# Data Storage - Quick Reference Card

## 🗂️ Where Your Data Goes

### 📍 Main Database (Single File)
```
📁 instance/placement.db
   └─ SQLite database file (~1-10 MB)
   └─ Contains ALL user, job, application, placement data
   └─ Auto-backed up when you export data
```

### 📍 Student Resumes (Folder)
```
📁 instance/resumes/
   ├─ resume_1.pdf
   ├─ resume_2.docx
   └─ ... (max 5 MB each, PDF/DOC/DOCX only)
```

### 📍 Application Logs (Folder)
```
📁 logs/
   ├─ security_audit.log    (Who did what & when)
   ├─ application.log       (System errors & info)
   └─ access.log           (HTTP requests)
```

### 📍 Configuration (File)
```
📄 .env
   ├─ Database location
   ├─ Admin credentials
   ├─ Upload folder path
   └─ Secret keys (KEEP SECURE!)
```

---

## 📊 What Data is Stored Where

### Student Registration Data
```
Location: instance/placement.db → student_profile table

Stored Fields:
✓ Phone number
✓ University/College name
✓ Degree (B.Tech, B.Sc, etc.)
✓ Branch (CSE, ECE, ME, etc.)
✓ Current year (1-5)
✓ Current CGPA
✓ 10th grade percentage & board
✓ 12th grade percentage & board
✓ Work authorization status
✓ Relocation preference
✓ Technical skills
✓ Soft skills
✓ Resume filename (actual file in instance/resumes/)
```

### Company Registration Data
```
Location: instance/placement.db → company_profile table

Stored Fields:
✓ Legal company name
✓ Contact person email & phone
✓ Company type (Product/Services/Startup/MNC)
✓ Industry (IT/Finance/Healthcare/etc.)
✓ HQ country & state
✓ Default job locations
✓ Work model (Onsite/Hybrid/Remote)
✓ Registration ID (GST/VAT/EIN)
✓ Website URL
✓ Company description
✓ Verification status
```

### Job Postings
```
Location: instance/placement.db → job table

Stored Fields:
✓ Job title
✓ Job description
✓ Required skills
✓ Minimum CGPA
✓ Location
✓ Salary range
✓ Eligible years
✓ Posting & deadline dates
```

### Applications & Placements
```
Location: instance/placement.db → application & placement tables

Stored Fields:
✓ Student ID & Job ID
✓ Application status
✓ Interview dates
✓ Offer details
✓ Salary & position
✓ Interview feedback
```

---

## 🔐 Data Security

| Aspect | Protection |
|--------|-----------|
| Passwords | PBKDF2+SHA256 hashing |
| Sessions | Encrypted cookies (24 hr expiry) |
| Database | SQLite file permissions |
| Resumes | File access via authenticated users only |
| Logs | Audit trail of all actions |
| Config | .env file (never commit to Git) |

---

## 📁 Complete File Structure

```
c:\Users\Trunal\OneDrive\Desktop\job\placement_system\
│
├── 📄 instance/
│   ├── 📊 placement.db          ← MAIN DATABASE
│   └── 📂 resumes/              ← STUDENT RESUMES
│
├── 📄 logs/                     ← APPLICATION LOGS
│   ├── security_audit.log
│   ├── application.log
│   └── access.log
│
├── 📄 .env                      ← CONFIGURATION (SECURE)
│
├── 📄 app/                      ← APPLICATION CODE
│   ├── models/                  (Database models)
│   ├── services/                (Business logic)
│   └── routes/                  (API endpoints)
│
├── 📄 static/                   ← FRONTEND FILES
│   ├── css/                     (Stylesheets)
│   └── js/                      (JavaScript)
│
├── 📄 templates/                ← HTML PAGES
│   ├── auth/                    (Login/Register)
│   ├── student/                 (Student dashboard)
│   ├── company/                 (Company dashboard)
│   └── admin/                   (Admin dashboard)
│
└── 📄 tests/                    ← TEST FILES
```

---

## 🔍 Quick Lookup: Where is My Data?

### "I want to see student information"
→ Open `instance/placement.db` with SQLite browser
→ Go to `student_profile` table
→ Query: `SELECT * FROM student_profile;`

### "I want to download/backup my data"
→ Copy `instance/placement.db` file
→ Zip `instance/resumes/` folder
→ Keep in backup location

### "I want to export reports"
→ Admin Dashboard → Reports section
→ Download CSV/Excel files

### "I want to see what happened when"
→ Open `logs/security_audit.log`
→ Shows all login, approval, deletion events

### "Where are uploaded resumes?"
→ Open `instance/resumes/` folder
→ Files named: `resume_[user_id].pdf`

### "How is sensitive data protected?"
→ View `app/models/` for encryption
→ Passwords hashed in database
→ Sessions encrypted in cookies
→ HTTPS in production

---

## ⚡ Quick Commands

### Check database size
```powershell
(Get-Item instance/placement.db).Length / 1MB  # Size in MB
```

### Check resumes folder size
```powershell
(Get-ChildItem instance/resumes/ -Recurse | Measure-Object -Property Length -Sum).Sum / 1MB
```

### View recent logs
```powershell
Get-Content logs/security_audit.log -Tail 20  # Last 20 entries
```

### View configuration
```powershell
Get-Content .env  # All settings
```

---

## 📋 Database Tables Summary

| Table | Records | Purpose |
|-------|---------|---------|
| user | 100-1000 | All accounts |
| student_profile | 100-500 | Student details |
| company_profile | 10-100 | Company details |
| job | 50-500 | Job postings |
| application | 100-10000 | Job applications |
| placement | 10-500 | Successful placements |
| notification | 100-1000 | Messages |
| audit_log | 1000+ | Admin actions |
| student_skill | 100-1000 | Skills mapping |
| application_history | 100-5000 | Status changes |

---

## ⚠️ Important Notes

1. **NEVER delete `instance/placement.db`** without backup
2. **Keep `.env` file secure** (contains passwords)
3. **Backup daily** in production
4. **Logs auto-rotate** at 10 MB to save space
5. **Sessions expire** after 24 hours
6. **Resumes limited** to 5 MB each

---

## 🚀 Data Access Levels

| Role | Can See |
|------|---------|
| Student | Only their own data |
| Company | Their jobs & applications |
| Admin | All data + audit logs |

---

## 💾 Recommended Backup Strategy

```
Daily:  Backup database (placement.db)
Weekly: Backup resumes folder
Monthly: Full system backup
Yearly: Archive old data
```

---

## 🆘 Need to Access Your Data?

**Full Guide:** See `DATA_STORAGE_GUIDE.md`
**Database Schema:** See `DATABASE_TABLES_GUIDE.md`
**Configuration:** See `.env` file
**Logs:** Check `logs/` directory

---
