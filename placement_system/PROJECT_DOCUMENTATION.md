# College Placement Management System

## Professional Project Documentation

This document is based on the actual Flask application structure, SQLAlchemy models, service layer, route definitions, templates, and test files present in the project workspace. The system is implemented as a role-based campus placement portal for students, companies, and administrators.

---

# Chapter 1: Introduction & Problem Statement

## 1.1 Introduction

The College Placement Management System is a web-based recruitment and placement platform designed to digitize the end-to-end placement process inside an academic institution. The application is built with Flask and SQLAlchemy, and it supports three primary user roles: Admin, Student, and Company. The platform provides a complete workflow for student registration, profile completion, resume upload, skill management, job discovery, job application, company job posting, interview scheduling, application status tracking, placement recording, analytics, notifications, and administrative approvals.

The codebase shows a mature modular structure. The application factory is defined in [app/__init__.py](app/__init__.py), business logic is separated into service classes under [app/services](app/services), persistent entities are modeled under [app/models](app/models), and the UI is rendered from organized template folders under [templates](templates). This separation improves maintainability and keeps authentication, business rules, and reporting logic independent from the presentation layer.

## 1.2 Problem Definition / Problem Abstract

Traditional placement coordination in colleges is usually handled through manual spreadsheets, email threads, paper forms, and fragmented communication between the placement cell, students, and recruiters. That approach creates several operational problems:

- Student profiles are difficult to standardize, so recruiters cannot compare candidates consistently.
- Eligibility decisions based on CGPA, branch, degree, backlog status, and skills are slow and error-prone.
- Companies must manually review large numbers of applications without a structured workflow.
- Students often do not know the exact status of their applications or whether they are eligible for a job.
- The placement office has limited visibility into analytics, placement ratios, and approval pipelines.
- Resume handling, interview scheduling, and status updates are frequently handled through scattered channels.

This system solves those problems by centralizing the placement lifecycle in one application, introducing database-backed workflows, and enforcing role-based access control, approval rules, and application history tracking.

## 1.3 Objectives

The main objectives of the system are:

- Digitize the campus placement process.
  - Convert registration, profile management, job posting, application review, and placement recording into a single online workflow.

- Support multiple user roles with clear separation of responsibilities.
  - Students manage profiles and applications, companies manage jobs and candidate review, and admins control approvals, analytics, and compliance.

- Enforce eligibility and business rules automatically.
  - The application checks CGPA, branch, year, degree, backlog limits, and skill requirements before allowing a student to apply.

- Maintain a complete application lifecycle.
  - Every application status change is tracked with timestamped history so the student and company can see the full journey from Applied to Selected or Rejected.

- Improve recruiter efficiency.
  - Companies can review eligible students, shortlist applications, schedule interviews, and update application outcomes from a structured dashboard.

- Provide administrative governance.
  - Admins approve users and companies, review jobs, manage placements, export reports, and audit important actions.

- Improve transparency and communication.
  - Notifications, password reset flow, timeline views, and status updates reduce ambiguity in the placement process.

- Strengthen security and operational reliability.
  - The codebase includes account lockout, CSRF protection, password hashing, session timeout, secure file serving, and logging.

---

# Chapter 2: Literature Review

## 2.1 Current System and Its Drawbacks

The traditional campus placement model depends heavily on manual coordination. Placement officers collect student data through forms, companies communicate vacancy details through emails or notices, and candidate selection often happens through spreadsheets or ad hoc filtering. This current approach has the following drawbacks:

- Data inconsistency across student records.
- Manual eligibility verification using multiple sheets or documents.
- No reliable application history or audit trail.
- Difficulty in tracking how many students applied, were shortlisted, interviewed, selected, or rejected.
- Delays in company approval and job validation.
- Weak security and poor access separation between different participants.
- Poor support for modern skill-based screening and certificate-backed verification.

## 2.2 Proposed System and Its Features

