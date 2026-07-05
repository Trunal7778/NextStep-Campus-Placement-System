# 🚀 Quick Start Guide

## Get Started in 5 Minutes!

### Option 1: Local Development (Fastest)

1. **Clone and setup**
```bash
cd placement_system
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

2. **Configure**
```bash
copy .env.example .env
# Edit .env with your settings
```

3. **Initialize database**
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

4. **Run**
```bash
python run.py
```

5. **Access**
- Application: http://localhost:5000
- Login with: admin@university.edu / admin123

---

### Option 2: Docker (Production-like)

1. **Start everything**
```bash
docker-compose up -d
```

2. **Run migrations**
```bash
docker-compose exec web flask db upgrade
```

3. **Access**
- Application: http://localhost:5000
- Flower (Celery): http://localhost:5555

---

### Option 3: Development with Docker

```bash
docker-compose -f docker-compose.dev.yml up
```

---

## Run Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# View coverage
start htmlcov\index.html  # Windows
```

---

## Common Commands

### Database
```bash
flask db migrate -m "Add new table"
flask db upgrade
flask db downgrade
```

### Code Quality
```bash
black app/ tests/
flake8 app/ tests/
```

### Docker
```bash
# View logs
docker-compose logs -f web

# Restart service
docker-compose restart web

# Stop all
docker-compose down
```

---

## Default Credentials

**Admin**: admin@university.edu / admin123  
**Student**: student@test.com / student123  
**Company**: company@test.com / company123

⚠️ **Change these immediately in production!**

---

## Need Help?

- 📖 Full docs: [README.md](README.md)
- 🐛 Report issues: GitHub Issues
- 💬 Questions: Open a discussion

---

**Happy coding! 🎉**
