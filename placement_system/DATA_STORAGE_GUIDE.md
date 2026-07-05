# Complete Data Storage Overview

## 🗄️ Where All Your Data is Stored

---

## 1. **MAIN DATABASE** (SQLite)
📍 **Location:** `instance/placement.db`

**What's stored:**
- ✅ All user accounts (admin, students, companies)
- ✅ Student profiles (name, email, phone, CGPA, academic details, 10th/12th marks)
- ✅ Company profiles (company info, contact, industry, work model)
- ✅ Job postings
- ✅ Student applications
- ✅ Placements data
- ✅ Audit logs
- ✅ Notifications
- ✅ Skills data
- ✅ Application history

**Tables in database:**
```
user                    → User accounts (students, companies, admins)
student_profile         → Student academic & personal information
company_profile         → Company information & details
job                     → Job postings
application             → Job applications
placement               → Placement records
notification            → Messages & notifications
audit_log               → Admin activity logs
student_skill           → Student skills mapping
application_history     → Application status history
```

**How to access:**
```
File: c:\Users\Trunal\OneDrive\Desktop\job\placement_system\instance\placement.db
Size: ~1-10 MB (depending on data volume)
Format: SQLite database (can be opened with DB browser, SQLite shell, etc.)
```

---

## 2. **STUDENT RESUMES** (Uploaded Files)
📍 **Location:** `instance/resumes/`

**What's stored:**
- ✅ Student resume PDF files
- ✅ Student resume DOC/DOCX files
- ✅ File naming: `{user_id}_{original_filename}`

**Supported formats:** `.pdf`, `.doc`, `.docx`

**File size limit:** 5 MB per resume

**Access path:**
```
c:\Users\Trunal\OneDrive\Desktop\job\placement_system\instance\resumes\
  ├── resume_user_1.pdf
  ├── resume_user_2.docx
  ├── resume_user_3.pdf
  └── ...
```

---

## 3. **ENVIRONMENT VARIABLES**
📍 **Location:** `.env` file (root directory)

**What's stored:**
```
FLASK_ENV=development
DATABASE_URL=sqlite:///placement.db
SECRET_KEY=your-secret-key-here
ADMIN_EMAIL=admin@university.edu
ADMIN_PASSWORD=admin123
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
MAX_CONTENT_LENGTH=5242880
UPLOAD_FOLDER=instance/resumes
```

**Access path:**
```
c:\Users\Trunal\OneDrive\Desktop\job\placement_system\.env
```

**Important:** Keep this file secure - contains passwords and API keys!

---

## 4. **APPLICATION LOGS**
📍 **Location:** `logs/` directory

**What's stored:**
- ✅ Security audit logs
- ✅ Application error logs
- ✅ Login/logout events
- ✅ User actions
- ✅ System events

**Log files:**
```
logs/
├── security_audit.log      → All security events
├── application.log         → App errors & info
└── access.log             → HTTP access logs
```

**Rotation:** Logs auto-rotate at 10MB to prevent disk space issues

**Access path:**
```
c:\Users\Trunal\OneDrive\Desktop\job\placement_system\logs\
```

---

## 5. **STATIC FILES** (CSS, JS, Images)
📍 **Location:** `static/` directory

**What's stored:**
- ✅ CSS stylesheets
- ✅ JavaScript files
- ✅ Images/icons
- ✅ Frontend assets

**Structure:**
```
static/
├── css/
│   ├── main.css
│   ├── style.css
│   └── theme.css
└── js/
    ├── dashboard.js
    ├── search.js
    ├── search-filter.js
    ├── theme.js
    └── utils.js
```

**Access path:**
```
c:\Users\Trunal\OneDrive\Desktop\job\placement_system\static\
```

---

## 6. **HTML TEMPLATES**
📍 **Location:** `templates/` directory

**What's stored:**
- ✅ HTML page templates
- ✅ Form templates
- ✅ Dashboard templates
- ✅ Email templates

**Structure:**
```
templates/
├── base.html               → Base template
├── landing.html
├── auth/                   → Login/Register forms
│   ├── login.html
│   ├── register_student.html
│   └── register_company.html
├── student/                → Student dashboards
│   ├── dashboard.html
│   └── jobs.html
├── company/                → Company dashboards
│   ├── dashboard.html
│   └── applications.html
└── admin/                  → Admin dashboards
    ├── dashboard.html
    └── analytics.html
```

**Access path:**
```
c:\Users\Trunal\OneDrive\Desktop\job\placement_system\templates\
```

---

## 7. **CONFIGURATION FILES**
📍 **Location:** Root directory & `app/` directory

**What's stored:**

- **`.env`** → Environment variables (passwords, API keys)
- **`app/config.py`** → Application configuration
- **`setup.cfg`** → Package configuration
- **`pytest.ini`** → Test configuration
- **`requirements.txt`** → Python dependencies

