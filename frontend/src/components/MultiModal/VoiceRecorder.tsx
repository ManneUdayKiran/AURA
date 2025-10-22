import React, { useState, useRef, useEffect, useCallback } from "react";
import {
  Button,
  Card,
  Typography,
  Space,
  Progress,
  Alert,
  Tooltip,
  Tag,
  Switch,
  Divider,
} from "antd";
import {
  AudioOutlined,
  PauseOutlined,
  PlayCircleOutlined,
  StopOutlined,
  DeleteOutlined,
  SoundOutlined,
  CheckCircleOutlined,
  MicrophoneIcon,
} from "@ant-design/icons";
import {
  multiModalService,
  type VoiceInput,
} from "../../services/multiModalService";
import styles from "./VoiceRecorder.module.css";

const { Title, Text } = Typography;

interface VoiceRecorderProps {
  onVoiceProcessed: (voiceInput: VoiceInput) => void;
  onRecordingStart?: () => void;
  onRecordingStop?: () => void;
  disabled?: boolean;
  maxDuration?: number; // in seconds
  autoTranscribe?: boolean;
}

interface RecordingState {
  isRecording: boolean;
  isPaused: boolean;
  isPlaying: boolean;
  isProcessing: boolean;
  duration: number;
  error?: string;
}

const VoiceRecorder: React.FC<VoiceRecorderProps> = ({
  onVoiceProcessed,
  onRecordingStart,
  onRecordingStop,
  disabled = false,
  maxDuration = 120, // 2 minutes default
  autoTranscribe = true,
}) => {
  const [recordingState, setRecordingState] = useState<RecordingState>({
    isRecording: false,
    isPaused: false,
    isPlaying: false,
    isProcessing: false,
    duration: 0,
  });
  const [processedVoice, setProcessedVoice] = useState<VoiceInput | null>(null);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const [audioUrl, setAudioUrl] = useState<string | null>(null);
  const [transcript, setTranscript] = useState<string>("");
  const [isListening, setIsListening] = useState<boolean>(false);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const speechRecognitionRef = useRef<any>(null);

  // Initialize speech recognition
  const initializeSpeechRecognition = useCallback(() => {
    if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
      const SpeechRecognition =
        (window as any).SpeechRecognition ||
        (window as any).webkitSpeechRecognition;
      const recognition = new SpeechRecognition();

      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.lang = "en-US";

      recognition.onstart = () => {
        console.log("Speech recognition started");
        setIsListening(true);
        setRecordingState((prev) => ({
          ...prev,
          isProcessing: false,
          error: undefined,
        }));
      };

      recognition.onresult = (event: any) => {
        let finalTranscript = "";
        let interimTranscript = "";

        for (let i = event.resultIndex; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            finalTranscript += transcript;
          } else {
            interimTranscript += transcript;
          }
        }

        const fullTranscript = (transcript + " " + finalTranscript).trim();
        setTranscript(fullTranscript);

        if (finalTranscript) {
          // Process the voice input
          const voiceInput: VoiceInput = {
            audioBlob: new Blob(),
            transcript: fullTranscript,
            confidence: 0.8,
          };
          setProcessedVoice(voiceInput);
          onVoiceProcessed(voiceInput);
        }
      };

      recognition.onerror = (event: any) => {
        console.error("Speech recognition error:", event.error);
        setRecordingState((prev) => ({
          ...prev,
          error: `Speech recognition error: ${event.error}. Please try again.`,
        }));
        setIsListening(false);
      };

      recognition.onend = () => {
        console.log("Speech recognition ended");
        setIsListening(false);
      };

      speechRecognitionRef.current = recognition;
      return recognition;
    }
    return null;
  }, [onVoiceProcessed, transcript]);

  // Initialize media recorder for audio recording
  const initializeRecorder = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          sampleRate: 44100,
        },
      });

      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: MediaRecorder.isTypeSupported("audio/webm")
          ? "audio/webm"
          : "audio/mp4",
      });

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        setAudioBlob(blob);
        setAudioUrl(URL.createObjectURL(blob));
        chunksRef.current = [];

        // Stop all tracks to release microphone
        stream.getTracks().forEach((track) => track.stop());
      };

      mediaRecorderRef.current = mediaRecorder;
      return mediaRecorder;
    } catch (error) {
      console.error("Failed to initialize recorder:", error);
      setRecordingState((prev) => ({
        ...prev,
        error: "Microphone access denied. Please allow microphone permissions.",
      }));
      return null;
    }
  }, []);

  // Start live transcription
  const startLiveTranscription = useCallback(async () => {
    if (disabled || isListening) return;

    const recognition = initializeSpeechRecognition();
    if (!recognition) {
      setRecordingState((prev) => ({
        ...prev,
        error:
          "Speech recognition not supported in your browser. Please use Chrome, Edge, or Safari.",
      }));
      return;
    }

    setRecordingState({
      isRecording: true,
      isPaused: false,
      isPlaying: false,
      isProcessing: false,
      duration: 0,
    });

    setTranscript("");
    setProcessedVoice(null);

    try {
      recognition.start();
      onRecordingStart?.();

      // Start duration timer
      intervalRef.current = setInterval(() => {
        setRecordingState((prev) => {
          const newDuration = prev.duration + 1;

          // Auto-stop at max duration
          if (newDuration >= maxDuration) {
            setTimeout(() => stopLiveTranscription(), 100);
            return { ...prev, duration: maxDuration };
          }

          return { ...prev, duration: newDuration };
        });
      }, 1000);
    } catch (error) {
      console.error("Failed to start speech recognition:", error);
      setRecordingState((prev) => ({
        ...prev,
        error:
          "Failed to start speech recognition. Please check microphone permissions.",
      }));
    }
  }, [
    disabled,
    isListening,
    initializeSpeechRecognition,
    maxDuration,
    onRecordingStart,
  ]);

  // Start audio recording (for playback)
  const startAudioRecording = useCallback(async () => {
    if (disabled || recordingState.isRecording) return;

    const recorder = await initializeRecorder();
    if (!recorder) return;

    setAudioBlob(null);
    setAudioUrl(null);

    recorder.start(1000); // Collect data every second
  }, [disabled, recordingState.isRecording, initializeRecorder]);

  // Stop live transcription
  const stopLiveTranscription = useCallback(() => {
    if (!isListening || !speechRecognitionRef.current) return;

    speechRecognitionRef.current.stop();

    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }

    setRecordingState((prev) => ({
      ...prev,
      isRecording: false,
      isPaused: false,
    }));

    setIsListening(false);
    onRecordingStop?.();
  }, [isListening, onRecordingStop]);

  // Stop audio recording
  const stopRecording = useCallback(() => {
    if (!recordingState.isRecording || !mediaRecorderRef.current) return;

    mediaRecorderRef.current.stop();

    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }

    setRecordingState((prev) => ({
      ...prev,
      isRecording: false,
      isPaused: false,
    }));

    onRecordingStop?.();
  }, [recordingState.isRecording, onRecordingStop]);

  // Clear recording
  const clearRecording = useCallback(() => {
    if (speechRecognitionRef.current) {
      speechRecognitionRef.current.stop();
    }
    setAudioBlob(null);
    setAudioUrl(null);
    setProcessedVoice(null);
    setTranscript("");
    setIsListening(false);
    setRecordingState({
      isRecording: false,
      isPaused: false,
      isPlaying: false,
      isProcessing: false,
      duration: 0,
    });
  }, []);

  // Format duration
  const formatDuration = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  // Get recording progress percentage
  const getProgress = (): number => {
    return Math.min((recordingState.duration / maxDuration) * 100, 100);
  };

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      stopLiveTranscription();
      stopRecording();
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
      if (audioUrl) {
        URL.revokeObjectURL(audioUrl);
      }
      if (speechRecognitionRef.current) {
        speechRecognitionRef.current.stop();
      }
    };
  }, [stopRecording, stopLiveTranscription, audioUrl]);

  return (
    <div className={styles.voiceRecorder}>
      <Card className={styles.recorderCard}>
        <div className={styles.recorderHeader}>
          <Title level={4}>
            <AudioOutlined /> Voice Input
          </Title>
          <Text type="secondary">
            Record voice commands to combine with your uploaded documents
          </Text>
        </div>

        {/* Recording Controls */}
        <div className={styles.recordingControls}>
          {!recordingState.isRecording && !processedVoice && (
            <div className={styles.startRecording}>
              <Space
                direction="vertical"
                style={{ width: "100%", textAlign: "center" }}
              >
                <Button
                  type="primary"
                  size="large"
                  icon={<AudioOutlined />}
                  onClick={startLiveTranscription}
                  disabled={disabled}
                  className={styles.recordButton}
                >
                  Start Voice Command
                </Button>
                <Text type="secondary" className={styles.maxDurationHint}>
                  Speak your command clearly (max {formatDuration(maxDuration)})
                </Text>
                <Text type="secondary" style={{ fontSize: "12px" }}>
                  💡 Try: "Schedule this for tomorrow at 2 PM" or "Create a
                  reminder for Friday"
                </Text>
              </Space>
            </div>
          )}

          {recordingState.isRecording && (
            <div className={styles.activeRecording}>
              <div className={styles.recordingIndicator}>
                <div className={styles.pulseAnimation} />
                <Space
                  direction="vertical"
                  style={{ textAlign: "center", width: "100%" }}
                >
                  <Text strong className={styles.recordingText}>
                    🎤 Listening... {formatDuration(recordingState.duration)}
                  </Text>
                  {transcript && (
                    <Text type="secondary" className={styles.liveTranscript}>
                      "{transcript}"
                    </Text>
                  )}
                </Space>
              </div>

              <Progress
                percent={getProgress()}
                showInfo={false}
                strokeColor={{
                  "0%": "#52c41a",
                  "50%": "#faad14",
                  "100%": "#ff4d4f",
                }}
                className={styles.durationProgress}
              />

              <Button
                type="primary"
                danger
                icon={<StopOutlined />}
                onClick={stopLiveTranscription}
                size="large"
                className={styles.stopButton}
              >
                Stop Listening
              </Button>
            </div>
          )}

          {/* Reset Controls */}
          {processedVoice && !recordingState.isRecording && (
            <div className={styles.resetControls}>
              <Space>
                <Button
                  type="default"
                  icon={<AudioOutlined />}
                  onClick={() => {
                    clearRecording();
                  }}
                >
                  Record New Command
                </Button>
                <Tooltip title="Clear voice command">
                  <Button
                    type="text"
                    danger
                    icon={<DeleteOutlined />}
                    onClick={clearRecording}
                  />
                </Tooltip>
              </Space>
            </div>
          )}
        </div>

        {/* Processing State */}
        {recordingState.isProcessing && (
          <div className={styles.processingState}>
            <Space
              direction="vertical"
              style={{ width: "100%", textAlign: "center" }}
            >
              <SoundOutlined className={styles.processingIcon} />
              <Text>Transcribing your voice...</Text>
              <Progress percent={100} showInfo={false} status="active" />
            </Space>
          </div>
        )}

        {/* Transcription Results */}
        {processedVoice && (
          <Card className={styles.transcriptionCard}>
            <div className={styles.transcriptionHeader}>
              <Title level={5}>
                <CheckCircleOutlined style={{ color: "#52c41a" }} />
                Voice Transcription
              </Title>
              {processedVoice.confidence !== undefined && (
                <Tag
                  color={
                    processedVoice.confidence > 0.8
                      ? "green"
                      : processedVoice.confidence > 0.6
                      ? "orange"
                      : "red"
                  }
                >
                  {Math.round((processedVoice.confidence || 0) * 100)}%
                  Confidence
                </Tag>
              )}
            </div>

            <div className={styles.transcriptionText}>
              {processedVoice.transcript ? (
                <Text className={styles.transcriptContent}>
                  "{processedVoice.transcript}"
                </Text>
              ) : (
                <Text type="secondary" className={styles.noTranscript}>
                  Could not transcribe audio. Please try speaking more clearly.
                </Text>
              )}
            </div>

            {processedVoice.transcript && (
              <div className={styles.transcriptionHint}>
                <Text type="secondary">
                  💡 Voice command will be combined with any uploaded images to
                  create intelligent suggestions.
                </Text>
              </div>
            )}
          </Card>
        )}

        {/* Error Display */}
        {recordingState.error && (
          <Alert
            message="Recording Error"
            description={recordingState.error}
            type="error"
            closable
            onClose={() =>
              setRecordingState((prev) => ({ ...prev, error: undefined }))
            }
            className={styles.errorAlert}
          />
        )}

        {/* Settings */}
        <div className={styles.recorderSettings}>
          <Space>
            <Text type="secondary">Auto-transcribe:</Text>
            <Switch
              checked={autoTranscribe}
              size="small"
              disabled={recordingState.isRecording}
            />
          </Space>
        </div>
      </Card>
    </div>
  );
};

export default VoiceRecorder;
