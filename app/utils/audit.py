"""
Audit logging utilities
"""
from sqlalchemy.orm import Session
from app.models.models import AuditLog
from typing import Optional, Dict, Any
from datetime import datetime


class AuditLogger:
    """Service for logging audit events"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def log_action(
        self,
        actor_id: Optional[int] = None,
        actor_type: str = "employee",
        action_type: str = "unknown",
        affected_table: str = "unknown",
        affected_record_id: Optional[int] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """Log an audit event"""
        import json
        
        audit_log = AuditLog(
            actor_id=actor_id,
            actor_type=actor_type,
            action_type=action_type,
            affected_table=affected_table,
            affected_record_id=affected_record_id,
            old_values=json.dumps(old_values) if old_values else None,
            new_values=json.dumps(new_values) if new_values else None,
            ip_address=ip_address,
            user_agent=user_agent,
            timestamp=datetime.utcnow()
        )
        
        self.db.add(audit_log)
        self.db.commit()
    
    def log_employee_action(
        self,
        actor_id: int,
        action_type: str,
        affected_record_id: Optional[int] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """Log employee-related action"""
        self.log_action(
            actor_id=actor_id,
            actor_type="employee",
            action_type=action_type,
            affected_table="employees",
            affected_record_id=affected_record_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def log_leave_action(
        self,
        actor_id: int,
        action_type: str,
        affected_record_id: Optional[int] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """Log leave-related action"""
        self.log_action(
            actor_id=actor_id,
            actor_type="employee",
            action_type=action_type,
            affected_table="leaves",
            affected_record_id=affected_record_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def log_payroll_action(
        self,
        actor_id: int,
        action_type: str,
        affected_record_id: Optional[int] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """Log payroll-related action"""
        self.log_action(
            actor_id=actor_id,
            actor_type="employee",
            action_type=action_type,
            affected_table="payroll",
            affected_record_id=affected_record_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def log_grievance_action(
        self,
        actor_id: int,
        action_type: str,
        affected_record_id: Optional[int] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """Log grievance-related action"""
        self.log_action(
            actor_id=actor_id,
            actor_type="employee",
            action_type=action_type,
            affected_table="grievances",
            affected_record_id=affected_record_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def log_ai_interaction(
        self,
        actor_id: int,
        action_type: str,
        affected_record_id: Optional[int] = None,
        old_values: Optional[Dict[str, Any]] = None,
        new_values: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """Log AI interaction"""
        self.log_action(
            actor_id=actor_id,
            actor_type="ai",
            action_type=action_type,
            affected_table="ai_interaction_logs",
            affected_record_id=affected_record_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address,
            user_agent=user_agent
        )


def get_audit_logger(db: Session) -> AuditLogger:
    """Get audit logger instance"""
    return AuditLogger(db)


