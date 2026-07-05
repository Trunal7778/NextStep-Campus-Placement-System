# Complete Data Storage Summary

## ✅ Quick Answer: Where Are All Your Data?

### **MAIN DATABASE** 📊
```
Location: c:\Users\Trunal\OneDrive\Desktop\job\placement_system\instance\placement.db
Type: SQLite Database
Size: 1-10 MB
Contains: Everything below
```

---

## 📍 Detailed Storage Breakdown

### 1️⃣ **STUDENT INFORMATION**
**Stored In:** `instance/placement.db` → `student_profile` table

```
Information Stored:
├─ Name, Email, Phone (from user table)
├─ University, Degree, Branch
├─ Year (1-5), CGPA
├─ 10th Grade: Percentage, Board, Year
├─ 12th Grade: Percentage, Board, Year
├─ Work Authorization Status
├─ Relocation Preference
├─ Technical Skills
├─ Soft Skills
├─ Resume Filename (actual file in instance/resumes/)
└─ Placement Status
```

**Who Can See?**
- ✓ Student (their own data)
- ✓ Companies (if student applied)
- ✓ Admin (all data)

---

### 2️⃣ **COMPANY INFORMATION**
**Stored In:** `instance/placement.db` → `company_profile` table

```
Information Stored:
├─ Legal Company Name
├─ Contact Person Name & Email & Phone
├─ Company Type (Product/Services/Startup/MNC)
├─ Industry (IT/Finance/Healthcare/etc)
├─ Headquarters Country & State
├─ Default Job Locations
├─ Work Model (Onsite/Hybrid/Remote)
├─ Registration ID (GST/VAT/EIN)
├─ Website URL
├─ Company Description
├─ Domain Verification Status
└─ Approval Status (Pending/Approved/Blocked)
```

**Who Can See?**
- ✓ Company (their own data)
- ✓ Students (company info when browsing jobs)
- ✓ Admin (all data)

---

### 3️⃣ **JOB POSTINGS**
**Stored In:** `instance/placement.db` → `job` table

```
Information Stored:
├─ Job Title & Description
├─ Required Skills
├─ Minimum CGPA
├─ Location & Work Model
├─ Salary Range
├─ Eligible Years (1-5)
├─ Posting & Deadline Dates
└─ Job Status (Open/Closed/Filled)
```

**Who Can See?**
- ✓ All Students (public jobs)
- ✓ Company (their posted jobs)
- ✓ Admin (all jobs)

---

### 4️⃣ **APPLICATIONS & PLACEMENTS**
**Stored In:** `instance/placement.db` → `application` & `placement` tables

```
Application Data:
├─ Student ID & Job ID
├─ Application Date
├─ Status (Pending/Shortlisted/Rejected/Accepted)
├─ Company Rating & Notes
├─ Interview Date & Feedback
└─ Updated Timestamp

Placement Data:
├─ Student & Company & Job IDs
├─ Offered Salary & Position
├─ Offer Date & Joining Date
├─ Placement Status
└─ Created Timestamp
```

**Who Can See?**
- ✓ Student (their applications/placements)
- ✓ Company (applications they received)
- ✓ Admin (all data)

---

### 5️⃣ **UPLOADED RESUMES**
**Stored In:** `instance/resumes/` folder

```
File Organization:
├─ resume_1.pdf (User 1's resume)
├─ resume_2.docx (User 2's resume)
├─ resume_3.pdf (User 3's resume)
└─ ... etc

Specifications:
├─ Max Size: 5 MB per file
├─ Formats: PDF, DOC, DOCX only
├─ Auto-named: resume_[userid].[extension]
└─ Access: Authenticated users only
```

**Storage Path:** `c:\Users\Trunal\OneDrive\Desktop\job\placement_system\instance\resumes\`

---

### 6️⃣ **ACTIVITY LOGS**
**Stored In:** `logs/` folder

```
Log Files:
├─ security_audit.log
│  └─ Login/logout events
│  └─ User approvals/blocks
│  └─ Admin actions
│  └─ Data modifications
│
├─ application.log
│  └─ System errors
│  └─ Database queries
│  └─ API responses
│
└─ access.log
   └─ HTTP requests
   └─ Page views
   └─ API calls

Features:
├─ Auto-rotate at 10 MB
├─ Keep 10 backup versions
└─ Timestamp on every entry
```

**Storage Path:** `c:\Users\Trunal\OneDrive\Desktop\job\placement_system\logs\`

---

### 7️⃣ **CONFIGURATION**
**Stored In:** `.env` file

```
Configuration Data:
├─ Database Location
├─ Admin Credentials
├─ Secret Key (for sessions)
├─ Upload Folder Path
├─ Max File Size
├─ Email Settings
├─ Server Settings
└─ Feature Flags

