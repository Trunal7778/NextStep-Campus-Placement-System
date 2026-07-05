"""
Production Database Migration Script
Adds new fields for production-grade security features
"""
import sqlite3
import os

# Find the database file
db_path = os.path.join('instance', 'placement.db')
if not os.path.exists(db_path):
    print(f"❌ Database not found at {db_path}")
    print("   Please run the app first to create the database")
    exit(1)

print("Starting production security database migration...")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Create login_attempt table
    print("Creating login_attempt table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS login_attempt (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email VARCHAR(255) NOT NULL,
            ip_address VARCHAR(50),
            attempted_at DATETIME NOT NULL,
            success BOOLEAN NOT NULL
        )
    ''')
    
    # Create indexes for login_attempt
    cursor.execute('CREATE INDEX IF NOT EXISTS ix_login_attempt_email ON login_attempt (email)')
    cursor.execute('CREATE INDEX IF NOT EXISTS ix_login_attempt_attempted_at ON login_attempt (attempted_at)')
    print("  ✓ Login attempt table created")
    
    # Add new fields to user table if they don't exist
    print("Adding security fields to user table...")
    
    # Check if columns exist
    cursor.execute("PRAGMA table_info(user)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if 'password_changed_at' not in columns:
        cursor.execute('ALTER TABLE user ADD COLUMN password_changed_at DATETIME')
        print("  ✓ Added password_changed_at column")
    else:
        print("  ✓ password_changed_at column already exists")
    
    if 'must_change_password' not in columns:
        cursor.execute('ALTER TABLE user ADD COLUMN must_change_password BOOLEAN DEFAULT 0')
        print("  ✓ Added must_change_password column")
    else:
        print("  ✓ must_change_password column already exists")
    
    if 'last_activity_at' not in columns:
        cursor.execute("ALTER TABLE user ADD COLUMN last_activity_at DATETIME DEFAULT CURRENT_TIMESTAMP")
        print("  ✓ Added last_activity_at column")
    else:
        print("  ✓ last_activity_at column already exists")
    
    conn.commit()
        print("✅ Migration completed successfully!")
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Migration failed: {str(e)}")
        raise

print("\n🔒 Production security features are now enabled!")
print("Features added:")
print("  • Session idle timeout (30 min)")
print("  • Account lockout after 5 failed attempts")
print("  • Password complexity requirements")
print("  • Forced password change on first login")
print("  • Redis-based rate limiting")
