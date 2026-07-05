"""
Change Admin Credentials
Simple script to update admin email and password
"""
from app import create_app, db
from app.models import User

def change_admin_credentials():
    """Change admin email and password"""
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*60)
        print("CHANGE ADMIN CREDENTIALS")
        print("="*60 + "\n")
        
        # Get current admin
        admin = User.query.filter_by(role='admin').first()
        
        if not admin:
            print("❌ No admin user found!")
            print("Run reset_database.py first to create admin account.\n")
            return
        
        print(f"Current admin email: {admin.email}\n")
        
        # Get new credentials from user
        print("Enter new credentials (press Enter to keep current):\n")
        
        new_email = input("New admin email: ").strip()
        new_password = input("New admin password: ").strip()
        
        if not new_email and not new_password:
            print("\n⚠️  No changes made.\n")
            return
        
        # Update email if provided
        if new_email:
            # Check if email is already taken by another user
            existing = User.query.filter_by(email=new_email).first()
            if existing and existing.id != admin.id:
                print(f"\n❌ Email '{new_email}' is already in use by another user!\n")
                return
            
            admin.email = new_email.lower().strip()
            print(f"✓ Email updated to: {admin.email}")
        
        # Update password if provided
        if new_password:
            admin.set_password(new_password)
            print(f"✓ Password updated")
        
        # Save changes
        db.session.commit()
        
        print("\n" + "="*60)
        print("✅ ADMIN CREDENTIALS UPDATED SUCCESSFULLY!")
        print("="*60)
        print("\n🔐 New Admin Credentials:")
        print(f"   📧 Email:    {admin.email}")
        if new_password:
            print(f"   🔑 Password: {new_password}")
        print("\n" + "="*60 + "\n")
        print("⚠️  IMPORTANT: Save these credentials securely!\n")

if __name__ == '__main__':
    change_admin_credentials()
