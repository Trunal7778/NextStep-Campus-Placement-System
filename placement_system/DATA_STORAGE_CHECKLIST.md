# Data Storage Quick Checklist

## 📍 Where Are Your Files?

Base Path: `c:\Users\Trunal\OneDrive\Desktop\job\placement_system\`

---

## ✅ Storage Locations Checklist

### **CRITICAL FILES** (Must Exist)
- [ ] `instance/placement.db` - Main database (1-10 MB)
- [ ] `.env` - Configuration file (keep secure!)
- [ ] `app/` - Application code folder
- [ ] `templates/` - HTML templates folder
- [ ] `static/` - CSS/JS files folder

### **DATA FOLDERS**
- [ ] `instance/resumes/` - Student resume uploads (5 MB each)
- [ ] `logs/` - Application logs (auto-rotating)

### **OPTIONAL FOLDERS**
- [ ] `tests/` - Test files
- [ ] `scripts/` - Utility scripts
- [ ] `k8s/` - Kubernetes configs (if using)

---

## 📊 DATABASE TABLES (10 Tables in SQLite)

| # | Table Name | Data Inside |
|---|------------|-------------|
| 1 | `user` | ✓ All user accounts (students, companies, admins) |
| 2 | `student_profile` | ✓ All student academic & personal info |
| 3 | `company_profile` | ✓ All company details & info |
| 4 | `job` | ✓ Job postings |
| 5 | `application` | ✓ Job applications |
| 6 | `placement` | ✓ Placement records |
| 7 | `notification` | ✓ Messages & notifications |
| 8 | `student_skill` | ✓ Skills mapping |
| 9 | `audit_log` | ✓ Admin activity logs |
| 10 | `application_history` | ✓ Application status history |

---

## 🗂️ File Organization

```
MAIN DATABASE FILE
│
└─ instance/placement.db (Single SQLite file = All 10 tables)
   Contains: Users, Students, Companies, Jobs, Applications, Placements, etc.
```

```
UPLOADED FILES
│
└─ instance/resumes/ (Folder)
   ├─ resume_1.pdf
   ├─ resume_2.docx
   ├─ resume_3.pdf
   └─ ... (max 5 MB each)
```

```
LOG FILES
│
└─ logs/ (Folder)
   ├─ security_audit.log (Who did what & when)
   ├─ application.log (Errors & system info)
   └─ access.log (HTTP requests)
```

```
CONFIGURATION
│
└─ .env (Single file)
   Database location, passwords, settings
```

---

## 🎯 Quick Lookup

**"Where is student data?"**
→ `instance/placement.db` → Table: `student_profile`

**"Where are company details?"**
→ `instance/placement.db` → Table: `company_profile`

**"Where are job applications?"**
→ `instance/placement.db` → Table: `application`

**"Where are placements stored?"**
→ `instance/placement.db` → Table: `placement`

**"Where are student resumes?"**
→ `instance/resumes/` folder

**"Where are system logs?"**
→ `logs/` folder

**"Where is database configuration?"**
→ `.env` file

**"Where are admin actions logged?"**
→ `logs/security_audit.log`

---

## 💾 Data Backup Checklist

### Daily Backup
- [ ] Copy `instance/placement.db` to backup location
- [ ] Verify file size is > 0 bytes
- [ ] Store in external drive or cloud

### Weekly Backup
- [ ] Zip `instance/resumes/` folder
- [ ] Store with date: `resumes_2026-01-01.zip`

### Monthly Backup
- [ ] Full system backup of entire project folder
- [ ] Compress to `.zip` file
- [ ] Store in secure location

### Archive Old Data
- [ ] Archive logs > 30 days old
- [ ] Compress old backups
- [ ] Keep for compliance (1-3 years)

---

## 🔒 Security Checklist

### File Permissions
- [ ] `.env` file: Read-only for app
- [ ] `instance/placement.db`: Read-write for app
- [ ] `instance/resumes/`: App upload directory
- [ ] `logs/`: App write directory

### Access Control
- [ ] `.env` NOT committed to Git
- [ ] Database backups encrypted
- [ ] Resumes scanned for viruses
- [ ] Logs retained for auditing

### Configuration
- [ ] Database password in `.env` (not hardcoded)
- [ ] Secret key in `.env` (not in code)
- [ ] Upload folder path in `.env`

---

## 📈 Size Monitoring

### Check Database Size
```powershell
(Get-Item instance/placement.db).Length / 1MB  # Size in MB
```

### Check Resumes Folder Size
```powershell
(Get-ChildItem instance/resumes/ -Recurse | 
  Measure-Object -Property Length -Sum).Sum / 1MB
```

### Check Log Files Size
```powershell
(Get-ChildItem logs/ -Recurse | 
  Measure-Object -Property Length -Sum).Sum / 1MB
```

### Expected Sizes
- Database: 1-10 MB
- Resumes: 100-500 MB (with 50-100 students)
- Logs: 10-50 MB/year
- Total: 200 MB - 1 GB

---

## 🚀 Accessing Your Data

### Option 1: SQLite Command Line
```bash
sqlite3 instance/placement.db
sqlite> SELECT * FROM student_profile;
sqlite> .exit
```

### Option 2: SQLite Browser
1. Download: https://sqlitebrowser.org
2. Open: `instance/placement.db`
3. Browse tables
4. Run SQL queries
5. Export data

### Option 3: Python Script
```python
import sqlite3
conn = sqlite3.connect('instance/placement.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM student_profile')
data = cursor.fetchall()
```

### Option 4: Admin Dashboard
1. Login to web application
2. Go to Admin Dashboard
3. View reports and analytics
4. Export data as CSV/PDF

---

## ⚠️ Important Notes

1. **Never delete `instance/placement.db`** without backup
2. **Keep `.env` file secure** (contains passwords)
3. **Backup regularly** to prevent data loss
4. **Check logs** periodically for errors
5. **Monitor disk space** for growth
6. **Archive old data** annually
7. **Test backups** by restoring to test system

---

## 🆘 Troubleshooting

### Database is Empty
→ Delete `instance/placement.db`
→ Restart app
→ Database will auto-create with schema

### Can't Find Resumes
→ Check: `instance/resumes/` folder exists
→ File naming: `resume_[userid].[ext]`
→ Check file permissions

### Logs Growing Too Large
→ Logs auto-rotate at 10 MB
→ Archive files older than 30 days
→ Delete unnecessary logs

### Database File Corrupted
→ Restore from backup
→ Or delete and recreate (lose data)
→ Always maintain recent backups

---

## 📞 Support Resources

- **Full Guide:** `DATA_STORAGE_GUIDE.md`
- **Database Schema:** `DATABASE_TABLES_GUIDE.md`
- **Quick Reference:** `DATA_STORAGE_QUICK_REFERENCE.md`
- **Complete Summary:** `WHERE_DATA_IS_STORED.md`

---

## ✅ Verification Checklist

After starting the app, verify:
- [ ] `instance/placement.db` exists and is > 100 KB
- [ ] `instance/resumes/` folder exists
- [ ] `logs/` folder exists with log files
- [ ] `.env` file exists with configuration
- [ ] Can login to admin dashboard
- [ ] Can view student/company data
- [ ] Can upload and download resumes
- [ ] Logs are being written

---

## 🎯 Summary

**All your data is stored in just a few locations:**

1. **Database** → `instance/placement.db` (Main file)
2. **Resumes** → `instance/resumes/` (Folder)
3. **Logs** → `logs/` (Folder)
4. **Config** → `.env` (File)

**Everything is automatic** - data saves as you use the system!

---
