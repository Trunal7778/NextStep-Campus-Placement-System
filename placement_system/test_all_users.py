from app import create_app, db
from app.models import User
from werkzeug.security import check_password_hash

app = create_app()

# Test all three users
test_accounts = [
    ('admin123@university.edu', 'Admin@123', 'admin'),
    ('trunal1115@gmail.com', 'Student@123', 'student'),
    ('ved12@gmail.com', 'Company@123', 'company'),
]

with app.app_context():
    print('=== Testing All Test Accounts ===\n')
    
    for email, password, expected_role in test_accounts:
        print(f'Testing: {email}')
        user = User.query.filter_by(email=email).first()
        
        if not user:
            print(f'  ❌ User NOT found in database')
        else:
            pwd_check = user.check_password(password)
            print(f'  ✓ User found')
            print(f'  ✓ Role: {user.role} (Expected: {expected_role})')
            print(f'  ✓ Active: {user.is_active}')
            print(f'  ✓ Password matches: {pwd_check}')
            
            if not pwd_check:
                print(f'  ❌ PASSWORD MISMATCH!')
        
        print()
