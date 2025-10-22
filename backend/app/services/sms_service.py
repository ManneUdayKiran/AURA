"""SMS service using Twilio for smart reminders and notifications."""
import os
import logging
from typing import Optional, Dict, Any
from twilio.rest import Client
from twilio.base.exceptions import TwilioException

from app.core.config import settings

logger = logging.getLogger(__name__)

class SMSService:
    """Service for sending SMS messages using Twilio."""
    
    def __init__(self):
        self.account_sid = getattr(settings, 'TWILIO_ACCOUNT_SID', None)
        self.auth_token = getattr(settings, 'TWILIO_AUTH_TOKEN', None)
        self.phone_number = getattr(settings, 'TWILIO_PHONE_NUMBER', None)
        
        if self.is_configured():
            self.client = Client(self.account_sid, self.auth_token)
        else:
            self.client = None
            logger.warning("Twilio SMS service not configured. SMS functionality will be disabled.")
    
    def is_configured(self) -> bool:
        """Check if Twilio SMS service is properly configured."""
        return bool(self.account_sid and self.auth_token and self.phone_number)
    
    async def send_sms(self, to_phone: str, message: str) -> Dict[str, Any]:
        """Send SMS message to a phone number."""
        if not self.is_configured():
            logger.error("SMS service not configured")
            return {
                "success": False,
                "error": "SMS service not configured",
                "message_sid": None
            }
        
        try:
            # Clean phone number format
            to_phone = self._format_phone_number(to_phone)
            
            # Send SMS
            message_obj = self.client.messages.create(
                body=message,
                from_=self.phone_number,
                to=to_phone
            )
            
            logger.info(f"SMS sent successfully to {to_phone}. SID: {message_obj.sid}")
            
            return {
                "success": True,
                "message_sid": message_obj.sid,
                "status": message_obj.status,
                "to": to_phone,
                "error": None
            }
            
        except TwilioException as e:
            logger.error(f"Twilio error sending SMS to {to_phone}: {e}")
            return {
                "success": False,
                "error": f"Twilio error: {str(e)}",
                "message_sid": None
            }
        except Exception as e:
            logger.error(f"Unexpected error sending SMS to {to_phone}: {e}")
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "message_sid": None
            }
    
    def _format_phone_number(self, phone: str) -> str:
        """Format phone number to E.164 format."""
        # Remove all non-digit characters
        digits_only = ''.join(filter(str.isdigit, phone))
        
        # Add country code if missing (assuming US)
        if len(digits_only) == 10:
            return f"+1{digits_only}"
        elif len(digits_only) == 11 and digits_only.startswith('1'):
            return f"+{digits_only}"
        else:
            # Return as is with + prefix if not already there
            return phone if phone.startswith('+') else f"+{phone}"
    
    async def send_task_reminder(self, to_phone: str, task_title: str, due_time: str) -> Dict[str, Any]:
        """Send task reminder SMS."""
        message = f"🎯 AURA Reminder: '{task_title}' is due {due_time}. Don't forget to complete it!"
        return await self.send_sms(to_phone, message)
    
    async def send_meeting_reminder(self, to_phone: str, meeting_title: str, start_time: str) -> Dict[str, Any]:
        """Send meeting reminder SMS."""
        message = f"📅 AURA Meeting Reminder: '{meeting_title}' starts {start_time}. Get ready!"
        return await self.send_sms(to_phone, message)
    
    async def send_wellness_reminder(self, to_phone: str, reminder_type: str) -> Dict[str, Any]:
        """Send wellness reminder SMS."""
        wellness_messages = {
            "break": "🌱 Time for a break! Step away from work and recharge for a few minutes.",
            "water": "💧 Hydration reminder! Don't forget to drink some water.",
            "lunch": "🍽️ Lunch break! Take time to eat and refuel your body.",
            "exercise": "🏃‍♂️ Time to move! A little exercise can boost your energy and focus.",
            "sleep": "😴 Wind down time! Consider preparing for a good night's sleep."
        }
        
        message = wellness_messages.get(reminder_type, "🌱 AURA Wellness Reminder: Take care of yourself!")
        return await self.send_sms(to_phone, message)
    
    async def send_deadline_alert(self, to_phone: str, project_name: str, deadline: str) -> Dict[str, Any]:
        """Send urgent deadline alert SMS."""
        message = f"⚠️ URGENT: '{project_name}' deadline is {deadline}! Make sure you're on track."
        return await self.send_sms(to_phone, message)
    
    async def send_custom_reminder(self, to_phone: str, title: str, message: str) -> Dict[str, Any]:
        """Send custom reminder SMS."""
        formatted_message = f"🔔 AURA: {title}\n{message}"
        return await self.send_sms(to_phone, formatted_message)
    
    async def get_message_status(self, message_sid: str) -> Dict[str, Any]:
        """Get the status of a sent message."""
        if not self.is_configured():
            return {"error": "SMS service not configured"}
        
        try:
            message = self.client.messages(message_sid).fetch()
            return {
                "sid": message.sid,
                "status": message.status,
                "to": message.to,
                "from": message.from_,
                "body": message.body,
                "date_sent": message.date_sent,
                "error_message": message.error_message
            }
        except TwilioException as e:
            logger.error(f"Error fetching message status: {e}")
            return {"error": str(e)}


# Global SMS service instance
sms_service = SMSService()

async def get_sms_service() -> SMSService:
    """Get the SMS service instance."""
    return sms_service