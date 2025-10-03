"""
Leave management routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from config.database import get_db
from app.schemas.schemas import LeaveCreate, LeaveResponse, LeaveUpdate, LeaveApproval
from app.models.models import Employee, Leave, LeaveStatus
from app.utils.auth import get_current_user, require_permission, Permissions
from app.utils.audit import get_audit_logger

router = APIRouter(prefix="/leaves", tags=["leaves"])


@router.post("/", response_model=LeaveResponse)
async def submit_leave(
    leave_data: LeaveCreate,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a leave request"""
    # Check if user has enough leave balance
    leave_days = (leave_data.end_date - leave_data.start_date).days + 1
    if leave_days > current_user.leave_balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient leave balance"
        )
    
    # Create leave request
    leave = Leave(
        employee_id=current_user.id,
        start_date=leave_data.start_date,
        end_date=leave_data.end_date,
        leave_type=leave_data.leave_type,
        reason=leave_data.reason,
        status=LeaveStatus.PENDING
    )
    
    db.add(leave)
    db.commit()
    db.refresh(leave)
    
    # Log the submission
    audit_logger = get_audit_logger(db)
    audit_logger.log_leave_action(
        actor_id=current_user.id,
        action_type="submit_leave",
        affected_record_id=leave.id,
        new_values={
            "start_date": str(leave.start_date),
            "end_date": str(leave.end_date),
            "leave_type": leave.leave_type,
            "status": leave.status.value
        }
    )
    
    return leave


@router.get("/my-leaves", response_model=List[LeaveResponse])
async def get_my_leaves(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's leave requests"""
    leaves = db.query(Leave).filter(Leave.employee_id == current_user.id).order_by(
        Leave.created_at.desc()
    ).all()
    return leaves


@router.get("/{leave_id}", response_model=LeaveResponse)
async def get_leave(
    leave_id: int,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific leave request"""
    leave = db.query(Leave).filter(Leave.id == leave_id).first()
    if not leave:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leave request not found"
        )
    
    # Check if user can view this leave
    if leave.employee_id != current_user.id and not has_permission(current_user, Permissions.APPROVE_LEAVES):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this leave request"
        )
    
    return leave


@router.put("/{leave_id}", response_model=LeaveResponse)
async def update_leave(
    leave_id: int,
    leave_update: LeaveUpdate,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update leave request (only if pending)"""
    leave = db.query(Leave).filter(Leave.id == leave_id).first()
    if not leave:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leave request not found"
        )
    
    # Check if user can update this leave
    if leave.employee_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this leave request"
        )
    
    # Only allow updates if status is pending
    if leave.status != LeaveStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update leave request that is not pending"
        )
    
    # Store old values for audit
    old_values = {
        "start_date": str(leave.start_date),
        "end_date": str(leave.end_date),
        "leave_type": leave.leave_type,
        "reason": leave.reason
    }
    
    # Update fields
    update_data = leave_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(leave, field, value)
    
    db.commit()
    db.refresh(leave)
    
    # Log the update
    audit_logger = get_audit_logger(db)
    audit_logger.log_leave_action(
        actor_id=current_user.id,
        action_type="update_leave",
        affected_record_id=leave.id,
        old_values=old_values,
        new_values=update_data
    )
    
    return leave


@router.delete("/{leave_id}")
async def cancel_leave(
    leave_id: int,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel leave request (only if pending)"""
    leave = db.query(Leave).filter(Leave.id == leave_id).first()
    if not leave:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leave request not found"
        )
    
    # Check if user can cancel this leave
    if leave.employee_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this leave request"
        )
    
    # Only allow cancellation if status is pending
    if leave.status != LeaveStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel leave request that is not pending"
        )
    
    leave.status = LeaveStatus.CANCELLED
    db.commit()
    
    # Log the cancellation
    audit_logger = get_audit_logger(db)
    audit_logger.log_leave_action(
        actor_id=current_user.id,
        action_type="cancel_leave",
        affected_record_id=leave.id,
        old_values={"status": LeaveStatus.PENDING.value},
        new_values={"status": LeaveStatus.CANCELLED.value}
    )
    
    return {"message": "Leave request cancelled successfully"}


# Manager/HR endpoints
@router.get("/pending/approvals", response_model=List[LeaveResponse])
async def get_pending_approvals(
    current_user: Employee = Depends(require_permission(Permissions.APPROVE_LEAVES)),
    db: Session = Depends(get_db)
):
    """Get pending leave requests for approval"""
    leaves = db.query(Leave).filter(Leave.status == LeaveStatus.PENDING).order_by(
        Leave.created_at.asc()
    ).all()
    return leaves


@router.post("/{leave_id}/approve", response_model=LeaveResponse)
async def approve_leave(
    leave_id: int,
    approval_data: LeaveApproval,
    current_user: Employee = Depends(require_permission(Permissions.APPROVE_LEAVES)),
    db: Session = Depends(get_db)
):
    """Approve or reject leave request"""
    leave = db.query(Leave).filter(Leave.id == leave_id).first()
    if not leave:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Leave request not found"
        )
    
    if leave.status != LeaveStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Leave request is not pending"
        )
    
    # Store old values for audit
    old_values = {
        "status": leave.status.value,
        "approved_by": leave.approved_by,
        "approved_at": str(leave.approved_at) if leave.approved_at else None,
        "rejection_reason": leave.rejection_reason
    }
    
    # Update leave status
    leave.status = approval_data.status
    leave.approved_by = current_user.id
    leave.approved_at = datetime.utcnow()
    
    if approval_data.status == LeaveStatus.REJECTED:
        leave.rejection_reason = approval_data.rejection_reason
    else:
        leave.rejection_reason = None
    
    # If approved, deduct leave balance
    if approval_data.status == LeaveStatus.APPROVED:
        leave_days = (leave.end_date - leave.start_date).days + 1
        leave.employee.leave_balance -= leave_days
    
    db.commit()
    db.refresh(leave)
    
    # Log the approval/rejection
    audit_logger = get_audit_logger(db)
    audit_logger.log_leave_action(
        actor_id=current_user.id,
        action_type=f"{approval_data.status.value}_leave",
        affected_record_id=leave.id,
        old_values=old_values,
        new_values={
            "status": leave.status.value,
            "approved_by": leave.approved_by,
            "approved_at": str(leave.approved_at),
            "rejection_reason": leave.rejection_reason
        }
    )
    
    return leave


def has_permission(user: Employee, permission: str) -> bool:
    """Helper function to check permissions"""
    from app.utils.auth import has_permission as check_permission
    return check_permission(user, permission)


