"""
Test Admin Login
Quick script to test if admin can authenticate
"""
from app import create_app
from app.services.auth_service import AuthService

app = create_app()

with app.app_context():
    print("\n" + "="*60)
    print("Testing Admin Login")
    print("="*60)
    
    email = "admin@university.edu"
    password = "admin123"
    
    print(f"\nAttempting login with:")
    print(f"  Email: {email}")
    print(f"  Password: {password}")
    print()
    
    success, user, error = AuthService.authenticate_user(email, password)
    
    print(f"Result:")
    print(f"  Success: {success}")
    print(f"  User: {user}")
    print(f"  Error: {error}")
    
    if success and user:
        print(f"\n✅ LOGIN SUCCESSFUL!")
        print(f"  Name: {user.name}")
        print(f"  Email: {user.email}")
        print(f"  Role: {user.role}")
        print(f"  Approved: {user.approved}")
        print(f"  Active: {user.is_active}")
    else:
        print(f"\n❌ LOGIN FAILED!")
        print(f"  Reason: {error}")
    
    print("\n" + "="*60 + "\n")
