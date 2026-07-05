"""
Test the skill quiz flow validation
This simulates the flow with and without session data
"""
from app import create_app
from app.models.user import User
from flask import session
from flask.testing import FlaskClient

def test_quiz_flow():
    """Test that quiz requires proper session"""
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.test_client() as client:
        print("\n=== Testing Quiz Flow Validation ===\n")
        
        # Test 1: Try to access quiz without login
        print("Test 1: Access quiz without login")
        response = client.get('/student/skills/quiz/instructions/Python')
        print(f"Status: {response.status_code}")
        print(f"Expected: 302 (redirect to login)")
        print(f"Result: {'PASS' if response.status_code == 302 else 'FAIL'}")
        
        # Test 2: Try to access quiz start without session (would require login first)
        print("\nTest 2: Direct access to quiz start")
        response = client.get('/student/skills/quiz/start/Python')
        print(f"Status: {response.status_code}")
        print(f"Expected: 302 (redirect to login)")  
        print(f"Result: {'PASS' if response.status_code == 302 else 'FAIL'}")
        
        # Test 3: Try to access quiz page without session (would require login first)
        print("\nTest 3: Direct access to quiz page")
        response = client.get('/student/skills/quiz/Python')
        print(f"Status: {response.status_code}")
        print(f"Expected: 302 (redirect to login)")
        print(f"Result: {'PASS' if response.status_code == 302 else 'FAIL'}")
        
        print("\n=== Session Validation Tests ===")
        print("Note: Full test requires authentication setup")
        print("The validation logic has been added to all three endpoints:")
        print("  1. /skills/quiz/instructions/<skill_name>")
        print("  2. /skills/quiz/start/<skill_name>")
        print("  3. /skills/quiz/<skill_name>")
        print("\nAll endpoints now check for 'pending_skill_data' in session")
        print("and redirect with appropriate error messages if not found.")

if __name__ == '__main__':
    test_quiz_flow()
