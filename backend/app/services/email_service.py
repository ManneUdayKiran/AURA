"""Email notification service for task management."""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Dict, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor
import jinja2

from app.core.config import settings
from app.models.task import TaskInDB
from app.models.user import UserInDB

logger = logging.getLogger(__name__)

class EmailService:
    """Email service for sending task-related notifications."""
    
    def __init__(self):
        self.smtp_server = getattr(settings, 'SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = getattr(settings, 'SMTP_PORT', 587)
        self.smtp_username = getattr(settings, 'SMTP_USERNAME', None)
        self.smtp_password = getattr(settings, 'SMTP_PASSWORD', None)
        self.from_email = getattr(settings, 'FROM_EMAIL', self.smtp_username)
        self.from_name = getattr(settings, 'FROM_NAME', 'AURA Task Manager')
        
        # Log email configuration for debugging
        logger.info(f"Email service configured: server={self.smtp_server}, port={self.smtp_port}, username={self.smtp_username is not None}")
        logger.info(f"Email service is_configured: {self.is_configured()}")
        
        # Initialize Jinja2 for email templates
        self.template_env = jinja2.Environment(
            loader=jinja2.DictLoader(self._get_email_templates())
        )
        
        # Thread pool for sending emails asynchronously
        self.executor = ThreadPoolExecutor(max_workers=3)
    
    def is_configured(self) -> bool:
        """Check if email service is properly configured."""
        return bool(self.smtp_username and self.smtp_password)
    
    def _get_email_templates(self) -> Dict[str, str]:
        """Get email templates for different notification types."""
        return {
            'task_reminder': '''
<!DOCTYPE html>
<html>
<head>
    <title>Task Reminder - AURA</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .header { background-color: #1890ff; color: white; padding: 20px; text-align: center; }
        .content { padding: 20px; }
        .task { background-color: #f8f9fa; padding: 15px; margin: 10px 0; border-left: 4px solid #1890ff; }
        .priority-high { border-left-color: #ff4d4f; }
        .priority-medium { border-left-color: #faad14; }
        .priority-low { border-left-color: #52c41a; }
        .footer { background-color: #f0f0f0; padding: 10px; text-align: center; font-size: 12px; }
        .button { background-color: #1890ff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🎯 Task Reminder from AURA</h1>
    </div>
    <div class="content">
        <p>Hello {{ user_name }},</p>
        <p>{{ message }}</p>
        
        {% if tasks %}
        <h3>Tasks requiring your attention:</h3>
        {% for task in tasks %}
        <div class="task priority-{{ task.priority }}">
            <h4>{{ task.title }}</h4>
            <p><strong>Description:</strong> {{ task.description or 'No description' }}</p>
            <p><strong>Priority:</strong> {{ task.priority.title() }}</p>
            <p><strong>Status:</strong> {{ task.status.replace('-', ' ').title() }}</p>
            {% if task.due_date %}
            <p><strong>Due:</strong> {{ task.due_date.strftime('%B %d, %Y at %I:%M %p') }}</p>
            {% endif %}
            {% if task.tags %}
            <p><strong>Tags:</strong> {{ task.tags | join(', ') }}</p>
            {% endif %}
        </div>
        {% endfor %}
        {% endif %}
        
        <p style="margin-top: 30px;">
            <a href="{{ app_url }}" class="button">Open AURA</a>
        </p>
    </div>
    <div class="footer">
        <p>This email was sent by AURA Task Manager. You can manage your notification preferences in the app.</p>
    </div>
</body>
</html>
            ''',
            
            'daily_summary': '''
<!DOCTYPE html>
<html>
<head>
    <title>Daily Task Summary - AURA</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .header { background-color: #52c41a; color: white; padding: 20px; text-align: center; }
        .content { padding: 20px; }
        .stats { display: flex; justify-content: space-around; margin: 20px 0; }
        .stat { text-align: center; padding: 15px; background-color: #f8f9fa; border-radius: 8px; }
        .stat-number { font-size: 24px; font-weight: bold; color: #1890ff; }
        .task-list { margin: 15px 0; }
        .task { background-color: #f8f9fa; padding: 10px; margin: 5px 0; border-radius: 5px; }
        .footer { background-color: #f0f0f0; padding: 10px; text-align: center; font-size: 12px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Your Daily Task Summary</h1>
        <p>{{ date_str }}</p>
    </div>
    <div class="content">
        <p>Hello {{ user_name }},</p>
        
        <div class="stats">
            <div class="stat">
                <div class="stat-number">{{ stats.completed_today }}</div>
                <div>Completed Today</div>
            </div>
            <div class="stat">
                <div class="stat-number">{{ stats.active_tasks }}</div>
                <div>Active Tasks</div>
            </div>
            <div class="stat">
                <div class="stat-number">{{ stats.overdue_tasks }}</div>
                <div>Overdue Tasks</div>
            </div>
        </div>
        
        {% if upcoming_tasks %}
        <h3>🔜 Tomorrow's Tasks</h3>
        <div class="task-list">
            {% for task in upcoming_tasks %}
            <div class="task">
                <strong>{{ task.title }}</strong>
                {% if task.due_date %}
                - Due: {{ task.due_date.strftime('%I:%M %p') }}
                {% endif %}
            </div>
            {% endfor %}
        </div>
        {% endif %}
        
        {% if overdue_tasks %}
        <h3>⚠️ Overdue Tasks</h3>
        <div class="task-list">
            {% for task in overdue_tasks %}
            <div class="task" style="border-left: 3px solid #ff4d4f;">
                <strong>{{ task.title }}</strong>
                - Overdue by {{ (now - task.due_date).days }} day(s)
            </div>
            {% endfor %}
        </div>
        {% endif %}
        
        <p style="margin-top: 30px; text-align: center;">
            <a href="{{ app_url }}" style="background-color: #52c41a; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                View All Tasks
            </a>
        </p>
    </div>
    <div class="footer">
        <p>Keep up the great work! 🎉</p>
    </div>
</body>
</html>
            ''',
            
            'task_completion': '''
<!DOCTYPE html>
<html>
<head>
    <title>Task Completed - AURA</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .header { background-color: #52c41a; color: white; padding: 20px; text-align: center; }
        .content { padding: 20px; }
        .task-details { background-color: #f6ffed; padding: 20px; border-radius: 8px; margin: 15px 0; }
        .achievement { text-align: center; padding: 20px; background: linear-gradient(135deg, #ffd700, #ffed4a); border-radius: 10px; margin: 20px 0; }
        .footer { background-color: #f0f0f0; padding: 10px; text-align: center; font-size: 12px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🎉 Task Completed!</h1>
    </div>
    <div class="content">
        <p>Hello {{ user_name }},</p>
        <p>Congratulations! You've successfully completed a task.</p>
        
        <div class="task-details">
            <h3>{{ task.title }}</h3>
            <p><strong>Description:</strong> {{ task.description or 'No description' }}</p>
            <p><strong>Completed:</strong> {{ task.completed_at.strftime('%B %d, %Y at %I:%M %p') }}</p>
            {% if task.time_tracked %}
            <p><strong>Time Spent:</strong> {{ (task.time_tracked // 60) }}h {{ (task.time_tracked % 60) }}m</p>
            {% endif %}
        </div>
        
        <div class="achievement">
            <h2>🏆 Great Job!</h2>
            <p>Every completed task brings you closer to your goals.</p>
        </div>
        
        <p style="text-align: center;">
            <a href="{{ app_url }}" style="background-color: #52c41a; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">
                View More Tasks
            </a>
        </p>
    </div>
    <div class="footer">
        <p>Keep up the momentum! 🚀</p>
    </div>
</body>
</html>
            ''',
            
            'greeting': '''
<!DOCTYPE html>
<html>
<head>
    <title>Welcome to AURA!</title>
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        .header { background: linear-gradient(90deg, #1890ff 60%, #52c41a 100%); color: white; padding: 32px; text-align: center; border-radius: 0 0 16px 16px; }
        .content { padding: 32px 24px; }
        .features { margin: 24px 0; }
        .feature-list { margin: 0; padding-left: 24px; }
        .cta-btn { display: inline-block; background: #1890ff; color: #fff; padding: 14px 32px; border-radius: 6px; text-decoration: none; font-weight: bold; margin-top: 32px; font-size: 18px; }
        .footer { background-color: #f0f0f0; padding: 18px; text-align: center; font-size: 13px; border-radius: 0 0 12px 12px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🎉 Welcome to the AURA Family, {{ user_name }}!</h1>
        <p style="font-size: 20px; margin-top: 12px;">Your journey to smarter, stress-free learning starts now.</p>
    </div>
    <div class="content">
        <p>Thank you for joining <b>AURA</b>! We’re here to help you achieve your goals, stay organized, and make learning enjoyable every day.</p>
        <div class="features">
            <h2 style="color:#1890ff;">✨ What you can do with AURA:</h2>
            <ul class="feature-list">
                <li><b>AI-Powered Study Planning:</b> Get personalized schedules and reminders tailored just for you.</li>
                <li><b>Smart Calendar Sync:</b> Connect with Google Calendar for seamless organization.</li>
                <li><b>Goal & Task Tracking:</b> Set goals, track your progress, and celebrate your wins.</li>
                <li><b>Instant AI Tutor:</b> Stuck on a topic? Get instant explanations and support.</li>
                <li><b>Productivity Insights:</b> Visualize your learning patterns and boost your habits.</li>
            </ul>
        </div>
        <p style="margin-top: 24px; font-size: 17px;">Ready to get started? Click below to explore your dashboard and set your first goal!</p>
        <a href="{{ app_url }}" class="cta-btn">🚀 Get Started with AURA</a>
        <p style="margin-top: 36px; color: #555;">If you ever need help, reply to this email or visit our Help Center. We’re always here for you!</p>
    </div>
    <div class="footer">
        <p>With you on your learning journey,<br><b>The AURA Team</b></p>
        <p style="margin-top:8px; color:#888;">Follow us on social media for tips, updates, and more!</p>
    </div>
</body>
</html>
            '''
        }
    
    async def send_email(self, 
                        to_email: str, 
                        subject: str, 
                        template_name: str, 
                        template_data: Dict[str, Any]) -> bool:
        """Send an email using the specified template."""
        if not self.is_configured():
            logger.warning("Email service not configured. Skipping email send.")
            return False
        
        try:
            # Render email template
            template = self.template_env.get_template(template_name)
            html_body = template.render(**template_data)
            
            # Send email in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            success = await loop.run_in_executor(
                self.executor, 
                self._send_email_sync, 
                to_email, 
                subject, 
                html_body
            )
            
            return success
            
        except Exception as e:
            logger.error(f"Error sending email to {to_email}: {e}")
            return False
    
    def _send_email_sync(self, to_email: str, subject: str, html_body: str) -> bool:
        """Synchronous email sending function."""
        try:
            # Basic email validation
            if not to_email or '@' not in to_email or '.' not in to_email.split('@')[-1]:
                logger.error(f"Invalid email format: {to_email}")
                return False
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Add HTML body
            html_part = MIMEText(html_body, 'html')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except smtplib.SMTPRecipientsRefused as e:
            logger.error(f"Email rejected by server for {to_email}: {e}")
            return False
        except smtplib.SMTPServerDisconnected as e:
            logger.error(f"SMTP server disconnected when sending to {to_email}: {e}")
            return False
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"SMTP authentication failed when sending to {to_email}: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending email to {to_email}: {type(e).__name__}: {e}")
            return False
    
    async def send_task_reminder(self, 
                               user: UserInDB, 
                               tasks: List[TaskInDB], 
                               message: str = "You have tasks that need attention.") -> bool:
        """Send task reminder email."""
        template_data = {
            'user_name': user.full_name or user.email.split('@')[0],
            'message': message,
            'tasks': tasks,
            'app_url': getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
        }
        
        return await self.send_email(
            to_email=user.email,
            subject="🎯 Task Reminder from AURA",
            template_name='task_reminder',
            template_data=template_data
        )
    
    async def send_daily_summary(self, 
                               user: UserInDB, 
                               stats: Dict[str, Any], 
                               upcoming_tasks: List[TaskInDB] = None, 
                               overdue_tasks: List[TaskInDB] = None) -> bool:
        """Send daily task summary email."""
        template_data = {
            'user_name': user.full_name or user.email.split('@')[0],
            'date_str': datetime.now().strftime('%B %d, %Y'),
            'stats': stats,
            'upcoming_tasks': upcoming_tasks or [],
            'overdue_tasks': overdue_tasks or [],
            'now': datetime.utcnow(),
            'app_url': getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
        }
        
        return await self.send_email(
            to_email=user.email,
            subject=f"📊 Your Daily Task Summary - {datetime.now().strftime('%B %d')}",
            template_name='daily_summary',
            template_data=template_data
        )
    
    async def send_task_completion_notification(self, user: UserInDB, task: TaskInDB) -> bool:
        """Send task completion notification."""
        template_data = {
            'user_name': user.full_name or user.email.split('@')[0],
            'task': task,
            'app_url': getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
        }
        
        return await self.send_email(
            to_email=user.email,
            subject=f"🎉 Task Completed: {task.title}",
            template_name='task_completion',
            template_data=template_data
        )
    
    async def send_overdue_reminder(self, user: UserInDB, overdue_tasks: List[TaskInDB]) -> bool:
        """Send overdue tasks reminder."""
        if not overdue_tasks:
            return True
        
        message = f"You have {len(overdue_tasks)} overdue task(s) that need immediate attention."
        
        return await self.send_task_reminder(user, overdue_tasks, message)
    
    async def send_greeting_email(self, user: UserInDB) -> bool:
        """Send greeting email to new user."""
        logger.info(f"Attempting to send greeting email to {user.email}")
        
        if not self.is_configured():
            logger.warning("Email service not configured - skipping greeting email")
            return False
        
        template_data = {
            'user_name': user.full_name or user.email.split('@')[0],
            'app_url': getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')
        }
        
        success = await self.send_email(
            to_email=user.email,
            subject="👋 Welcome to AURA! Your AI Study Companion",
            template_name='greeting',
            template_data=template_data
        )
        
        if success:
            logger.info(f"Greeting email sent successfully to {user.email}")
        else:
            logger.error(f"Failed to send greeting email to {user.email}")
            
        return success


# Global email service instance
email_service = EmailService()


async def get_email_service() -> EmailService:
    """Get the email service instance."""
    return email_service