"""
Pydantic schemas for API validation and serialization
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.models import UserRole, LeaveStatus, GrievanceStatus, GrievanceCategory


# Base schemas
class BaseSchema(BaseModel):
    """Base schema with common configuration"""
    class Config:
        from_attributes = True
        use_enum_values = True


# Employee schemas
class EmployeeBase(BaseSchema):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=20)
    department_id: int
    role_id: int


class EmployeeCreate(EmployeeBase):
    leave_balance: Optional[float] = Field(21.0, ge=0, le=365)


class EmployeeUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    department_id: Optional[int] = None
    role_id: Optional[int] = None
    leave_balance: Optional[float] = Field(None, ge=0, le=365)
    is_active: Optional[bool] = None


class EmployeeResponse(EmployeeBase):
    id: int
    date_joined: datetime
    leave_balance: float
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None


class EmployeeProfile(BaseSchema):
    id: int
    name: str
    email: str
    phone: Optional[str] = None
    department_name: Optional[str] = None
    role_name: Optional[str] = None
    date_joined: datetime
    leave_balance: float


# Department schemas
class DepartmentBase(BaseSchema):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = None


class DepartmentResponse(DepartmentBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


# Role schemas
class RoleBase(BaseSchema):
    name: str = Field(..., min_length=2, max_length=50)
    permissions: str


class RoleCreate(RoleBase):
    pass


class RoleUpdate(BaseSchema):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    permissions: Optional[str] = None


class RoleResponse(RoleBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None


# Leave schemas
class LeaveBase(BaseSchema):
    start_date: datetime
    end_date: datetime
    leave_type: str = Field("annual", max_length=50)
    reason: Optional[str] = None

    @validator('end_date')
    def end_date_must_be_after_start_date(cls, v, values):
        if 'start_date' in values and v <= values['start_date']:
            raise ValueError('End date must be after start date')
        return v


class LeaveCreate(LeaveBase):
    pass


class LeaveUpdate(BaseSchema):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    leave_type: Optional[str] = Field(None, max_length=50)
    reason: Optional[str] = None
    status: Optional[LeaveStatus] = None
    rejection_reason: Optional[str] = None


class LeaveResponse(LeaveBase):
    id: int
    employee_id: int
    status: LeaveStatus
    approved_by: Optional[int] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class LeaveApproval(BaseSchema):
    status: LeaveStatus
    rejection_reason: Optional[str] = None


# Payroll schemas
class PayrollBase(BaseSchema):
    month: str = Field(..., pattern=r'^\d{4}-\d{2}$')
    year: int = Field(..., ge=2020, le=2030)


class PayrollCreate(PayrollBase):
    salary: float = Field(..., ge=0)
    bonuses: float = Field(0, ge=0)
    deductions: float = Field(0, ge=0)


class PayrollUpdate(BaseSchema):
    salary: Optional[float] = Field(None, ge=0)
    bonuses: Optional[float] = Field(None, ge=0)
    deductions: Optional[float] = Field(None, ge=0)
    is_paid: Optional[bool] = None


class PayrollResponse(PayrollBase):
    id: int
    employee_id: int
    salary: float
    bonuses: float
    deductions: float
    net_pay: float
    is_paid: bool
    paid_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


class PayrollSummary(BaseSchema):
    employee_name: str
    month: str
    year: int
    salary: float
    bonuses: float
    deductions: float
    net_pay: float
    is_paid: bool


# Grievance schemas
class GrievanceBase(BaseSchema):
    category: GrievanceCategory
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)


class GrievanceCreate(GrievanceBase):
    pass


class GrievanceUpdate(BaseSchema):
    category: Optional[GrievanceCategory] = None
    title: Optional[str] = Field(None, min_length=5, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    status: Optional[GrievanceStatus] = None
    assigned_to: Optional[int] = None
    resolution_notes: Optional[str] = None


class GrievanceResponse(GrievanceBase):
    id: int
    employee_id: int
    status: GrievanceStatus
    assigned_to: Optional[int] = None
    resolution_notes: Optional[str] = None
    resolved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None


# AI Interaction schemas
class AIQuery(BaseSchema):
    query: str = Field(..., min_length=1, max_length=1000)
    session_id: Optional[str] = None
    context: Optional[dict] = None


class AIResponse(BaseSchema):
    response: str
    workflow_triggered: Optional[str] = None
    session_id: str
    timestamp: datetime


class AIInteractionLog(BaseSchema):
    log_id: int
    employee_id: int
    query: str
    ai_response: str
    workflow_triggered: Optional[str] = None
    timestamp: datetime
    session_id: Optional[str] = None


# Authentication schemas
class Token(BaseSchema):
    access_token: str
    token_type: str
    refresh_token: str


class TokenData(BaseSchema):
    email: Optional[str] = None
    scopes: List[str] = []


class LoginRequest(BaseSchema):
    email: EmailStr
    password: str


class PasswordChange(BaseSchema):
    current_password: str
    new_password: str = Field(..., min_length=8)


# Audit log schemas
class AuditLogResponse(BaseSchema):
    action_id: int
    actor_id: Optional[int] = None
    actor_type: Optional[str] = None
    action_type: str
    affected_table: str
    affected_record_id: Optional[int] = None
    old_values: Optional[str] = None
    new_values: Optional[str] = None
    ip_address: Optional[str] = None
    timestamp: datetime


# Notification schemas
class NotificationRequest(BaseSchema):
    recipient_email: EmailStr
    subject: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1)
    template_name: Optional[str] = None
    template_data: Optional[dict] = None


class NotificationResponse(BaseSchema):
    message_id: str
    status: str
    sent_at: datetime

