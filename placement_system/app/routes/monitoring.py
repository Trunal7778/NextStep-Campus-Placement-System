"""
Health Check and Monitoring Routes
Provides endpoints for system health, readiness, and metrics
"""
import psutil
import time
from datetime import datetime
from flask import Blueprint, jsonify, current_app
from sqlalchemy import text
from app.models import db, User, StudentProfile, CompanyProfile, Job, Application

monitoring_bp = Blueprint('monitoring', __name__)


@monitoring_bp.route('/health', methods=['GET'])
def health_check():
    """
    Basic health check endpoint
    Returns 200 if application is running
    """
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'service': current_app.config.get('APP_NAME', 'Placement System'),
        'version': current_app.config.get('APP_VERSION', '2.0.0')
    }), 200


@monitoring_bp.route('/health/ready', methods=['GET'])
def readiness_check():
    """
    Readiness check - verifies all dependencies are available
    - Database connectivity
    - Cache availability (if configured)
    """
    checks = {
        'database': False,
        'cache': False
    }
    
    # Check database
    try:
        db.session.execute(text('SELECT 1'))
        checks['database'] = True
    except Exception as e:
        current_app.logger.error(f"Database health check failed: {str(e)}")
    
    # Check Redis cache (if configured)
    try:
        from flask_caching import Cache
        cache = Cache(current_app)
        cache.set('health_check', 'ok', timeout=5)
        checks['cache'] = cache.get('health_check') == 'ok'
    except Exception:
        checks['cache'] = None  # Cache not configured
    
    # Overall status
    all_healthy = checks['database'] and (checks['cache'] or checks['cache'] is None)
    
    return jsonify({
        'status': 'ready' if all_healthy else 'not_ready',
        'checks': checks,
        'timestamp': datetime.utcnow().isoformat()
    }), 200 if all_healthy else 503


@monitoring_bp.route('/health/live', methods=['GET'])
def liveness_check():
    """
    Liveness check - indicates if application should be restarted
    Simple check to see if Flask is responding
    """
    return jsonify({
        'status': 'alive',
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@monitoring_bp.route('/metrics', methods=['GET'])
def metrics():
    """
    Application metrics endpoint (Prometheus-compatible format)
    """
    try:
        # Database statistics
        total_users = User.query.count()
        active_users = User.query.filter_by(is_active=True).count()
        total_students = StudentProfile.query.count()
        total_companies = CompanyProfile.query.count()
        total_jobs = Job.query.count()
        active_jobs = Job.query.filter_by(is_active=True).count()
        total_applications = Application.query.count()
        
        # System metrics
        cpu_percent = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        metrics_data = {
            'database': {
                'total_users': total_users,
                'active_users': active_users,
                'total_students': total_students,
                'total_companies': total_companies,
                'total_jobs': total_jobs,
                'active_jobs': active_jobs,
                'total_applications': total_applications
            },
            'system': {
                'cpu_percent': cpu_percent,
                'memory_used_mb': memory.used / (1024 * 1024),
                'memory_total_mb': memory.total / (1024 * 1024),
                'memory_percent': memory.percent,
                'disk_used_gb': disk.used / (1024 * 1024 * 1024),
                'disk_total_gb': disk.total / (1024 * 1024 * 1024),
                'disk_percent': disk.percent
            },
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify(metrics_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Metrics collection failed: {str(e)}")
        return jsonify({'error': 'Failed to collect metrics'}), 500


@monitoring_bp.route('/stats', methods=['GET'])
def statistics():
    """
    Application statistics dashboard data
    """
    try:
        stats = {
            'users': {
                'total': User.query.count(),
                'active': User.query.filter_by(is_active=True).count(),
                'by_role': {
                    'admin': User.query.filter_by(role='admin').count(),
                    'student': User.query.filter_by(role='student').count(),
                    'company': User.query.filter_by(role='company').count()
                }
            },
            'jobs': {
                'total': Job.query.count(),
                'active': Job.query.filter_by(is_active=True).count(),
                'inactive': Job.query.filter_by(is_active=False).count()
            },
            'applications': {
                'total': Application.query.count(),
                'by_status': {
                    'pending': Application.query.filter_by(current_status='pending').count(),
                    'shortlisted': Application.query.filter_by(current_status='shortlisted').count(),
                    'rejected': Application.query.filter_by(current_status='rejected').count(),
                    'selected': Application.query.filter_by(current_status='selected').count()
                }
            },
            'timestamp': datetime.utcnow().isoformat()
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        current_app.logger.error(f"Statistics collection failed: {str(e)}")
        return jsonify({'error': 'Failed to collect statistics'}), 500
