"""
Employee routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from config.database import get_db
from app.schemas.schemas import EmployeeResponse, EmployeeUpdate, EmployeeProfile
from app.models.models import Employee, Department, Role
from app.utils.auth import get_current_user, require_permission, Permissions
from app.utils.audit import get_audit_logger

router = APIRouter(prefix="/employees", tags=["employees"])


@router.get("/profile", response_model=EmployeeProfile)
async def get_own_profile(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's profile"""
    return EmployeeProfile(
        id=current_user.id,
        name=current_user.name,
        email=current_user.email,
        phone=current_user.phone,
        department_name=current_user.department.name if current_user.department else None,
        role_name=current_user.role.name if current_user.role else None,
        date_joined=current_user.date_joined,
        leave_balance=current_user.leave_balance
    )


@router.put("/profile", response_model=EmployeeResponse)
async def update_own_profile(
    employee_update: EmployeeUpdate,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user's profile"""
    # Store old values for audit
    old_values = {
        "name": current_user.name,
        "phone": current_user.phone,
        "department_id": current_user.department_id,
        "role_id": current_user.role_id
    }
    
    # Update fields
    update_data = employee_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    # Log the update
    audit_logger = get_audit_logger(db)
    audit_logger.log_employee_action(
        actor_id=current_user.id,
        action_type="update_profile",
        affected_record_id=current_user.id,
        old_values=old_values,
        new_values=update_data
    )
    
    return current_user


@router.get("/leave-balance")
async def get_leave_balance(
    current_user: Employee = Depends(get_current_user)
):
    """Get current user's leave balance"""
    return {
        "employee_id": current_user.id,
        "leave_balance": current_user.leave_balance,
        "employee_name": current_user.name
    }


@router.get("/payroll-summary")
async def get_payroll_summary(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's payroll summary"""
    # Get latest payroll record
    latest_payroll = db.query(current_user.payroll_records).order_by(
        current_user.payroll_records.created_at.desc()
    ).first()
    
    if not latest_payroll:
        return {
            "employee_id": current_user.id,
            "employee_name": current_user.name,
            "message": "No payroll records found"
        }
    
    return {
        "employee_id": current_user.id,
        "employee_name": current_user.name,
        "month": latest_payroll.month,
        "year": latest_payroll.year,
        "salary": latest_payroll.salary,
        "bonuses": latest_payroll.bonuses,
        "deductions": latest_payroll.deductions,
        "net_pay": latest_payroll.net_pay,
        "is_paid": latest_payroll.is_paid,
        "paid_at": latest_payroll.paid_at
    }


# HR/Admin only endpoints
@router.get("/", response_model=List[EmployeeResponse])
async def get_all_employees(
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES)),
    db: Session = Depends(get_db)
):
    """Get all employees (HR/Admin only)"""
    employees = db.query(Employee).all()
    return employees


@router.get("/{employee_id}", response_model=EmployeeResponse)
async def get_employee(
    employee_id: int,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES)),
    db: Session = Depends(get_db)
):
    """Get specific employee (HR/Admin only)"""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    return employee


@router.put("/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: int,
    employee_update: EmployeeUpdate,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES)),
    db: Session = Depends(get_db)
):
    """Update employee (HR/Admin only)"""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Store old values for audit
    old_values = {
        "name": employee.name,
        "email": employee.email,
        "phone": employee.phone,
        "department_id": employee.department_id,
        "role_id": employee.role_id,
        "leave_balance": employee.leave_balance,
        "is_active": employee.is_active
    }
    
    # Update fields
    update_data = employee_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(employee, field, value)
    
    db.commit()
    db.refresh(employee)
    
    # Log the update
    audit_logger = get_audit_logger(db)
    audit_logger.log_employee_action(
        actor_id=current_user.id,
        action_type="update_employee",
        affected_record_id=employee.id,
        old_values=old_values,
        new_values=update_data
    )
    
    return employee


@router.delete("/{employee_id}")
async def deactivate_employee(
    employee_id: int,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_EMPLOYEES)),
    db: Session = Depends(get_db)
):
    """Deactivate employee (HR/Admin only)"""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    if employee.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate yourself"
        )
    
    employee.is_active = False
    db.commit()
    
    # Log the deactivation
    audit_logger = get_audit_logger(db)
    audit_logger.log_employee_action(
        actor_id=current_user.id,
        action_type="deactivate_employee",
        affected_record_id=employee.id,
        old_values={"is_active": True},
        new_values={"is_active": False}
    )
    
    return {"message": "Employee deactivated successfully"}


