"""
Quick migration script to add new columns to database
"""
from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        try:
            # Add columns to application table
            conn.execute(text("ALTER TABLE application ADD COLUMN linkedin_profile VARCHAR(255)"))
            print("✅ Added linkedin_profile column")
            
            conn.execute(text("ALTER TABLE application ADD COLUMN portfolio_url VARCHAR(255)"))
            print("✅ Added portfolio_url column")
            
            conn.execute(text("ALTER TABLE application ADD COLUMN cover_letter TEXT"))
            print("✅ Added cover_letter column")
            
            conn.execute(text("ALTER TABLE application ADD COLUMN expected_salary VARCHAR(100)"))
            print("✅ Added expected_salary column")
            
            conn.execute(text("ALTER TABLE application ADD COLUMN availability_date DATE"))
            print("✅ Added availability_date column")
            
            conn.execute(text("ALTER TABLE application ADD COLUMN additional_notes TEXT"))
            print("✅ Added additional_notes column")
            
            # Add column to job table
            conn.execute(text("ALTER TABLE job ADD COLUMN job_type VARCHAR(50) DEFAULT 'Full-time'"))
            print("✅ Added job_type column")
            
            conn.commit()
            print("\n🎉 Database migration completed successfully!")
            
        except Exception as e:
            print(f"❌ Error during migration: {str(e)}")
            print("Note: If columns already exist, this is expected. You can proceed to run the app.")
