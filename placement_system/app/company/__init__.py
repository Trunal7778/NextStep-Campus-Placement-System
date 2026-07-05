"""
Company Blueprint Initialization
"""
from flask import Blueprint, abort, redirect, request, url_for
from flask_login import current_user

company_bp = Blueprint('company', __name__, url_prefix='/company')


@company_bp.before_request
def _enforce_company_role():
	"""Deny non-company users from company URLs; require authentication."""
	if not current_user.is_authenticated:
		return redirect(url_for('auth.login', next=request.url))
	if current_user.role != 'company':
		abort(403)


from app.company import routes
