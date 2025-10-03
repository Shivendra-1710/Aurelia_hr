"""
Workflow service for triggering background tasks
"""
from app.workflows.tasks import (
    leave_workflow_task,
    payroll_workflow_task,
    grievance_workflow_task,
    ai_workflow_task
)
from typing import Dict, Any


class WorkflowService:
    """Service for triggering background workflows"""
    
    @staticmethod
    def trigger_leave_workflow(leave_id: int, workflow_type: str, **kwargs) -> Dict[str, Any]:
        """Trigger leave workflow"""
        task = leave_workflow_task.delay(leave_id, workflow_type, **kwargs)
        return {
            "task_id": task.id,
            "status": "triggered",
            "workflow_type": workflow_type,
            "leave_id": leave_id
        }
    
    @staticmethod
    def trigger_payroll_workflow(payroll_id: int, workflow_type: str, **kwargs) -> Dict[str, Any]:
        """Trigger payroll workflow"""
        task = payroll_workflow_task.delay(payroll_id, workflow_type, **kwargs)
        return {
            "task_id": task.id,
            "status": "triggered",
            "workflow_type": workflow_type,
            "payroll_id": payroll_id
        }
    
    @staticmethod
    def trigger_grievance_workflow(grievance_id: int, workflow_type: str, **kwargs) -> Dict[str, Any]:
        """Trigger grievance workflow"""
        task = grievance_workflow_task.delay(grievance_id, workflow_type, **kwargs)
        return {
            "task_id": task.id,
            "status": "triggered",
            "workflow_type": workflow_type,
            "grievance_id": grievance_id
        }
    
    @staticmethod
    def trigger_ai_workflow(employee_id: int, workflow_type: str, query: str, **kwargs) -> Dict[str, Any]:
        """Trigger AI workflow"""
        task = ai_workflow_task.delay(employee_id, workflow_type, query, **kwargs)
        return {
            "task_id": task.id,
            "status": "triggered",
            "workflow_type": workflow_type,
            "employee_id": employee_id
        }
    
    @staticmethod
    def get_task_status(task_id: str) -> Dict[str, Any]:
        """Get task status"""
        from celery.result import AsyncResult
        task_result = AsyncResult(task_id)
        
        return {
            "task_id": task_id,
            "status": task_result.status,
            "result": task_result.result if task_result.ready() else None,
            "ready": task_result.ready()
        }


# Global workflow service instance
workflow_service = WorkflowService()


