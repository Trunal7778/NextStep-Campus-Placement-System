"""
Test script to verify skill quiz flow
Run this to check if quiz flow is working properly
"""
from app import create_app
from app.models.skill import Skill
from app.models.skill_quiz import SkillQuizQuestion
from app.models import db

def test_python_quiz_setup():
    app = create_app()
    with app.app_context():
        # Check Python skill
        python_skill = Skill.query.filter_by(name='Python').first()
        print(f"\n=== Python Skill Check ===")
        print(f"Python Skill exists: {python_skill is not None}")
        
        if python_skill:
            print(f"Skill ID: {python_skill.id}")
            print(f"Skill Name: {python_skill.name}")
            print(f"Skill Category: {python_skill.category}")
            
            # Check questions
            questions = SkillQuizQuestion.query.filter_by(
                skill_id=python_skill.id,
                is_active=True
            ).all()
            
            print(f"\n=== Quiz Questions Check ===")
            print(f"Total active questions: {len(questions)}")
            print(f"Minimum required: 10")
            print(f"Quiz can start: {len(questions) >= 10}")
            
            if questions:
                print(f"\n=== Sample Questions (first 3) ===")
                for i, q in enumerate(questions[:3], 1):
                    print(f"\nQuestion {i}:")
                    print(f"  Text: {q.question_text}")
                    print(f"  Difficulty: {q.difficulty_level}")
                    print(f"  Options: A) {q.option_a[:30]}...")
                    print(f"  Correct: {q.correct_answer}")
        else:
            print("ERROR: Python skill not found in database!")
            print("\nTo fix this, run:")
            print("  python add_skill_quiz_questions.py")

if __name__ == '__main__':
    test_python_quiz_setup()
