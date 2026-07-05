# Celery Configuration and Deployment Guide

## Overview

The Placement System uses **Celery** with **Redis** as a message broker for asynchronous task processing. This enables background execution of time-consuming operations like:

- 📧 **Email Sending** - Async email notifications with HTML templates
- 📊 **Report Generation** - Large data exports and analytics reports
- 🔔 **Notification Processing** - Application status updates, interview scheduling
- 🧹 **Maintenance Tasks** - File cleanup, database backups

---

## Architecture

```
Flask App → Celery Tasks → Redis Broker → Celery Workers → Execute Tasks
```

- **Flask Application** - Queues tasks via `task_name.delay(...)`
- **Redis** - Message broker for task queuing (default: `redis://localhost:6379/0`)
- **Celery Workers** - Background processes that execute queued tasks
- **Celery Beat** - Scheduler for periodic tasks (daily cleanup, backups)

---

## Prerequisites

### 1. Install Redis

**Windows:**
```powershell
# Using Chocolatey
choco install redis-64

# Or download from: https://github.com/microsoftarchive/redis/releases
# Install and start as Windows service
```

**Linux/macOS:**
```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis
sudo systemctl enable redis

# macOS
brew install redis
brew services start redis
```

### 2. Verify Redis Installation

```powershell
# Test Redis connection
redis-cli ping
# Expected output: PONG
```

---

## Configuration

### Environment Variables

Add to your `.env` or `config.py`:

```python
# Celery Configuration
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'

# Email Configuration (required for email tasks)
MAIL_SERVER = 'smtp.gmail.com'
MAIL_PORT = 587
MAIL_USE_TLS = True
MAIL_USERNAME = 'your-email@gmail.com'
MAIL_PASSWORD = 'your-app-password'
MAIL_DEFAULT_SENDER = 'noreply@upsidepath.com'

# Base URL for email links
BASE_URL = 'http://localhost:5000'  # Change in production
```

---

## Available Celery Tasks

### 1. Email Tasks

#### `send_email_async`
```python
from app.celery_app import send_email_async

send_email_async.delay(
    subject="Welcome to UpsidePath",
    recipients=["student@example.com"],
    body="Welcome message",
    html="<h1>Welcome!</h1>"
)
```

#### `send_bulk_email_async`
```python
from app.celery_app import send_bulk_email_async

recipients = [
    ("student1@example.com", "John Doe"),
    ("student2@example.com", "Jane Smith")
]

send_bulk_email_async.delay(
    subject="Placement Update",
    recipients_list=recipients,
    body_template="Dear {name}, ...",
    data_dict={"event": "Job Fair"}
)
```

### 2. Report Generation

#### `generate_placement_report_async`
```python
from app.celery_app import generate_placement_report_async

generate_placement_report_async.delay(
    year=2024,
    department="Computer Science"
)
```

### 3. Application Notifications

#### `send_application_notification`
```python
from app.celery_app import send_application_notification

send_application_notification.delay(
    application_id=123,
    status='selected'
)
```

### 4. Maintenance Tasks (Scheduled)

#### `cleanup_old_files`
- **Schedule**: Daily
- **Action**: Removes uploaded files older than 1 year
- **Automatic**: Runs via Celery Beat

#### `database_backup`
- **Schedule**: Daily
- **Action**: Creates PostgreSQL database backup
- **Automatic**: Runs via Celery Beat

---

## Running Celery

### Option 1: Development (Separate Terminal)

**Terminal 1 - Flask App:**
```powershell
python run.py
```

**Terminal 2 - Celery Worker:**
```powershell
celery -A app.celery_app:celery_app worker --loglevel=info --pool=solo
```

**Terminal 3 - Celery Beat (Optional - for scheduled tasks):**
```powershell
celery -A app.celery_app:celery_app beat --loglevel=info
```

### Option 2: Development (PowerShell with Start-Job)

```powershell
# Start Redis (if not running as service)
Start-Job -ScriptBlock { redis-server }

# Start Celery Worker
Start-Job -ScriptBlock { celery -A app.celery_app:celery_app worker --loglevel=info --pool=solo }

# Start Celery Beat (for scheduled tasks)
Start-Job -ScriptBlock { celery -A app.celery_app:celery_app beat --loglevel=info }

# Start Flask
python run.py

# Check running jobs
Get-Job

# Stop all jobs when done
Get-Job | Stop-Job
Get-Job | Remove-Job
```

### Option 3: Production (Supervisor/Systemd)

**Supervisor Configuration (`/etc/supervisor/conf.d/placement-celery.conf`):**

```ini
[program:placement-celery-worker]
command=/path/to/venv/bin/celery -A app.celery_app:celery_app worker --loglevel=info
directory=/path/to/placement_system
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/celery/worker.log
stderr_logfile=/var/log/celery/worker-error.log

[program:placement-celery-beat]
command=/path/to/venv/bin/celery -A app.celery_app:celery_app beat --loglevel=info
directory=/path/to/placement_system
user=www-data
autostart=true
autorestart=true
stdout_logfile=/var/log/celery/beat.log
stderr_logfile=/var/log/celery/beat-error.log
```

