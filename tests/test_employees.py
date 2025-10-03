"""
Test employee endpoints
"""
import pytest
from fastapi import status


class TestEmployeeEndpoints:
    """Test employee endpoints"""
    
    def test_get_own_profile(self, client, auth_headers):
        """Test getting own profile"""
        response = client.get("/employees/profile", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "id" in data
        assert "name" in data
        assert "email" in data
        assert "leave_balance" in data
    
    def test_update_own_profile(self, client, auth_headers):
        """Test updating own profile"""
        update_data = {
            "name": "Updated Name",
            "phone": "+9876543210"
        }
        
        response = client.put(
            "/employees/profile",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["phone"] == "+9876543210"
    
    def test_get_leave_balance(self, client, auth_headers):
        """Test getting leave balance"""
        response = client.get("/employees/leave-balance", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "employee_id" in data
        assert "leave_balance" in data
        assert data["leave_balance"] == 21.0
    
    def test_get_payroll_summary(self, client, auth_headers, test_payroll):
        """Test getting payroll summary"""
        response = client.get("/employees/payroll-summary", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "employee_id" in data
        assert "employee_name" in data
        assert "month" in data
        assert "year" in data
        assert "net_pay" in data
    
    def test_get_all_employees_unauthorized(self, client, auth_headers):
        """Test getting all employees without proper permissions"""
        response = client.get("/employees/", headers=auth_headers)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_get_all_employees_hr(self, client, hr_auth_headers):
        """Test getting all employees with HR permissions"""
        response = client.get("/employees/", headers=hr_auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_employee_by_id_hr(self, client, hr_auth_headers, test_employee):
        """Test getting employee by ID with HR permissions"""
        response = client.get(f"/employees/{test_employee.id}", headers=hr_auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_employee.id
        assert data["name"] == test_employee.name
    
    def test_update_employee_hr(self, client, hr_auth_headers, test_employee):
        """Test updating employee with HR permissions"""
        update_data = {
            "name": "Updated Employee Name",
            "leave_balance": 25.0
        }
        
        response = client.put(
            f"/employees/{test_employee.id}",
            json=update_data,
            headers=hr_auth_headers
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Updated Employee Name"
        assert data["leave_balance"] == 25.0
    
    def test_deactivate_employee_hr(self, client, hr_auth_headers, test_employee):
        """Test deactivating employee with HR permissions"""
        response = client.delete(f"/employees/{test_employee.id}", headers=hr_auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["message"] == "Employee deactivated successfully"
    
    def test_deactivate_self_forbidden(self, client, hr_auth_headers, test_hr):
        """Test that HR cannot deactivate themselves"""
        response = client.delete(f"/employees/{test_hr.id}", headers=hr_auth_headers)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Cannot deactivate yourself" in response.json()["detail"]


