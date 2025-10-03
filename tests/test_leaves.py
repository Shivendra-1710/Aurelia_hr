"""
Test leave endpoints
"""
import pytest
from fastapi import status
from datetime import datetime, timedelta


class TestLeaveEndpoints:
    """Test leave endpoints"""
    
    def test_submit_leave(self, client, auth_headers):
        """Test submitting a leave request"""
        leave_data = {
            "start_date": (datetime.utcnow() + timedelta(days=1)).isoformat(),
            "end_date": (datetime.utcnow() + timedelta(days=3)).isoformat(),
            "leave_type": "annual",
            "reason": "Test leave request"
        }
        
        response = client.post("/leaves/", json=leave_data, headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "id" in data
        assert data["leave_type"] == "annual"
        assert data["status"] == "pending"
    
    def test_submit_leave_insufficient_balance(self, client, auth_headers, db_session, test_employee):
        """Test submitting leave with insufficient balance"""
        # Set employee leave balance to 0
        test_employee.leave_balance = 0
        db_session.commit()
        
        leave_data = {
            "start_date": (datetime.utcnow() + timedelta(days=1)).isoformat(),
            "end_date": (datetime.utcnow() + timedelta(days=3)).isoformat(),
            "leave_type": "annual",
            "reason": "Test leave request"
        }
        
        response = client.post("/leaves/", json=leave_data, headers=auth_headers)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Insufficient leave balance" in response.json()["detail"]
    
    def test_get_my_leaves(self, client, auth_headers, test_leave):
        """Test getting own leave requests"""
        response = client.get("/leaves/my-leaves", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_leave_by_id(self, client, auth_headers, test_leave):
        """Test getting specific leave request"""
        response = client.get(f"/leaves/{test_leave.id}", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_leave.id
        assert data["leave_type"] == test_leave.leave_type
    
    def test_update_leave(self, client, auth_headers, test_leave):
        """Test updating leave request"""
        update_data = {
            "reason": "Updated reason for leave"
        }
        
        response = client.put(
            f"/leaves/{test_leave.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["reason"] == "Updated reason for leave"
    
    def test_cancel_leave(self, client, auth_headers, test_leave):
        """Test cancelling leave request"""
        response = client.delete(f"/leaves/{test_leave.id}", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["message"] == "Leave request cancelled successfully"
    
    def test_get_pending_approvals_manager(self, client, manager_auth_headers, test_leave):
        """Test getting pending approvals as manager"""
        response = client.get("/leaves/pending/approvals", headers=manager_auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
    
    def test_approve_leave_manager(self, client, manager_auth_headers, test_leave):
        """Test approving leave as manager"""
        approval_data = {
            "status": "approved"
        }
        
        response = client.post(
            f"/leaves/{test_leave.id}/approve",
            json=approval_data,
            headers=manager_auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "approved"
    
    def test_reject_leave_manager(self, client, manager_auth_headers, test_leave):
        """Test rejecting leave as manager"""
        rejection_data = {
            "status": "rejected",
            "rejection_reason": "Insufficient coverage"
        }
        
        response = client.post(
            f"/leaves/{test_leave.id}/approve",
            json=rejection_data,
            headers=manager_auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "rejected"
        assert data["rejection_reason"] == "Insufficient coverage"
    
    def test_approve_leave_unauthorized(self, client, auth_headers, test_leave):
        """Test approving leave without proper permissions"""
        approval_data = {
            "status": "approved"
        }
        
        response = client.post(
            f"/leaves/{test_leave.id}/approve",
            json=approval_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_update_leave_not_owner(self, client, manager_auth_headers, test_leave):
        """Test updating leave request that doesn't belong to user"""
        update_data = {
            "reason": "Unauthorized update"
        }
        
        response = client.put(
            f"/leaves/{test_leave.id}",
            json=update_data,
            headers=manager_auth_headers
        )
        
        assert response.status_code == status.HTTP_403_FORBIDDEN


