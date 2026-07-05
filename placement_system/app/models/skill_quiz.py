"""
Skill Quiz Models
MCQ-based skill verification system
"""
from datetime import datetime
from app.models import db
import json


class SkillQuizQuestion(db.Model):
    """
    MCQ questions for skill verification
    
    Attributes:
        id: Primary key
        skill_id: Foreign key to Skill
        question_text: The question
        option_a: First option
        option_b: Second option
        option_c: Third option
        option_d: Fourth option
        correct_answer: Correct option (A/B/C/D)
        difficulty_level: Easy/Medium/Hard
        is_active: Whether question is active
    """
    __tablename__ = 'quizzes_info'
    
    id = db.Column(db.Integer, primary_key=True)
    skill_id = db.Column(
        db.Integer,
        db.ForeignKey('skill.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(500), nullable=False)
    option_b = db.Column(db.String(500), nullable=False)
    option_c = db.Column(db.String(500), nullable=False)
    option_d = db.Column(db.String(500), nullable=False)
    correct_answer = db.Column(db.String(1), nullable=False)  # A, B, C, or D
    difficulty_level = db.Column(db.String(20), default='Medium')  # Easy, Medium, Hard
    is_active = db.Column(db.Boolean, default=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship
    skill = db.relationship('Skill', backref='quiz_questions')
    
    def __repr__(self):
        return f'<SkillQuizQuestion {self.id} for skill_id={self.skill_id}>'
    
    def to_dict(self, include_answer=False):
        """Convert to dictionary"""
        data = {
            'id': self.id,
            'question': self.question_text,
            'options': {
                'A': self.option_a,
                'B': self.option_b,
                'C': self.option_c,
                'D': self.option_d
            },
            'difficulty': self.difficulty_level
        }
        if include_answer:
            data['correct_answer'] = self.correct_answer
        return data


class SkillQuizAttempt(db.Model):
    """
    Student's quiz attempt for skill verification
    
    Attributes:
        id: Primary key
        student_id: Foreign key to StudentProfile
        skill_id: Foreign key to Skill
        student_skill_id: Foreign key to StudentSkill (if skill was added)
        score: Number of correct answers out of 10
        passed: Whether student passed (>= 7/10)
        answers: JSON of student's answers
        attempted_at: When quiz was taken
    """
    __tablename__ = 'quizzes_info_attempt'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(
        db.Integer,
        db.ForeignKey('student_info.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    skill_id = db.Column(
        db.Integer,
        db.ForeignKey('skill.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    student_skill_id = db.Column(
        db.Integer,
        db.ForeignKey('student_skill.id', ondelete='SET NULL'),
        nullable=True
    )
    score = db.Column(db.Integer, nullable=False)  # Out of 10
    passed = db.Column(db.Boolean, nullable=False, index=True)
    answers = db.Column(db.Text)  # JSON string of {question_id: selected_answer}
    attempted_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    student = db.relationship('StudentProfile', backref='quiz_attempts')
    skill = db.relationship('Skill', backref='quiz_attempts')
    student_skill = db.relationship('StudentSkill', backref='quiz_attempt', foreign_keys=[student_skill_id])
    
    def __repr__(self):
        return f'<SkillQuizAttempt student_id={self.student_id} skill_id={self.skill_id} score={self.score}/10>'
    
    def get_answers_dict(self):
        """Parse answers JSON to dictionary"""
        if self.answers:
            try:
                return json.loads(self.answers)
            except:
                return {}
        return {}
    
    def set_answers_dict(self, answers_dict):
        """Set answers from dictionary"""
        self.answers = json.dumps(answers_dict)
