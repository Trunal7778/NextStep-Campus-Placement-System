from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    users = User.query.all()
    print('=== All Users in Database ===')
    if not users:
        print('NO USERS FOUND!')
    else:
        for user in users:
            print(f'Email: {user.email}, Role: {user.role}, Active: {user.is_active}')
    print(f'Total: {len(users)}')
