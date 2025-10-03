"""
Test utilities
"""
import pytest
from app.utils.encryption import EncryptionService
from app.utils.auth import verify_password, get_password_hash, create_access_token, verify_token
from app.utils.audit import AuditLogger
from datetime import datetime, timedelta


class TestEncryptionService:
    """Test encryption service"""
    
    def test_encrypt_decrypt(self):
        """Test encryption and decryption"""
        service = EncryptionService()
        
        original_text = "This is sensitive data"
        encrypted = service.encrypt(original_text)
        decrypted = service.decrypt(encrypted)
        
        assert encrypted != original_text
        assert decrypted == original_text
    
    def test_encrypt_empty_string(self):
        """Test encrypting empty string"""
        service = EncryptionService()
        
        encrypted = service.encrypt("")
        decrypted = service.decrypt(encrypted)
        
        assert decrypted == ""
    
    def test_encrypt_none(self):
        """Test encrypting None"""
        service = EncryptionService()
        
        encrypted = service.encrypt(None)
        decrypted = service.decrypt(encrypted)
        
        assert decrypted is None
    
    def test_decrypt_invalid_data(self):
        """Test decrypting invalid data"""
        service = EncryptionService()
        
        # Should return the original data if decryption fails
        result = service.decrypt("invalid_encrypted_data")
        assert result == "invalid_encrypted_data"


class TestAuthUtils:
    """Test authentication utilities"""
    
    def test_password_hashing(self):
        """Test password hashing and verification"""
        password = "test_password_123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert verify_password(password, hashed) is True
        assert verify_password("wrong_password", hashed) is False
    
    def test_create_access_token(self):
        """Test creating access token"""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0
    
    def test_verify_token(self):
        """Test verifying token"""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_access_token(data)
        
        payload = verify_token(token)
        assert payload["sub"] == "test@example.com"
        assert payload["user_id"] == 1
    
    def test_verify_invalid_token(self):
        """Test verifying invalid token"""
        with pytest.raises(Exception):
            verify_token("invalid_token")
    
    def test_verify_expired_token(self):
        """Test verifying expired token"""
        data = {"sub": "test@example.com", "user_id": 1}
        token = create_access_token(data, expires_delta=timedelta(seconds=-1))
        
        with pytest.raises(Exception):
            verify_token(token)


class TestAuditLogger:
    """Test audit logger"""
    
    def test_log_action(self, db_session):
        """Test logging audit action"""
        logger = AuditLogger(db_session)
        
        logger.log_action(
            actor_id=1,
            actor_type="employee",
            action_type="test_action",
            affected_table="test_table",
            affected_record_id=1,
            old_values={"field": "old_value"},
            new_values={"field": "new_value"}
        )
        
        # Verify the log was created
        from app.models.models import AuditLog
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == "test_action"
        ).first()
        
        assert audit_log is not None
        assert audit_log.actor_id == 1
        assert audit_log.actor_type == "employee"
        assert audit_log.affected_table == "test_table"
        assert audit_log.affected_record_id == 1
    
    def test_log_employee_action(self, db_session):
        """Test logging employee action"""
        logger = AuditLogger(db_session)
        
        logger.log_employee_action(
            actor_id=1,
            action_type="update_profile",
            affected_record_id=1,
            old_values={"name": "Old Name"},
            new_values={"name": "New Name"}
        )
        
        # Verify the log was created
        from app.models.models import AuditLog
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == "update_profile"
        ).first()
        
        assert audit_log is not None
        assert audit_log.actor_id == 1
        assert audit_log.affected_table == "employees"
    
    def test_log_leave_action(self, db_session):
        """Test logging leave action"""
        logger = AuditLogger(db_session)
        
        logger.log_leave_action(
            actor_id=1,
            action_type="submit_leave",
            affected_record_id=1,
            new_values={"status": "pending"}
        )
        
        # Verify the log was created
        from app.models.models import AuditLog
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == "submit_leave"
        ).first()
        
        assert audit_log is not None
        assert audit_log.actor_id == 1
        assert audit_log.affected_table == "leaves"
    
    def test_log_payroll_action(self, db_session):
        """Test logging payroll action"""
        logger = AuditLogger(db_session)
        
        logger.log_payroll_action(
            actor_id=1,
            action_type="create_payroll",
            affected_record_id=1,
            new_values={"salary": 5000}
        )
        
        # Verify the log was created
        from app.models.models import AuditLog
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == "create_payroll"
        ).first()
        
        assert audit_log is not None
        assert audit_log.actor_id == 1
        assert audit_log.affected_table == "payroll"
    
    def test_log_grievance_action(self, db_session):
        """Test logging grievance action"""
        logger = AuditLogger(db_session)
        
        logger.log_grievance_action(
            actor_id=1,
            action_type="submit_grievance",
            affected_record_id=1,
            new_values={"status": "open"}
        )
        
        # Verify the log was created
        from app.models.models import AuditLog
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == "submit_grievance"
        ).first()
        
        assert audit_log is not None
        assert audit_log.actor_id == 1
        assert audit_log.affected_table == "grievances"
    
    def test_log_ai_interaction(self, db_session):
        """Test logging AI interaction"""
        logger = AuditLogger(db_session)
        
        logger.log_ai_interaction(
            actor_id=1,
            action_type="ai_query",
            affected_record_id=1,
            new_values={"query": "test query"}
        )
        
        # Verify the log was created
        from app.models.models import AuditLog
        audit_log = db_session.query(AuditLog).filter(
            AuditLog.action_type == "ai_query"
        ).first()
        
        assert audit_log is not None
        assert audit_log.actor_id == 1
        assert audit_log.actor_type == "ai"
        assert audit_log.affected_table == "ai_interaction_logs"