The proposed system replaces the manual workflow with a structured web application. Its main features are visible in the model layer, route layer, and service layer of the codebase:

- Student registration and profile completion with academic, contact, and placement-related details.
- Resume upload and secure file download.
- Skill management with proficiency levels, certificates, verification, and strength scoring.
- Skill quiz verification for selected technical skills.
- Job discovery, search, filtering, and eligibility checks.
- Application submission with LinkedIn, portfolio, cover letter, salary expectation, and availability fields.
- Application timeline tracking with status history.
- Company profile approval, job creation, eligible student lookup, application review, shortlist, rejection, and interview scheduling.
- Admin dashboards, user approvals, job approvals, placement recording, exports, and analytics.
- In-app notifications, email templates, monitoring endpoints, and audit logging.

Compared with the current manual process, the proposed system is more scalable, auditable, secure, and transparent.

## 2.3 Scope of the Project

The project is designed for a college placement cell or similar recruitment environment. Its scope includes:

- Student account creation and profile management.
- Company account creation and recruiter workflows.
- Admin verification and operational oversight.
- Job posting and candidate application processing.
- Eligibility screening based on academics, branch, year, degree, backlogs, and skills.
- Interview scheduling and status updates.
- Final placement recording and reporting.
- Search, notifications, exports, monitoring, and audit logging.

The system does not attempt to replace an external HR platform or payroll system. It focuses specifically on placement coordination and candidate-to-job matching within an academic environment.

## 2.4 Technical Specification

The project uses a Python-based web stack rather than PHP/MySQL. The actual implementation is centered around Flask and SQLAlchemy, with optional production support for PostgreSQL and operational integrations for Redis, Celery, and email services.

| Layer | Technology Used | Justification |
| --- | --- | --- |
| Backend Framework | Flask 3.1 | Lightweight and modular, suitable for role-based web applications and route-based organization. |
| ORM / Database Layer | SQLAlchemy 2.0 + Flask-SQLAlchemy | Simplifies relational data modeling, joins, constraints, and relationship management. |
| Default Development Database | SQLite | Easy local setup and quick testing for the development environment. |
| Production-Ready Database Support | PostgreSQL-ready configuration | Better suited for concurrent users, reporting workloads, and scalable deployment. |
| Authentication | Flask-Login | Handles login session management and user identity across requests. |
| Form Protection | Flask-WTF | Adds CSRF protection and structured form handling. |
| Rate Limiting | Flask-Limiter | Prevents brute-force login attempts and request abuse. |
| Email | Flask-Mail | Supports password reset and notification email delivery. |
| Background Jobs | Celery | Suitable for asynchronous emails, cleanup, and report generation. |
| Caching | Flask-Caching + Redis | Helps performance for repeated reads and dashboard statistics. |
| Database Migrations | Flask-Migrate / Alembic | Supports schema evolution and safe updates. |
| Reporting | pandas, openpyxl, xlsxwriter | Useful for CSV/Excel exports and placement reporting. |
| Monitoring | psutil, health endpoints, logging | Enables operational checks and system metrics. |
| Deployment | Gunicorn, Docker, Docker Compose | Supports production hosting and repeatable deployment. |

## 2.5 Process Model

The project best matches an iterative waterfall model with incremental delivery. The reason is visible in the repository history and structure: the application began with a core authentication and database foundation, then expanded into student, company, and admin modules, and later introduced skill verification, notifications, exports, monitoring, and production hardening.

Why this model fits the project:

- The system had a clearly defined domain and stable functional requirements.
- Core database entities had to be established before advanced modules could be built.
- Each module could be implemented, tested, and validated before moving to the next.
- Later enhancements such as skill quizzes, reporting, and rate limiting were layered into the existing structure without rewriting the whole application.

The project therefore reflects a staged development approach with feedback-driven refinement at each stage.

---

# Chapter 3: Requirement Analysis & Design

## 3.1 Gantt Chart

