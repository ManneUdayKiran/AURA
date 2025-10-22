# Google Calendar Integration Setup Guide

## Overview

The Aura AI Tutor now includes Google Calendar integration to automatically sync your events and reminders with Google Calendar, providing seamless cross-platform access to your schedule.

## 🔧 Backend Setup

### 1. Install Required Dependencies

The required packages are already in `requirements.txt`:

```
google-api-python-client==2.110.0
google-auth-httplib2==0.2.0
google-auth-oauthlib==1.2.0
```

Install them with:

```bash
pip install -r requirements.txt
```

### 2. Google Cloud Console Setup

1. **Create a Google Cloud Project**:

   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one

2. **Enable Google Calendar API**:

   - Navigate to "APIs & Services" > "Library"
   - Search for "Google Calendar API"
   - Click "Enable"

3. **Create OAuth 2.0 Credentials**:

   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Select "Desktop application"
   - Download the JSON file

4. **Configure OAuth Consent Screen**:
   - Go to "APIs & Services" > "OAuth consent screen"
   - Configure the consent screen with your app information
   - Add test users if in development mode

### 3. Environment Configuration

Add to your `.env` file:

```env
# Google Calendar Integration
GOOGLE_CALENDAR_CREDENTIALS_FILE=path/to/your/credentials.json
GOOGLE_CREDENTIALS_DIR=./google_credentials
```

Alternatively, set the credentials as an environment variable:

```env
GOOGLE_CALENDAR_CLIENT_CONFIG={"web":{"client_id":"your-client-id","client_secret":"your-secret"}}
```

## 🎯 Frontend Integration

### 1. Fixed API Path Issues

- Updated calendar service to use correct base URL `/calendar` instead of `/api/v1/calendar`
- This fixes the 404 error with double `/api/v1/api/v1/calendar/events` paths

### 2. Google Calendar Component

Created `GoogleCalendarIntegration.tsx` component with:

- OAuth authorization flow
- Event synchronization
- Status checking
- User-friendly setup wizard

### 3. Usage Example

```tsx
import GoogleCalendarIntegration from "./components/Calendar/GoogleCalendarIntegration";

function CalendarPage() {
  return (
    <div>
      <h1>Calendar Management</h1>
      <GoogleCalendarIntegration
        onSync={(success) => {
          if (success) {
            console.log("Events synced successfully!");
          }
        }}
      />
    </div>
  );
}
```

## 🚀 Features Implemented

### Backend Endpoints

- `GET /api/v1/calendar/google/auth-url` - Get authorization URL
- `POST /api/v1/calendar/google/authorize` - Complete OAuth flow
- `POST /api/v1/calendar/google/sync` - Sync events to Google Calendar
- `POST /api/v1/calendar/google/create-event` - Create event with Google sync

### Frontend Features

- **Authorization Wizard**: Step-by-step Google Calendar connection
- **Status Monitoring**: Real-time connection status display
- **Sync Management**: One-click event synchronization
- **Error Handling**: User-friendly error messages and recovery

### Google Calendar Service

- OAuth 2.0 authentication flow
- Event CRUD operations (Create, Read, Update, Delete)
- Automatic credential refresh
- Secure credential storage
- Event format conversion between internal and Google formats

## 🔄 How It Works

### Authorization Flow:

1. User clicks "Connect Google Calendar"
2. System generates Google OAuth URL
3. User authorizes in Google's interface
4. User enters authorization code
5. System exchanges code for access tokens
6. Tokens stored securely for future use

### Event Synchronization:

1. User creates event in Aura
2. Event saved to internal database
3. If Google Calendar connected, event automatically synced
4. Google Calendar ID stored with internal event
5. Future updates sync both ways

## 🛡️ Security Features

- **OAuth 2.0**: Industry-standard secure authorization
- **Token Refresh**: Automatic token renewal
- **Scoped Access**: Only calendar read/write permissions
- **Secure Storage**: Encrypted credential storage
- **Error Recovery**: Graceful handling of auth failures

## 📱 User Experience

- **Visual Status**: Clear indication of connection status
- **One-Click Setup**: Streamlined authorization process
- **Automatic Sync**: Background synchronization
- **Cross-Platform**: Access events on all devices
- **Real-time Updates**: Immediate sync feedback

## 🔧 Troubleshooting

### Common Issues:

1. **404 Calendar API Error**:

   - ✅ Fixed by correcting API base path
   - Calendar service now uses `/calendar` instead of `/api/v1/calendar`

2. **Authorization Failures**:

   - Check Google Cloud credentials
   - Verify OAuth consent screen setup
   - Ensure correct redirect URI configuration

3. **Sync Issues**:
   - Verify Google Calendar API is enabled
   - Check network connectivity
   - Review error logs for specific issues

## 🎉 Next Steps

1. **Two-Way Sync**: Implement Google→Aura event synchronization
2. **Multiple Calendars**: Support for multiple Google calendars
3. **Conflict Resolution**: Handle scheduling conflicts intelligently
4. **Mobile Support**: Mobile app integration
5. **Team Calendars**: Shared calendar functionality

The Google Calendar integration is now ready to use! Users can connect their Google Calendar and automatically sync events for seamless cross-platform scheduling.