⚠️ SECURITY: Keep this file PRIVATE!
Never commit to Git or share publicly!
```

**Storage Path:** `c:\Users\Trunal\OneDrive\Desktop\job\placement_system\.env`

---

## 🗃️ Database Tables (10 Tables Total)

| # | Table Name | Purpose | Records |
|---|------------|---------|---------|
| 1 | `user` | All accounts | 100-1000 |
| 2 | `student_profile` | Student details | 100-500 |
| 3 | `company_profile` | Company details | 10-100 |
| 4 | `job` | Job postings | 50-500 |
| 5 | `application` | Job applications | 100-10000 |
| 6 | `placement` | Placements | 10-500 |
| 7 | `notification` | Messages | 100-1000 |
| 8 | `student_skill` | Skills mapping | 100-1000 |
| 9 | `audit_log` | Admin actions | 1000+ |
| 10 | `application_history` | Status history | 100-5000 |

---

## 📁 Complete Directory Tree

```
placement_system/
│
├── 📊 MAIN DATABASE
│   └── instance/
│       ├── placement.db           ← ALL DATA STORED HERE
│       └── resumes/               ← STUDENT RESUMES
│           ├── resume_1.pdf
│           ├── resume_2.docx
│           └── ...
│
├── 📋 LOGS
│   └── logs/
│       ├── security_audit.log     ← WHO DID WHAT & WHEN
│       ├── application.log        ← ERRORS & INFO
│       └── access.log            ← HTTP REQUESTS
│
├── ⚙️ CONFIGURATION
│   ├── .env                       ← DATABASE & SETTINGS
│   └── .env.example               ← TEMPLATE
│
├── 💻 APPLICATION CODE
│   └── app/
│       ├── models/                ← DATABASE DEFINITIONS
│       ├── services/              ← BUSINESS LOGIC
│       ├── routes/                ← API ENDPOINTS
│       └── config.py              ← CONFIGURATION
│
├── 🎨 FRONTEND
│   ├── static/                    ← CSS, JS, IMAGES
│   │   ├── css/
│   │   └── js/
│   └── templates/                 ← HTML PAGES
│       ├── auth/
│       ├── student/
│       ├── company/
│       └── admin/
│
└── 🧪 TESTING
    └── tests/                     ← TEST FILES
```

---

## 🔍 How to Access Data

### View Student Data:
```
Open: instance/placement.db
Table: student_profile
Query: SELECT * FROM student_profile;
```

### View Company Data:
```
Open: instance/placement.db
Table: company_profile
Query: SELECT * FROM company_profile;
```

### View All Applications:
```
Open: instance/placement.db
Table: application
Query: SELECT * FROM application;
```

### View Audit Logs:
```
Open: logs/security_audit.log
```

### View Resumes:
```
Open: instance/resumes/ folder
Files: resume_[userid].[ext]
```

---

## 💾 Backup Recommendations

**Daily:**
```
Copy: instance/placement.db
To: D:\Backups\placement_db_$(date).db
```

**Weekly:**
```
Zip: instance/resumes/
To: D:\Backups\resumes_$(date).zip
```

**Monthly:**
```
Zip: Entire project folder
To: D:\Backups\placement_system_$(date).zip
```

---

## 🔐 Data Security

```
Passwords    → PBKDF2+SHA256 hashed
Sessions     → Encrypted cookies (24 hr expiry)
Database     → SQLite with file permissions
Resumes      → Access restricted to authenticated users
Logs         → Audit trail for all actions
Config       → .env file (never shared)
Backups      → Keep offline/cloud storage
```

---

## 📊 Typical Database Size

| Type | Single Record | 1000 Records | 10000 Records |
|------|---------------|--------------|---------------|
| Students | 0.2 KB | 200 KB | 2 MB |
| Companies | 0.5 KB | 500 KB | 5 MB |
| Jobs | 0.3 KB | 300 KB | 3 MB |
| Applications | 0.1 KB | 100 KB | 1 MB |

**Total Database:** 1-10 MB (without resumes)
**Resumes:** 5 MB × number of students

---

## ✅ Checklist: What's Stored Where

- ✓ **Student Registration Data** → `student_profile` table
- ✓ **Company Registration Data** → `company_profile` table
- ✓ **Job Postings** → `job` table
- ✓ **Applications** → `application` table
- ✓ **Placements** → `placement` table
- ✓ **Student Resumes** → `instance/resumes/` folder
- ✓ **User Accounts** → `user` table
- ✓ **Notifications** → `notification` table
- ✓ **Skills Data** → `student_skill` table
- ✓ **Activity Logs** → `logs/` folder
- ✓ **Admin Logs** → `audit_log` table
- ✓ **Configuration** → `.env` file

---

## 🎯 Summary

| Item | Location | Format | Size |
|------|----------|--------|------|
| **All User Data** | instance/placement.db | SQLite | 1-10 MB |
| **Student Resumes** | instance/resumes/ | PDF/DOC | 5 MB each |
| **System Logs** | logs/ | Text | 10-50 MB/year |
| **Configuration** | .env | Text | < 1 KB |
| **Frontend** | static/ + templates/ | CSS/JS/HTML | ~5 MB |

---

## 🚀 Getting Started with Your Data

1. **View Database:** Use SQLite Browser or command line
2. **Backup Data:** Copy `instance/placement.db` daily
3. **Check Logs:** Open `logs/security_audit.log` for activity
4. **Access Configuration:** Edit `.env` for settings
5. **Download Resumes:** Access files in `instance/resumes/`

---

**All your data is safe, secure, and automatically saved!**

For detailed information:
- Database schema → See `DATABASE_TABLES_GUIDE.md`
- Complete guide → See `DATA_STORAGE_GUIDE.md`
- Quick reference → See `DATA_STORAGE_QUICK_REFERENCE.md`
