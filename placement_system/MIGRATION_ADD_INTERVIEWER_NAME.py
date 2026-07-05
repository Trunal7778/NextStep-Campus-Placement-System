"""
Quick migration script to add interviewer_name to application_status_history
"""
from app import create_app, db
from sqlalchemy import text

app = create_app()

with app.app_context():
    with db.engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE application_status_history ADD COLUMN interviewer_name VARCHAR(255)"))
            print("✅ Added interviewer_name column to application_status_history")

            conn.commit()
            print("\n🎉 Database migration completed successfully!")

        except Exception as e:
            print(f"❌ Error during migration: {str(e)}")
            print("Note: If the column already exists, this is expected. You can proceed to run the app.")
