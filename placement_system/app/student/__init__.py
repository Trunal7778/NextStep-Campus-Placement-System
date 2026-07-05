"""
Student Blueprint Initialization
"""
from flask import Blueprint, abort, redirect, request, url_for
from flask_login import current_user

student_bp = Blueprint('student', __name__, url_prefix='/student')


@student_bp.before_request
def _enforce_student_role():
	"""Deny non-students from student URLs; require authentication."""
	if not current_user.is_authenticated:
		return redirect(url_for('auth.login', next=request.url))
	if current_user.role != 'student':
		abort(403)


from app.student import routes
