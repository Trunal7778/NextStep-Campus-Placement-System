"""
Unit Tests for Database Models
"""
import pytest
from app.models import User, StudentProfile, CompanyProfile, Job, Application


@pytest.mark.unit
class TestUserModel:
    """Test User model"""
    
    def test_create_user(self, db_session):
        """Test user creation"""
        from werkzeug.security import generate_password_hash
        
        user = User(
            email='test@example.com',
            password_hash=generate_password_hash('password123'),
            role='student',
            is_active=True
        )
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.email == 'test@example.com'
        assert user.role == 'student'
        assert user.is_active is True
    
    def test_password_verification(self, db_session):
        """Test password hashing and verification"""
        from werkzeug.security import generate_password_hash, check_password_hash
        
        password = 'secure_password123'
        user = User(
            email='test@example.com',
            password_hash=generate_password_hash(password),
            role='student',
            is_active=True
        )
        db_session.add(user)
        db_session.commit()
        
        assert check_password_hash(user.password_hash, password)
        assert not check_password_hash(user.password_hash, 'wrong_password')


@pytest.mark.unit
class TestStudentModel:
    """Test Student model"""
    
    def test_create_student(self, db_session, student_user):
        """Test student profile creation"""
        student = StudentProfile.query.filter_by(user_id=student_user.id).first()
        
        assert student is not None
        assert student.branch == 'Computer Science'
        assert student.cgpa == 8.5
    
    def test_student_user_relationship(self, db_session, student_user):
        """Test student-user relationship"""
        student = StudentProfile.query.filter_by(user_id=student_user.id).first()
        
        assert student.user.email == 'student@test.com'
        assert student.user.role == 'student'


@pytest.mark.unit
class TestJobModel:
    """Test Job model"""
    
    def test_create_job(self, db_session, sample_job):
        """Test job creation"""
        assert sample_job.id is not None
        assert sample_job.title == 'Software Engineer'
        assert sample_job.min_cgpa == 7.0
        assert sample_job.is_active is True
    
    def test_job_company_relationship(self, db_session, sample_job):
        """Test job-company relationship"""
        assert sample_job.company is not None
        assert sample_job.company.company_name == 'Test Company'


@pytest.mark.unit
class TestApplicationModel:
    """Test Application model"""
    
    def test_create_application(self, db_session, sample_job, student_user):
        """Test application creation"""
        student = StudentProfile.query.filter_by(user_id=student_user.id).first()
        
        application = Application(
            job_id=sample_job.id,
            student_id=student.id,
            current_status='pending',
            cover_letter='I am interested in this position'
        )
        db_session.add(application)
        db_session.commit()
        
        assert application.id is not None
        assert application.current_status == 'pending'
        assert application.student_id == student.id
        assert application.job_id == sample_job.id
