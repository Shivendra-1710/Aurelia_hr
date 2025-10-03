"""
Database initialization and seeding
"""
from sqlalchemy.orm import Session
from app.models.models import Department, Role, Employee, UserRole
from app.utils.auth import get_password_hash
from config.database import SessionLocal


def create_default_departments(db: Session):
    """Create default departments"""
    departments = [
        {"name": "Human Resources", "description": "HR Department"},
        {"name": "Engineering", "description": "Software Engineering"},
        {"name": "Marketing", "description": "Marketing and Sales"},
        {"name": "Finance", "description": "Finance and Accounting"},
        {"name": "Operations", "description": "Operations Management"},
    ]
    
    for dept_data in departments:
        existing = db.query(Department).filter(Department.name == dept_data["name"]).first()
        if not existing:
            department = Department(**dept_data)
            db.add(department)
    
    db.commit()


def create_default_roles(db: Session):
    """Create default roles with permissions"""
    roles = [
        {
            "name": "employee",
            "permissions": '["view_own_profile", "update_own_profile", "submit_leave", "view_own_leaves", "view_own_payroll", "submit_grievance", "view_own_grievances", "chat_with_ai"]'
        },
        {
            "name": "manager",
            "permissions": '["employee_permissions", "approve_leaves", "view_team_leaves", "view_team_payroll", "view_team_grievances"]'
        },
        {
            "name": "hr",
            "permissions": '["manager_permissions", "manage_employees", "manage_roles", "manage_departments", "view_all_payroll", "manage_grievances", "view_audit_logs"]'
        },
        {
            "name": "admin",
            "permissions": '["hr_permissions", "system_admin", "manage_system_settings", "view_all_audit_logs"]'
        }
    ]
    
    for role_data in roles:
        existing = db.query(Role).filter(Role.name == role_data["name"]).first()
        if not existing:
            role = Role(**role_data)
            db.add(role)
    
    db.commit()


def create_default_admin(db: Session):
    """Create default admin user"""
    admin_email = "admin@aureliahr.com"
    existing_admin = db.query(Employee).filter(Employee.email == admin_email).first()
    
    if not existing_admin:
        # Get HR department and admin role
        hr_dept = db.query(Department).filter(Department.name == "Human Resources").first()
        admin_role = db.query(Role).filter(Role.name == "admin").first()
        
        if hr_dept and admin_role:
            admin = Employee(
                name="System Administrator",
                email=admin_email,
                phone="+1234567890",
                department_id=hr_dept.id,
                role_id=admin_role.id,
                leave_balance=30.0
            )
            db.add(admin)
            db.commit()


def seed_database():
    """Seed the database with default data"""
    db = SessionLocal()
    try:
        create_default_departments(db)
        create_default_roles(db)
        create_default_admin(db)
        print("Database seeded successfully!")
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()


