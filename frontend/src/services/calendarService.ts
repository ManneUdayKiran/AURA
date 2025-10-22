import apiClient from "./api";

export interface CalendarEvent {
  id: string;
  title: string;
  description?: string;
  start_date: string;
  end_date?: string;
  event_type: string;
  priority: string;
  location?: string;
  attendees?: string[];
  recurrence_pattern?: string;
  reminder_minutes?: number;
  is_all_day?: boolean;
  created_by: string;
  conversation_id?: string;
  created_at: string;
  updated_at: string;
}

export interface EventCreate {
  title: string;
  description?: string;
  start_date: string;
  end_date?: string;
  event_type?: string;
  priority?: string;
  location?: string;
  attendees?: string[];
  recurrence_pattern?: string;
  reminder_minutes?: number;
  is_all_day?: boolean;
}

export interface BirthdayReminderRequest {
  name: string;
  birth_date: string;
  yearly_reminder?: boolean;
}

export interface SmartEventRequest {
  text: string;
  conversation_id?: string;
}

export interface EventExtractionResult {
  is_calendar_request: boolean;
  title?: string;
  description?: string;
  start_date?: string;
  event_type?: string;
  priority?: string;
  person_name?: string;
  confidence_score: number;
  extracted_entities: Record<string, any>;
  suggested_reminders?: string[];
}

class CalendarService {
  private baseUrl = "/calendar";

  // Basic CRUD operations
  async createEvent(eventData: EventCreate): Promise<CalendarEvent> {
    const response = await apiClient.post<CalendarEvent>(
      `${this.baseUrl}/events`,
      eventData
    );
    return response.data;
  }

  async getEvents(
    startDate?: string,
    endDate?: string,
    eventType?: string,
    limit?: number,
    offset?: number
  ): Promise<{ events: CalendarEvent[]; total: number }> {
    const params = new URLSearchParams();
    if (startDate) params.append("start_date", startDate);
    if (endDate) params.append("end_date", endDate);
    if (eventType) params.append("event_type", eventType);
    if (limit) params.append("limit", limit.toString());
    if (offset) params.append("offset", offset.toString());

    const response = await apiClient.get<{
      events: CalendarEvent[];
      total: number;
    }>(`${this.baseUrl}/events?${params.toString()}`);
    return response.data;
  }

  async getEvent(eventId: string): Promise<CalendarEvent> {
    const response = await apiClient.get<CalendarEvent>(
      `${this.baseUrl}/events/${eventId}`
    );
    return response.data;
  }

  async updateEvent(
    eventId: string,
    eventData: Partial<EventCreate>
  ): Promise<CalendarEvent> {
    const response = await apiClient.put<CalendarEvent>(
      `${this.baseUrl}/events/${eventId}`,
      eventData
    );
    return response.data;
  }

  async deleteEvent(eventId: string): Promise<{ message: string }> {
    const response = await apiClient.delete<{ message: string }>(
      `${this.baseUrl}/events/${eventId}`
    );
    return response.data;
  }

  // Smart event creation from natural language
  async createSmartEvent(request: SmartEventRequest): Promise<{
    event: CalendarEvent;
    extraction_result: EventExtractionResult;
  }> {
    const response = await apiClient.post<{
      event: CalendarEvent;
      extraction_result: EventExtractionResult;
    }>(`${this.baseUrl}/smart-create`, request);
    return response.data;
  }

  // Extract event information from text
  async extractEventFromText(
    request: SmartEventRequest
  ): Promise<EventExtractionResult> {
    const response = await apiClient.post<EventExtractionResult>(
      `${this.baseUrl}/extract-event`,
      request
    );
    return response.data;
  }

  // Birthday reminders
  async createBirthdayReminder(
    request: BirthdayReminderRequest
  ): Promise<CalendarEvent> {
    const response = await apiClient.post<CalendarEvent>(
      `${this.baseUrl}/birthday-reminder`,
      request
    );
    return response.data;
  }

  // Get events by type
  async getBirthdays(month?: number, year?: number): Promise<CalendarEvent[]> {
    const params = new URLSearchParams();
    if (month) params.append("month", month.toString());
    if (year) params.append("year", year.toString());

    const response = await apiClient.get<CalendarEvent[]>(
      `${this.baseUrl}/birthdays?${params.toString()}`
    );
    return response.data;
  }

