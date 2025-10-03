"""
Authentication and authorization utilities
"""
from datetime import datetime, timedelta
from typing import Optional, List
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from config.database import get_db
from config.settings import settings
from app.models.models import Employee, Role
import json

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token scheme
security = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.refresh_token_expire_days)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> dict:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        if payload.get("type") != token_type:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Employee:
    """Get current authenticated user"""
    token = credentials.credentials
    payload = verify_token(token)
    
    email: str = payload.get("sub")
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = db.query(Employee).filter(Employee.email == email).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


def get_user_permissions(user: Employee) -> List[str]:
    """Get user permissions from their role"""
    if not user.role:
        return []
    
    try:
        permissions = json.loads(user.role.permissions)
        return permissions
    except (json.JSONDecodeError, AttributeError):
        return []


def has_permission(user: Employee, permission: str) -> bool:
    """Check if user has a specific permission"""
    permissions = get_user_permissions(user)
    return permission in permissions


def require_permission(permission: str):
    """Decorator to require specific permission"""
    def permission_checker(current_user: Employee = Depends(get_current_user)):
        if not has_permission(current_user, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        return current_user
    return permission_checker


def require_role(role_name: str):
    """Decorator to require specific role"""
    def role_checker(current_user: Employee = Depends(get_current_user)):
        if not current_user.role or current_user.role.name != role_name:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {role_name} role"
            )
        return current_user
    return role_checker


def authenticate_user(db: Session, email: str, password: str) -> Optional[Employee]:
    """Authenticate user with email and password"""
    user = db.query(Employee).filter(Employee.email == email).first()
    if not user:
        return None
    
    # For MVP, we'll use a simple password check
    # In production, you'd store hashed passwords in the database
    if password == "admin123":  # Default password for MVP
        return user
    
    return None


def create_user_tokens(user: Employee) -> dict:
    """Create access and refresh tokens for user"""
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id, "role": user.role.name if user.role else "employee"},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token(
        data={"sub": user.email, "user_id": user.id}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# Permission constants
class Permissions:
    # Employee permissions
    VIEW_OWN_PROFILE = "view_own_profile"
    UPDATE_OWN_PROFILE = "update_own_profile"
    SUBMIT_LEAVE = "submit_leave"
    VIEW_OWN_LEAVES = "view_own_leaves"
    VIEW_OWN_PAYROLL = "view_own_payroll"
    SUBMIT_GRIEVANCE = "submit_grievance"
    VIEW_OWN_GRIEVANCES = "view_own_grievances"
    CHAT_WITH_AI = "chat_with_ai"
    
    # Manager permissions
    APPROVE_LEAVES = "approve_leaves"
    VIEW_TEAM_LEAVES = "view_team_leaves"
    VIEW_TEAM_PAYROLL = "view_team_payroll"
    VIEW_TEAM_GRIEVANCES = "view_team_grievances"
    
    # HR permissions
    MANAGE_EMPLOYEES = "manage_employees"
    MANAGE_ROLES = "manage_roles"
    MANAGE_DEPARTMENTS = "manage_departments"
    VIEW_ALL_PAYROLL = "view_all_payroll"
    MANAGE_GRIEVANCES = "manage_grievances"
    VIEW_AUDIT_LOGS = "view_audit_logs"
    
    # Admin permissions
    SYSTEM_ADMIN = "system_admin"
    MANAGE_SYSTEM_SETTINGS = "manage_system_settings"
    VIEW_ALL_AUDIT_LOGS = "view_all_audit_logs"

