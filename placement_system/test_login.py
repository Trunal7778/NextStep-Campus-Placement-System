from app import create_app, db
from app.models import User
from app.services.auth_service import AuthService

app = create_app()
with app.app_context():
    # Test student login
    print('=== Testing Student Login ===')
    success, user, error = AuthService.authenticate_user('trunal1115@gmail.com', 'Student@123')
    print(f'Email: trunal1115@gmail.com')
    print(f'Password: Student@123')
    print(f'Success: {success}')
    print(f'Error: {error}')
    if user:
        print(f'User found: {user.email}, Role: {user.role}')
    
    # Check the user's password hash
    print('\n=== Checking User Password Hash ===')
    user = User.query.filter_by(email='trunal1115@gmail.com').first()
    if user:
        print(f'User: {user.email}')
        print(f'Password hash: {user.password_hash[:30]}...')
        print(f'Check with correct password: {user.check_password("Student@123")}')
        print(f'Check with wrong password: {user.check_password("wrongpassword")}')
