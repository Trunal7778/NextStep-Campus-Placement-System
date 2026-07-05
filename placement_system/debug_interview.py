#!/usr/bin/env python3
"""Debug script to check interview scheduling issue"""

from app import create_app
from app.models import db, Application, ApplicationStatusChange
from datetime import datetime

app = create_app()
ctx = app.app_context()
ctx.push()

# Get first application
app_obj = Application.query.first()
if app_obj:
    print('Application found:', app_obj.id, app_obj.current_status)
    print('Student:', app_obj.student_profile.user.name)
    print('Job:', app_obj.job.title)
    
    # Check ApplicationStatusChange model
    changes = ApplicationStatusChange.query.filter_by(application_id=app_obj.id).all()
    print(f'Status changes: {len(changes)}')
    for c in changes:
        print(f'  - {c.changed_at}: {c.old_status} -> {c.new_status}')
        if c.interview_date:
            print(f'    Interview: {c.interview_date} at {c.interview_location}')
else:
    print('No applications found')

ctx.pop()
