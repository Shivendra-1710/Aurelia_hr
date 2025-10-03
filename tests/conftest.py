"""
Test configuration and utilities
"""
import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from config.database import get_db, Base
from config.settings import settings
from app.main import app
from app.models.models import Employee, Department, Role, Leave, Payroll, Grievance
from app.utils.auth import create_access_token
import os

# Test database URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

# Create test engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Create test session
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def db_session():
    """Create a test database session."""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    """Create a test client."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_employee(db_session):
    """Create a test employee."""
    # Create test department
    department = Department(name="Test Department", description="Test Department Description")
    db_session.add(department)
    db_session.commit()
    db_session.refresh(department)
    
    # Create test role
    role = Role(name="employee", permissions='["view_own_profile", "update_own_profile"]')
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    
    # Create test employee
    employee = Employee(
        name="Test Employee",
        email="test@example.com",
        phone="+1234567890",
        department_id=department.id,
        role_id=role.id,
        leave_balance=21.0
    )
    db_session.add(employee)
    db_session.commit()
    db_session.refresh(employee)
    
    return employee


@pytest.fixture
def test_manager(db_session):
    """Create a test manager."""
    # Create test department
    department = Department(name="Management", description="Management Department")
    db_session.add(department)
    db_session.commit()
    db_session.refresh(department)
    
    # Create manager role
    role = Role(name="manager", permissions='["approve_leaves", "view_team_leaves"]')
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    
    # Create test manager
    manager = Employee(
        name="Test Manager",
        email="manager@example.com",
        phone="+1234567891",
        department_id=department.id,
        role_id=role.id,
        leave_balance=25.0
    )
    db_session.add(manager)
    db_session.commit()
    db_session.refresh(manager)
    
    return manager


@pytest.fixture
def test_hr(db_session):
    """Create a test HR employee."""
    # Create HR department
    department = Department(name="Human Resources", description="HR Department")
    db_session.add(department)
    db_session.commit()
    db_session.refresh(department)
    
    # Create HR role
    role = Role(name="hr", permissions='["manage_employees", "manage_grievances"]')
    db_session.add(role)
    db_session.commit()
    db_session.refresh(role)
    
    # Create test HR
    hr = Employee(
        name="Test HR",
        email="hr@example.com",
        phone="+1234567892",
        department_id=department.id,
        role_id=role.id,
        leave_balance=30.0
    )
    db_session.add(hr)
    db_session.commit()
    db_session.refresh(hr)
    
    return hr


@pytest.fixture
def auth_headers(test_employee):
    """Create authentication headers for test employee."""
    token = create_access_token(data={"sub": test_employee.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def manager_auth_headers(test_manager):
    """Create authentication headers for test manager."""
    token = create_access_token(data={"sub": test_manager.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def hr_auth_headers(test_hr):
    """Create authentication headers for test HR."""
    token = create_access_token(data={"sub": test_hr.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_leave(db_session, test_employee):
    """Create a test leave request."""
    from datetime import datetime, timedelta
    
    leave = Leave(
        employee_id=test_employee.id,
        start_date=datetime.utcnow() + timedelta(days=1),
        end_date=datetime.utcnow() + timedelta(days=3),
        leave_type="annual",
        reason="Test leave request",
        status="pending"
    )
    db_session.add(leave)
    db_session.commit()
    db_session.refresh(leave)
    
    return leave


@pytest.fixture
def test_payroll(db_session, test_employee):
    """Create a test payroll record."""
    payroll = Payroll(
        employee_id=test_employee.id,
        month="2024-01",
        year=2024,
        salary=5000.0,
        bonuses=500.0,
        deductions=1000.0,
        net_pay=4500.0
    )
    db_session.add(payroll)
    db_session.commit()
    db_session.refresh(payroll)
    
    return payroll


@pytest.fixture
def test_grievance(db_session, test_employee):
    """Create a test grievance."""
    grievance = Grievance(
        employee_id=test_employee.id,
        category="workplace_issues",
        title="Test Grievance",
        description="This is a test grievance",
        status="open"
    )
    db_session.add(grievance)
    db_session.commit()
    db_session.refresh(grievance)
    
    return grievance


