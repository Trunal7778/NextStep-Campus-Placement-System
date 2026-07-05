"""
Pytest Configuration and Fixtures
"""
import os
import pytest
import tempfile
from app import create_app
from app.models import db, User, StudentProfile, CompanyProfile, Job, Application


@pytest.fixture(scope='session')
def app():
    """Create application for testing"""
    # Use temporary database
    db_fd, db_path = tempfile.mkstemp()
    
    os.environ['FLASK_ENV'] = 'testing'
    os.environ['DATABASE_URL'] = f'sqlite:///{db_path}'
    os.environ['SECRET_KEY'] = 'test-secret-key'
    os.environ['WTF_CSRF_ENABLED'] = 'False'
    
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()
    
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture(scope='function')
def client(app):
    """Test client"""
    return app.test_client()


@pytest.fixture(scope='function')
def db_session(app):
    """Database session for testing"""
    with app.app_context():
        yield db.session
        db.session.rollback()


@pytest.fixture
def admin_user(db_session):
    """Create admin user"""
    from werkzeug.security import generate_password_hash
    
    admin = User(
        email='admin@test.com',
        password_hash=generate_password_hash('admin123'),
        role='admin',
        is_active=True
    )
    db_session.add(admin)
    db_session.commit()
    return admin


@pytest.fixture
def student_user(db_session, admin_user):
    """Create student user with profile"""
    from werkzeug.security import generate_password_hash
    
    user = User(
        email='student@test.com',
        password_hash=generate_password_hash('student123'),
        role='student',
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    
    student = StudentProfile(
        user_id=user.id,
        branch='Computer Science',
        year=3,
        cgpa=8.5,
        graduation_year=2024
    )
    db_session.add(student)
    db_session.commit()
    return user


@pytest.fixture
def company_user(db_session, admin_user):
    """Create company user with profile"""
    from werkzeug.security import generate_password_hash
    
    user = User(
        email='company@test.com',
        password_hash=generate_password_hash('company123'),
        role='company',
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    
    company = CompanyProfile(
        user_id=user.id,
        phone='9999999999',
        contact_person_email='hr@test.com',
        company_type='Product',
        industry='IT',
        street_address='123 Test Street',
        city='Test City',
        postal_code='123456',
        country='India',
        hq_country='India',
        hq_state='Test State',
        default_job_location='Remote',
        work_model='Remote',
        terms_accepted=True,
        company_name='Test Company',
        website='https://test.com',
        description='Test company description'
    )
    db_session.add(company)
    db_session.commit()
    return user


@pytest.fixture
def sample_job(db_session, company_user):
    """Create sample job posting"""
    company = CompanyProfile.query.filter_by(user_id=company_user.id).first()
    
    job = Job(
        company_id=company.id,
        title='Software Engineer',
        description='Test job description',
        required_skills='Python, Flask',
        eligible_branches='Computer Science, IT',
        min_cgpa=7.0,
        package_ctc='50000-70000',
        is_active=True
    )
    db_session.add(job)
    db_session.commit()
    return job


@pytest.fixture
def authenticated_client(client, student_user):
    """Client with authenticated student"""
    with client.session_transaction() as sess:
        sess['_user_id'] = str(student_user.id)
    return client