  async getReminders(
    daysAhead?: number,
    includeCompleted?: boolean
  ): Promise<CalendarEvent[]> {
    const params = new URLSearchParams();
    if (daysAhead) params.append("days_ahead", daysAhead.toString());
    if (includeCompleted !== undefined) {
      params.append("include_completed", includeCompleted.toString());
    }

    const response = await apiClient.get<CalendarEvent[]>(
      `${this.baseUrl}/reminders?${params.toString()}`
    );
    return response.data;
  }

  // Utility methods for date handling
  formatEventDate(dateStr: string): string {
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US", {
      weekday: "long",
      year: "numeric",
      month: "long",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  formatEventTime(dateStr: string): string {
    const date = new Date(dateStr);
    return date.toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  // Check if text might be a calendar request
  isCalendarRequest(text: string): boolean {
    const calendarKeywords = [
      "birthday",
      "reminder",
      "meeting",
      "appointment",
      "event",
      "schedule",
      "calendar",
      "date",
      "time",
      "remind me",
      "set up",
      "plan",
      "book",
      "reserve",
    ];

    const datePatterns = [
      /\b\d{1,2}\/\d{1,2}\/\d{4}\b/, // MM/DD/YYYY
      /\b\d{1,2}-\d{1,2}-\d{4}\b/, // MM-DD-YYYY
      /\b(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2},?\s+\d{4}\b/i,
      /\b\d{1,2}\s+(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}\b/i,
      /\btomorrow\b/i,
      /\bnext\s+(week|month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b/i,
      /\bin\s+\d+\s+(days?|weeks?|months?)\b/i,
    ];

    const lowerText = text.toLowerCase();

    // Check for calendar keywords
    const hasKeywords = calendarKeywords.some((keyword) =>
      lowerText.includes(keyword)
    );

    // Check for date patterns
    const hasDatePattern = datePatterns.some((pattern) => pattern.test(text));

    return hasKeywords || hasDatePattern;
  }

  // Get calendar view data for a specific month
  async getCalendarViewData(
    year: number,
    month: number
  ): Promise<{
    events: CalendarEvent[];
    monthStats: {
      totalEvents: number;
      birthdays: number;
      meetings: number;
      reminders: number;
    };
  }> {
    const startDate = new Date(year, month - 1, 1).toISOString();
    const endDate = new Date(year, month, 0, 23, 59, 59).toISOString();

    const { events } = await this.getEvents(startDate, endDate);

    const monthStats = {
      totalEvents: events.length,
      birthdays: events.filter((e) => e.event_type === "birthday").length,
      meetings: events.filter((e) => e.event_type === "meeting").length,
      reminders: events.filter((e) => e.event_type === "reminder").length,
    };

    return { events, monthStats };
  }

  // Google Calendar Integration Methods
  async getGoogleCalendarAuthUrl(): Promise<{ auth_url: string }> {
    const response = await apiClient.get<{ auth_url: string }>(
      `${this.baseUrl}/google/auth-url`
    );
    return response.data;
  }

  async authorizeGoogleCalendar(
    authCode: string
  ): Promise<{ message: string }> {
    const response = await apiClient.post<{ message: string }>(
      `${this.baseUrl}/google/authorize`,
      { auth_code: authCode }
    );
    return response.data;
  }

  async syncEventsToGoogle(): Promise<{
    success: boolean;
    message: string;
    synced_count?: number;
    needs_auth?: boolean;
  }> {
    const response = await apiClient.post<{
      success: boolean;
      message: string;
      synced_count?: number;
      needs_auth?: boolean;
    }>(`${this.baseUrl}/google/sync`);
    return response.data;
  }

  async createEventWithGoogleSync(eventData: EventCreate): Promise<{
    success: boolean;
    event: CalendarEvent;
    google_calendar_id?: string;
    google_synced: boolean;
  }> {
    const response = await apiClient.post<{
      success: boolean;
      event: CalendarEvent;
      google_calendar_id?: string;
      google_synced: boolean;
    }>(`${this.baseUrl}/google/create-event`, eventData);
    return response.data;
  }

  // Check if user has Google Calendar authorization
  async checkGoogleCalendarStatus(): Promise<{
    authorized: boolean;
    needs_auth: boolean;
  }> {
    try {
      const result = await this.syncEventsToGoogle();
      return {
        authorized: result.success,
        needs_auth: result.needs_auth || false,
      };
    } catch (error) {
      return {
        authorized: false,
        needs_auth: true,
      };
    }
  }
}

export const calendarService = new CalendarService();
