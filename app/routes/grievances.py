"""
Grievance routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from config.database import get_db
from app.schemas.schemas import GrievanceCreate, GrievanceResponse, GrievanceUpdate
from app.models.models import Employee, Grievance, GrievanceStatus
from app.utils.auth import get_current_user, require_permission, Permissions
from app.utils.audit import get_audit_logger

router = APIRouter(prefix="/grievances", tags=["grievances"])


@router.post("/", response_model=GrievanceResponse)
async def submit_grievance(
    grievance_data: GrievanceCreate,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a grievance"""
    grievance = Grievance(
        employee_id=current_user.id,
        category=grievance_data.category,
        title=grievance_data.title,
        description=grievance_data.description,
        status=GrievanceStatus.OPEN
    )
    
    db.add(grievance)
    db.commit()
    db.refresh(grievance)
    
    # Log the submission
    audit_logger = get_audit_logger(db)
    audit_logger.log_grievance_action(
        actor_id=current_user.id,
        action_type="submit_grievance",
        affected_record_id=grievance.id,
        new_values={
            "category": grievance.category.value,
            "title": grievance.title,
            "status": grievance.status.value
        }
    )
    
    return grievance


@router.get("/my-grievances", response_model=List[GrievanceResponse])
async def get_my_grievances(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's grievances"""
    grievances = db.query(Grievance).filter(
        Grievance.employee_id == current_user.id
    ).order_by(Grievance.created_at.desc()).all()
    return grievances


@router.get("/{grievance_id}", response_model=GrievanceResponse)
async def get_grievance(
    grievance_id: int,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific grievance"""
    grievance = db.query(Grievance).filter(Grievance.id == grievance_id).first()
    if not grievance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grievance not found"
        )
    
    # Check if user can view this grievance
    if grievance.employee_id != current_user.id and not has_permission(current_user, Permissions.MANAGE_GRIEVANCES):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this grievance"
        )
    
    return grievance


@router.put("/{grievance_id}", response_model=GrievanceResponse)
async def update_grievance(
    grievance_id: int,
    grievance_update: GrievanceUpdate,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update grievance"""
    grievance = db.query(Grievance).filter(Grievance.id == grievance_id).first()
    if not grievance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grievance not found"
        )
    
    # Check if user can update this grievance
    if grievance.employee_id != current_user.id and not has_permission(current_user, Permissions.MANAGE_GRIEVANCES):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this grievance"
        )
    
    # Store old values for audit
    old_values = {
        "category": grievance.category.value,
        "title": grievance.title,
        "description": grievance.description,
        "status": grievance.status.value,
        "assigned_to": grievance.assigned_to,
        "resolution_notes": grievance.resolution_notes
    }
    
    # Update fields
    update_data = grievance_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(grievance, field, value)
    
    # If status is being changed to resolved, set resolved_at
    if grievance_update.status == GrievanceStatus.RESOLVED and grievance.status != GrievanceStatus.RESOLVED:
        from datetime import datetime
        grievance.resolved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(grievance)
    
    # Log the update
    audit_logger = get_audit_logger(db)
    audit_logger.log_grievance_action(
        actor_id=current_user.id,
        action_type="update_grievance",
        affected_record_id=grievance.id,
        old_values=old_values,
        new_values=update_data
    )
    
    return grievance


# HR endpoints
@router.get("/all", response_model=List[GrievanceResponse])
async def get_all_grievances(
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_GRIEVANCES)),
    db: Session = Depends(get_db)
):
    """Get all grievances (HR only)"""
    grievances = db.query(Grievance).order_by(Grievance.created_at.desc()).all()
    return grievances


@router.get("/open", response_model=List[GrievanceResponse])
async def get_open_grievances(
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_GRIEVANCES)),
    db: Session = Depends(get_db)
):
    """Get open grievances (HR only)"""
    grievances = db.query(Grievance).filter(
        Grievance.status == GrievanceStatus.OPEN
    ).order_by(Grievance.created_at.asc()).all()
    return grievances


@router.post("/{grievance_id}/assign")
async def assign_grievance(
    grievance_id: int,
    assigned_to: int,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_GRIEVANCES)),
    db: Session = Depends(get_db)
):
    """Assign grievance to HR staff"""
    grievance = db.query(Grievance).filter(Grievance.id == grievance_id).first()
    if not grievance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grievance not found"
        )
    
    # Check if assigned employee exists and is HR
    assigned_employee = db.query(Employee).filter(Employee.id == assigned_to).first()
    if not assigned_employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assigned employee not found"
        )
    
    if not assigned_employee.role or assigned_employee.role.name not in ['hr', 'admin']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assigned employee must be HR or Admin"
        )
    
    old_assigned_to = grievance.assigned_to
    grievance.assigned_to = assigned_to
    grievance.status = GrievanceStatus.IN_PROGRESS
    
    db.commit()
    
    # Log the assignment
    audit_logger = get_audit_logger(db)
    audit_logger.log_grievance_action(
        actor_id=current_user.id,
        action_type="assign_grievance",
        affected_record_id=grievance.id,
        old_values={"assigned_to": old_assigned_to, "status": grievance.status.value},
        new_values={"assigned_to": assigned_to, "status": GrievanceStatus.IN_PROGRESS.value}
    )
    
    return {"message": "Grievance assigned successfully"}


@router.post("/{grievance_id}/resolve")
async def resolve_grievance(
    grievance_id: int,
    resolution_notes: str,
    current_user: Employee = Depends(require_permission(Permissions.MANAGE_GRIEVANCES)),
    db: Session = Depends(get_db)
):
    """Resolve grievance"""
    grievance = db.query(Grievance).filter(Grievance.id == grievance_id).first()
    if not grievance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grievance not found"
        )
    
    if grievance.status == GrievanceStatus.RESOLVED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Grievance is already resolved"
        )
    
    from datetime import datetime
    grievance.status = GrievanceStatus.RESOLVED
    grievance.resolution_notes = resolution_notes
    grievance.resolved_at = datetime.utcnow()
    
    db.commit()
    
    # Log the resolution
    audit_logger = get_audit_logger(db)
    audit_logger.log_grievance_action(
        actor_id=current_user.id,
        action_type="resolve_grievance",
        affected_record_id=grievance.id,
        old_values={"status": grievance.status.value},
        new_values={
            "status": GrievanceStatus.RESOLVED.value,
            "resolution_notes": resolution_notes,
            "resolved_at": str(grievance.resolved_at)
        }
    )
    
    return {"message": "Grievance resolved successfully"}


def has_permission(user: Employee, permission: str) -> bool:
    """Helper function to check permissions"""
    from app.utils.auth import has_permission as check_permission
    return check_permission(user, permission)


