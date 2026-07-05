from app import create_app, db
from app.models.skill_quiz import SkillQuizAttempt
from app.models.skill import StudentSkill

app = create_app()
app.app_context().push()

# Check if there are any attempts
attempts = SkillQuizAttempt.query.limit(3).all()

print("\n" + "="*80)
print("QUIZ RESULT DISPLAY FLOW")
print("="*80)

if attempts:
    print('\nSAMPLE QUIZ ATTEMPTS FROM DATABASE:')
    print("-"*80)
    for i, attempt in enumerate(attempts, 1):
        student_skill = StudentSkill.query.get(attempt.student_skill_id) if attempt.student_skill_id else None
        status = "PASSED ✅" if attempt.passed else "FAILED ❌"
        
        print(f'\nAttempt {i}:')
        print(f'  Skill: {attempt.skill.name}')
        print(f'  Student ID: {attempt.student_id}')
        print(f'  Score: {attempt.score}/10')
        print(f'  Status: {status}')
        print(f'  Skill Added: {"Yes" if student_skill else "No"}')
        if student_skill:
            verified = "✓ Verified" if student_skill.quiz_verified else "Pending"
            print(f'  Badge: {verified}')
        print(f'  Attempted At: {attempt.attempted_at}')
else:
    print('\nNo quiz attempts found in database yet.')
    print('Results will appear here after first student submits a quiz.')

print("\n" + "="*80)
print("RESULT DISPLAY MECHANISM")
print("="*80)
print("""
1. IMMEDIATE FLASH MESSAGE (After Submit):
   - Shown on manage_skills page
   - Different messages for PASS vs FAIL
   
2. FLASH MESSAGE FOR PASS:
   "✓ Success: Congratulations! You scored X/10 and passed the quiz! 
    Skill 'HTML' has been added to your profile with verification."
   
3. FLASH MESSAGE FOR FAIL:
   "✕ Error: You scored X/10. You need at least 5/10 to pass. 
    Please try again after studying more about HTML."

4. SKILL CARD DISPLAY (in Skills Page):
   - Shows badge "✓ Verified" if passed
   - Shows badge "📜 Certified" if has certificate
   - Shows "Strength" score (for admin/company matching)
   - Shows proficiency level and experience

5. DATABASE STORAGE:
   - Attempt saved in skill_quiz_attempt table
   - Score, passed status, answers all stored
   - Can be reviewed by student or admin anytime
""")
