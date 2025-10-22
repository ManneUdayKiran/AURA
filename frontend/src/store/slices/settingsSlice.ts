import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import { Settings } from "../../types";

const initialState: Settings = {
  notifications: {
    email: true,
    push: true,
    sms: false,
    taskReminders: true,
    dailySummary: true,
  },
  privacy: {
    dataCollection: false,
    analytics: true,
    personalizedAds: false,
  },
  preferences: {
    theme: "light",
    language: "en",
    timezone: "UTC",
    dateFormat: "MM/DD/YYYY",
  },
};

const settingsSlice = createSlice({
  name: "settings",
  initialState,
  reducers: {
    updateNotifications: (
      state,
      action: PayloadAction<Partial<Settings["notifications"]>>
    ) => {
      state.notifications = { ...state.notifications, ...action.payload };
    },
    updatePrivacy: (
      state,
      action: PayloadAction<Partial<Settings["privacy"]>>
    ) => {
      state.privacy = { ...state.privacy, ...action.payload };
    },
    updatePreferences: (
      state,
      action: PayloadAction<Partial<Settings["preferences"]>>
    ) => {
      state.preferences = { ...state.preferences, ...action.payload };
    },
    updateSettings: (state, action: PayloadAction<Partial<Settings>>) => {
      return { ...state, ...action.payload };
    },
    resetSettings: () => {
      return initialState;
    },
  },
});

export const {
  updateNotifications,
  updatePrivacy,
  updatePreferences,
  updateSettings,
  resetSettings,
} = settingsSlice.actions;

export default settingsSlice.reducer;