**Access path:**
```
c:\Users\Trunal\OneDrive\Desktop\job\placement_system\
```

---

## 8. **SESSION DATA** (Temporary)
📍 **Location:** Memory/Browser cookies

**What's stored:**
- ✅ User login session
- ✅ CSRF tokens
- ✅ User role info
- ✅ Temporary preferences

**Duration:** 24 hours (auto-expire)

**Stored as:** Browser cookies (encrypted, HTTPONLY)

---

## 9. **CACHE DATA** (Optional)
📍 **Location:** Redis or In-memory cache

**What's stored:**
- ✅ Search results cache
- ✅ Job listings cache
- ✅ User data cache
- ✅ Application state cache

**Configuration:** `app/config.py` (CACHE_TYPE setting)

---

## 10. **BACKUP & EXPORT**
📍 **Location:** Custom locations (on demand)

**What can be exported:**
- ✅ Placement reports (CSV/PDF)
- ✅ Student lists
- ✅ Company lists
- ✅ Job listings
- ✅ Application data

**Access:** Admin dashboard → Reports section

---

## 📊 Data Storage Summary Table

| Data Type | Location | Format | Size | Access |
|-----------|----------|--------|------|--------|
| Database | `instance/placement.db` | SQLite | 1-10 MB | File system |
| Resumes | `instance/resumes/` | PDF/DOC | 5 MB max each | File system |
| Logs | `logs/` | Text logs | Auto-rotating | File system |
| Environment | `.env` | Text | < 1 KB | File system |
| Static files | `static/` | CSS/JS | ~5 MB | Web server |
| Templates | `templates/` | HTML | ~2 MB | Flask app |
| Sessions | Browser/Memory | Cookies | ~10 KB | Browser |

---

## 🔒 Data Security

**Encryption:**
- ✅ Passwords hashed with PBKDF2+SHA256
- ✅ Session cookies encrypted
- ✅ CSRF tokens for form protection

**Access Control:**
- ✅ Role-based (Admin/Student/Company)
- ✅ Database relationships enforce data isolation
- ✅ File access restricted to authenticated users

**Backups:**
- 📁 Manual backups: Copy `instance/placement.db`
- 📁 Automated: Implement backup script (see scripts/ folder)

---

## 📂 Complete Directory Structure

```
placement_system/
├── instance/                      ← DATA STORAGE
│   ├── placement.db              ← Main Database
│   └── resumes/                  ← Student resumes
├── logs/                         ← Application logs
├── static/                       ← CSS, JS, images
├── templates/                    ← HTML templates
├── app/                          ← Application code
│   ├── models/                   ← Database models
│   ├── services/                 ← Business logic
│   ├── routes/                   ← URL routes
│   ├── config.py                 ← Configuration
│   └── __init__.py
├── tests/                        ← Test files
├── scripts/                      ← Utility scripts
├── .env                          ← Environment variables
├── .env.example                  ← Environment template
├── requirements.txt              ← Python dependencies
├── run.py                        ← Main entry point
├── setup.cfg                     ← Package config
└── README.md                     ← Documentation
```

---

## 🔍 How to Access Your Data

### To View Database:
```bash
# Option 1: Using SQLite command line
sqlite3 instance/placement.db
> SELECT * FROM user;
> SELECT * FROM student_profile;

# Option 2: Using DB Browser for SQLite
# Download from: https://sqlitebrowser.org
```

### To View Logs:
```bash
# Windows PowerShell
Get-Content logs/security_audit.log
Get-Content logs/application.log

# Linux/Mac
tail -f logs/security_audit.log
```

### To View Resumes:
```bash
# Windows
explorer instance/resumes/

# Linux/Mac
ls -la instance/resumes/
```

### To View Configuration:
```bash
# View environment variables
Get-Content .env

# View app configuration
Get-Content app/config.py
```

---

## 💾 Data Retention & Cleanup

**Automatic Cleanup:**
- Session data: 24 hours expiry
- Logs: Auto-rotate at 10 MB
- Cache: Depends on Redis/memory settings

**Manual Deletion:**
- Delete resumes: Remove files from `instance/resumes/`
- Clear logs: Archive and delete from `logs/` folder
- Database reset: Delete `instance/placement.db`

---

## ⚠️ Important Notes

1. **Database file (`placement.db`)** is the heart of your application - BACKUP REGULARLY
2. **`.env` file** contains sensitive data - NEVER commit to Git or share publicly
3. **Resume files** should be scanned for viruses before accepting
4. **Logs** help with debugging - keep them for at least 30 days
5. **Session data** is automatically cleared after 24 hours of inactivity

---

## 🆘 Data Recovery

If you accidentally delete data:
1. Check if backup exists
2. Review audit logs in `logs/security_audit.log`
3. Database transactions can be rolled back if done immediately
4. Always keep recent backups!

For detailed database schema, see: `app/models/` directory

---
