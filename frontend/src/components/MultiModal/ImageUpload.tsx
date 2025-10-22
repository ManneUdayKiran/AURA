import React, { useState, useCallback } from "react";
import {
  Upload,
  Button,
  Card,
  Typography,
  Spin,
  Progress,
  Space,
  Tag,
  Alert,
  Image,
  Row,
  Col,
} from "antd";
import {
  UploadOutlined,
  CameraOutlined,
  FileImageOutlined,
  ScanOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
} from "@ant-design/icons";
import type { UploadProps, UploadFile } from "antd/es/upload/interface";
import {
  multiModalService,
  type ImageInput,
} from "../../services/multiModalService";
import styles from "./ImageUpload.module.css";

const { Title, Text, Paragraph } = Typography;
const { Dragger } = Upload;

interface ImageUploadProps {
  onImageProcessed: (imageInput: ImageInput) => void;
  onProcessingStart?: () => void;
  onProcessingComplete?: () => void;
  disabled?: boolean;
  maxSize?: number; // in MB
}

interface ProcessingState {
  isProcessing: boolean;
  progress: number;
  stage: "uploading" | "ocr" | "analyzing" | "complete";
  error?: string;
}

const ImageUpload: React.FC<ImageUploadProps> = ({
  onImageProcessed,
  onProcessingStart,
  onProcessingComplete,
  disabled = false,
  maxSize = 10,
}) => {
  const [fileList, setFileList] = useState<UploadFile[]>([]);
  const [processingState, setProcessingState] = useState<ProcessingState>({
    isProcessing: false,
    progress: 0,
    stage: "uploading",
  });
  const [processedImage, setProcessedImage] = useState<ImageInput | null>(null);
  const [previewVisible, setPreviewVisible] = useState(false);

  const stageMessages = {
    uploading: "Uploading image...",
    ocr: "Extracting text from image...",
    analyzing: "Analyzing content...",
    complete: "Processing complete!",
  };

  const beforeUpload = (file: File) => {
    // Validate file type
    const isImage = file.type.startsWith("image/");
    if (!isImage) {
      setProcessingState((prev) => ({
        ...prev,
        error: "Please upload an image file (JPG, PNG, GIF, etc.)",
      }));
      return false;
    }

    // Validate file size
    const isValidSize = file.size / 1024 / 1024 < maxSize;
    if (!isValidSize) {
      setProcessingState((prev) => ({
        ...prev,
        error: `Image must be smaller than ${maxSize}MB`,
      }));
      return false;
    }

    return true;
  };

  const handleUpload = useCallback(
    async (file: File) => {
      if (disabled) return;

      onProcessingStart?.();
      setProcessingState({
        isProcessing: true,
        progress: 10,
        stage: "uploading",
      });

      try {
        // Simulate upload progress
        setProcessingState((prev) => ({ ...prev, progress: 30 }));

        // Start OCR processing
        setProcessingState((prev) => ({
          ...prev,
          progress: 50,
          stage: "ocr",
        }));

        const imageInput = await multiModalService.processImage(file);

        // Analyzing stage
        setProcessingState((prev) => ({
          ...prev,
          progress: 80,
          stage: "analyzing",
        }));

        // Complete processing
        setProcessingState((prev) => ({
          ...prev,
          progress: 100,
          stage: "complete",
        }));

        setProcessedImage(imageInput);
        onImageProcessed(imageInput);
        onProcessingComplete?.();

        // Reset processing state after delay
        setTimeout(() => {
          setProcessingState({
            isProcessing: false,
            progress: 0,
            stage: "uploading",
          });
        }, 1000);
      } catch (error) {
        console.error("Image processing failed:", error);
        setProcessingState({
          isProcessing: false,
          progress: 0,
          stage: "uploading",
          error: "Failed to process image. Please try again.",
        });
        onProcessingComplete?.();
      }
    },
    [disabled, onImageProcessed, onProcessingStart, onProcessingComplete]
  );

  const uploadProps: UploadProps = {
    name: "image",
    multiple: false,
    fileList,
    beforeUpload: (file) => {
      const isValid = beforeUpload(file);
      if (isValid) {
        const uploadFile: UploadFile = {
          uid: Date.now().toString(),
          name: file.name,
          status: "uploading",
          originFileObj: file,
        };
        setFileList([uploadFile]);
        handleUpload(file);
      }
      return false; // Prevent default upload
    },
    onRemove: () => {
      setFileList([]);
      setProcessedImage(null);
      setProcessingState({
        isProcessing: false,
        progress: 0,
        stage: "uploading",
      });
    },
    showUploadList: false,
  };

  const handleCameraCapture = () => {
    // Trigger camera input (for mobile devices)
    const input = document.createElement("input");
    input.type = "file";
    input.accept = "image/*";
    input.capture = "camera" as any; // TypeScript doesn't recognize this attribute
    input.onchange = (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (file && beforeUpload(file)) {
        const uploadFile: UploadFile = {
          uid: Date.now().toString(),
          name: file.name,
          status: "uploading",
          originFileObj: file,
        };
        setFileList([uploadFile]);
        handleUpload(file);
      }
    };
    input.click();
  };

  const getConfidenceColor = (confidence: number): string => {
    if (confidence >= 0.8) return "#52c41a";
    if (confidence >= 0.6) return "#faad14";
    return "#ff4d4f";
  };

  const getConfidenceText = (confidence: number): string => {
    if (confidence >= 0.8) return "High";
    if (confidence >= 0.6) return "Medium";
    return "Low";
  };

  return (
    <div className={styles.imageUpload}>
      <Card className={styles.uploadCard}>
        <div className={styles.uploadHeader}>
          <Title level={4}>
            <FileImageOutlined /> Upload Document or Screenshot
          </Title>
          <Paragraph type="secondary">
            Upload images of meeting agendas, assignments, schedules, emails, or
            any document. AURA will extract text and help you create tasks
            automatically.
          </Paragraph>
        </div>

        {/* Upload Area */}
        {!processedImage && (
          <div className={styles.uploadArea}>
            <Dragger
              {...uploadProps}
              className={styles.dragger}
              disabled={disabled}
            >
              <div className={styles.dragContent}>
                <ScanOutlined className={styles.uploadIcon} />
                <Title level={4}>Drop your document here</Title>
                <Text type="secondary">
                  Support JPG, PNG, GIF, PDF screenshots
                </Text>
                <Text
                  type="secondary"
                  style={{ display: "block", marginTop: "8px" }}
                >
                  Maximum file size: {maxSize}MB
                </Text>
              </div>
            </Dragger>

            <div className={styles.uploadActions}>
              <Space size="middle">
                <Button
                  icon={<UploadOutlined />}
                  size="large"
                  disabled={disabled}
                  onClick={() => {
                    // Trigger file input
                    const input = document.createElement("input");
                    input.type = "file";
                    input.accept = "image/*";
                    input.onchange = (e) => {
                      const file = (e.target as HTMLInputElement).files?.[0];
                      if (file && beforeUpload(file)) {
                        const uploadFile: UploadFile = {
                          uid: Date.now().toString(),
                          name: file.name,
                          status: "uploading",
                          originFileObj: file,
                        };
                        setFileList([uploadFile]);
                        handleUpload(file);
                      }
                    };
                    input.click();
                  }}
                >
                  Choose File
                </Button>
                <Button
                  icon={<CameraOutlined />}
                  size="large"
                  disabled={disabled}
                  onClick={handleCameraCapture}
                >
                  Take Photo
                </Button>
              </Space>
            </div>
          </div>
        )}

        {/* Processing State */}
        {processingState.isProcessing && (
          <Card className={styles.processingCard}>
            <Space direction="vertical" style={{ width: "100%" }}>
              <div className={styles.processingHeader}>
                <Spin size="large" />
                <Title level={4}>{stageMessages[processingState.stage]}</Title>
              </div>
              <Progress
                percent={processingState.progress}
                status={processingState.error ? "exception" : "active"}
                strokeColor={{
                  "0%": "#667eea",
                  "100%": "#764ba2",
                }}
              />
              <Text type="secondary">
                {processingState.stage === "ocr" &&
                  "This may take a few moments..."}
                {processingState.stage === "analyzing" &&
                  "Extracting tasks and dates..."}
              </Text>
            </Space>
          </Card>
        )}

        {/* Error Display */}
        {processingState.error && (
          <Alert
            message="Processing Error"
            description={processingState.error}
            type="error"
            closable
            onClose={() =>
              setProcessingState((prev) => ({ ...prev, error: undefined }))
            }
            className={styles.errorAlert}
          />
        )}

        {/* Processed Results */}
        {processedImage && !processingState.isProcessing && (
          <Card className={styles.resultCard}>
            <Row gutter={[16, 16]}>
              <Col xs={24} md={10}>
                <div className={styles.imagePreview}>
                  <Image
                    src={processedImage.preview}
                    alt="Uploaded document"
                    style={{ width: "100%", borderRadius: "8px" }}
                    preview={{
                      visible: previewVisible,
                      onVisibleChange: setPreviewVisible,
                    }}
                  />
                  <Button
                    type="link"
                    onClick={() => setPreviewVisible(true)}
                    className={styles.previewButton}
                  >
                    View Full Image
                  </Button>
                </div>
              </Col>
              <Col xs={24} md={14}>
                <div className={styles.extractedContent}>
                  <div className={styles.confidenceHeader}>
                    <Title level={5}>
                      <CheckCircleOutlined style={{ color: "#52c41a" }} />
                      Text Extracted Successfully
                    </Title>
                    <Tag
                      color={getConfidenceColor(processedImage.confidence || 0)}
                      className={styles.confidenceTag}
                    >
                      {getConfidenceText(processedImage.confidence || 0)}{" "}
                      Confidence
                    </Tag>
                  </div>

                  <div className={styles.extractedText}>
                    {processedImage.extractedText ? (
                      <Paragraph className={styles.textContent}>
                        {processedImage.extractedText}
                      </Paragraph>
                    ) : (
                      <div className={styles.noText}>
                        <ExclamationCircleOutlined />
                        <Text type="secondary">
                          No text could be extracted from this image. Try
                          uploading a clearer image or document.
                        </Text>
                      </div>
                    )}
                  </div>

                  {processedImage.extractedText && (
                    <div className={styles.processingHint}>
                      <Text type="secondary">
                        💡 Now you can add voice commands or additional text to
                        help AURA understand what to do with this information.
                      </Text>
                    </div>
                  )}
                </div>
              </Col>
            </Row>
          </Card>
        )}
      </Card>
    </div>
  );
};

export default ImageUpload;