The following is a textual Gantt-style timeline based on the actual implementation sequence visible in the codebase and supporting scripts.

| Phase | Estimated Duration | Main Work Items | Deliverable |
| --- | --- | --- | --- |
| Requirement Analysis | Week 1 | Identify student, company, and admin workflows; define module boundaries. | Functional specification draft. |
| Database Design | Week 2 | Define user, profile, job, application, placement, skill, and audit tables. | SQLAlchemy data model set. |
| Authentication Module | Week 3 | Login, logout, registration, password reset, password policy, lockout handling. | Secure access layer. |
| Student Module | Weeks 4-5 | Profile editing, resume upload, job browsing, application submission, skill management, quiz flow. | Student dashboard and workflows. |
| Company Module | Weeks 6-7 | Company profile, job creation, eligible students, application review, interview scheduling. | Recruiter dashboard and workflows. |
| Admin Module | Weeks 8-9 | User approvals, job approvals, placements, analytics, contact message management, exports. | Administrative control center. |
| Security and Optimization | Week 10 | CSRF, rate limiting, idle timeout, audit logging, secure file serving, monitoring. | Hardened application layer. |
| Testing and Validation | Week 11 | Pytest suite for auth, models, API, quizzes, registration, limiter, and flows. | Verified functionality. |
| Documentation and Deployment | Week 12 | Deployment notes, report generation, quick references, production scripts. | Final project package. |

## 3.2 Modules and Sub Modules

| Main Module | Sub Modules | Description |
| --- | --- | --- |
| Authentication Module | Login, logout, student registration, company registration, forgot password, reset password, change password | Manages identity, access control, password policy, account lockout, and approval-based access. |
| Student Module | Dashboard, profile, resume, skills, skill quiz, job listing, job details, application submit, application timeline, application withdrawal | Gives students control over their profile, skills, and applications. |
| Company Module | Dashboard, profile, create job, eligible students, application list, application detail, shortlist, reject, interview scheduling, reports, analytics | Supports recruiter-side hiring operations and candidate management. |
| Admin Module | Dashboard, analytics, approvals, blocking, user activation, job approval, placements, exports, contact messages, bulk actions | Provides governance, moderation, reporting, and operational oversight. |
| Shared Services | Eligibility engine, application service, job service, search service, notification service, placement service, export service, skill service | Encapsulates reusable business logic. |
| Monitoring and Security | Health checks, metrics, audit logs, login attempts, rate limiting, session timeout, security headers | Improves observability and protects the system. |

## 3.3 System Side (Flowchart Diagrams)

### 3.3.1 Use Case Diagram

The system has four major actors:

- Student
- Company
- Admin
- Anonymous visitor

Their main use cases are:

- Anonymous visitor: view landing page, about page, contact form, and public information.
- Student: register, log in, edit profile, upload resume, manage skills, take skill quizzes, browse jobs, apply for jobs, view application timeline, withdraw applications, and receive notifications.
- Company: register, log in, edit profile, post jobs, inspect eligible students, review applications, shortlist candidates, reject candidates, schedule interviews, and view reports.
- Admin: approve users and companies, approve or reject jobs, manage students and companies, mark placements, export data, review analytics, manage contact messages, and monitor system health.

The use-case structure is centered on approval-based workflows and role separation, which is a key design feature of the application.

### 3.3.2 Class Diagram

The class diagram is built around the following main entities:

- User
- StudentProfile
- CompanyProfile
- CompanyHR
- Job
- Application
- ApplicationStatusHistory
- Placement
- Skill
- StudentSkill
- SkillEndorsement
- SkillQuizQuestion
- SkillQuizAttempt
- Notification
- AuditLog
- LoginAttempt
- ContactMessage

Important relationships:

