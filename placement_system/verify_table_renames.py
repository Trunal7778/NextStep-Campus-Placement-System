"""
Verification Script - Check Table Renames
==========================================

This script verifies that all table names have been updated correctly
and checks the relationships between tables.
"""

from app import create_app, db
from sqlalchemy import inspect, text

def verify_models():
    """Verify all model classes load correctly"""
    print("\n" + "=" * 60)
    print("STEP 1: Verifying Model Classes")
    print("=" * 60)
    
    try:
        from app.models import (
            User, StudentProfile, CompanyProfile, Job, Application,
            ContactMessage, SkillQuizQuestion, SkillQuizAttempt,
            ApplicationStatusHistory, Skill, StudentSkill
        )
        print("✓ All model classes imported successfully")
        return True
    except Exception as e:
        print(f"✗ Error importing models: {e}")
        return False

def verify_table_names():
    """Verify table names in the database"""
    print("\n" + "=" * 60)
    print("STEP 2: Verifying Table Names")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
        try:
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            
            expected_tables = {
                'student_info': False,
                'companies_info': False,
                'job_info': False,
                'application_info': False,
                'faq_info': False,
                'quizzes_info': False,
                'quizzes_info_attempt': False
            }
            
            print("\nChecking for new table names:")
            for table in tables:
                if table in expected_tables:
                    expected_tables[table] = True
                    print(f"  ✓ Found: {table}")
            
            print("\nChecking for old table names (should NOT exist):")
            old_tables = [
                'student_profile', 'company_profile', 'job', 'application',
                'contact_message', 'skill_quiz_question', 'skill_quiz_attempt'
            ]
            
            old_found = []
            for old_table in old_tables:
                if old_table in tables:
                    print(f"  ⚠ WARNING: Old table still exists: {old_table}")
                    old_found.append(old_table)
                else:
                    print(f"  ✓ Old table removed: {old_table}")
            
            print("\n" + "-" * 60)
            if all(expected_tables.values()) and not old_found:
                print("✓ All table names updated correctly!")
                return True
            else:
                if not all(expected_tables.values()):
                    print("⚠ Some new tables not found:")
                    for table, found in expected_tables.items():
                        if not found:
                            print(f"    Missing: {table}")
                if old_found:
                    print("⚠ Old tables still exist - migration may not have run")
                return False
                
        except Exception as e:
            print(f"✗ Error checking tables: {e}")
            return False

def verify_foreign_keys():
    """Verify foreign key relationships"""
    print("\n" + "=" * 60)
    print("STEP 3: Verifying Foreign Key References")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
        try:
            inspector = inspect(db.engine)
            
            # Check foreign keys for key tables
            tables_to_check = {
                'application_info': ['student_info', 'job_info'],
                'job_info': ['companies_info'],
                'student_skill': ['student_info'],
                'quizzes_info_attempt': ['student_info']
            }
            
            all_correct = True
            
            for table, expected_refs in tables_to_check.items():
                if table not in inspector.get_table_names():
                    print(f"  ⚠ Table '{table}' not found, skipping FK check")
                    continue
                
                print(f"\n  Checking foreign keys in '{table}':")
                fks = inspector.get_foreign_keys(table)
                
                for fk in fks:
                    referred_table = fk['referred_table']
                    print(f"    - References: {referred_table}")
                    
                    if referred_table in expected_refs:
                        print(f"      ✓ Correct reference")
                    elif referred_table in ['student_profile', 'company_profile', 'job', 'application']:
                        print(f"      ✗ ERROR: Still references old table name!")
                        all_correct = False
            
            print("\n" + "-" * 60)
            if all_correct:
                print("✓ All foreign key references are correct!")
                return True
            else:
                print("✗ Some foreign keys still reference old table names")
                return False
                
        except Exception as e:
            print(f"✗ Error checking foreign keys: {e}")
            return False

def verify_model_metadata():
    """Verify SQLAlchemy model metadata"""
    print("\n" + "=" * 60)
    print("STEP 4: Verifying Model Metadata")
    print("=" * 60)
    
    app = create_app()
    
    with app.app_context():
        try:
            from app.models import (
                StudentProfile, CompanyProfile, Job, Application,
                ContactMessage, SkillQuizQuestion, SkillQuizAttempt
            )
            
            model_table_map = {
                'StudentProfile': 'student_info',
                'CompanyProfile': 'companies_info',
                'Job': 'job_info',
                'Application': 'application_info',
                'ContactMessage': 'faq_info',
                'SkillQuizQuestion': 'quizzes_info',
                'SkillQuizAttempt': 'quizzes_info_attempt'
            }
            
            models = {
                'StudentProfile': StudentProfile,
                'CompanyProfile': CompanyProfile,
                'Job': Job,
                'Application': Application,
                'ContactMessage': ContactMessage,
                'SkillQuizQuestion': SkillQuizQuestion,
                'SkillQuizAttempt': SkillQuizAttempt
            }
            
            all_correct = True
            
            for model_name, expected_table in model_table_map.items():
                model = models[model_name]
                actual_table = model.__tablename__
                
                if actual_table == expected_table:
                    print(f"  ✓ {model_name}.__tablename__ = '{actual_table}'")
                else:
                    print(f"  ✗ {model_name}.__tablename__ = '{actual_table}' (expected '{expected_table}')")
                    all_correct = False
            
            print("\n" + "-" * 60)
            if all_correct:
                print("✓ All model metadata is correct!")
                return True
            else:
                print("✗ Some models have incorrect table names")
                return False
                
        except Exception as e:
            print(f"✗ Error checking model metadata: {e}")
            return False

def main():
    """Run all verification checks"""
    print("""
╔════════════════════════════════════════════════════════════════╗
║        TABLE RENAME VERIFICATION SCRIPT                        ║
║                                                                ║
║  This script checks if all table renames were successful      ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    results = []
    
    # Run all checks
    results.append(("Model Import", verify_models()))
    results.append(("Model Metadata", verify_model_metadata()))
    results.append(("Table Names", verify_table_names()))
    results.append(("Foreign Keys", verify_foreign_keys()))
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for check_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {check_name}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 SUCCESS! All verifications passed!")
        print("\nYour database table renames are complete and working correctly.")
        print("You can now test your application.")
    else:
        print("\n⚠ WARNING! Some verifications failed.")
        print("\nPlease check the errors above and fix them before proceeding.")
        print("If tables haven't been renamed yet, run: python migrate_table_names.py")
    
    print()

if __name__ == '__main__':
    main()
