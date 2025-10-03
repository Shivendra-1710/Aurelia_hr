"""
Celery configuration and task definitions
"""
from celery import Celery
from config.settings import settings
from config.database import SessionLocal
from app.models.models import Employee, Leave, Payroll, Grievance, LeaveStatus, GrievanceStatus
from app.services.notification import NotificationService
from app.utils.audit import get_audit_logger
from datetime import datetime, timedelta
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Celery instance
celery_app = Celery(
    "aureliahr",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=['app.workflows.tasks']
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)


@celery_app.task(bind=True)
def leave_workflow_task(self, leave_id: int, workflow_type: str, **kwargs):
    """
    Background task for leave workflow processing
    """
    db = SessionLocal()
    try:
        leave = db.query(Leave).filter(Leave.id == leave_id).first()
        if not leave:
            logger.error(f"Leave {leave_id} not found")
            return {"status": "error", "message": "Leave not found"}
        
        if workflow_type == "validate_eligibility":
            return validate_leave_eligibility(leave, db)
        elif workflow_type == "auto_approve":
            return auto_approve_leave(leave, db)
        elif workflow_type == "notify_approval":
            return notify_leave_approval(leave, db)
        elif workflow_type == "notify_rejection":
            return notify_leave_rejection(leave, db)
        else:
            logger.error(f"Unknown workflow type: {workflow_type}")
            return {"status": "error", "message": "Unknown workflow type"}
            
    except Exception as e:
        logger.error(f"Error in leave workflow: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()


@celery_app.task(bind=True)
def payroll_workflow_task(self, payroll_id: int, workflow_type: str, **kwargs):
    """
    Background task for payroll workflow processing
    """
    db = SessionLocal()
    try:
        payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
        if not payroll:
            logger.error(f"Payroll {payroll_id} not found")
            return {"status": "error", "message": "Payroll not found"}
        
        if workflow_type == "calculate_salary":
            return calculate_payroll(payroll, db)
        elif workflow_type == "notify_payroll":
            return notify_payroll_update(payroll, db)
        elif workflow_type == "generate_payslip":
            return generate_payslip(payroll, db)
        else:
            logger.error(f"Unknown workflow type: {workflow_type}")
            return {"status": "error", "message": "Unknown workflow type"}
            
    except Exception as e:
        logger.error(f"Error in payroll workflow: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()


@celery_app.task(bind=True)
def grievance_workflow_task(self, grievance_id: int, workflow_type: str, **kwargs):
    """
    Background task for grievance workflow processing
    """
    db = SessionLocal()
    try:
        grievance = db.query(Grievance).filter(Grievance.id == grievance_id).first()
        if not grievance:
            logger.error(f"Grievance {grievance_id} not found")
            return {"status": "error", "message": "Grievance not found"}
        
        if workflow_type == "auto_assign":
            return auto_assign_grievance(grievance, db)
        elif workflow_type == "notify_submission":
            return notify_grievance_submission(grievance, db)
        elif workflow_type == "notify_resolution":
            return notify_grievance_resolution(grievance, db)
        elif workflow_type == "escalate":
            return escalate_grievance(grievance, db)
        else:
            logger.error(f"Unknown workflow type: {workflow_type}")
            return {"status": "error", "message": "Unknown workflow type"}
            
    except Exception as e:
        logger.error(f"Error in grievance workflow: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()


@celery_app.task(bind=True)
def ai_workflow_task(self, employee_id: int, workflow_type: str, query: str, **kwargs):
    """
    Background task for AI-triggered workflows
    """
    db = SessionLocal()
    try:
        employee = db.query(Employee).filter(Employee.id == employee_id).first()
        if not employee:
            logger.error(f"Employee {employee_id} not found")
            return {"status": "error", "message": "Employee not found"}
        
        if workflow_type == "trigger_leave_request":
            return trigger_leave_request_from_ai(employee, query, db)
        elif workflow_type == "trigger_payroll_query":
            return trigger_payroll_query_from_ai(employee, query, db)
        elif workflow_type == "trigger_grievance_submission":
            return trigger_grievance_submission_from_ai(employee, query, db)
        else:
            logger.error(f"Unknown AI workflow type: {workflow_type}")
            return {"status": "error", "message": "Unknown workflow type"}
            
    except Exception as e:
        logger.error(f"Error in AI workflow: {str(e)}")
        return {"status": "error", "message": str(e)}
    finally:
        db.close()


# Leave workflow functions
def validate_leave_eligibility(leave: Leave, db: SessionLocal):
    """Validate leave eligibility"""
    try:
        # Check leave balance
        if leave.employee.leave_balance < (leave.end_date - leave.start_date).days + 1:
            return {
                "status": "error",
                "message": "Insufficient leave balance",
                "eligible": False
            }
        
        # Check for overlapping leaves
        overlapping_leaves = db.query(Leave).filter(
            Leave.employee_id == leave.employee_id,
            Leave.status.in_([LeaveStatus.PENDING, LeaveStatus.APPROVED]),
            Leave.id != leave.id,
            Leave.start_date <= leave.end_date,
            Leave.end_date >= leave.start_date
        ).count()
        
        if overlapping_leaves > 0:
            return {
                "status": "error",
                "message": "Overlapping leave request exists",
                "eligible": False
            }
        
        return {
            "status": "success",
            "message": "Leave eligibility validated",
            "eligible": True
        }
        
    except Exception as e:
        logger.error(f"Error validating leave eligibility: {str(e)}")
        return {"status": "error", "message": str(e)}


def auto_approve_leave(leave: Leave, db: SessionLocal):
    """Auto-approve leave based on rules"""
    try:
        # Auto-approve if leave is 1 day or less and employee has sufficient balance
        leave_days = (leave.end_date - leave.start_date).days + 1
        
        if leave_days <= 1 and leave.employee.leave_balance >= leave_days:
            leave.status = LeaveStatus.APPROVED
            leave.approved_by = None  # System approval
            leave.approved_at = datetime.utcnow()
            leave.employee.leave_balance -= leave_days
            
            db.commit()
            
            # Log the auto-approval
            audit_logger = get_audit_logger(db)
            audit_logger.log_leave_action(
                actor_id=leave.employee_id,
                action_type="auto_approve_leave",
                affected_record_id=leave.id,
                new_values={"status": LeaveStatus.APPROVED.value}
            )
            
            return {
                "status": "success",
                "message": "Leave auto-approved",
                "approved": True
            }
        
        return {
            "status": "success",
            "message": "Leave requires manual approval",
            "approved": False
        }
        
    except Exception as e:
        logger.error(f"Error auto-approving leave: {str(e)}")
        return {"status": "error", "message": str(e)}


def notify_leave_approval(leave: Leave, db: SessionLocal):
    """Send notification for leave approval"""
    try:
        notification_service = NotificationService()
        
        subject = f"Leave Request Approved - {leave.leave_type.title()}"
        message = f"""
        Dear {leave.employee.name},
        
        Your leave request has been approved.
        
        Details:
        - Type: {leave.leave_type}
        - Start Date: {leave.start_date.strftime('%Y-%m-%d')}
        - End Date: {leave.end_date.strftime('%Y-%m-%d')}
        - Days: {(leave.end_date - leave.start_date).days + 1}
        - Remaining Balance: {leave.employee.leave_balance}
        
        Best regards,
        HR Team
        """
        
        notification_service.send_email(
            recipient_email=leave.employee.email,
            subject=subject,
            message=message
        )
        
        return {"status": "success", "message": "Approval notification sent"}
        
    except Exception as e:
        logger.error(f"Error sending leave approval notification: {str(e)}")
        return {"status": "error", "message": str(e)}


def notify_leave_rejection(leave: Leave, db: SessionLocal):
    """Send notification for leave rejection"""
    try:
        notification_service = NotificationService()
        
        subject = f"Leave Request Rejected - {leave.leave_type.title()}"
        message = f"""
        Dear {leave.employee.name},
        
        Your leave request has been rejected.
        
        Details:
        - Type: {leave.leave_type}
        - Start Date: {leave.start_date.strftime('%Y-%m-%d')}
        - End Date: {leave.end_date.strftime('%Y-%m-%d')}
        - Reason: {leave.rejection_reason or 'Not specified'}
        
        Please contact HR if you have any questions.
        
        Best regards,
        HR Team
        """
        
        notification_service.send_email(
            recipient_email=leave.employee.email,
            subject=subject,
            message=message
        )
        
        return {"status": "success", "message": "Rejection notification sent"}
        
    except Exception as e:
        logger.error(f"Error sending leave rejection notification: {str(e)}")
        return {"status": "error", "message": str(e)}


# Payroll workflow functions
def calculate_payroll(payroll: Payroll, db: SessionLocal):
    """Calculate payroll details"""
    try:
        # Recalculate net pay
        payroll.net_pay = payroll.salary + payroll.bonuses - payroll.deductions
        
        db.commit()
        
        return {
            "status": "success",
            "message": "Payroll calculated",
            "net_pay": payroll.net_pay
        }
        
    except Exception as e:
        logger.error(f"Error calculating payroll: {str(e)}")
        return {"status": "error", "message": str(e)}


def notify_payroll_update(payroll: Payroll, db: SessionLocal):
    """Send notification for payroll update"""
    try:
        notification_service = NotificationService()
        
        subject = f"Payroll Update - {payroll.month} {payroll.year}"
        message = f"""
        Dear {payroll.employee.name},
        
        Your payroll for {payroll.month} {payroll.year} has been processed.
        
        Details:
        - Basic Salary: ${payroll.salary:,.2f}
        - Bonuses: ${payroll.bonuses:,.2f}
        - Deductions: ${payroll.deductions:,.2f}
        - Net Pay: ${payroll.net_pay:,.2f}
        - Status: {'Paid' if payroll.is_paid else 'Pending'}
        
        Best regards,
        HR Team
        """
        
        notification_service.send_email(
            recipient_email=payroll.employee.email,
            subject=subject,
            message=message
        )
        
        return {"status": "success", "message": "Payroll notification sent"}
        
    except Exception as e:
        logger.error(f"Error sending payroll notification: {str(e)}")
        return {"status": "error", "message": str(e)}


def generate_payslip(payroll: Payroll, db: SessionLocal):
    """Generate payslip (placeholder for future implementation)"""
    try:
        # This would integrate with a payslip generation service
        # For now, just log the request
        
        audit_logger = get_audit_logger(db)
        audit_logger.log_payroll_action(
            actor_id=payroll.employee_id,
            action_type="generate_payslip",
            affected_record_id=payroll.id,
            new_values={"month": payroll.month, "year": payroll.year}
        )
        
        return {
            "status": "success",
            "message": "Payslip generation requested",
            "payslip_id": f"PS-{payroll.id}-{payroll.month}"
        }
        
    except Exception as e:
        logger.error(f"Error generating payslip: {str(e)}")
        return {"status": "error", "message": str(e)}


# Grievance workflow functions
def auto_assign_grievance(grievance: Grievance, db: SessionLocal):
    """Auto-assign grievance to available HR staff"""
    try:
        # Find available HR staff
        hr_staff = db.query(Employee).join(Employee.role).filter(
            Employee.role.has(name__in=['hr', 'admin']),
            Employee.is_active == True
        ).first()
        
        if hr_staff:
            grievance.assigned_to = hr_staff.id
            grievance.status = GrievanceStatus.IN_PROGRESS
            
            db.commit()
            
            return {
                "status": "success",
                "message": f"Grievance assigned to {hr_staff.name}",
                "assigned_to": hr_staff.id
            }
        
        return {
            "status": "warning",
            "message": "No HR staff available for assignment"
        }
        
    except Exception as e:
        logger.error(f"Error auto-assigning grievance: {str(e)}")
        return {"status": "error", "message": str(e)}


def notify_grievance_submission(grievance: Grievance, db: SessionLocal):
    """Send notification for grievance submission"""
    try:
        notification_service = NotificationService()
        
        subject = f"New Grievance Submitted - {grievance.category.value.replace('_', ' ').title()}"
        message = f"""
        A new grievance has been submitted.
        
        Details:
        - Employee: {grievance.employee.name}
        - Category: {grievance.category.value.replace('_', ' ').title()}
        - Title: {grievance.title}
        - Description: {grievance.description[:200]}...
        - Submitted: {grievance.created_at.strftime('%Y-%m-%d %H:%M')}
        
        Please review and take appropriate action.
        
        Best regards,
        HR System
        """
        
        # Send to HR team
        hr_staff = db.query(Employee).join(Employee.role).filter(
            Employee.role.has(name__in=['hr', 'admin']),
            Employee.is_active == True
        ).all()
        
        for hr in hr_staff:
            notification_service.send_email(
                recipient_email=hr.email,
                subject=subject,
                message=message
            )
        
        return {"status": "success", "message": "Grievance submission notification sent"}
        
    except Exception as e:
        logger.error(f"Error sending grievance submission notification: {str(e)}")
        return {"status": "error", "message": str(e)}


def notify_grievance_resolution(grievance: Grievance, db: SessionLocal):
    """Send notification for grievance resolution"""
    try:
        notification_service = NotificationService()
        
        subject = f"Grievance Resolved - {grievance.category.value.replace('_', ' ').title()}"
        message = f"""
        Dear {grievance.employee.name},
        
        Your grievance has been resolved.
        
        Details:
        - Category: {grievance.category.value.replace('_', ' ').title()}
        - Title: {grievance.title}
        - Resolution: {grievance.resolution_notes or 'Please contact HR for details'}
        - Resolved: {grievance.resolved_at.strftime('%Y-%m-%d %H:%M')}
        
        Thank you for bringing this to our attention.
        
        Best regards,
        HR Team
        """
        
        notification_service.send_email(
            recipient_email=grievance.employee.email,
            subject=subject,
            message=message
        )
        
        return {"status": "success", "message": "Grievance resolution notification sent"}
        
    except Exception as e:
        logger.error(f"Error sending grievance resolution notification: {str(e)}")
        return {"status": "error", "message": str(e)}


def escalate_grievance(grievance: Grievance, db: SessionLocal):
    """Escalate grievance to senior management"""
    try:
        # Check if grievance is unresolved for more than 7 days
        days_since_submission = (datetime.utcnow() - grievance.created_at).days
        
        if days_since_submission >= 7 and grievance.status != GrievanceStatus.RESOLVED:
            # Escalate to admin
            admin = db.query(Employee).join(Employee.role).filter(
                Employee.role.has(name='admin'),
                Employee.is_active == True
            ).first()
            
            if admin:
                grievance.assigned_to = admin.id
                grievance.status = GrievanceStatus.IN_PROGRESS
                
                db.commit()
                
                return {
                    "status": "success",
                    "message": f"Grievance escalated to {admin.name}",
                    "escalated": True
                }
        
        return {
            "status": "success",
            "message": "Grievance does not require escalation",
            "escalated": False
        }
        
    except Exception as e:
        logger.error(f"Error escalating grievance: {str(e)}")
        return {"status": "error", "message": str(e)}


# AI workflow functions
def trigger_leave_request_from_ai(employee: Employee, query: str, db: SessionLocal):
    """Trigger leave request from AI interaction"""
    try:
        # This would parse the AI query and create a leave request
        # For now, just log the intent
        
        audit_logger = get_audit_logger(db)
        audit_logger.log_ai_interaction(
            actor_id=employee.id,
            action_type="ai_trigger_leave_request",
            new_values={"query": query[:100]}
        )
        
        return {
            "status": "success",
            "message": "Leave request workflow triggered from AI",
            "workflow": "leave_request"
        }
        
    except Exception as e:
        logger.error(f"Error triggering leave request from AI: {str(e)}")
        return {"status": "error", "message": str(e)}


def trigger_payroll_query_from_ai(employee: Employee, query: str, db: SessionLocal):
    """Trigger payroll query from AI interaction"""
    try:
        audit_logger = get_audit_logger(db)
        audit_logger.log_ai_interaction(
            actor_id=employee.id,
            action_type="ai_trigger_payroll_query",
            new_values={"query": query[:100]}
        )
        
        return {
            "status": "success",
            "message": "Payroll query workflow triggered from AI",
            "workflow": "payroll_query"
        }
        
    except Exception as e:
        logger.error(f"Error triggering payroll query from AI: {str(e)}")
        return {"status": "error", "message": str(e)}


def trigger_grievance_submission_from_ai(employee: Employee, query: str, db: SessionLocal):
    """Trigger grievance submission from AI interaction"""
    try:
        audit_logger = get_audit_logger(db)
        audit_logger.log_ai_interaction(
            actor_id=employee.id,
            action_type="ai_trigger_grievance_submission",
            new_values={"query": query[:100]}
        )
        
        return {
            "status": "success",
            "message": "Grievance submission workflow triggered from AI",
            "workflow": "grievance_submission"
        }
        
    except Exception as e:
        logger.error(f"Error triggering grievance submission from AI: {str(e)}")
        return {"status": "error", "message": str(e)}