- One User can have one StudentProfile or one CompanyProfile.
- One CompanyProfile can post many Jobs.
- One StudentProfile can submit many Applications.
- One Job can receive many Applications.
- One Application can have many ApplicationStatusHistory records.
- One StudentProfile can have many StudentSkill records.
- One Skill can be linked to many StudentSkill records.
- One Placement links a student, company, and job together after final selection.
- Notifications and audit logs are attached to individual users for traceability.

This class structure keeps the domain model normalized while still supporting rich placement logic and historical tracking.

### 3.3.3 Activity Diagram

The main workflow of the system is as follows:

1. A student or company registers through the authentication module.
2. The system creates a User record and a role-specific profile record.
3. The student completes the profile, uploads a resume, and adds skills.
4. The company completes its profile and waits for approval when required.
5. The company creates a job with requirements such as CGPA, branch, degree, year, and skills.
6. The system checks whether the job is active and whether the student is eligible.
7. The student submits an application with supporting data such as LinkedIn, portfolio, and notes.
8. The company reviews applications, shortlists suitable students, and schedules interviews.
9. Each status transition is saved in the history table.
10. If the student is selected, the admin can record the final placement.
11. Notifications and optional emails are generated during significant events.

This workflow ensures that the placement journey is traceable from registration to final placement.

## 3.4 Data Dictionary

The project already contains a detailed field-level data dictionary artifact in [DATA_DICTIONARY.html](DATA_DICTIONARY.html). The summary below explains the actual database design and how the key entities are related.

### Core Database Explanation

The application uses a relational schema centered on the `User` table and extended through role-specific and workflow-specific tables. In development, the configuration defaults to SQLite, while the application is structured to support PostgreSQL in production. The schema is created automatically by SQLAlchemy when the application starts in development mode.

The current workspace does not show a physical SQLite database file under the instance folder, but the database structure is fully defined in the SQLAlchemy model layer and migration scripts.

### Main Tables and Their Purpose

| Table | Purpose | Key Relationships |
| --- | --- | --- |
| user | Stores authenticated accounts for admins, students, and companies. | Parent table for student and company profiles; linked to notifications, audit logs, login attempts, and approval actions. |
| student_info | Stores academic and placement-related student information. | One-to-one with user; one-to-many with applications, skills, placements, and quiz attempts. |
| companies_info | Stores company profile and recruitment information. | One-to-one with user; one-to-many with jobs and placements. |
| company_hr | Stores recruiter-level information for company staff. | Links a user account to a company profile. |
| job_info | Stores job postings and eligibility rules. | Many jobs belong to one company; one job receives many applications and placements. |
| application_info | Stores job applications and current application status. | Connects one student with one job through a unique pair constraint. |
| application_status_history | Stores every status change for each application. | One application can have multiple history rows. |
| placement | Stores final placement records. | Connects student, company, and job after final selection. |
| skill | Master catalog of skills. | One skill can map to many student skill records. |
| student_skill | Stores a student’s proficiency, certificate, and verification details for one skill. | Rich skill record linked to one student and one skill. |
| quizzes_info | Stores skill quiz questions. | Each question belongs to one skill. |
| quizzes_info_attempt | Stores quiz attempts and results. | Links student, skill, and optionally a student-skill record. |
| notifications | Stores in-app notifications. | Linked to user. |
| audit_logs | Stores security and administrative action logs. | Linked to user when available. |
| login_attempt | Stores successful and failed login attempts for lockout protection. | Indexed by email and timestamp. |
| contact_message | Stores messages submitted through the public contact form. | Managed by admin workflows. |
| branch | Normalized branch catalog. | Used for branch-based filtering and eligibility. |

### Functional Database Notes

- The `application_info` table uses a unique constraint on student and job, ensuring that a student can apply to a job only once.
- The `application_status_history` table preserves an audit trail of each workflow transition such as Applied, Shortlisted, Interview Scheduled, Selected, and Rejected.
- The `student_skill` table stores proficiency, certification, years of experience, verification status, and a calculated strength score, which is used by the eligibility engine.
- The `job_info` table contains multi-parameter eligibility data such as minimum CGPA, eligible branches, eligible degrees, backlog limits, graduation year, and weight distribution for scoring.
- The `placement` table captures the final outcome of the recruitment pipeline and links the successful student with the company and job.
- Audit and login tracking tables improve security, compliance, and incident investigation.

