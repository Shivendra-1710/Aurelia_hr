"""
AI Agent Integration Service
"""
import json
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from sqlalchemy.orm import Session
from config.settings import settings
from app.models.models import Employee, AIInteractionLog
from app.utils.audit import get_audit_logger
from app.services.open_source_ai_agent import OpenSourceAIAgentService


class AIAgentService:
    """Service for AI agent integration and workflow mapping"""
    
    def __init__(self):
        self.model = settings.ai_model
        self.max_tokens = settings.ai_max_tokens
        self.temperature = settings.ai_temperature
        self.ai_service = OpenSourceAIAgentService()
        
        # HR knowledge base
        self.hr_knowledge_base = {
            "leave_policies": {
                "annual_leave": "Employees are entitled to 21 days of annual leave per year",
                "sick_leave": "Sick leave is unlimited with medical certificate",
                "personal_leave": "Personal leave can be taken for emergencies",
                "carry_forward": "Up to 5 days can be carried forward to next year"
            },
            "payroll_info": {
                "pay_date": "Salary is paid on the last working day of each month",
                "overtime": "Overtime is paid at 1.5x the hourly rate",
                "bonuses": "Performance bonuses are paid quarterly",
                "deductions": "Standard deductions include tax, insurance, and retirement fund"
            },
            "grievance_process": {
                "submission": "Grievances can be submitted through the HR portal",
                "timeline": "Grievances are typically resolved within 7-10 working days",
                "escalation": "Unresolved grievances can be escalated to senior management",
                "confidentiality": "All grievances are treated with strict confidentiality"
            },
            "company_policies": {
                "work_hours": "Standard work hours are 9 AM to 6 PM, Monday to Friday",
                "remote_work": "Remote work is allowed up to 2 days per week",
                "dress_code": "Business casual dress code applies",
                "code_of_conduct": "All employees must follow the company code of conduct"
            }
        }
    
    def sanitize_input(self, query: str) -> str:
        """Sanitize user input to prevent injection attacks"""
        # Remove potentially harmful characters
        sanitized = re.sub(r'[<>"\']', '', query)
        # Limit length
        sanitized = sanitized[:1000]
        return sanitized.strip()
    
    def get_conversation_context(self, session_id: str, db: Session) -> List[Dict]:
        """Get conversation context for continuity"""
        interactions = db.query(AIInteractionLog).filter(
            AIInteractionLog.session_id == session_id
        ).order_by(AIInteractionLog.timestamp.desc()).limit(5).all()
        
        context = []
        for interaction in reversed(interactions):
            context.append({
                "role": "user",
                "content": interaction.query
            })
            context.append({
                "role": "assistant",
                "content": interaction.ai_response
            })
        
        return context
    
    def map_query_to_workflow(self, query: str) -> Optional[str]:
        """Map user query to appropriate workflow"""
        query_lower = query.lower()
        
        # Leave-related queries
        if any(keyword in query_lower for keyword in ['leave', 'vacation', 'holiday', 'time off', 'sick leave']):
            return 'leave_workflow'
        
        # Payroll-related queries
        if any(keyword in query_lower for keyword in ['salary', 'pay', 'payroll', 'bonus', 'deduction', 'payslip']):
            return 'payroll_workflow'
        
        # Grievance-related queries
        if any(keyword in query_lower for keyword in ['complaint', 'grievance', 'issue', 'problem', 'concern']):
            return 'grievance_workflow'
        
        # General HR queries
        if any(keyword in query_lower for keyword in ['policy', 'rule', 'procedure', 'guideline']):
            return 'hr_policy_workflow'
        
        return None
    
    def generate_ai_response(self, query: str, user: Employee, session_id: str, db: Session) -> Tuple[str, Optional[str]]:
        """Generate AI response and determine workflow"""
        # Sanitize input
        sanitized_query = self.sanitize_input(query)
        
        # Get conversation context
        context = self.get_conversation_context(session_id, db)
        
        try:
            # Generate response using open-source AI
            ai_response, workflow_triggered = self.ai_service.generate_ai_response(
                query=sanitized_query,
                user=user,
                session_id=session_id,
                db=db
            )
            
            return ai_response, workflow_triggered
            
        except Exception as e:
            return f"I apologize, but I'm experiencing technical difficulties. Please try again later or contact HR directly. Error: {str(e)}", None
    
    def get_workflow_info(self, workflow: str) -> str:
        """Get information about triggered workflow"""
        workflow_info = {
            'leave_workflow': "I can help you submit a leave request. Would you like me to guide you through the process?",
            'payroll_workflow': "I can help you with payroll information or request a payslip. What specific information do you need?",
            'grievance_workflow': "I can help you submit a grievance. Would you like me to guide you through the process?",
            'hr_policy_workflow': "I can provide information about HR policies. What specific policy are you asking about?"
        }
        return workflow_info.get(workflow, "")
    
    def log_interaction(self, user: Employee, query: str, response: str, workflow_triggered: Optional[str], session_id: str, db: Session):
        """Log AI interaction for audit and context"""
        interaction = AIInteractionLog(
            employee_id=user.id,
            query=query,
            ai_response=response,
            workflow_triggered=workflow_triggered,
            session_id=session_id,
            timestamp=datetime.utcnow()
        )
        
        db.add(interaction)
        db.commit()
        
        # Log in audit
        audit_logger = get_audit_logger(db)
        audit_logger.log_ai_interaction(
            actor_id=user.id,
            action_type="ai_query",
            affected_record_id=interaction.log_id,
            new_values={
                "query": query[:100],  # Truncate for audit
                "workflow_triggered": workflow_triggered,
                "session_id": session_id
            }
        )
    
    def process_query(self, query: str, user: Employee, session_id: str, db: Session) -> Dict:
        """Main method to process user query"""
        # Generate AI response
        response, workflow_triggered = self.generate_ai_response(query, user, session_id, db)
        
        # Log interaction
        self.log_interaction(user, query, response, workflow_triggered, session_id, db)
        
        return {
            "response": response,
            "workflow_triggered": workflow_triggered,
            "session_id": session_id,
            "timestamp": datetime.utcnow()
        }


# Global AI agent service instance
ai_agent_service = AIAgentService()

