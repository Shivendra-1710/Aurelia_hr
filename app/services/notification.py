"""
Email notification service
"""
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from config.settings import settings
from typing import List, Optional, Dict
import logging

logger = logging.getLogger(__name__)


class NotificationService:
    """Service for sending email notifications"""
    
    def __init__(self):
        self.conf = ConnectionConfig(
            MAIL_USERNAME=settings.mail_username,
            MAIL_PASSWORD=settings.mail_password,
            MAIL_FROM=settings.mail_from,
            MAIL_PORT=settings.mail_port,
            MAIL_SERVER=settings.mail_server,
            MAIL_STARTTLS=True,
            MAIL_SSL_TLS=False,
            USE_CREDENTIALS=True,
            VALIDATE_CERTS=True
        )
        self.fastmail = FastMail(self.conf)
    
    async def send_email(
        self,
        recipient_email: str,
        subject: str,
        message: str,
        template_name: Optional[str] = None,
        template_data: Optional[dict] = None
    ) -> bool:
        """Send email notification"""
        try:
            message_schema = MessageSchema(
                subject=subject,
                recipients=[recipient_email],
                body=message,
                subtype="html"
            )
            
            await self.fastmail.send_message(message_schema)
            logger.info(f"Email sent successfully to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {recipient_email}: {str(e)}")
            return False
    
    async def send_bulk_email(
        self,
        recipient_emails: List[str],
        subject: str,
        message: str,
        template_name: Optional[str] = None,
        template_data: Optional[dict] = None
    ) -> Dict[str, bool]:
        """Send bulk email notifications"""
        results = {}
        
        for email in recipient_emails:
            success = await self.send_email(email, subject, message, template_name, template_data)
            results[email] = success
        
        return results
    
    def send_email_sync(
        self,
        recipient_email: str,
        subject: str,
        message: str,
        template_name: Optional[str] = None,
        template_data: Optional[dict] = None
    ) -> bool:
        """Send email notification synchronously (for Celery tasks)"""
        import asyncio
        
        try:
            # Create new event loop for Celery task
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                self.send_email(recipient_email, subject, message, template_name, template_data)
            )
            
            loop.close()
            return result
            
        except Exception as e:
            logger.error(f"Failed to send email synchronously to {recipient_email}: {str(e)}")
            return False
    
    def send_bulk_email_sync(
        self,
        recipient_emails: List[str],
        subject: str,
        message: str,
        template_name: Optional[str] = None,
        template_data: Optional[dict] = None
    ) -> Dict[str, bool]:
        """Send bulk email notifications synchronously"""
        results = {}
        
        for email in recipient_emails:
            success = self.send_email_sync(email, subject, message, template_name, template_data)
            results[email] = success
        
        return results


