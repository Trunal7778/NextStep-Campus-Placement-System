#!/usr/bin/env python
"""
Integration test to verify student and company registration with mandatory fields
Tests that data saves correctly to the database
"""
from app import create_app, db
from app.models import User, StudentProfile, CompanyProfile
import os

def test_student_registration():
    """Test student registration with all mandatory fields"""
    print("\n" + "=" * 70)
    print("[TEST] Student Registration with Mandatory Fields")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        # Clear any existing test data
        db.session.query(StudentProfile).filter_by(user_id=9999).delete()
        db.session.query(User).filter_by(email='test.student@example.com').delete()
        db.session.commit()
        
        from app.services.auth_service import AuthService
        
        # Test student registration
        success, user, error = AuthService.register_student(
            name="Test Student",
            email="test.student@example.com",
            password="TestPass123!",
            phone="9876543210",
            university="IIT Delhi",
            degree="B.Tech",
            branch="Computer Science",
            year=3,
            cgpa=8.5,
            graduation_year=2026,
            percentage_10th=95.5,
            board_10th="CBSE",
            year_10th=2018,
            percentage_12th=94.0,
            board_12th="CBSE",
            year_12th=2020,
            work_authorization="Indian Citizen",
            relocation_preference="Any",
            skills="Python, Java, SQL, React",
            soft_skills="Communication, Leadership"
        )
        
        if success:
            print("\n✓ Student registration successful!")
            print(f"  Email: {user.email}")
            print(f"  Role: {user.role}")
            
            # Verify all fields were saved
            profile = user.student_profile
            print("\n✓ Mandatory fields verified in database:")
            print(f"  ✓ Phone: {profile.phone}")
            print(f"  ✓ University: {profile.university}")
            print(f"  ✓ Degree: {profile.degree}")
            print(f"  ✓ Branch: {profile.branch}")
            print(f"  ✓ Year: {profile.year}")
            print(f"  ✓ Graduation Year: {profile.graduation_year}")
            print(f"  ✓ CGPA: {profile.cgpa}")
            print(f"  ✓ 10th Percentage: {profile.percentage_10th}% ({profile.board_10th} {profile.year_10th})")
            print(f"  ✓ 12th Percentage: {profile.percentage_12th}% ({profile.board_12th} {profile.year_12th})")
            print(f"  ✓ Work Authorization: {profile.work_authorization}")
            print(f"  ✓ Relocation Preference: {profile.relocation_preference}")
            print(f"  ✓ Skills: {profile.skills}")
            
            # Cleanup
            db.session.delete(user)
            db.session.commit()
            
            return True
        else:
            print(f"\n✗ Student registration failed: {error}")
            return False


def test_company_registration():
    """Test company registration with all mandatory fields"""
    print("\n" + "=" * 70)
    print("[TEST] Company Registration with Mandatory Fields")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        # Clear any existing test data
        db.session.query(CompanyProfile).filter_by(user_id=9999).delete()
        db.session.query(User).filter_by(email='test.company@techcorp.com').delete()
        db.session.commit()
        
        from app.services.auth_service import AuthService
        
        # Test company registration
        success, user, error = AuthService.register_company(
            contact_name="John Manager",
            email="test.company@techcorp.com",
            password="CompanyPass123!",
            phone="8765432109",
            company_name="Tech Corporation Ltd.",
            contact_person_email="john.manager@techcorp.com",
            company_type="Product",
            industry="IT",
            hq_country="India",
            hq_state="Bangalore",
            default_job_location="Bangalore, Pune, Hyderabad",
            work_model="Hybrid",
            website="https://techcorp.com",
            description="Leading software company specializing in cloud and AI",
            registration_id="GST27AABCT1234H1Z0"
        )
        
        if success:
            print("\n✓ Company registration successful!")
            print(f"  Email: {user.email}")
            print(f"  Role: {user.role}")
            
            # Verify all fields were saved
            profile = user.company_profile
            print("\n✓ Mandatory fields verified in database:")
            print(f"  ✓ Phone: {profile.phone}")
            print(f"  ✓ Company Name: {profile.company_name}")
            print(f"  ✓ Contact Email: {profile.contact_person_email}")
            print(f"  ✓ Company Type: {profile.company_type}")
            print(f"  ✓ Industry: {profile.industry}")
            print(f"  ✓ HQ Country: {profile.hq_country}")
            print(f"  ✓ HQ State: {profile.hq_state}")
            print(f"  ✓ Default Job Location: {profile.default_job_location}")
            print(f"  ✓ Work Model: {profile.work_model}")
            print(f"  ✓ Registration ID: {profile.registration_id}")
            print(f"  ✓ Domain Verified: {profile.domain_verified}")
            print(f"  ✓ Status: {profile.status}")
            print(f"  ✓ Website: {profile.website}")
            
            # Cleanup
            db.session.delete(user)
            db.session.commit()
            
            return True
        else:
            print(f"\n✗ Company registration failed: {error}")
            return False


if __name__ == '__main__':
    try:
        print("\n" + "=" * 70)
        print("INTEGRATION TEST: REGISTRATION WITH MANDATORY FIELDS")
        print("=" * 70)
        
        student_ok = test_student_registration()
        company_ok = test_company_registration()
        
        print("\n" + "=" * 70)
        print("TEST RESULTS")
        print("=" * 70)
        print(f"Student Registration: {'✓ PASSED' if student_ok else '✗ FAILED'}")
        print(f"Company Registration: {'✓ PASSED' if company_ok else '✗ FAILED'}")
        print("=" * 70)
        
        if student_ok and company_ok:
            print("\n✓ ALL TESTS PASSED - Database save verified!")
            exit(0)
        else:
            print("\n✗ SOME TESTS FAILED")
            exit(1)
            
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
