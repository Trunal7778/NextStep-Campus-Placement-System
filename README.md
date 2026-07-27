# NextStep Campus Placement System

NextStep is a Flask-based campus placement management platform for students, companies, and administrators. It supports profile management, job posting, applications, interviews, analytics, and role-based access control.

<p align="center">
  <a href="https://next-step-campus-placement-system.vercel.app/" target="_blank">
    <img src="https://img.shields.io/badge/🌐_Live_Demo-Visit_Website-success?style=for-the-badge" alt="Live Demo">
  </a>
</p>

---

## ✨ Features

- 🎓 Student profile and resume management
- 🏢 Company registration, verification, and job posting
- 📄 Online job applications and status tracking
- 📅 Interview scheduling and application workflow management
- 📊 Admin dashboard, audit logs, and reporting
- 🔒 Secure authentication and account protection

## Tech Stack

- Backend: Python, Flask, SQLAlchemy
- Database: PostgreSQL / SQLite
- Cache/Queue: Redis, Celery
- Frontend: Jinja2, Bootstrap, JavaScript
- Testing: Pytest

## Project Structure

- app/ — application modules, routes, services, and models
- templates/ — HTML templates
- static/ — CSS, JS, and static assets
- tests/ — automated test suite
- instance/ — runtime data and local config

## Getting Started

1. Clone the repository
   ```bash
   git clone https://github.com/Trunal7778/NextStep-Campus-Placement-System.git
   cd NextStep-Campus-Placement-System
   ```

2. Create and activate a virtual environment
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application
   ```bash
   python run.py
   ```

5. Open the app in your browser
   ```text
   http://localhost:5000
   ```

## Testing

Run the test suite with:

```bash
pytest
```

## Deployment

Docker and Docker Compose configuration files are included for containerized deployment.

## License

This project is licensed under the MIT License.
