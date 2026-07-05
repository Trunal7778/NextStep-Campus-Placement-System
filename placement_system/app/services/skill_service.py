"""
Skill Management Service
Business logic for skill operations and calculations

WHY THIS SERVICE:
- Centralized skill management logic
- Consistent skill strength calculations
- Reusable across different routes
- Easy to test and maintain
- Separation of concerns
"""
import os
from sqlalchemy import func
from datetime import datetime, date
from werkzeug.utils import secure_filename
from app.models import db
from app.models.skill import Skill, StudentSkill, SkillEndorsement
from app.models.student import StudentProfile


class SkillService:
    """Service for managing student skills"""
    
    @staticmethod
    def get_or_create_skill(skill_name, category='Technical'):
        """
        Get existing skill or create new one
        
        Args:
            skill_name: Name of the skill
            category: Skill category
            
        Returns:
            Skill object
        """
        skill_name = skill_name.strip()
        skill = Skill.query.filter(func.lower(Skill.name) == skill_name.lower()).first()
        
        if not skill:
            skill = Skill(name=skill_name, category=category)
            db.session.add(skill)
            db.session.flush()
        
        return skill
    
    @staticmethod
    def add_student_skill(student_id, skill_name, proficiency_level='Beginner',
                         years_of_experience=0.0, certificate_file=None,
                         certificate_issuer=None, certificate_issue_date=None,
                         last_used=None, notes=None, category='Technical'):
        """
        Add skill to student profile
        
        Args:
            student_id: Student profile ID
            skill_name: Name of skill to add
            proficiency_level: Beginner/Intermediate/Advanced/Expert
            years_of_experience: Years using this skill
            certificate_file: Uploaded certificate file
            certificate_issuer: Who issued the certificate
            certificate_issue_date: When certificate was issued
            last_used: Date when skill was last used
            notes: Additional notes
            category: Skill category (Technical/Soft Skill)
            
        Returns:
            StudentSkill object or None if error
        """
        try:
            # Get or create skill
            skill = SkillService.get_or_create_skill(skill_name, category=category)
            
            # Check if student already has this skill
            existing = StudentSkill.query.filter_by(
                student_id=student_id,
                skill_id=skill.id
            ).first()
            
            if existing:
                return None  # Already exists
            
            # Create student skill
            student_skill = StudentSkill(
                student_id=student_id,
                skill_id=skill.id,
                proficiency_level=proficiency_level,
                years_of_experience=years_of_experience,
                certificate_issuer=certificate_issuer,
                certificate_issue_date=certificate_issue_date,
                last_used=last_used,
                notes=notes
            )
            
            # Handle certificate file if provided
            if certificate_file and certificate_file.filename:
                filename = SkillService.save_certificate(
                    student_id,
                    skill.id,
                    certificate_file
                )
                student_skill.certificate_filename = filename
            
            # Calculate skill strength
            student_skill.calculate_skill_strength()
            
            db.session.add(student_skill)
            db.session.commit()
            
            # Sync text fields from advanced skills
            student_profile = StudentProfile.query.get(student_id)
            if student_profile:
                student_profile.sync_skills_from_advanced()
            
            return student_skill
            
        except Exception as e:
            db.session.rollback()
            try:
                from flask import current_app
                current_app.logger.exception('Error adding skill for student_id=%s', student_id)
            except Exception:
                print(f"Error adding skill: {e}")
            return None
    
    @staticmethod
    def update_student_skill(student_skill_id, proficiency_level=None,
                            years_of_experience=None, certificate_file=None,
                            certificate_issuer=None, certificate_issue_date=None,
                            last_used=None, notes=None):
        """
        Update existing student skill
        
        Args:
            student_skill_id: StudentSkill ID
            proficiency_level: New proficiency level
            years_of_experience: Updated years
            certificate_file: New certificate file
            certificate_issuer: Certificate issuer
            certificate_issue_date: Issue date
            last_used: Last used date
            notes: Additional notes
            
        Returns:
            Updated StudentSkill object or None
        """
        try:
            student_skill = StudentSkill.query.get(student_skill_id)
            if not student_skill:
                return None
            
            # Update fields if provided
            if proficiency_level:
                student_skill.proficiency_level = proficiency_level
            
            if years_of_experience is not None:
                student_skill.years_of_experience = years_of_experience
            
            if certificate_issuer:
                student_skill.certificate_issuer = certificate_issuer
            
            if certificate_issue_date:
                student_skill.certificate_issue_date = certificate_issue_date
            
            if last_used:
                student_skill.last_used = last_used
            
            if notes is not None:
                student_skill.notes = notes
            
            # Handle certificate file
            if certificate_file and certificate_file.filename:
                filename = SkillService.save_certificate(
                    student_skill.student_id,
                    student_skill.skill_id,
                    certificate_file
                )
                student_skill.certificate_filename = filename
            
            # Recalculate skill strength
            student_skill.calculate_skill_strength()
            student_skill.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            # Sync text fields from advanced skills
            student_profile = StudentProfile.query.get(student_skill.student_id)
            if student_profile:
                student_profile.sync_skills_from_advanced()
            
            return student_skill
            
        except Exception as e:
            db.session.rollback()
            print(f"Error updating skill: {e}")
            return None
    
    @staticmethod
    def delete_student_skill(student_skill_id):
        """
        Delete student skill
        
        Args:
            student_skill_id: StudentSkill ID
            
        Returns:
            Boolean success status
        """
        try:
            student_skill = StudentSkill.query.get(student_skill_id)
            if not student_skill:
                return False
            
            # Delete certificate file if exists
            if student_skill.certificate_filename:
                SkillService.delete_certificate(student_skill.certificate_filename)
            
            student_id = student_skill.student_id
            db.session.delete(student_skill)
            db.session.commit()
            
            # Sync text fields from advanced skills
            student_profile = StudentProfile.query.get(student_id)
            if student_profile:
                student_profile.sync_skills_from_advanced()
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"Error deleting skill: {e}")
            return False
    
    @staticmethod
    def save_certificate(student_id, skill_id, file):
        """
        Save certificate file
        
        Args:
            student_id: Student ID
            skill_id: Skill ID
            file: File object
            
        Returns:
            Saved filename
        """
        from flask import current_app
        
        # Generate secure filename
        original_filename = secure_filename(file.filename)
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        filename = f"cert_{student_id}_{skill_id}_{timestamp}_{original_filename}"
        
        # Save to certificates folder
        upload_folder = current_app.config.get('UPLOAD_FOLDER', 'instance/resumes')
        cert_folder = os.path.join(
            os.path.dirname(upload_folder),
            'certificates'
        )
        os.makedirs(cert_folder, exist_ok=True)
        
        filepath = os.path.join(cert_folder, filename)
        file.save(filepath)
        
        return filename
    
    @staticmethod
    def delete_certificate(filename):
        """Delete certificate file"""
        from flask import current_app
        try:
            upload_folder = current_app.config.get('UPLOAD_FOLDER', 'instance/resumes')
            cert_folder = os.path.join(
                os.path.dirname(upload_folder),
                'certificates'
            )
            filepath = os.path.join(cert_folder, filename)
            if os.path.exists(filepath):
                os.remove(filepath)
        except Exception as e:
            print(f"Error deleting certificate: {e}")
    
    @staticmethod
    def get_student_skills(student_id):
        """
        Get all skills for a student
        
        Args:
            student_id: Student profile ID
            
        Returns:
            List of StudentSkill objects
        """
        return StudentSkill.query.filter_by(
            student_id=student_id
        ).join(Skill).order_by(
            StudentSkill.skill_strength_score.desc()
        ).all()
    
    @staticmethod
    def get_skills_by_category(student_id):
        """
        Get student skills grouped by category
        
        Args:
            student_id: Student profile ID
            
        Returns:
            Dictionary with categories as keys
        """
        skills = SkillService.get_student_skills(student_id)
        categorized = {}
        
        for student_skill in skills:
            category = student_skill.skill.category
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(student_skill)
        
        return categorized
    
    @staticmethod
    def recalculate_all_scores(student_id):
        """
        Recalculate skill strength scores for all skills
        
        Args:
            student_id: Student profile ID
        """
        skills = StudentSkill.query.filter_by(student_id=student_id).all()
        for skill in skills:
            skill.calculate_skill_strength()
        db.session.commit()
    
    @staticmethod
    def get_all_skills():
        """Get all available skills"""
        return Skill.query.filter_by(is_active=True).order_by(Skill.name).all()
    
    @staticmethod
    def search_skills(query):
        """
        Search skills by name
        
        Args:
            query: Search query
            
        Returns:
            List of matching skills
        """
        return Skill.query.filter(
            Skill.name.ilike(f'%{query}%'),
            Skill.is_active == True
        ).limit(10).all()
    
    @staticmethod
    def add_endorsement(student_skill_id, endorser_name, endorser_role,
                       endorser_email=None, endorsement_text=None):
        """
        Add endorsement to a student skill
        
        Args:
            student_skill_id: StudentSkill ID
            endorser_name: Name of endorser
            endorser_role: Role (Student/Faculty/Company)
            endorser_email: Email for verification
            endorsement_text: Recommendation text
            
        Returns:
            SkillEndorsement object or None
        """
        try:
            endorsement = SkillEndorsement(
                student_skill_id=student_skill_id,
                endorser_name=endorser_name,
                endorser_role=endorser_role,
                endorser_email=endorser_email,
                endorsement_text=endorsement_text
            )
            db.session.add(endorsement)
            db.session.commit()
            return endorsement
        except Exception as e:
            db.session.rollback()
            print(f"Error adding endorsement: {e}")
            return None
