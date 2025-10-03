"""
AI Interaction routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from config.database import get_db
from app.schemas.schemas import AIQuery, AIResponse, AIInteractionLog
from app.models.models import Employee
from app.utils.auth import get_current_user, require_permission, Permissions
from app.services.ai_agent import ai_agent_service
import uuid

router = APIRouter(prefix="/ai", tags=["ai-interaction"])


@router.post("/chat", response_model=AIResponse)
async def chat_with_ai(
    query_data: AIQuery,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Chat with AI agent"""
    # Generate session ID if not provided
    session_id = query_data.session_id or str(uuid.uuid4())
    
    # Process the query
    result = ai_agent_service.process_query(
        query=query_data.query,
        user=current_user,
        session_id=session_id,
        db=db
    )
    
    return AIResponse(
        response=result["response"],
        workflow_triggered=result["workflow_triggered"],
        session_id=result["session_id"],
        timestamp=result["timestamp"]
    )


@router.get("/history", response_model=List[AIInteractionLog])
async def get_ai_history(
    session_id: str,
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI interaction history for a session"""
    interactions = db.query(AIInteractionLog).filter(
        AIInteractionLog.employee_id == current_user.id,
        AIInteractionLog.session_id == session_id
    ).order_by(AIInteractionLog.timestamp.asc()).all()
    
    return interactions


@router.get("/my-sessions")
async def get_my_ai_sessions(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all AI sessions for current user"""
    sessions = db.query(AIInteractionLog.session_id).filter(
        AIInteractionLog.employee_id == current_user.id
    ).distinct().all()
    
    session_list = []
    for session in sessions:
        # Get latest interaction for each session
        latest_interaction = db.query(AIInteractionLog).filter(
            AIInteractionLog.session_id == session.session_id,
            AIInteractionLog.employee_id == current_user.id
        ).order_by(AIInteractionLog.timestamp.desc()).first()
        
        if latest_interaction:
            session_list.append({
                "session_id": session.session_id,
                "last_query": latest_interaction.query,
                "last_response": latest_interaction.ai_response[:100] + "..." if len(latest_interaction.ai_response) > 100 else latest_interaction.ai_response,
                "last_timestamp": latest_interaction.timestamp,
                "workflow_triggered": latest_interaction.workflow_triggered
            })
    
    return session_list


# HR/Admin endpoints
@router.get("/all-interactions", response_model=List[AIInteractionLog])
async def get_all_ai_interactions(
    current_user: Employee = Depends(require_permission(Permissions.VIEW_AUDIT_LOGS)),
    db: Session = Depends(get_db),
    limit: int = 100
):
    """Get all AI interactions (HR/Admin only)"""
    interactions = db.query(AIInteractionLog).order_by(
        AIInteractionLog.timestamp.desc()
    ).limit(limit).all()
    
    return interactions


@router.get("/employee/{employee_id}/interactions", response_model=List[AIInteractionLog])
async def get_employee_ai_interactions(
    employee_id: int,
    current_user: Employee = Depends(require_permission(Permissions.VIEW_AUDIT_LOGS)),
    db: Session = Depends(get_db)
):
    """Get AI interactions for specific employee (HR/Admin only)"""
    interactions = db.query(AIInteractionLog).filter(
        AIInteractionLog.employee_id == employee_id
    ).order_by(AIInteractionLog.timestamp.desc()).all()
    
    return interactions


@router.get("/analytics")
async def get_ai_analytics(
    current_user: Employee = Depends(require_permission(Permissions.VIEW_AUDIT_LOGS)),
    db: Session = Depends(get_db)
):
    """Get AI usage analytics (HR/Admin only)"""
    from sqlalchemy import func
    
    # Total interactions
    total_interactions = db.query(func.count(AIInteractionLog.log_id)).scalar()
    
    # Interactions by workflow
    workflow_stats = db.query(
        AIInteractionLog.workflow_triggered,
        func.count(AIInteractionLog.log_id)
    ).group_by(AIInteractionLog.workflow_triggered).all()
    
    # Top users
    top_users = db.query(
        AIInteractionLog.employee_id,
        func.count(AIInteractionLog.log_id)
    ).group_by(AIInteractionLog.employee_id).order_by(
        func.count(AIInteractionLog.log_id).desc()
    ).limit(10).all()
    
    # Recent activity (last 7 days)
    from datetime import datetime, timedelta
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_interactions = db.query(func.count(AIInteractionLog.log_id)).filter(
        AIInteractionLog.timestamp >= week_ago
    ).scalar()
    
    return {
        "total_interactions": total_interactions,
        "workflow_stats": {workflow: count for workflow, count in workflow_stats},
        "top_users": [{"employee_id": user_id, "interaction_count": count} for user_id, count in top_users],
        "recent_interactions": recent_interactions
    }


