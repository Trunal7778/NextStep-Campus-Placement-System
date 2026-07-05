"""
Integration tests for student skills API and shared skill catalog behavior.
"""
import pytest
from werkzeug.security import generate_password_hash
from sqlalchemy import func

from app.models import db
from app.models.user import User
from app.models.student import StudentProfile
from app.models.skill import Skill, StudentSkill
from app.services.skill_service import SkillService


def _create_student(db_session, email, name):
    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash('student123'),
        role='student',
        is_active=True,
        approved=True
    )
    db_session.add(user)
    db_session.commit()

    profile = StudentProfile(user_id=user.id)
    db_session.add(profile)
    db_session.commit()

    return user, profile


def _login_client(client, user):
    with client.session_transaction() as sess:
        sess['_user_id'] = str(user.id)


@pytest.mark.integration
class TestStudentSkillsApi:
    def test_skills_api_only_current_user(self, client, db_session):
        user1, profile1 = _create_student(db_session, 'student1@test.com', 'Student One')
        user2, profile2 = _create_student(db_session, 'student2@test.com', 'Student Two')

        skill1 = SkillService.add_student_skill(profile1.id, 'Python', proficiency_level='Beginner')
        skill2 = SkillService.add_student_skill(profile2.id, 'Python', proficiency_level='Intermediate')
        assert skill1 is not None
        assert skill2 is not None

        _login_client(client, user1)

        response = client.get('/student/api/skills')
        assert response.status_code == 200
        payload = response.get_json()
        assert payload['success'] is True
        assert len(payload['skills']) == 1
        assert payload['skills'][0]['id'] == skill1.id
        assert payload['skills'][0]['name'] == 'Python'

        response = client.patch(
            f'/student/api/skills/{skill2.id}',
            json={'proficiency_level': 'Advanced'}
        )
        assert response.status_code == 403

        response = client.delete(f'/student/api/skills/{skill2.id}')
        assert response.status_code == 403

        response = client.patch(
            f'/student/api/skills/{skill1.id}',
            json={'proficiency_level': 'Advanced'}
        )
        assert response.status_code == 200
        payload = response.get_json()
        assert payload['skill']['proficiency_level'] == 'Advanced'


@pytest.mark.integration
class TestSharedSkillCatalog:
    def test_two_students_can_add_same_skill_name(self, db_session):
        user1, profile1 = _create_student(db_session, 'student3@test.com', 'Student Three')
        user2, profile2 = _create_student(db_session, 'student4@test.com', 'Student Four')

        skill1 = SkillService.add_student_skill(profile1.id, 'Java', proficiency_level='Beginner')
        skill2 = SkillService.add_student_skill(profile2.id, 'Java', proficiency_level='Intermediate')

        assert skill1 is not None
        assert skill2 is not None

        skill_count = Skill.query.filter(func.lower(Skill.name) == 'java').count()
        assert skill_count == 1

        student_skill_count = StudentSkill.query.filter_by(skill_id=skill1.skill_id).count()
        assert student_skill_count == 2
