"""
Test authentication endpoints
"""
import pytest
from fastapi import status


class TestAuthEndpoints:
    """Test authentication endpoints"""
    
    def test_login_success(self, client, test_employee):
        """Test successful login"""
        response = client.post(
            "/auth/login",
            json={
                "email": test_employee.email,
                "password": "password123"
            }
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        response = client.post(
            "/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "wrongpassword"
            }
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_current_user(self, client, auth_headers):
        """Test getting current user info"""
        response = client.get("/auth/me", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "id" in data
        assert "name" in data
        assert "email" in data
    
    def test_get_current_user_unauthorized(self, client):
        """Test getting current user without authentication"""
        response = client.get("/auth/me")
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_logout(self, client, auth_headers):
        """Test logout"""
        response = client.post("/auth/logout", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["message"] == "Successfully logged out"
    
    def test_change_password(self, client, auth_headers):
        """Test password change"""
        response = client.post(
            "/auth/change-password",
            json={
                "current_password": "oldpassword",
                "new_password": "newpassword123"
            },
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["message"] == "Password changed successfully"
    
    def test_refresh_token(self, client, test_employee):
        """Test token refresh"""
        # First login to get refresh token
        login_response = client.post(
            "/auth/login",
            json={
                "email": test_employee.email,
                "password": "password123"
            }
        )
        
        refresh_token = login_response.json()["refresh_token"]
        
        # Use refresh token
        response = client.post(
            "/auth/refresh",
            headers={"Authorization": f"Bearer {refresh_token}"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data