---

# Chapter 4: Software Design & Implementation

## 4.1 Screens / User Interface

The template structure shows that the user interface is divided by role and function.

### Public Screens

- Landing page: summary of the system and key statistics.
- About page: system overview.
- Contact page: public contact message form.
- Search results page: global search interface.
- Error pages: 403, 404, and 500.

### Authentication Screens

- Login page.
- Student registration page.
- Company registration page.
- Forgot password page.
- Reset password page.
- Change password page.

### Student Screens

- Student dashboard.
- Profile page.
- Resume page and resume upload flow.
- Jobs list and job details pages.
- Application list and application timeline pages.
- Skill management pages.
- Skill quiz instructions, quiz, and submission pages.

### Company Screens

- Company dashboard.
- Company profile page.
- New job page.
- Eligible students page.
- Applications page and application detail page.
- Interviews page.
- Reports page.
- Student detail and student resume pages.

### Admin Screens

- Admin dashboard.
- Analytics page.
- Students list and student detail pages.
- Companies list and company detail pages.
- Jobs list and job detail pages.
- Applications list.
- Placements and reports views.
- Contact message management pages.

### Email Templates

The project also contains email templates for:

- Welcome messages.
- Account approval.
- Interview scheduling.
- Application status updates.
- New application notifications.
- Password reset emails.

These templates are located under [templates/emails](templates/emails) and are used by the notification service.

## 4.2 Code Behavior Summary

Per your note, this documentation does not reproduce raw code snippets. Instead, it explains the most important implementation areas that make the system work.

### Application Factory and Security Setup

The application factory in [app/__init__.py](app/__init__.py) initializes SQLAlchemy, Flask-Login, CSRF protection, rate limiting, mail, migrations, and caching. It also configures logging, session timeout enforcement, role-based redirects, and global context variables for templates.

This file is critical because it is where the application’s security baseline is established.

### Authentication and Account Control

The authentication service in [app/services/auth_service.py](app/services/auth_service.py) handles:

- user authentication,
- password hashing and verification,
- email and password validation,
- student and company registration,
- account approval and blocking,
- password reset token generation,
- password reset email handling,
- login attempt tracking,
- account lockout enforcement.

The corresponding routes in [app/auth/routes.py](app/auth/routes.py) provide the login, logout, registration, forgot password, reset password, and change password pages.

### Eligibility and Job Matching

The eligibility logic in [app/services/eligibility_engine.py](app/services/eligibility_engine.py) evaluates student-job fit using hard constraints and weighted scoring.

Hard constraints include:

- CGPA,
- backlog count,
- eligible degree,
- eligible branch,
- eligible year,
- 10th percentage,
- 12th percentage,
- graduation year.

Weighted scoring uses:

- CGPA,
- skills,
- branch,
- year,
- academic performance.

The job service in [app/services/job_service.py](app/services/job_service.py) uses this engine to create jobs, validate eligibility, and return eligible student lists.

### Application Lifecycle

The application service in [app/services/application_service.py](app/services/application_service.py) manages:

- application submission,
- duplicate application prevention,
- status validation,
- status transition rules,
- interview scheduling,
- bulk status updates,
- timeline retrieval,
- statistics and pipeline metrics.

The application model and history model work together so every major state change is stored, not just the final status.

### Skill Management and Quiz Verification

The skill service in [app/services/skill_service.py](app/services/skill_service.py) supports skill creation, student-skill linking, certificate upload, strength scoring, endorsement support, and category-based retrieval.

The skill quiz model in [app/models/skill_quiz.py](app/models/skill_quiz.py) supports MCQ-based verification of a student’s claimed skills.

