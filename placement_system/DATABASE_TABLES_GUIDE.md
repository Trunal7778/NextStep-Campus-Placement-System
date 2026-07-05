# Database Tables & Data Structure

## 📊 Complete Database Schema

Your SQLite database (`instance/placement.db`) contains 10 main tables:

---

## 1. **USER** Table
**Purpose:** Stores all user accounts (students, companies, admins)

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Unique user ID |
| name | String | Full name |
| email | String | Email address |
| password_hash | String | Hashed password (PBKDF2) |
| role | String | 'student', 'company', or 'admin' |
| approved | Boolean | Whether approved by admin |
| is_active | Boolean | Account active/blocked status |
| created_at | DateTime | Registration timestamp |
| updated_at | DateTime | Last update timestamp |

**Example:**
```
id=1, name="Rahul Kumar", email="rahul@example.com", role="student"
id=2, name="Tech Corp", email="hr@techcorp.com", role="company"
id=3, name="Admin User", email="admin@university.edu", role="admin"
```

---

## 2. **STUDENT_PROFILE** Table
**Purpose:** Stores detailed student academic and personal information

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Profile ID |
| user_id | Integer | Foreign key to user table |
| phone | String | 10-digit phone number |
| university | String | University/College name |
| degree | String | B.Tech, B.Sc, M.Tech, etc. |
| branch | String | CSE, ECE, ME, etc. |
| year | Integer | Current year (1-5) |
| cgpa | Float | Current CGPA (0-10) |
| graduation_year | Integer | Expected graduation year |
| percentage_10th | Float | 10th grade percentage |
| board_10th | String | CBSE, ICSE, State Board, etc. |
| year_10th | Integer | Year of 10th exam |
| percentage_12th | Float | 12th grade percentage |
| board_12th | String | CBSE, ICSE, State Board, etc. |
| year_12th | Integer | Year of 12th exam |
| work_authorization | String | Indian Citizen, Visa eligible, etc. |
| relocation_preference | String | Any, Same City, Limited |
| skills | String | Comma-separated technical skills |
| soft_skills | String | Comma-separated soft skills |
| resume_filename | String | Uploaded resume file name |
| placement_status | String | Not Placed, Placed, etc. |
| active_backlogs | Integer | Number of active backlogs |
| created_at | DateTime | Profile creation timestamp |
| updated_at | DateTime | Last update timestamp |

**Example:**
```
id=1, user_id=1, phone="9876543210", university="IIT Delhi", 
degree="B.Tech", branch="CSE", year=3, cgpa=8.5, 
percentage_10th=95, board_10th="CBSE", year_10th=2018,
percentage_12th=94, board_12th="CBSE", year_12th=2020,
skills="Python, Java, SQL, React", resume_filename="resume_1.pdf"
```

---

## 3. **COMPANY_PROFILE** Table
**Purpose:** Stores company information and recruitment details

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Profile ID |
| user_id | Integer | Foreign key to user table |
| phone | String | Company phone |
| company_name | String | Legal company name |
| contact_person_email | String | Primary contact email |
| company_type | String | Product, Services, Startup, MNC |
| industry | String | IT, Finance, Healthcare, etc. |
| hq_country | String | Headquarters country |
| hq_state | String | Headquarters state/region |
| domain_verified | Boolean | Domain verification status |
| registration_id | String | GST/VAT/EIN number |
| default_job_location | String | Default job location(s) |
| work_model | String | Onsite, Hybrid, Remote |
| terms_accepted | Boolean | Terms acceptance |
| website | String | Company website URL |
| description | String | Company description |
| status | String | 'pending', 'approved', 'blocked' |
| created_at | DateTime | Registration timestamp |
| updated_at | DateTime | Last update timestamp |

**Example:**
```
id=1, user_id=2, phone="8765432109", company_name="Tech Solutions Pvt Ltd",
contact_person_email="john@techsolutions.com", company_type="Product",
industry="IT", hq_country="India", hq_state="Bangalore",
default_job_location="Bangalore, Pune", work_model="Hybrid",
registration_id="GST27AABCT1234H1Z0", status="approved"
```

---

## 4. **JOB** Table
**Purpose:** Stores job postings from companies

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Job ID |
| company_id | Integer | Foreign key to company_profile |
| job_title | String | Job title |
| job_description | String | Full job description |
| required_skills | String | Required skills (comma-separated) |
| min_cgpa | Float | Minimum CGPA required |
| location | String | Job location |
| salary_range | String | Salary range (e.g., "5-8 LPA") |
| eligible_years | String | Eligible years (e.g., "3,4,5") |
| job_type | String | Full-time, Internship, Contract |
| posted_date | DateTime | Job posting date |
| application_deadline | DateTime | Application deadline |
| status | String | 'open', 'closed', 'filled' |

**Example:**
```
id=1, company_id=1, job_title="Senior Developer", required_skills="Python, Django",
min_cgpa=7.0, location="Bangalore", salary_range="8-12 LPA",
eligible_years="3,4,5", job_type="Full-time", status="open"
```

---

## 5. **APPLICATION** Table
**Purpose:** Stores student job applications

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Application ID |
| student_id | Integer | Foreign key to student_profile |
| job_id | Integer | Foreign key to job |
| applied_date | DateTime | Application date/time |
| status | String | 'pending', 'shortlisted', 'rejected', 'accepted' |
| rating | Float | Application rating (0-5) |
| notes | String | Company notes on application |
| interview_date | DateTime | Scheduled interview date |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last update timestamp |

