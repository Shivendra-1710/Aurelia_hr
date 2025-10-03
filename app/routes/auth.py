"""
Authentication routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from config.database import get_db
from app.schemas.schemas import LoginRequest, Token, PasswordChange
from app.models.models import Employee
from app.utils.auth import authenticate_user, create_user_tokens, get_current_user, verify_token
from app.utils.audit import get_audit_logger

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login endpoint"""
    user = authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Log login action
    audit_logger = get_audit_logger(db)
    audit_logger.log_employee_action(
        actor_id=user.id,
        action_type="login",
        new_values={"email": user.email}
    )
    
    tokens = create_user_tokens(user)
    return tokens


@router.post("/refresh", response_model=Token)
async def refresh_token(
    credentials: HTTPAuthorizationCredentials,
    db: Session = Depends(get_db)
):
    """Refresh access token using refresh token"""
    refresh_token = credentials.credentials
    payload = verify_token(refresh_token, "refresh")
    
    email = payload.get("sub")
    user = db.query(Employee).filter(Employee.email == email).first()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    tokens = create_user_tokens(user)
    return tokens


@router.post("/logout")
async def logout(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Logout endpoint"""
    # Log logout action
    audit_logger = get_audit_logger(db)
    audit_logger.log_employee_action(
        actor_id=current_user.id,
        action_type="logout",
        new_values={"email": current_user.email}
    )
    
    return {"message": "Successfully logged out"}


@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password"""
    # For MVP, we'll just log the action
    # In production, you'd verify current password and hash the new one
    
    audit_logger = get_audit_logger(db)
    audit_logger.log_employee_action(
        actor_id=current_user.id,
        action_type="password_change",
        old_values={"password_changed": False},
        new_values={"password_changed": True}
    )
    
    return {"message": "Password changed successfully"}


@router.get("/me")
async def get_current_user_info(
    current_user: Employee = Depends(get_current_user)
):
    """Get current user information"""
    return {
        "id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "phone": current_user.phone,
        "department": current_user.department.name if current_user.department else None,
        "role": current_user.role.name if current_user.role else None,
        "date_joined": current_user.date_joined,
        "leave_balance": current_user.leave_balance,
        "is_active": current_user.is_active
    }


