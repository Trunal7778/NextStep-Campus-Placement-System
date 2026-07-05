"""
Models Package Initialization
Exports all database models for easy importing
"""
from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance
db = SQLAlchemy()

# Import models after db initialization to avoid circular imports
from app.models.user import User
from app.models.student import StudentProfile
from app.models.company import CompanyProfile
from app.models.job import Job
from app.models.application import Application
from app.models.placement import Placement

# Import advanced skill management models
from app.models.skill import Skill, StudentSkill, SkillEndorsement

# Import skill quiz models
from app.models.skill_quiz import SkillQuizQuestion, SkillQuizAttempt

# Import contact message model
from app.models.contact_message import ContactMessage

# Import application lifecycle tracking
from app.models.application_history import ApplicationStatusHistory

# Import notification and audit log models
from app.models.notification import Notification
from app.models.audit_log import AuditLog

# Import login attempt tracking
from app.models.login_attempt import LoginAttempt

# Import normalized models (3NF compliant) - excluding Skill since it's imported above
from app.models.normalized_models import (
    Branch,
    CompanyHR,
    student_skills,
    job_required_skills,
    job_eligible_branches
)

__all__ = [
    'db',
    'User',
    'StudentProfile',
    'CompanyProfile',
    'Job',
    'Application',
    'Placement',
    # Normalized models
    'Skill',
    'Branch',
    'CompanyHR',
    'ApplicationStatusHistory',
    # Notification and Audit
    'Notification',
    'AuditLog',
    'LoginAttempt',
    # Skill Quiz
    'SkillQuizQuestion',
    'SkillQuizAttempt',
    # Association tables
    'student_skills',
    'job_required_skills',
    'job_eligible_branches'
]