# Email templates
class EmailTemplates:
    """Email templates for different notification types"""
    
    @staticmethod
    def leave_approval_template(employee_name: str, leave_details: dict) -> str:
        """Template for leave approval notification"""
        return f"""
        <html>
        <body>
            <h2>Leave Request Approved</h2>
            <p>Dear {employee_name},</p>
            <p>Your leave request has been approved.</p>
            
            <h3>Leave Details:</h3>
            <ul>
                <li><strong>Type:</strong> {leave_details.get('type', 'N/A')}</li>
                <li><strong>Start Date:</strong> {leave_details.get('start_date', 'N/A')}</li>
                <li><strong>End Date:</strong> {leave_details.get('end_date', 'N/A')}</li>
                <li><strong>Days:</strong> {leave_details.get('days', 'N/A')}</li>
                <li><strong>Remaining Balance:</strong> {leave_details.get('balance', 'N/A')} days</li>
            </ul>
            
            <p>Best regards,<br>HR Team</p>
        </body>
        </html>
        """
    
    @staticmethod
    def leave_rejection_template(employee_name: str, leave_details: dict) -> str:
        """Template for leave rejection notification"""
        return f"""
        <html>
        <body>
            <h2>Leave Request Rejected</h2>
            <p>Dear {employee_name},</p>
            <p>Your leave request has been rejected.</p>
            
            <h3>Leave Details:</h3>
            <ul>
                <li><strong>Type:</strong> {leave_details.get('type', 'N/A')}</li>
                <li><strong>Start Date:</strong> {leave_details.get('start_date', 'N/A')}</li>
                <li><strong>End Date:</strong> {leave_details.get('end_date', 'N/A')}</li>
                <li><strong>Reason:</strong> {leave_details.get('reason', 'Not specified')}</li>
            </ul>
            
            <p>Please contact HR if you have any questions.</p>
            <p>Best regards,<br>HR Team</p>
        </body>
        </html>
        """
    
    @staticmethod
    def payroll_notification_template(employee_name: str, payroll_details: dict) -> str:
        """Template for payroll notification"""
        return f"""
        <html>
        <body>
            <h2>Payroll Update</h2>
            <p>Dear {employee_name},</p>
            <p>Your payroll for {payroll_details.get('month', 'N/A')} {payroll_details.get('year', 'N/A')} has been processed.</p>
            
            <h3>Payroll Details:</h3>
            <ul>
                <li><strong>Basic Salary:</strong> ${payroll_details.get('salary', 0):,.2f}</li>
                <li><strong>Bonuses:</strong> ${payroll_details.get('bonuses', 0):,.2f}</li>
                <li><strong>Deductions:</strong> ${payroll_details.get('deductions', 0):,.2f}</li>
                <li><strong>Net Pay:</strong> ${payroll_details.get('net_pay', 0):,.2f}</li>
                <li><strong>Status:</strong> {'Paid' if payroll_details.get('is_paid') else 'Pending'}</li>
            </ul>
            
            <p>Best regards,<br>HR Team</p>
        </body>
        </html>
        """
    
    @staticmethod
    def grievance_submission_template(employee_name: str, grievance_details: dict) -> str:
        """Template for grievance submission notification"""
        return f"""
        <html>
        <body>
            <h2>Grievance Submitted</h2>
            <p>Dear {employee_name},</p>
            <p>Your grievance has been submitted and is being reviewed.</p>
            
            <h3>Grievance Details:</h3>
            <ul>
                <li><strong>Category:</strong> {grievance_details.get('category', 'N/A')}</li>
                <li><strong>Title:</strong> {grievance_details.get('title', 'N/A')}</li>
                <li><strong>Submitted:</strong> {grievance_details.get('submitted_at', 'N/A')}</li>
                <li><strong>Status:</strong> {grievance_details.get('status', 'Open')}</li>
            </ul>
            
            <p>We will review your grievance and get back to you within 7-10 working days.</p>
            <p>Best regards,<br>HR Team</p>
        </body>
        </html>
        """
    
    @staticmethod
    def grievance_resolution_template(employee_name: str, grievance_details: dict) -> str:
        """Template for grievance resolution notification"""
        return f"""
        <html>
        <body>
            <h2>Grievance Resolved</h2>
            <p>Dear {employee_name},</p>
            <p>Your grievance has been resolved.</p>
            
            <h3>Grievance Details:</h3>
            <ul>
                <li><strong>Category:</strong> {grievance_details.get('category', 'N/A')}</li>
                <li><strong>Title:</strong> {grievance_details.get('title', 'N/A')}</li>
                <li><strong>Resolution:</strong> {grievance_details.get('resolution', 'Please contact HR for details')}</li>
                <li><strong>Resolved:</strong> {grievance_details.get('resolved_at', 'N/A')}</li>
            </ul>
            
            <p>Thank you for bringing this to our attention.</p>
            <p>Best regards,<br>HR Team</p>
        </body>
        </html>
        """
    
    @staticmethod
    def welcome_email_template(employee_name: str, employee_details: dict) -> str:
        """Template for welcome email"""
        return f"""
        <html>
        <body>
            <h2>Welcome to AureliaHR!</h2>
            <p>Dear {employee_name},</p>
            <p>Welcome to our team! We're excited to have you on board.</p>
            
            <h3>Your Account Details:</h3>
            <ul>
                <li><strong>Name:</strong> {employee_details.get('name', 'N/A')}</li>
                <li><strong>Email:</strong> {employee_details.get('email', 'N/A')}</li>
                <li><strong>Department:</strong> {employee_details.get('department', 'N/A')}</li>
                <li><strong>Role:</strong> {employee_details.get('role', 'N/A')}</li>
                <li><strong>Start Date:</strong> {employee_details.get('start_date', 'N/A')}</li>
            </ul>
            
            <p>You can now access the AureliaHR system using your credentials.</p>
            <p>If you have any questions, please don't hesitate to contact HR.</p>
            
            <p>Best regards,<br>HR Team</p>
        </body>
        </html>
        """


# Global notification service instance
notification_service = NotificationService()