### Notifications, Reports, and Monitoring

The notification service in [app/services/notification_service.py](app/services/notification_service.py) creates in-app notifications and optionally sends email notifications through templates and Celery or Flask-Mail fallback.

The export service in [app/services/export_service.py](app/services/export_service.py) generates CSV exports for students, companies, jobs, applications, placements, and placement reports using chunked processing to support larger datasets.

The monitoring routes in [app/routes/monitoring.py](app/routes/monitoring.py) provide health, readiness, liveness, metrics, and statistics endpoints.

## 4.3 Unit Test Coverage Summary

The repository includes a practical pytest-based test suite covering the most important behavior paths. Rather than fabricating a formal test-case matrix, this section summarizes the verified coverage already present in the project.

| Area | What Is Covered | Relevant Test Files |
| --- | --- | --- |
| Authentication | Login success/failure, session handling, password checks | [test_login.py](test_login.py), [tests/test_auth.py](tests/test_auth.py), [tests/test_api.py](tests/test_api.py) |
| Registration | Student and company onboarding flows | [test_registration_integration.py](test_registration_integration.py), [tests/test_auth.py](tests/test_auth.py) |
| Models | Core ORM behavior, relationships, and constraints | [test_models.py](test_models.py), [tests/test_models.py](tests/test_models.py) |
| Skill Quiz | Quiz setup and answer validation | [test_skill_quiz_flow.py](test_skill_quiz_flow.py), [test_quiz_validation.py](test_quiz_validation.py), [tests/test_skills_api.py](tests/test_skills_api.py) |
| Rate Limiting | Login and request throttling behavior | [test_limiter.py](test_limiter.py) |
| Functional Fix Checks | Regression-related checks for critical fixes | [test_fixes.py](test_fixes.py), [test_all_users.py](test_all_users.py), [test_admin_login.py](test_admin_login.py) |

Key observation: the presence of these tests confirms that the project does not rely only on manual validation; it includes automated checks around authentication, model structure, registration, and the quiz flow.

## 4.4 Reports

The system generates or supports the following report types:

- Admin dashboard summary counts for students, companies, jobs, and applications.
- Admin analytics view with placement statistics and application metrics.
- Company analytics data and recruitment dashboards.
- Placement report exports with branch-wise, company-wise, and package-wise summaries.
- CSV exports for students, companies, jobs, applications, and placements.
- Contact message management reports through the admin interface.
- Health and metrics outputs for operational monitoring.
- Application timeline views for detailed lifecycle reporting.

These reports are important because they convert raw database records into decision-making information for placement officers and recruiters.

---

# Chapter 5: Conclusion

## 5.1 Summary

The College Placement Management System is a complete role-based recruitment portal built with Flask, SQLAlchemy, and a modular service architecture. It automates student onboarding, company registration, job posting, candidate application, interview handling, placement recording, reporting, and administrative governance.

## 5.2 Key Achievements

- Implemented role-based access for Admin, Student, and Company users.
- Created normalized and extensible database models for placement workflows.
- Added eligibility computation using academic and skill-based criteria.
- Supported application history tracking and interview scheduling.
- Built skill verification through quizzes and certificate-backed skill records.
- Added secure password reset, login lockout, session management, and CSRF protection.
- Provided analytics, exports, audit logs, notifications, and monitoring endpoints.

## 5.3 Learning Outcomes

Working with this project demonstrates practical understanding of:

- Flask application structure and blueprint organization.
- SQLAlchemy relationships, constraints, and model design.
- Separation of concerns through service classes.
- Secure authentication and session management.
- Role-based workflow design.
- Reporting, export generation, and application lifecycle auditing.

## 5.4 Challenges Faced

The implementation reflects several non-trivial engineering concerns:

