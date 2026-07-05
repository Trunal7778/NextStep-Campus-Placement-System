"""
Database Migration: Add Skill Quiz Tables
Adds tables for skill quiz questions and attempts
"""
from app import create_app
from app.models import db

def migrate():
    app = create_app()
    with app.app_context():
        print("Adding new columns to student_skill table...")
        
        # Add new columns to student_skill if they don't exist
        from sqlalchemy import text
        
        try:
            # Check if columns exist
            with db.engine.connect() as conn:
                # Add quiz_verified column
                try:
                    conn.execute(text("ALTER TABLE student_skill ADD COLUMN quiz_verified BOOLEAN DEFAULT 0"))
                    conn.commit()
                    print("✓ Added quiz_verified column")
                except Exception as e:
                    if "duplicate column name" not in str(e).lower():
                        print(f"  quiz_verified: {e}")
                
                # Add quiz_score column
                try:
                    conn.execute(text("ALTER TABLE student_skill ADD COLUMN quiz_score INTEGER"))
                    conn.commit()
                    print("✓ Added quiz_score column")
                except Exception as e:
                    if "duplicate column name" not in str(e).lower():
                        print(f"  quiz_score: {e}")
        except Exception as e:
            print(f"Error adding columns: {e}")
        
        print("\nCreating new tables...")
        db.create_all()
        print("✓ Database tables created/updated successfully!")
        
        print("\n✅ Migration completed!")

if __name__ == '__main__':
    migrate()
