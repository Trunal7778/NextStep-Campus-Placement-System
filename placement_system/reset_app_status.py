#!/usr/bin/env python
"""Reset application status to Shortlisted for testing"""
from app import create_app, db
from app.models import Application

app = create_app()
with app.app_context():
    # Get the first application
    app_obj = Application.query.first()
    if app_obj:
        app_obj.current_status = 'Shortlisted'
        db.session.commit()
        print(f'✅ Application ID {app_obj.id} status changed to Shortlisted')
    else:
        print('❌ No application found')
