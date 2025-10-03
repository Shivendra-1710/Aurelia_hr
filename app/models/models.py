"""
SQLAlchemy models for AureliaHR Backend
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from config.database import Base
from app.utils.encryption import encryption_service
import enum


class UserRole(str, enum.Enum):
    """User roles enum"""
    EMPLOYEE = "employee"
    MANAGER = "manager"
    HR = "hr"
    ADMIN = "admin"


class LeaveStatus(str, enum.Enum):
    """Leave status enum"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class GrievanceStatus(str, enum.Enum):
    """Grievance status enum"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class GrievanceCategory(str, enum.Enum):
    """Grievance categories"""
    WORKPLACE_ISSUES = "workplace_issues"
    PAYROLL_ISSUES = "payroll_issues"
    LEAVE_ISSUES = "leave_issues"
    HARASSMENT = "harassment"
    DISCRIMINATION = "discrimination"
    OTHER = "other"


class Department(Base):
    """Department model"""
    __tablename__ = "departments"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    employees = relationship("Employee", back_populates="department")


class Role(Base):
    """Role model for RBAC"""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    permissions = Column(Text)  # JSON string of permissions
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    employees = relationship("Employee", back_populates="role")


class Employee(Base):
    """Employee model with encrypted sensitive fields"""
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    phone = Column(String(20))  # Encrypted
    department_id = Column(Integer, ForeignKey("departments.id"))
    role_id = Column(Integer, ForeignKey("roles.id"))
    date_joined = Column(DateTime(timezone=True), server_default=func.now())
    leave_balance = Column(Float, default=21.0)  # Default 21 days
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Encrypted fields (stored as encrypted strings)
    _encrypted_phone = Column("phone_encrypted", String(255))
    
    # Relationships
    department = relationship("Department", back_populates="employees")
    role = relationship("Role", back_populates="employees")
    leaves = relationship("Leave", foreign_keys="Leave.employee_id", back_populates="employee")
    payroll_records = relationship("Payroll", back_populates="employee")
    grievances = relationship("Grievance", foreign_keys="Grievance.employee_id", back_populates="employee")
    ai_interactions = relationship("AIInteractionLog", back_populates="employee")
    
    @property
    def phone(self):
        """Get decrypted phone number"""
        return encryption_service.decrypt(self._encrypted_phone) if self._encrypted_phone else None
    
    @phone.setter
    def phone(self, value):
        """Set encrypted phone number"""
        self._encrypted_phone = encryption_service.encrypt(value) if value else None


class Leave(Base):
    """Leave request model"""
    __tablename__ = "leaves"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    leave_type = Column(String(50), default="annual")  # annual, sick, personal, etc.
    reason = Column(Text)
    status = Column(Enum(LeaveStatus), default=LeaveStatus.PENDING)
    approved_by = Column(Integer, ForeignKey("employees.id"))
    approved_at = Column(DateTime(timezone=True))
    rejection_reason = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    employee = relationship("Employee", foreign_keys=[employee_id], back_populates="leaves")
    approver = relationship("Employee", foreign_keys=[approved_by], overlaps="leaves")


class Payroll(Base):
    """Payroll model with encrypted salary information"""
    __tablename__ = "payroll"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    month = Column(String(7), nullable=False)  # Format: YYYY-MM
    year = Column(Integer, nullable=False)
    
    # Encrypted salary fields
    _encrypted_salary = Column("salary_encrypted", String(255))
    _encrypted_bonuses = Column("bonuses_encrypted", String(255))
    _encrypted_deductions = Column("deductions_encrypted", String(255))
    
    # Non-sensitive fields
    net_pay = Column(Float)  # Calculated field, not encrypted
    is_paid = Column(Boolean, default=False)
    paid_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    employee = relationship("Employee", back_populates="payroll_records")
    
    @property
    def salary(self):
        """Get decrypted salary"""
        return float(encryption_service.decrypt(self._encrypted_salary)) if self._encrypted_salary else 0.0
    
    @salary.setter
    def salary(self, value):
        """Set encrypted salary"""
        self._encrypted_salary = encryption_service.encrypt(str(value)) if value else None
    
    @property
    def bonuses(self):
        """Get decrypted bonuses"""
        return float(encryption_service.decrypt(self._encrypted_bonuses)) if self._encrypted_bonuses else 0.0
    
    @bonuses.setter
    def bonuses(self, value):
        """Set encrypted bonuses"""
        self._encrypted_bonuses = encryption_service.encrypt(str(value)) if value else None
    
    @property
    def deductions(self):
        """Get decrypted deductions"""
        return float(encryption_service.decrypt(self._encrypted_deductions)) if self._encrypted_deductions else 0.0
    
    @deductions.setter
    def deductions(self, value):
        """Set encrypted deductions"""
        self._encrypted_deductions = encryption_service.encrypt(str(value)) if value else None


class Grievance(Base):
    """Grievance model"""
    __tablename__ = "grievances"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    category = Column(Enum(GrievanceCategory), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum(GrievanceStatus), default=GrievanceStatus.OPEN)
    assigned_to = Column(Integer, ForeignKey("employees.id"))
    resolution_notes = Column(Text)
    resolved_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    employee = relationship("Employee", foreign_keys=[employee_id], back_populates="grievances")
    assigned_hr = relationship("Employee", foreign_keys=[assigned_to], overlaps="grievances")


class AIInteractionLog(Base):
    """AI interaction logs for audit and context"""
    __tablename__ = "ai_interaction_logs"
    
    log_id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    query = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    workflow_triggered = Column(String(100))  # Which workflow was triggered
    context_data = Column(Text)  # JSON string of context
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    session_id = Column(String(100))  # For conversation continuity
    
    # Relationships
    employee = relationship("Employee", back_populates="ai_interactions")


class AuditLog(Base):
    """Audit logs for all actions"""
    __tablename__ = "audit_logs"
    
    action_id = Column(Integer, primary_key=True, index=True)
    actor_id = Column(Integer, ForeignKey("employees.id"))
    actor_type = Column(String(20))  # "employee", "ai", "system"
    action_type = Column(String(50), nullable=False)  # "create", "update", "delete", "approve", etc.
    affected_table = Column(String(50), nullable=False)
    affected_record_id = Column(Integer)
    old_values = Column(Text)  # JSON string
    new_values = Column(Text)  # JSON string
    ip_address = Column(String(45))
    user_agent = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    actor = relationship("Employee", foreign_keys=[actor_id])

