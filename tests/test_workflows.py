"""
Test workflow service
"""
import pytest
from unittest.mock import patch, MagicMock
from app.services.workflow import WorkflowService
from app.workflows.tasks import (
    leave_workflow_task,
    payroll_workflow_task,
    grievance_workflow_task,
    ai_workflow_task
)


class TestWorkflowService:
    """Test workflow service"""
    
    @patch('app.services.workflow.leave_workflow_task.delay')
    def test_trigger_leave_workflow(self, mock_delay):
        """Test triggering leave workflow"""
        mock_task = MagicMock()
        mock_task.id = "test-task-id"
        mock_delay.return_value = mock_task
        
        result = WorkflowService.trigger_leave_workflow(
            leave_id=1,
            workflow_type="validate_eligibility"
        )
        
        assert result["task_id"] == "test-task-id"
        assert result["status"] == "triggered"
        assert result["workflow_type"] == "validate_eligibility"
        assert result["leave_id"] == 1
        
        mock_delay.assert_called_once_with(1, "validate_eligibility")
    
    @patch('app.services.workflow.payroll_workflow_task.delay')
    def test_trigger_payroll_workflow(self, mock_delay):
        """Test triggering payroll workflow"""
        mock_task = MagicMock()
        mock_task.id = "test-payroll-task-id"
        mock_delay.return_value = mock_task
        
        result = WorkflowService.trigger_payroll_workflow(
            payroll_id=1,
            workflow_type="calculate_salary"
        )
        
        assert result["task_id"] == "test-payroll-task-id"
        assert result["status"] == "triggered"
        assert result["workflow_type"] == "calculate_salary"
        assert result["payroll_id"] == 1
        
        mock_delay.assert_called_once_with(1, "calculate_salary")
    
    @patch('app.services.workflow.grievance_workflow_task.delay')
    def test_trigger_grievance_workflow(self, mock_delay):
        """Test triggering grievance workflow"""
        mock_task = MagicMock()
        mock_task.id = "test-grievance-task-id"
        mock_delay.return_value = mock_task
        
        result = WorkflowService.trigger_grievance_workflow(
            grievance_id=1,
            workflow_type="auto_assign"
        )
        
        assert result["task_id"] == "test-grievance-task-id"
        assert result["status"] == "triggered"
        assert result["workflow_type"] == "auto_assign"
        assert result["grievance_id"] == 1
        
        mock_delay.assert_called_once_with(1, "auto_assign")
    
    @patch('app.services.workflow.ai_workflow_task.delay')
    def test_trigger_ai_workflow(self, mock_delay):
        """Test triggering AI workflow"""
        mock_task = MagicMock()
        mock_task.id = "test-ai-task-id"
        mock_delay.return_value = mock_task
        
        result = WorkflowService.trigger_ai_workflow(
            employee_id=1,
            workflow_type="trigger_leave_request",
            query="I want to take leave"
        )
        
        assert result["task_id"] == "test-ai-task-id"
        assert result["status"] == "triggered"
        assert result["workflow_type"] == "trigger_leave_request"
        assert result["employee_id"] == 1
        
        mock_delay.assert_called_once_with(1, "trigger_leave_request", "I want to take leave")
    
    @patch('app.services.workflow.AsyncResult')
    def test_get_task_status(self, mock_async_result):
        """Test getting task status"""
        mock_result = MagicMock()
        mock_result.status = "SUCCESS"
        mock_result.result = {"status": "completed"}
        mock_result.ready.return_value = True
        mock_async_result.return_value = mock_result
        
        result = WorkflowService.get_task_status("test-task-id")
        
        assert result["task_id"] == "test-task-id"
        assert result["status"] == "SUCCESS"
        assert result["result"] == {"status": "completed"}
        assert result["ready"] is True
        
        mock_async_result.assert_called_once_with("test-task-id")
    
    @patch('app.services.workflow.AsyncResult')
    def test_get_task_status_pending(self, mock_async_result):
        """Test getting task status for pending task"""
        mock_result = MagicMock()
        mock_result.status = "PENDING"
        mock_result.result = None
        mock_result.ready.return_value = False
        mock_async_result.return_value = mock_result
        
        result = WorkflowService.get_task_status("test-task-id")
        
        assert result["task_id"] == "test-task-id"
        assert result["status"] == "PENDING"
        assert result["result"] is None
        assert result["ready"] is False


