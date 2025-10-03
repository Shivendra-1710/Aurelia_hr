"""
Test AI interaction endpoints
"""
import pytest
from fastapi import status


class TestAIEndpoints:
    """Test AI interaction endpoints"""
    
    def test_chat_with_ai(self, client, auth_headers):
        """Test chatting with AI"""
        query_data = {
            "query": "What is my leave balance?",
            "session_id": "test-session-123"
        }
        
        response = client.post("/ai/chat", json=query_data, headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "response" in data
        assert "session_id" in data
        assert "timestamp" in data
        assert data["session_id"] == "test-session-123"
    
    def test_chat_with_ai_no_session_id(self, client, auth_headers):
        """Test chatting with AI without session ID"""
        query_data = {
            "query": "How do I submit a leave request?"
        }
        
        response = client.post("/ai/chat", json=query_data, headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "response" in data
        assert "session_id" in data
        assert data["session_id"] is not None
    
    def test_get_ai_history(self, client, auth_headers):
        """Test getting AI interaction history"""
        # First, create some interactions
        query_data = {
            "query": "What is my leave balance?",
            "session_id": "test-session-history"
        }
        
        client.post("/ai/chat", json=query_data, headers=auth_headers)
        
        # Get history
        response = client.get("/ai/history?session_id=test-session-history", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_my_ai_sessions(self, client, auth_headers):
        """Test getting AI sessions for current user"""
        # Create some interactions
        query_data = {
            "query": "What is my leave balance?",
            "session_id": "test-session-sessions"
        }
        
        client.post("/ai/chat", json=query_data, headers=auth_headers)
        
        # Get sessions
        response = client.get("/ai/my-sessions", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_all_ai_interactions_unauthorized(self, client, auth_headers):
        """Test getting all AI interactions without proper permissions"""
        response = client.get("/ai/all-interactions", headers=auth_headers)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_get_all_ai_interactions_hr(self, client, hr_auth_headers):
        """Test getting all AI interactions with HR permissions"""
        response = client.get("/ai/all-interactions", headers=hr_auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_employee_ai_interactions_hr(self, client, hr_auth_headers, test_employee):
        """Test getting AI interactions for specific employee with HR permissions"""
        response = client.get(f"/ai/employee/{test_employee.id}/interactions", headers=hr_auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_ai_analytics_hr(self, client, hr_auth_headers):
        """Test getting AI analytics with HR permissions"""
        response = client.get("/ai/analytics", headers=hr_auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "total_interactions" in data
        assert "workflow_stats" in data
        assert "top_users" in data
        assert "recent_interactions" in data
    
    def test_chat_with_ai_unauthorized(self, client):
        """Test chatting with AI without authentication"""
        query_data = {
            "query": "What is my leave balance?"
        }
        
        response = client.post("/ai/chat", json=query_data)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_chat_with_ai_empty_query(self, client, auth_headers):
        """Test chatting with AI with empty query"""
        query_data = {
            "query": ""
        }
        
        response = client.post("/ai/chat", json=query_data, headers=auth_headers)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_chat_with_ai_long_query(self, client, auth_headers):
        """Test chatting with AI with very long query"""
        query_data = {
            "query": "A" * 2000  # Very long query
        }
        
        response = client.post("/ai/chat", json=query_data, headers=auth_headers)
        
        # Should still work as we sanitize input
        assert response.status_code == status.HTTP_200_OK


