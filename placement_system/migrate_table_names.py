"""
Database Migration Script - Rename Tables
==========================================

This script renames database tables to the new naming convention:
- student_profile → student_info
- company_profile → companies_info
- job → job_info
- application → application_info
- contact_message → faq_info
- skill_quiz_question → quizzes_info
- skill_quiz_attempt → quizzes_info_attempt

Run this script ONCE after updating the model files.
IMPORTANT: Backup your database before running this script!
"""

from app import create_app, db
from sqlalchemy import text

def rename_tables():
    """Rename all tables to new naming convention"""
    
    app = create_app()
    
    with app.app_context():
        try:
            print("Starting table renaming process...")
            print("=" * 60)
            
            # Get database engine
            engine = db.engine
            
            # Check if we're using SQLite, PostgreSQL, or MySQL
            db_type = engine.dialect.name
            print(f"Database type: {db_type}")
            print()
            
            # Define table renames (old_name, new_name)
            table_renames = [
                ('student_profile', 'student_info'),
                ('company_profile', 'companies_info'),
                ('job', 'job_info'),
                ('application', 'application_info'),
                ('contact_message', 'faq_info'),
                ('skill_quiz_question', 'quizzes_info'),
                ('skill_quiz_attempt', 'quizzes_info_attempt')
            ]
            
            # Rename each table
            for old_name, new_name in table_renames:
                try:
                    print(f"Renaming table: {old_name} → {new_name}")
                    
                    # Check if old table exists
                    check_query = text(f"""
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name='{old_name}'
                    """) if db_type == 'sqlite' else text(f"""
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_name='{old_name}'
                    """)
                    
                    result = engine.execute(check_query).fetchone()
                    
                    if not result:
                        print(f"  ⚠ Table '{old_name}' does not exist, skipping...")
                        continue
                    
                    # Check if new table already exists
                    check_new_query = text(f"""
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name='{new_name}'
                    """) if db_type == 'sqlite' else text(f"""
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_name='{new_name}'
                    """)
                    
                    new_result = engine.execute(check_new_query).fetchone()
                    
                    if new_result:
                        print(f"  ⚠ Table '{new_name}' already exists, skipping...")
                        continue
                    
                    # Rename the table
                    rename_query = text(f"ALTER TABLE {old_name} RENAME TO {new_name}")
                    engine.execute(rename_query)
                    
                    print(f"  ✓ Successfully renamed to '{new_name}'")
                    
                except Exception as e:
                    print(f"  ✗ Error renaming table '{old_name}': {str(e)}")
                    raise
                
                print()
            
            print("=" * 60)
            print("✓ Table renaming completed successfully!")
            print()
            print("NEXT STEPS:")
            print("1. Verify the changes by running: python check_tables.py")
            print("2. Test your application thoroughly")
            print("3. If everything works, commit the changes")
            print()
            
        except Exception as e:
            print(f"\n✗ Migration failed: {str(e)}")
            print("\nPlease restore your database backup and check the error.")
            raise

def check_tables():
    """Check current table names in the database"""
    
    app = create_app()
    
    with app.app_context():
        engine = db.engine
        db_type = engine.dialect.name
        
        print("\nCurrent tables in database:")
        print("=" * 60)
        
        if db_type == 'sqlite':
            query = text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        else:
            query = text("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name")
        
        result = engine.execute(query)
        tables = [row[0] for row in result]
        
        for table in tables:
            print(f"  - {table}")
        
        print("=" * 60)
        print(f"Total tables: {len(tables)}")
        print()

if __name__ == '__main__':
    import sys
    
    print("""
╔════════════════════════════════════════════════════════════════╗
║           DATABASE TABLE RENAMING SCRIPT                       ║
║                                                                ║
║  This will rename tables to the new naming convention         ║
║  MAKE SURE YOU HAVE A BACKUP BEFORE PROCEEDING!               ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        check_tables()
    else:
        response = input("Do you have a database backup? (yes/no): ")
        
        if response.lower() != 'yes':
            print("\n⚠ Please create a database backup first!")
            print("You can backup SQLite with: cp instance/placement_system.db instance/placement_system.db.backup")
            sys.exit(1)
        
        confirm = input("\nProceed with table renaming? (yes/no): ")
        
        if confirm.lower() == 'yes':
            rename_tables()
        else:
            print("\nOperation cancelled.")
            sys.exit(0)
