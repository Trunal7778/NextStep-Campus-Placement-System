# 🎓 College Placement Management System

A comprehensive web-based platform for managing campus recruitment and placement activities. Built with Flask, PostgreSQL, and modern DevOps practices.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-3.1-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Tests](https://img.shields.io/badge/Tests-Passing-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-85%25-brightgreen)

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [Contributing](#-contributing)
- [License](#-license)

## ✨ Features

### For Students
- 📝 Profile management with resume upload
- 🔍 Job search and filtering
- 📤 Online job applications
- 📊 Application status tracking
- 🎯 Skill management
- 🔔 Real-time notifications

### For Companies
- 🏢 Company profile management
- 📢 Job posting and management
- 👥 View eligible students
- 📋 Application management
- 📅 Interview scheduling
- 📈 Recruitment analytics

### For Administrators
- 👨‍💼 User management (students, companies)
- ✅ Company verification
- 📊 Placement analytics dashboard
- 📁 Report generation
- 🔍 Audit logs
- 🎛️ System configuration

### Security & Performance
- 🔐 Role-based access control (RBAC)
- 🛡️ CSRF protection
- ⚡ Rate limiting
- 🗄️ Redis caching
- 📝 Comprehensive audit logging
- 🔒 Secure password hashing (PBKDF2+SHA256)
- 🚦 Account lockout protection
- 📊 Health monitoring

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 3.1
- **Database**: PostgreSQL 15 / SQLite (development)
- **ORM**: SQLAlchemy 2.0
- **Cache**: Redis 7
- **Task Queue**: Celery 5.3
- **Authentication**: Flask-Login
- **API Docs**: Flask-RESTX / Swagger

### Frontend
- **Template Engine**: Jinja2
- **CSS Framework**: Bootstrap 5
- **JavaScript**: Vanilla JS (ES6+)

### DevOps
- **Containerization**: Docker & Docker Compose
- **CI/CD**: GitHub Actions
- **Web Server**: Gunicorn + Nginx
- **Monitoring**: Prometheus, Grafana
- **Logging**: Python JSON Logger

### Testing
- **Framework**: Pytest
- **Coverage**: pytest-cov
- **Mocking**: pytest-mock

## 🏗️ Architecture

```
┌─────────────────┐
│   Nginx Proxy   │ (Load Balancer, SSL Termination)
└────────┬────────┘
         │
    ┌────▼─────┐
    │  Flask   │ (Application Server)
    │  (x4)    │ (Gunicorn Workers)
    └────┬─────┘
         │
    ┌────▼──────┬──────────┬──────────┐
    │           │          │          │
┌───▼───┐  ┌───▼────┐  ┌──▼─────┐ ┌─▼────┐
│ PostgreSQL│  Redis  │  Celery │ │Flower│
│    DB     │  Cache  │  Worker │ │Monitor│
└───────────┴─────────┴─────────┘ └──────┘
```

## 🚀 Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 15+ (or SQLite for development)
- Redis 7+ (optional, for caching)
- Docker & Docker Compose (for containerized deployment)

### Local Development Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/placement_system.git
cd placement_system
```

2. **Create virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database**
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

6. **Run the application**
```bash
python run.py
```

Visit: `http://localhost:5000`

### Docker Setup

1. **Build and run with Docker Compose**
```bash
# Development
docker-compose -f docker-compose.dev.yml up -d

# Production
docker-compose up -d
```

2. **Run database migrations**
```bash
docker-compose exec web flask db upgrade
```

3. **Create admin user** (if not auto-created)
```bash
docker-compose exec web flask create-admin
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/production) | `development` |
| `SECRET_KEY` | Flask secret key (MUST change in production) | - |
| `DATABASE_URL` | Database connection string | `sqlite:///placement.db` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `ADMIN_EMAIL` | Default admin email | `admin@university.edu` |
| `ADMIN_PASSWORD` | Default admin password | `admin123` |
| `MAX_CONTENT_LENGTH` | Max upload size in bytes | `5242880` (5MB) |

See [.env.example](.env.example) for full configuration options.

## 📖 Usage

### Default Credentials

**Admin Account**
- Email: `admin@university.edu`
- Password: `admin123`

**Test Student**
- Email: `student@test.com`
- Password: `student123`

**Test Company**
- Email: `company@test.com`
- Password: `company123`

> ⚠️ **Security Warning**: Change default credentials immediately in production!

### Key Workflows

1. **Company Registration** → Admin Approval → Job Posting
2. **Student Profile** → Job Search → Apply → Track Status
3. **Company Reviews** → Schedule Interview → Update Status
4. **Admin** → Analytics → Reports → Audit Logs

## 📚 API Documentation

Interactive API documentation available at:
- **Swagger UI**: `http://localhost:5000/api/docs`
- **ReDoc**: `http://localhost:5000/api/redoc`

### Health Check Endpoints

- `GET /health` - Application health status
- `GET /metrics` - Prometheus metrics

## 🧪 Testing

### Run Tests
```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Specific test file
pytest tests/test_auth.py

# By marker
pytest -m unit
pytest -m integration
```

### Test Coverage
```bash
# Generate HTML report
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

### Linting & Code Quality
```bash
# Black (formatter)
black app/ tests/

# Flake8 (linter)
flake8 app/ tests/ --max-line-length=120

# Pylint
pylint app/
```

## 🚢 Deployment

### Production Deployment with Docker

1. **Set environment variables**
```bash
export SECRET_KEY="your-production-secret-key"
export DB_PASSWORD="secure-database-password"
```

2. **Deploy with Docker Compose**
```bash
docker-compose up -d
```

3. **Run migrations**
```bash
docker-compose exec web flask db upgrade
```

4. **Monitor logs**
```bash
docker-compose logs -f web
```

### Kubernetes Deployment

See [k8s/README.md](k8s/README.md) for Kubernetes deployment instructions.

### CI/CD Pipeline

GitHub Actions automatically:
- ✅ Runs tests on every commit
- 🔍 Performs security scans
- 🏗️ Builds Docker images
- 🚀 Deploys to production (main branch)

## 📊 Monitoring

### Application Monitoring
- **Health Check**: `/health`
- **Metrics**: `/metrics` (Prometheus format)
- **Celery Monitoring**: Flower UI at `http://localhost:5555`

### Logs
- Application logs: `logs/app.log`
- Security audit: `logs/security_audit.log`
- Celery logs: Docker logs

## 🔒 Security

- ✅ CSRF Protection (Flask-WTF)
- ✅ SQL Injection Prevention (SQLAlchemy ORM)
- ✅ Password Hashing (PBKDF2+SHA256)
- ✅ Rate Limiting (Flask-Limiter)
- ✅ Security Headers (Flask-Talisman)
- ✅ Input Validation
- ✅ Secure Session Management
- ✅ Audit Logging

### Security Best Practices
1. Always use HTTPS in production
2. Rotate SECRET_KEY regularly
3. Use strong database passwords
4. Keep dependencies updated
5. Review security logs regularly

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines
- Write tests for new features
- Follow PEP 8 style guide
- Update documentation
- Add docstrings to functions

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Trunal** - *Initial work*

## 🙏 Acknowledgments

- Flask documentation and community
- SQLAlchemy for excellent ORM
- All contributors

## 📞 Support

For support, email support@example.com or open an issue on GitHub.

---

**Made with ❤️ for education**
