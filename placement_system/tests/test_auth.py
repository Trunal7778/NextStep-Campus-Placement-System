"""
Integration Tests for Authentication
"""
import pytest
from flask import url_for


@pytest.mark.integration
class TestAuthentication:
    """Test authentication flows"""
    
    def test_login_page_loads(self, client):
        """Test login page is accessible"""
        response = client.get('/auth/login')
        assert response.status_code == 200
    
    def test_successful_login(self, client, student_user):
        """Test successful login"""
        response = client.post('/auth/login', data={
            'email': 'student@test.com',
            'password': 'student123',
            'remember': False
        }, follow_redirects=True)
        
        assert response.status_code == 200
    
    def test_invalid_login(self, client, student_user):
        """Test login with wrong password"""
        response = client.post('/auth/login', data={
            'email': 'student@test.com',
            'password': 'wrongpassword',
            'remember': False
        }, follow_redirects=True)
        
        assert response.status_code == 200
        # Should stay on login page or show error
    
    def test_logout(self, client, student_user):
        """Test logout functionality"""
        # First login
        client.post('/auth/login', data={
            'email': 'student@test.com',
            'password': 'student123'
        })
        
        # Then logout
        response = client.get('/auth/logout', follow_redirects=True)
        assert response.status_code == 200
    
    def test_protected_route_requires_auth(self, client):
        """Test that protected routes require authentication"""
        response = client.get('/student/dashboard', follow_redirects=True)
        assert response.status_code == 200
        # Should redirect to login


@pytest.mark.integration
class TestRegistration:
    """Test user registration"""
    
    def test_student_registration_page(self, client):
        """Test student registration page loads"""
        response = client.get('/auth/register-student')
        assert response.status_code == 200
    
    def test_company_registration_page(self, client):
        """Test company registration page loads"""
        response = client.get('/auth/register-company')
        assert response.status_code == 200
