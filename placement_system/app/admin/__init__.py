"""
Admin Blueprint Initialization
"""
from flask import Blueprint, abort, redirect, request, url_for
from flask_login import current_user

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.before_request
def _enforce_admin_role():
	"""Deny non-admins and unauthenticated users from admin URLs."""
	if not current_user.is_authenticated:
		return redirect(url_for('auth.login', next=request.url))
	if current_user.role != 'admin':
		abort(403)


from app.admin import routes
