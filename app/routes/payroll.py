"""
Payroll routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from config.database import get_db
from app.schemas.schemas import PayrollResponse, PayrollSummary, PayrollCreate, PayrollUpdate
from app.models.models import Employee, Payroll
from app.utils.auth import get_current_user, require_permission, Permissions
from app.utils.audit import get_audit_logger

router = APIRouter(prefix="/payroll", tags=["payroll"])


@router.get("/my-payroll", response_model=List[PayrollResponse])
async def get_my_payroll(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's payroll records"""
    payroll_records = db.query(Payroll).filter(
        Payroll.employee_id == current_user.id
    ).order_by(Payroll.created_at.desc()).all()
    return payroll_records


@router.get("/my-payroll/{payroll_id}", response_model=PayrollResponse)
async def get_my_payroll_detail(
    payroll_id: int,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific payroll record for current user"""
    payroll = db.query(Payroll).filter(
        Payroll.id == payroll_id,
        Payroll.employee_id == current_user.id
    ).first()
    
    if not payroll:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payroll record not found"
        )
    
    return payroll


@router.post("/request-payslip/{payroll_id}")
async def request_payslip(
    payroll_id: int,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Request payslip for specific payroll record"""
    payroll = db.query(Payroll).filter(
        Payroll.id == payroll_id,
        Payroll.employee_id == current_user.id
    ).first()
    
    if not payroll:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payroll record not found"
        )
    
    # Log the payslip request
    audit_logger = get_audit_logger(db)
    audit_logger.log_payroll_action(
        actor_id=current_user.id,
        action_type="request_payslip",
        affected_record_id=payroll.id,
        new_values={
            "month": payroll.month,
            "year": payroll.year,
            "net_pay": payroll.net_pay
        }
    )
    
    return {
        "message": "Payslip request submitted successfully",
        "payroll_id": payroll.id,
        "month": payroll.month,
        "year": payroll.year,
        "net_pay": payroll.net_pay
    }


# HR/Admin endpoints
@router.get("/all", response_model=List[PayrollResponse])
async def get_all_payroll(
    current_user: Employee = Depends(require_permission(Permissions.VIEW_ALL_PAYROLL)),
    db: Session = Depends(get_db)
):
    """Get all payroll records (HR/Admin only)"""
    payroll_records = db.query(Payroll).order_by(Payroll.created_at.desc()).all()
    return payroll_records


@router.get("/employee/{employee_id}", response_model=List[PayrollResponse])
async def get_employee_payroll(
    employee_id: int,
    current_user: Employee = Depends(require_permission(Permissions.VIEW_ALL_PAYROLL)),
    db: Session = Depends(get_db)
):
    """Get payroll records for specific employee (HR/Admin only)"""
    payroll_records = db.query(Payroll).filter(
        Payroll.employee_id == employee_id
    ).order_by(Payroll.created_at.desc()).all()
    return payroll_records


@router.post("/", response_model=PayrollResponse)
async def create_payroll(
    payroll_data: PayrollCreate,
    current_user: Employee = Depends(require_permission(Permissions.VIEW_ALL_PAYROLL)),
    db: Session = Depends(get_db)
):
    """Create new payroll record (HR/Admin only)"""
    # Check if employee exists
    employee = db.query(Employee).filter(Employee.id == payroll_data.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Check if payroll record already exists for this month/year
    existing_payroll = db.query(Payroll).filter(
        Payroll.employee_id == payroll_data.employee_id,
        Payroll.month == payroll_data.month,
        Payroll.year == payroll_data.year
    ).first()
    
    if existing_payroll:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payroll record already exists for this month and year"
        )
    
    # Calculate net pay
    net_pay = payroll_data.salary + payroll_data.bonuses - payroll_data.deductions
    
    # Create payroll record
    payroll = Payroll(
        employee_id=payroll_data.employee_id,
        month=payroll_data.month,
        year=payroll_data.year,
        salary=payroll_data.salary,
        bonuses=payroll_data.bonuses,
        deductions=payroll_data.deductions,
        net_pay=net_pay
    )
    
    db.add(payroll)
    db.commit()
    db.refresh(payroll)
    
    # Log the creation
    audit_logger = get_audit_logger(db)
    audit_logger.log_payroll_action(
        actor_id=current_user.id,
        action_type="create_payroll",
        affected_record_id=payroll.id,
        new_values={
            "employee_id": payroll.employee_id,
            "month": payroll.month,
            "year": payroll.year,
            "salary": payroll.salary,
            "bonuses": payroll.bonuses,
            "deductions": payroll.deductions,
            "net_pay": payroll.net_pay
        }
    )
    
    return payroll


@router.put("/{payroll_id}", response_model=PayrollResponse)
async def update_payroll(
    payroll_id: int,
    payroll_update: PayrollUpdate,
    current_user: Employee = Depends(require_permission(Permissions.VIEW_ALL_PAYROLL)),
    db: Session = Depends(get_db)
):
    """Update payroll record (HR/Admin only)"""
    payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
    if not payroll:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payroll record not found"
        )
    
    # Store old values for audit
    old_values = {
        "salary": payroll.salary,
        "bonuses": payroll.bonuses,
        "deductions": payroll.deductions,
        "net_pay": payroll.net_pay,
        "is_paid": payroll.is_paid
    }
    
    # Update fields
    update_data = payroll_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(payroll, field, value)
    
    # Recalculate net pay if salary/bonuses/deductions changed
    if any(field in update_data for field in ['salary', 'bonuses', 'deductions']):
        payroll.net_pay = payroll.salary + payroll.bonuses - payroll.deductions
    
    db.commit()
    db.refresh(payroll)
    
    # Log the update
    audit_logger = get_audit_logger(db)
    audit_logger.log_payroll_action(
        actor_id=current_user.id,
        action_type="update_payroll",
        affected_record_id=payroll.id,
        old_values=old_values,
        new_values=update_data
    )
    
    return payroll


@router.post("/{payroll_id}/mark-paid")
async def mark_payroll_paid(
    payroll_id: int,
    current_user: Employee = Depends(require_permission(Permissions.VIEW_ALL_PAYROLL)),
    db: Session = Depends(get_db)
):
    """Mark payroll as paid (HR/Admin only)"""
    payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
    if not payroll:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payroll record not found"
        )
    
    if payroll.is_paid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payroll is already marked as paid"
        )
    
    from datetime import datetime
    payroll.is_paid = True
    payroll.paid_at = datetime.utcnow()
    
    db.commit()
    
    # Log the payment
    audit_logger = get_audit_logger(db)
    audit_logger.log_payroll_action(
        actor_id=current_user.id,
        action_type="mark_payroll_paid",
        affected_record_id=payroll.id,
        old_values={"is_paid": False},
        new_values={"is_paid": True, "paid_at": str(payroll.paid_at)}
    )
    
    return {"message": "Payroll marked as paid successfully"}


