"""
Database Reset Script - Fresh Start
Clears all data and recreates admin account
Also cleans up uploaded resume files
"""
from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash
import os
import shutil
from pathlib import Path

app = create_app()

with app.app_context():
    print("\n" + "="*60)
    print("🧹 CLEANING DATABASE - FRESH START")
    print("="*60 + "\n")
    
    # Clean up resume files
    resume_folder = Path('instance/resumes')
    if resume_folder.exists():
        print("📁 Cleaning resume files...")
        try:
            for file in resume_folder.glob('*'):
                if file.is_file():
                    file.unlink()
            print("   ✓ All resume files deleted\n")
        except Exception as e:
            print(f"   ⚠️  Warning: Could not delete some files: {e}\n")
    
    print("🗑️  Dropping all database tables...")
    db.drop_all()
    print("   ✓ All tables dropped\n")
    
    print("🔨 Creating fresh tables...")
    db.create_all()
    print("   ✓ Tables created\n")
    
    # Create admin account with correct credentials
    admin_email = app.config.get('ADMIN_EMAIL', 'admin@university.edu')
    admin_password = 'admin123'  # Default password from app config
    
    print("👤 Creating admin account...")
    admin = User(
        name='Admin',
        email=admin_email,
        role='admin',
        approved=True
    )
    admin.set_password(admin_password)
    
    db.session.add(admin)
    db.session.commit()
    print("   ✓ Admin account created\n")
    
    print("="*60)
    print("✅ DATABASE CLEANED SUCCESSFULLY!")
    print("="*60)
    print("\n🔐 Admin Login Credentials:")
    print(f"   📧 Email:    {admin_email}")
    print(f"   🔑 Password: {admin_password}")
    print("\n" + "="*60)
    print("🎉 Your website is now clean and fresh!")
    print("💡 All users can register from scratch")
    print("📊 No students, companies, jobs, or applications")
    print("📁 All resume files cleared")
    print("="*60 + "\n")