- Maintaining consistent eligibility logic across student, company, and admin actions.
- Preventing duplicate applications while preserving a clean application history.
- Keeping legacy text-based skill fields synchronized with the richer StudentSkill model.
- Supporting secure file handling for resumes and certificates.
- Balancing usability with security features such as account lockout, rate limiting, and password enforcement.

## 5.5 Project Impact

The project improves the placement process by making it faster, more transparent, and easier to audit. Students can understand their application status more clearly, companies can review eligible candidates more efficiently, and administrators gain a centralized control panel for approvals, analytics, and reports.

---

# Chapter 6: Future Enhancement

## 6.1 Planned Features

- In-app notification center with unread counters and filters.
- Advanced recruiter collaboration with multiple HR users per company.
- Offer management and joining confirmation workflows.
- Better global search consolidation across jobs, students, companies, and applications.
- More detailed skill endorsement and verification workflows.
- Scheduled reminders for interviews and pending approvals.

## 6.2 Technical Improvements

- Move from SQLite development defaults to PostgreSQL for production deployment.
- Strengthen async processing for email and report generation with Celery workers.
- Add Redis-backed caching for dashboard and search-heavy pages.
- Improve package metadata filtering for package range comparisons.
- Extend API documentation and response schemas for easier integration.
- Add more granular unit and integration tests around advanced workflow transitions.

## 6.3 Priority Roadmap

| Priority | Enhancement | Reason |
| --- | --- | --- |
| High | Fix and consolidate global search across all entity types | Search is central to recruiter and admin productivity. |
| High | Expand notification UI and unread counters | Users need visible, immediate status updates. |
| Medium | Improve async email delivery and background processing | Reduces wait time and improves reliability under load. |
| Medium | Add richer analytics visualizations and filters | Helps placement officers understand trends better. |
| Medium | Strengthen interview and offer lifecycle tracking | Makes the recruitment pipeline more complete. |
| Low | Add multi-company HR collaboration workflows | Useful for larger enterprises but not essential for the core system. |

## 6.4 Conclusion

The current system already delivers a robust placement management foundation. The future roadmap should focus on search completeness, user-facing notifications, asynchronous processing, and broader analytics to move the application closer to a production-grade institutional recruitment platform.

---

# References

## Project Sources

- [app/__init__.py](app/__init__.py)
- [app/config.py](app/config.py)
- [app/models](app/models)
- [app/services](app/services)
- [app/auth/routes.py](app/auth/routes.py)
- [app/student/routes.py](app/student/routes.py)
- [app/company/routes.py](app/company/routes.py)
- [app/admin/routes.py](app/admin/routes.py)
- [app/routes/search.py](app/routes/search.py)
- [app/routes/monitoring.py](app/routes/monitoring.py)
- [app/routes/notifications.py](app/routes/notifications.py)
- [tests](tests)

## Technology References

- Flask Documentation: https://flask.palletsprojects.com/
- SQLAlchemy Documentation: https://docs.sqlalchemy.org/
- Flask-Login Documentation: https://flask-login.readthedocs.io/
- Flask-WTF Documentation: https://flask-wtf.readthedocs.io/
- Flask-Limiter Documentation: https://flask-limiter.readthedocs.io/
- Flask-Mail Documentation: https://pythonhosted.org/Flask-Mail/
- Flask-Migrate Documentation: https://flask-migrate.readthedocs.io/
- Celery Documentation: https://docs.celeryq.dev/
- Redis Documentation: https://redis.io/docs/
- Bootstrap Documentation: https://getbootstrap.com/

## Supporting Project Artifacts

- [DATABASE_TABLES_GUIDE.md](DATABASE_TABLES_GUIDE.md)
- [WHERE_DATA_IS_STORED.md](WHERE_DATA_IS_STORED.md)
- [PROJECT_FEATURE_ANALYSIS_REPORT.md](PROJECT_FEATURE_ANALYSIS_REPORT.md)
- [DATA_DICTIONARY.html](DATA_DICTIONARY.html)