**Systemd Service (`/etc/systemd/system/placement-celery.service`):**

```ini
[Unit]
Description=Placement System Celery Worker
After=network.target redis.service

[Service]
Type=forking
User=www-data
Group=www-data
WorkingDirectory=/path/to/placement_system
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/celery -A app.celery_app:celery_app worker --detach --loglevel=info

[Install]
WantedBy=multi-user.target
```

---

## Health Checks

### Check Celery Worker Status

```powershell
# Inspect active workers
celery -A app.celery_app:celery_app inspect active

# Check registered tasks
celery -A app.celery_app:celery_app inspect registered

# View task statistics
celery -A app.celery_app:celery_app inspect stats
```

### API Health Endpoint

A monitoring endpoint is available at `/health`:

```python
GET /health
```

**Response:**
```json
{
    "status": "healthy",
    "database": "connected",
    "timestamp": "2026-01-04T10:30:00Z"
}
```

---

## Troubleshooting

### Issue: "No module named 'celery'"

**Solution:**
```powershell
pip install celery redis
```

### Issue: Redis connection refused

**Solution:**
```powershell
# Start Redis server
redis-server

# Or on Windows (if installed as service)
net start Redis
```

### Issue: Tasks not executing

**Check:**
1. Redis is running: `redis-cli ping`
2. Celery worker is running: `celery -A app.celery_app:celery_app inspect active`
3. Check logs for errors: Look at terminal output or log files

### Issue: Email tasks failing

**Check:**
1. SMTP configuration in `.env` is correct
2. App password is generated (for Gmail: https://myaccount.google.com/apppasswords)
3. Flask-Mail is installed: `pip install Flask-Mail`

### Issue: "kombu.exceptions.EncodeError"

**Solution:**
- Ensure all task parameters are JSON-serializable (no complex objects)
- Pass IDs instead of model instances

---

## Production Deployment Checklist

- [ ] Redis installed and configured
- [ ] Celery workers running as systemd/supervisor service
- [ ] Celery Beat running for scheduled tasks
- [ ] Redis persistence enabled (`appendonly yes` in redis.conf)
- [ ] Celery worker logs configured and monitored
- [ ] Email credentials configured securely
- [ ] Firewall allows Redis port (6379) from app servers
- [ ] Monitoring/alerting set up for Celery worker failures
- [ ] Task retry policies configured
- [ ] Dead letter queue for failed tasks

---

## Performance Tuning

### Worker Concurrency

```powershell
# Default: Number of CPU cores
celery -A app.celery_app:celery_app worker --concurrency=4

# For I/O bound tasks (emails, API calls)
celery -A app.celery_app:celery_app worker --concurrency=10
```

### Task Time Limits

```python
@celery_app.task(name='send_email', time_limit=300, soft_time_limit=240)
def send_email_async(...):
    # Task will be killed after 5 minutes (300s)
    # Soft limit gives warning at 4 minutes (240s)
    pass
```

### Task Retries

```python
@celery_app.task(name='send_email', autoretry_for=(Exception,), retry_kwargs={'max_retries': 3, 'countdown': 5})
def send_email_async(...):
    # Will retry up to 3 times with 5-second delay between retries
    pass
```

---

## Monitoring Dashboard (Optional)

### Flower - Celery Monitoring Tool

**Install:**
```powershell
pip install flower
```

**Run:**
```powershell
celery -A app.celery_app:celery_app flower --port=5555
```

**Access:** http://localhost:5555

**Features:**
- Real-time task monitoring
- Worker management
- Task history and statistics
- Task graphs and charts

---

## Current Implementation Status

### ✅ Implemented
- Celery configuration in `app/celery_app.py`
- 6 background tasks defined
- Redis broker configuration
- Periodic tasks schedule (Celery Beat)
- Email integration with HTML templates
- Notification service integration

### ⚠️ Deployment Required
- Redis server must be running in production
- Celery workers must be started as services
- Environment variables must be configured
- Monitoring should be set up

### 📝 Recommended Next Steps
1. **Install Redis** on production server
2. **Configure systemd/supervisor** for Celery workers
3. **Set up monitoring** (Flower or custom dashboard)
4. **Test all email tasks** with real SMTP server
5. **Configure log rotation** for Celery logs
6. **Set up alerts** for failed tasks

---

## Contact

For issues with Celery configuration:
- Check logs: `logs/celery_worker.log`
- GitHub Issues: [Project Repository]
- Email: support@upsidepath.com

---

**Last Updated:** January 4, 2026  
**Celery Version:** 5.x  
**Redis Version:** 6.x+  
**Python Version:** 3.8+
