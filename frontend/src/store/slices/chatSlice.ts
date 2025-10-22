import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import { ChatState, Message } from "../../types";

const initialState: ChatState = {
  messages: [
    {
      id: "1",
      type: "assistant",
      content: "Hello! I'm AURA, your AI assistant. How can I help you today?",
      timestamp: new Date(),
    },
  ],
  isLoading: false,
  isRecording: false,
};

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    addMessage: (state, action: PayloadAction<Message>) => {
      state.messages.push(action.payload);
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload;
    },
    setRecording: (state, action: PayloadAction<boolean>) => {
      state.isRecording = action.payload;
    },
    clearMessages: (state) => {
      state.messages = [initialState.messages[0]]; // Keep initial welcome message
    },
  },
});

export const { addMessage, setLoading, setRecording, clearMessages } =
  chatSlice.actions;

export default chatSlice.reducer;
