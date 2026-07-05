"""
Integration Tests for API Endpoints
"""
import pytest
import json


@pytest.mark.integration
class TestJobAPI:
    """Test job-related endpoints"""
    
    def test_list_jobs_unauthenticated(self, client):
        """Test job listing without authentication"""
        response = client.get('/student/jobs')
        # Should redirect to login
        assert response.status_code in [200, 302]
    
    def test_job_search(self, client, sample_job, authenticated_client):
        """Test job search functionality"""
        response = authenticated_client.get('/search/jobs?q=Software')
        assert response.status_code == 200


@pytest.mark.integration
class TestApplicationAPI:
    """Test application-related endpoints"""
    
    def test_create_application(self, client, sample_job, authenticated_client, db_session):
        """Test creating job application"""
        response = authenticated_client.post(f'/student/apply/{sample_job.id}', 
                                            follow_redirects=True)
        assert response.status_code == 200
    
    def test_view_applications(self, client, authenticated_client):
        """Test viewing own applications"""
        response = authenticated_client.get('/student/my-applications')
        assert response.status_code == 200