**Example:**
```
id=1, student_id=1, job_id=1, applied_date="2026-01-01 10:30",
status="pending", interview_date="2026-01-15 14:00"
```

---

## 6. **PLACEMENT** Table
**Purpose:** Stores successful placements

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Placement ID |
| student_id | Integer | Foreign key to student_profile |
| company_id | Integer | Foreign key to company_profile |
| job_id | Integer | Foreign key to job |
| salary | Float | Offered salary |
| position | String | Position offered |
| offer_date | DateTime | Offer date |
| joining_date | DateTime | Joining date |
| status | String | 'Placed', 'Offer Accepted', etc. |
| created_at | DateTime | Creation timestamp |

**Example:**
```
id=1, student_id=1, company_id=1, job_id=1, salary=850000,
position="Software Engineer", offer_date="2026-01-10",
joining_date="2026-06-01", status="Placed"
```

---

## 7. **STUDENT_SKILL** Table
**Purpose:** Maps skills to students for better search and filtering

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Skill ID |
| student_id | Integer | Foreign key to student |
| skill_name | String | Skill name (e.g., "Python") |
| proficiency | String | 'Beginner', 'Intermediate', 'Expert' |
| years_experience | Integer | Years of experience |

**Example:**
```
id=1, student_id=1, skill_name="Python", proficiency="Expert", years_experience=2
id=2, student_id=1, skill_name="Django", proficiency="Intermediate", years_experience=1
```

---

## 8. **NOTIFICATION** Table
**Purpose:** Stores messages and notifications

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Notification ID |
| recipient_id | Integer | User who receives notification |
| sender_id | Integer | User who sends notification |
| message | String | Notification message |
| type | String | 'info', 'warning', 'success', 'error' |
| is_read | Boolean | Read status |
| created_at | DateTime | Creation timestamp |

**Example:**
```
id=1, recipient_id=1, sender_id=2, message="Your application was shortlisted",
type="success", is_read=False
```

---

## 9. **AUDIT_LOG** Table
**Purpose:** Security audit trail of all admin actions

| Column | Type | Content |
|--------|------|---------|
| id | Integer | Log ID |
| admin_id | Integer | Admin who performed action |
| action | String | Action description |
| target_type | String | 'User', 'Job', 'Application', etc. |
| target_id | Integer | ID of affected record |
| details | String | Additional details |
| timestamp | DateTime | When action occurred |

**Example:**
```
id=1, admin_id=3, action="Approved Company", target_type="company", 
target_id=1, timestamp="2026-01-01 12:00"
```

---

## 10. **APPLICATION_HISTORY** Table
**Purpose:** Tracks status changes of applications

| Column | Type | Content |
|--------|------|---------|
| id | Integer | History ID |
| application_id | Integer | Foreign key to application |
| old_status | String | Previous status |
| new_status | String | New status |
| changed_by | Integer | User who made change |
| changed_at | DateTime | When change occurred |
| notes | String | Reason for change |

**Example:**
```
id=1, application_id=1, old_status="pending", new_status="shortlisted",
changed_by=2, changed_at="2026-01-05 10:00", notes="Good technical skills"
```

---

## 🔍 How to Query the Database

### View all students:
```sql
SELECT id, name, email, role FROM user WHERE role='student';
```

### View student profile with academic details:
```sql
SELECT u.name, u.email, s.phone, s.university, s.degree, s.branch, 
       s.year, s.cgpa, s.percentage_10th, s.percentage_12th 
FROM user u 
JOIN student_profile s ON u.id = s.user_id;
```

### View all job applications:
```sql
SELECT u.name as student, j.job_title, a.status, a.applied_date 
FROM application a 
JOIN student_profile sp ON a.student_id = sp.id 
JOIN user u ON sp.user_id = u.id 
JOIN job j ON a.job_id = j.id;
```

### View placements:
```sql
SELECT u.name, c.company_name, p.salary, p.position, p.joining_date 
FROM placement p 
JOIN student_profile sp ON p.student_id = sp.id 
JOIN user u ON sp.user_id = u.id 
JOIN company_profile c ON p.company_id = c.id;
```

---

## 📈 Data Growth Estimate

| Data Type | Growth Rate | Typical Size |
|-----------|------------|--------------|
| Students (1000) | +100/month | 200 KB |
| Companies (100) | +10/month | 50 KB |
| Jobs (500) | +50/month | 150 KB |
| Applications (10000) | +1000/month | 500 KB |
| Placements (500) | +50/month | 100 KB |
| Audit logs | +1000/day | 10-50 MB/year |
| Resumes | ~5 MB each | 5000 MB (1000 resumes) |

**Total Database Size:** 1-10 MB (without resumes)  
**Total Resumes Size:** 5-50 GB (depending on uploads)

---

## 💾 Backup Recommendations

1. **Daily backup of database:**
   ```bash
   cp instance/placement.db backup/placement_$(date +%Y-%m-%d).db
   ```

2. **Weekly backup of resumes:**
   ```bash
   zip -r backup/resumes_$(date +%Y-%m-%d).zip instance/resumes/
   ```

3. **Monthly backup of entire app:**
   ```bash
   zip -r backup/placement_system_$(date +%Y-%m-%d).zip .
   ```

---

All your data is automatically saved to the database and files are stored in the folders mentioned above!
