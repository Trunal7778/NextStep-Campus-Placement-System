"""
Migration script to add eligible_degrees field to Job table
This separates Degree (program like B.Tech, IMSC(IT)) from Branch (specialization like IT, CS)
"""
from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        try:
            # Add eligible_degrees column to job table
            conn.execute(text("ALTER TABLE job ADD COLUMN eligible_degrees TEXT"))
            print("✅ Added eligible_degrees column to job table")
            
            conn.commit()
            print("\n🎉 Database migration completed successfully!")
            print("\nNote: Companies can now specify both:")
            print("  - Eligible Degrees: B.Tech, IMSC(IT), B.E., B.Sc, M.Sc, MCA, MBA, etc.")
            print("  - Eligible Branches: Information Technology, Computer Science, etc.")
            
        except Exception as e:
            print(f"❌ Error during migration: {str(e)}")
            print("Note: If column already exists, this is expected. You can proceed.")
