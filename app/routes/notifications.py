"""
Notification routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from config.database import get_db
from app.schemas.schemas import NotificationRequest, NotificationResponse
from app.models.models import Employee
from app.utils.auth import get_current_user, require_permission, Permissions
from app.services.notification import notification_service, EmailTemplates
from datetime import datetime

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("/send", response_model=NotificationResponse)
async def send_notification(
    notification_data: NotificationRequest,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES)),
    db: Session = Depends(get_db)
):
    """Send notification (HR/Admin only)"""
    try:
        # Send email
        success = await notification_service.send_email(
            recipient_email=notification_data.recipient_email,
            subject=notification_data.subject,
            message=notification_data.message,
            template_name=notification_data.template_name,
            template_data=notification_data.template_data
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send notification"
            )
        
        return NotificationResponse(
            message_id=f"msg_{datetime.utcnow().timestamp()}",
            status="sent",
            sent_at=datetime.utcnow()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending notification: {str(e)}"
        )


@router.post("/send-bulk")
async def send_bulk_notifications(
    recipient_emails: list[str],
    subject: str,
    message: str,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES)),
    db: Session = Depends(get_db)
):
    """Send bulk notifications (HR/Admin only)"""
    try:
        results = await notification_service.send_bulk_email(
            recipient_emails=recipient_emails,
            subject=subject,
            message=message
        )
        
        successful = sum(1 for success in results.values() if success)
        failed = len(results) - successful
        
        return {
            "total_recipients": len(recipient_emails),
            "successful": successful,
            "failed": failed,
            "results": results
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending bulk notifications: {str(e)}"
        )


@router.post("/test-email")
async def test_email(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send test email to current user"""
    try:
        test_message = f"""
        <html>
        <body>
            <h2>Test Email from AureliaHR</h2>
            <p>Dear {current_user.name},</p>
            <p>This is a test email to verify that the notification system is working correctly.</p>
            <p>Sent at: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>Best regards,<br>AureliaHR System</p>
        </body>
        </html>
        """
        
        success = await notification_service.send_email(
            recipient_email=current_user.email,
            subject="Test Email - AureliaHR",
            message=test_message
        )
        
        if success:
            return {"message": "Test email sent successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send test email"
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending test email: {str(e)}"
        )


@router.get("/templates")
async def get_email_templates(
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES))
):
    """Get available email templates (HR/Admin only)"""
    templates = {
        "leave_approval": "Template for leave approval notifications",
        "leave_rejection": "Template for leave rejection notifications",
        "payroll_notification": "Template for payroll update notifications",
        "grievance_submission": "Template for grievance submission notifications",
        "grievance_resolution": "Template for grievance resolution notifications",
        "welcome_email": "Template for new employee welcome emails"
    }
    
    return {"templates": templates}


@router.post("/preview-template")
async def preview_template(
    template_name: str,
    template_data: dict,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES))
):
    """Preview email template (HR/Admin only)"""
    try:
        if template_name == "leave_approval":
            html_content = EmailTemplates.leave_approval_template(
                template_data.get("employee_name", "John Doe"),
                template_data
            )
        elif template_name == "leave_rejection":
            html_content = EmailTemplates.leave_rejection_template(
                template_data.get("employee_name", "John Doe"),
                template_data
            )
        elif template_name == "payroll_notification":
            html_content = EmailTemplates.payroll_notification_template(
                template_data.get("employee_name", "John Doe"),
                template_data
            )
        elif template_name == "grievance_submission":
            html_content = EmailTemplates.grievance_submission_template(
                template_data.get("employee_name", "John Doe"),
                template_data
            )
        elif template_name == "grievance_resolution":
            html_content = EmailTemplates.grievance_resolution_template(
                template_data.get("employee_name", "John Doe"),
                template_data
            )
        elif template_name == "welcome_email":
            html_content = EmailTemplates.welcome_email_template(
                template_data.get("employee_name", "John Doe"),
                template_data
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unknown template name"
            )
        
        return {"html_content": html_content}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error previewing template: {str(e)}"
        )


