#!/usr/bin/env python3
"""
College Placement Management System - Project Report Generator
Generates a comprehensive PDF report explaining the system's capabilities role-wise
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from datetime import datetime
import os

class PlacementSystemReport:
    def __init__(self, filename="College_Placement_System_Report.pdf"):
        self.filename = filename
        self.doc = SimpleDocTemplate(filename, pagesize=letter,
                                     rightMargin=72, leftMargin=72,
                                     topMargin=72, bottomMargin=72)
        self.elements = []
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()

    def _create_custom_styles(self):
        """Create custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#0D6EFD'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='Subtitle',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.grey,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Oblique'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#0D6EFD'),
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        # Subsection header
        self.styles.add(ParagraphStyle(
            name='SubsectionHeader',
            parent=self.styles['Heading3'],
            fontSize=13,
            textColor=colors.HexColor('#28a745'),
            spaceAfter=10,
            spaceBefore=15,
            fontName='Helvetica-Bold'
        ))
        
        # Feature text
        self.styles.add(ParagraphStyle(
            name='FeatureText',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            leftIndent=20,
            fontName='Helvetica'
        ))
        
        # Body text
        self.styles.add(ParagraphStyle(
            name='CustomBodyText',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            alignment=TA_JUSTIFY,
            fontName='Helvetica'
        ))

    def add_cover_page(self):
        """Add cover page"""
        # Title
        title = Paragraph("🎓 College Placement<br/>Management System", self.styles['CustomTitle'])
        self.elements.append(title)
        self.elements.append(Spacer(1, 0.3*inch))
        
        # Subtitle
        subtitle = Paragraph("Comprehensive Feature Documentation", self.styles['Subtitle'])
        self.elements.append(subtitle)
        self.elements.append(Spacer(1, 0.2*inch))
        
        subtitle2 = Paragraph("Role-Wise System Capabilities Report", self.styles['Subtitle'])
        self.elements.append(subtitle2)
        self.elements.append(Spacer(1, 1*inch))
        
        # System Overview Box
        overview_data = [
            ['Platform', 'Web-Based Placement Management System'],
            ['Technology', 'Flask 3.1 + PostgreSQL + Redis'],
            ['Architecture', 'Microservices with Role-Based Access Control'],
            ['Roles', 'Student, Company (HR), Administrator, Public'],
            ['Report Date', datetime.now().strftime('%B %d, %Y')],
            ['Version', '2.0']
        ]
        
        overview_table = Table(overview_data, colWidths=[2*inch, 4*inch])
        overview_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#0D6EFD')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        self.elements.append(overview_table)
        self.elements.append(Spacer(1, 1*inch))
        
        # Key Highlights
        highlights = Paragraph("""
            <b>Key Highlights:</b><br/>
            ✓ Complete placement lifecycle management<br/>
            ✓ Role-based access control with 4 user types<br/>
            ✓ 60+ administrative features<br/>
            ✓ Real-time application tracking<br/>
            ✓ Advanced analytics and reporting<br/>
            ✓ Secure authentication and audit logging
        """, self.styles['CustomBodyText'])
        self.elements.append(highlights)
        
        self.elements.append(PageBreak())

    def add_executive_summary(self):
        """Add executive summary"""
        self.elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        summary_text = """
        The College Placement Management System is a comprehensive web-based platform designed to 
        streamline and automate the entire campus recruitment process. Built with modern technologies 
        (Flask 3.1, PostgreSQL, Redis) and following industry best practices, the system serves as a 
        central hub connecting students, companies, and administrative staff.
        """
        self.elements.append(Paragraph(summary_text, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        summary_text2 = """
        The system implements role-based access control (RBAC) with four distinct user types, each 
        with tailored features and workflows. From student profile management and job applications to 
        company recruitment workflows and administrative oversight, every aspect of campus placement 
        is digitized and automated.
        """
        self.elements.append(Paragraph(summary_text2, self.styles['CustomBodyText']))
        
        # Statistics Table
        stats_data = [
            ['Metric', 'Count'],
            ['Total Features', '140+'],
            ['User Roles', '4'],
            ['Student Features', '35+'],
            ['Company Features', '40+'],
            ['Admin Features', '60+'],
            ['API Endpoints', '90+'],
            ['Database Tables', '15+'],
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0D6EFD')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ]))
        
        self.elements.append(Spacer(1, 0.3*inch))
        self.elements.append(stats_table)
        self.elements.append(PageBreak())

    def add_student_role(self):
        """Add Student role features"""
        self.elements.append(Paragraph("Role 1: STUDENT", self.styles['SectionHeader']))
        
        intro = """
        Students are the primary beneficiaries of the placement system. They can create profiles, 
        manage their academic and skill information, search and apply for jobs, and track their 
        application status throughout the recruitment process.
        """
        self.elements.append(Paragraph(intro, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Authentication & Account Management
        self.elements.append(Paragraph("Authentication & Account Management", self.styles['SubsectionHeader']))
        
        auth_features = [
            "• Student registration with mandatory fields (name, email, roll number, degree, branch, CGPA)",
            "• Secure login/logout with session management",
            "• Password reset via email verification tokens",
            "• Profile viewing with complete academic information",
            "• Profile editing for personal, education, and contact details",
            "• Account must be approved by admin before full access",
        ]
        
        for feature in auth_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Job Discovery & Applications
        self.elements.append(Paragraph("Job Discovery & Applications", self.styles['SubsectionHeader']))
        
        job_features = [
            "• <b>Job Listings:</b> Browse all active job postings with pagination",
            "• <b>Advanced Search:</b> Search jobs by title, description, required skills",
            "• <b>Smart Filters:</b> Filter by company, CGPA requirements, branch eligibility, salary package, job type, posting date",
            "• <b>Job Details:</b> View complete job information including requirements, eligibility criteria, and company details",
            "• <b>Eligibility Verification:</b> Automatic eligibility check before application (CGPA, branch, degree validation)",
            "• <b>Online Application:</b> Apply to jobs with professional application form",
            "• <b>Enhanced Application Form:</b> Submit LinkedIn profile, portfolio URL, cover letter, expected salary, availability date",
            "• <b>Application Tracking:</b> Real-time tracking of all submitted applications",
            "• <b>Application Timeline:</b> View complete application history with status updates and timestamps",
            "• <b>Application Withdrawal:</b> Withdraw pending applications before deadline",
            "• <b>Status Updates:</b> Track application progress (Applied → Shortlisted → Under Review → Interview Scheduled → Selected/Rejected)",
        ]
        
        for feature in job_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Skills Management
        self.elements.append(Paragraph("Skills Management", self.styles['SubsectionHeader']))
        
        skill_features = [
            "• <b>Skills Portfolio:</b> Maintain comprehensive list of technical and soft skills",
            "• <b>Add Skills:</b> Add new skills with proficiency levels (Beginner, Intermediate, Advanced, Expert)",
            "• <b>Skill Certification:</b> Upload skill certificates (PDF/DOC/DOCX format)",
            "• <b>Edit Skills:</b> Modify skill details with ownership verification",
            "• <b>Proficiency Updates:</b> Update skill proficiency levels and strength scores",
            "• <b>Delete Skills:</b> Remove outdated or irrelevant skills from profile",
            "• <b>Certificate Download:</b> Download uploaded skill certificates for reference",
            "• <b>Skills Showcase:</b> Skills displayed to companies when reviewing applications",
        ]
        
        for feature in skill_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())
        
        # Resume Management
        self.elements.append(Paragraph("Resume Management", self.styles['SubsectionHeader']))
        
        resume_features = [
            "• <b>Resume Upload:</b> Upload resume in PDF, DOC, or DOCX format (max 5MB)",
            "• <b>Resume Update:</b> Replace existing resume with newer version",
            "• <b>Resume Preview:</b> View current resume status and upload date",
            "• <b>Resume Download:</b> Download uploaded resume file",
            "• <b>Secure Storage:</b> Resumes stored securely in instance/resumes/ directory",
            "• <b>Company Access:</b> Companies can view and download resumes of applicants",
        ]
        
        for feature in resume_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Dashboard & Analytics
        self.elements.append(Paragraph("Dashboard & Analytics", self.styles['SubsectionHeader']))
        
        dashboard_features = [
            "• <b>Personal Dashboard:</b> Comprehensive overview of placement activities",
            "• <b>Application Statistics:</b> Count of applications by status (Applied, Shortlisted, Selected, Rejected)",
            "• <b>Profile Completion:</b> Track profile completeness percentage with recommendations",
            "• <b>Quick Actions:</b> Direct access to common tasks (browse jobs, view applications, update profile)",
            "• <b>Recent Activity:</b> Timeline of recent applications and status changes",
            "• <b>Placement Status:</b> View if placed and placement details",
        ]
        
        for feature in dashboard_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Key Benefits
        benefits_header = Paragraph("<b>Key Benefits for Students:</b>", self.styles['SubsectionHeader'])
        self.elements.append(benefits_header)
        
        benefits = [
            "✓ One-stop platform for all placement activities",
            "✓ Transparent application tracking and status updates",
            "✓ Automated eligibility verification saves time",
            "✓ Professional profile showcases skills and achievements",
            "✓ 24/7 access to job opportunities and application status",
            "✓ Organized resume and skill certificate management",
        ]
        
        for benefit in benefits:
            self.elements.append(Paragraph(benefit, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())

    def add_company_role(self):
        """Add Company role features"""
        self.elements.append(Paragraph("Role 2: COMPANY (HR/Recruiter)", self.styles['SectionHeader']))
        
        intro = """
        Companies (HR departments and recruiters) use the system to post job openings, review 
        student applications, schedule interviews, and manage the entire recruitment pipeline. 
        The platform provides powerful tools for finding and selecting the best candidates from 
        the college's talent pool.
        """
        self.elements.append(Paragraph(intro, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Authentication & Account Management
        self.elements.append(Paragraph("Authentication & Account Management", self.styles['SubsectionHeader']))
        
        auth_features = [
            "• Company registration with detailed profile (name, industry, website, address, contact details)",
            "• Secure login/logout with company credentials",
            "• Password reset functionality",
            "• Company profile management (view and edit company information)",
            "• Admin approval workflow - companies must be verified before posting jobs",
            "• Account status tracking (Pending, Approved, Rejected)",
        ]
        
        for feature in auth_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Job Posting Management
        self.elements.append(Paragraph("Job Posting Management", self.styles['SubsectionHeader']))
        
        job_features = [
            "• <b>Create Job Postings:</b> Post new job opportunities with comprehensive details",
            "• <b>Job Details Configuration:</b> Define title, description, CTC package, job type, location",
            "• <b>Eligibility Criteria:</b> Set minimum CGPA, eligible branches, eligible degrees",
            "• <b>Required Skills:</b> Specify technical and soft skills required for the position",
            "• <b>Application Deadline:</b> Set last date for receiving applications",
            "• <b>Job Type Options:</b> Full-time, Part-time, Internship, Contract positions",
            "• <b>Date Validation:</b> Automatic validation of interview dates and deadlines",
            "• <b>Job Listing:</b> View all company's posted jobs with status indicators",
            "• <b>Edit Job Postings:</b> Modify job details before applications start",
            "• <b>Job Approval Process:</b> Jobs reviewed and approved by admin before going live",
            "• <b>Job Status Tracking:</b> Monitor job status (Draft, Pending Approval, Active, Closed)",
        ]
        
        for feature in job_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Application Management
        self.elements.append(Paragraph("Application Management", self.styles['SubsectionHeader']))
        
        app_features = [
            "• <b>View All Applications:</b> Comprehensive list of all applications received",
            "• <b>Application Filters:</b> Filter by job posting, status, date range, CGPA, branch eligibility",
            "• <b>Application Details:</b> View complete application with student profile, resume, and skills",
            "• <b>Student Profile Access:</b> Review student's academic record, CGPA, projects, and certifications",
            "• <b>Resume Download:</b> Download student resumes for offline review",
            "• <b>Skills Assessment:</b> View student's technical skills with proficiency levels",
            "• <b>Application Timeline:</b> Track complete application history with all status changes",
            "• <b>Status Updates:</b> Change application status (Applied → Shortlisted → Under Review → Interview Scheduled → Selected → Rejected)",
            "• <b>Shortlist Candidates:</b> Mark promising candidates for further review",
            "• <b>Bulk Status Update:</b> Update multiple applications simultaneously for efficiency",
            "• <b>Reject with Feedback:</b> Reject candidates with optional feedback message",
            "• <b>Application Analytics:</b> View statistics and trends of received applications",
        ]
        
        for feature in app_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())
        
        # Student Discovery
        self.elements.append(Paragraph("Student Discovery & Search", self.styles['SubsectionHeader']))
        
        discovery_features = [
            "• <b>Eligible Students:</b> View list of students eligible for specific job postings",
            "• <b>Advanced Filtering:</b> Filter students by CGPA, branch, degree, graduation year",
            "• <b>Skill-Based Search:</b> Find students with specific technical skills",
            "• <b>Talent Pool Access:</b> Browse complete student database for proactive recruitment",
            "• <b>Profile Preview:</b> Quick view of student qualifications and skills",
            "• <b>Resume Preview:</b> Direct access to student resumes from search results",
        ]
        
        for feature in discovery_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Interview Management
        self.elements.append(Paragraph("Interview Management", self.styles['SubsectionHeader']))
        
        interview_features = [
            "• <b>Schedule Interviews:</b> Set interview date, time, mode (Online/Offline), and venue",
            "• <b>Interview Modes:</b> Support for in-person, video, and phone interviews",
            "• <b>Interview Notes:</b> Add instructions and notes for candidates",
            "• <b>Interview Calendar:</b> View all scheduled interviews in chronological order",
            "• <b>Interview Tracking:</b> Monitor interview status and outcomes",
            "• <b>Automated Notifications:</b> System sends interview details to candidates (when email is configured)",
            "• <b>Interview History:</b> Complete record of all interviews conducted",
        ]
        
        for feature in interview_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Analytics & Reports
        self.elements.append(Paragraph("Analytics & Reports", self.styles['SubsectionHeader']))
        
        analytics_features = [
            "• <b>Company Dashboard:</b> Overview of recruitment activities and metrics",
            "• <b>Application Statistics:</b> Count and percentage of applications by status",
            "• <b>Application Trends:</b> Visual charts showing application trends over time",
            "• <b>Job Performance:</b> Analytics per job posting (applications received, conversion rate)",
            "• <b>Source Tracking:</b> Identify which jobs attract most applications",
            "• <b>Time-to-Hire Metrics:</b> Track average time from application to selection",
            "• <b>Export Functionality:</b> Export application data to CSV for external analysis",
            "• <b>Hiring Reports:</b> Generate comprehensive recruitment reports",
        ]
        
        for feature in analytics_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Key Benefits
        benefits_header = Paragraph("<b>Key Benefits for Companies:</b>", self.styles['SubsectionHeader'])
        self.elements.append(benefits_header)
        
        benefits = [
            "✓ Streamlined recruitment process from job posting to candidate selection",
            "✓ Access to pre-screened, qualified student talent pool",
            "✓ Automated eligibility checking saves HR time",
            "✓ Centralized application management with powerful filtering",
            "✓ Data-driven recruitment decisions with comprehensive analytics",
            "✓ Professional interface enhances company brand image",
            "✓ Efficient bulk operations for high-volume recruitment",
        ]
        
        for benefit in benefits:
            self.elements.append(Paragraph(benefit, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())

    def add_admin_role(self):
        """Add Admin role features"""
        self.elements.append(Paragraph("Role 3: ADMINISTRATOR", self.styles['SectionHeader']))
        
        intro = """
        Administrators have the highest level of access and control over the entire placement system. 
        They manage user accounts, approve companies and job postings, monitor system activities, 
        generate reports, and ensure smooth operation of the placement process. With 60+ features, 
        the admin role is the most comprehensive in the system.
        """
        self.elements.append(Paragraph(intro, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        # User Management
        self.elements.append(Paragraph("Student Management", self.styles['SubsectionHeader']))
        
        student_mgmt = [
            "• <b>View All Students:</b> Comprehensive list of all registered students with search and filters",
            "• <b>Student Details:</b> Access complete student profiles, academic records, and applications",
            "• <b>Approve Students:</b> Approve pending student registrations after verification",
            "• <b>Reject Students:</b> Reject invalid registrations with reason",
            "• <b>Bulk Approve:</b> Approve multiple student registrations simultaneously",
            "• <b>Bulk Reject:</b> Reject multiple students at once with efficiency",
            "• <b>Activate Students:</b> Reactivate previously deactivated student accounts",
            "• <b>Deactivate Students:</b> Temporarily disable student accounts without deletion",
            "• <b>Block Users:</b> Block students from system access for policy violations",
            "• <b>Unblock Users:</b> Restore blocked student accounts",
            "• <b>Search Students:</b> Advanced search by name, email, roll number, branch, CGPA",
            "• <b>Filter Students:</b> Filter by degree, branch, graduation year, status, CGPA range",
            "• <b>Student Analytics:</b> View student registration and placement statistics",
        ]
        
        for feature in student_mgmt:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Company Management
        self.elements.append(Paragraph("Company Management", self.styles['SubsectionHeader']))
        
        company_mgmt = [
            "• <b>View All Companies:</b> List all registered companies with detailed information",
            "• <b>Company Details:</b> Access complete company profiles and posted jobs",
            "• <b>Approve Companies:</b> Verify and approve company registrations",
            "• <b>Reject Companies:</b> Reject suspicious or invalid company registrations",
            "• <b>Bulk Approve:</b> Approve multiple company registrations at once",
            "• <b>Bulk Reject:</b> Efficiently reject multiple companies simultaneously",
            "• <b>Company Verification:</b> Validate company credentials and authenticity",
            "• <b>Search Companies:</b> Search by company name, industry, location",
            "• <b>Filter Companies:</b> Filter by industry, approval status, registration date",
            "• <b>Block Companies:</b> Block companies from posting jobs or accessing system",
            "• <b>Unblock Companies:</b> Restore blocked company accounts",
            "• <b>Company Analytics:</b> Track company engagement and recruitment success",
        ]
        
        for feature in company_mgmt:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Job Oversight
        self.elements.append(Paragraph("Job Posting Oversight", self.styles['SubsectionHeader']))
        
        job_oversight = [
            "• <b>View All Jobs:</b> System-wide view of all job postings with status indicators",
            "• <b>Job Details:</b> Review complete job information and requirements",
            "• <b>Approve Jobs:</b> Approve company job postings before they go live",
            "• <b>Reject Jobs:</b> Reject inappropriate or policy-violating job postings with reason",
            "• <b>Job Search:</b> Search jobs by title, company, package, requirements",
            "• <b>Job Filters:</b> Filter by company, status, date posted, CGPA requirements, job type",
            "• <b>Job Analytics:</b> Track job posting trends and application rates",
            "• <b>Quality Control:</b> Ensure job postings meet university standards",
            "• <b>Edit Jobs:</b> Modify job details if required (with audit logging)",
            "• <b>Close Jobs:</b> Close job postings that are filled or expired",
        ]
        
        for feature in job_oversight:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())
        
        # Application Monitoring
        self.elements.append(Paragraph("Application Monitoring", self.styles['SubsectionHeader']))
        
        app_monitoring = [
            "• <b>View All Applications:</b> System-wide view of all student applications",
            "• <b>Application Search:</b> Advanced search with multiple filter criteria",
            "• <b>Application Details:</b> Access complete application information",
            "• <b>Status Override:</b> Override application status if needed",
            "• <b>Application Analytics:</b> Track application trends, success rates, and patterns",
            "• <b>Monitor Progress:</b> Track applications through the recruitment pipeline",
            "• <b>Dispute Resolution:</b> Handle application-related issues and disputes",
            "• <b>Quality Assurance:</b> Ensure fair and transparent application process",
        ]
        
        for feature in app_monitoring:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Placement Management
        self.elements.append(Paragraph("Placement Management", self.styles['SubsectionHeader']))
        
        placement_mgmt = [
            "• <b>Create Placements:</b> Record final placement offers and acceptances",
            "• <b>Placement Tracking:</b> Monitor overall placement statistics and progress",
            "• <b>Placement Reports:</b> Generate comprehensive placement summary reports",
            "• <b>Company-wise Placement:</b> Track placements by company",
            "• <b>Branch-wise Placement:</b> Analyze placement rates by branch",
            "• <b>Package Analysis:</b> Track salary packages offered and accepted",
            "• <b>Placement History:</b> Maintain historical placement records for trends",
            "• <b>Success Metrics:</b> Calculate placement percentage and average CTC",
        ]
        
        for feature in placement_mgmt:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Contact Message Management
        self.elements.append(Paragraph("Contact Message Management", self.styles['SubsectionHeader']))
        
        contact_mgmt = [
            "• <b>View Messages:</b> List all contact form submissions from users",
            "• <b>Message Details:</b> Read complete message content with sender information",
            "• <b>Reply to Messages:</b> Send responses directly to message sender",
            "• <b>Archive Messages:</b> Archive processed or resolved messages",
            "• <b>Unarchive Messages:</b> Restore archived messages to active list",
            "• <b>Delete Messages:</b> Soft delete unwanted or spam messages",
            "• <b>Restore Messages:</b> Restore soft-deleted messages",
            "• <b>Hard Delete:</b> Permanently remove messages from database",
            "• <b>Message Filters:</b> Filter by status (new, replied, archived)",
            "• <b>Message Search:</b> Search messages by sender, subject, or content",
        ]
        
        for feature in contact_mgmt:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Data Export & Reports
        self.elements.append(Paragraph("Data Export & Report Generation", self.styles['SubsectionHeader']))
        
        export_features = [
            "• <b>Export Students CSV:</b> Export complete student database with timestamps",
            "• <b>Export Companies CSV:</b> Export all company information and statistics",
            "• <b>Export Applications CSV:</b> Export application records for analysis",
            "• <b>Export Jobs CSV:</b> Export all job postings with details",
            "• <b>Export Placements CSV:</b> Export placement data for reporting",
            "• <b>Generate Placement Report:</b> Comprehensive PDF/Excel placement reports",
            "• <b>Custom Date Ranges:</b> Filter exports by specific date ranges",
            "• <b>Automatic Timestamps:</b> Files named with generation timestamp for versioning",
            "• <b>Efficient CSV Generation:</b> Uses StringIO for memory-efficient processing",
            "• <b>Reports Dashboard:</b> Centralized interface with 6 export buttons",
        ]
        
        for feature in export_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())
        
        # Analytics & Dashboard
        self.elements.append(Paragraph("Analytics & Admin Dashboard", self.styles['SubsectionHeader']))
        
        analytics_features = [
            "• <b>Admin Dashboard:</b> Comprehensive system overview with key metrics",
            "• <b>System Statistics:</b> Total counts (students, companies, applications, placements)",
            "• <b>Recent Activity:</b> Timeline of latest system activities",
            "• <b>Pending Approvals:</b> Quick view of pending student, company, and job approvals",
            "• <b>Application Trends:</b> Charts showing application trends over time",
            "• <b>Placement Analytics:</b> Real-time placement statistics and progress",
            "• <b>Company Analytics:</b> Company engagement and recruitment metrics",
            "• <b>Student Analytics:</b> Student registration and application patterns",
            "• <b>Analytics API:</b> JSON data endpoints for charts and visualizations",
            "• <b>Performance Metrics:</b> System performance and usage statistics",
            "• <b>Comparative Analysis:</b> Year-over-year and branch-wise comparisons",
        ]
        
        for feature in analytics_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # System Monitoring
        self.elements.append(Paragraph("System Monitoring & Health", self.styles['SubsectionHeader']))
        
        monitoring_features = [
            "• <b>Health Check Endpoint:</b> /health - Overall system health status",
            "• <b>Readiness Check:</b> /health/ready - Database connectivity verification",
            "• <b>Liveness Check:</b> /health/live - Basic service availability",
            "• <b>Metrics Endpoint:</b> /metrics - Prometheus-format system metrics",
            "• <b>Statistics API:</b> /stats - Real-time application statistics",
            "• <b>Database Status:</b> Monitor database connections and performance",
            "• <b>Cache Status:</b> Monitor Redis cache connectivity and usage",
            "• <b>Error Tracking:</b> Monitor application errors and exceptions",
            "• <b>Performance Monitoring:</b> Track response times and throughput",
        ]
        
        for feature in monitoring_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Audit & Compliance
        self.elements.append(Paragraph("Audit Logging & Compliance", self.styles['SubsectionHeader']))
        
        audit_features = [
            "• <b>Comprehensive Audit Logging:</b> All admin actions logged via _log_admin_action()",
            "• <b>Action History:</b> Complete trail of who did what and when",
            "• <b>User Activity Tracking:</b> Monitor user account changes and activities",
            "• <b>Security Events:</b> Track login attempts, password resets, account lockouts",
            "• <b>Data Changes:</b> Log all database modifications with before/after values",
            "• <b>Compliance Reports:</b> Generate audit reports for compliance requirements",
            "• <b>Search Audit Logs:</b> Search logs by user, action, date, or entity",
            "• <b>Export Audit Logs:</b> Export audit trail for external review",
        ]
        
        for feature in audit_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Key Benefits
        benefits_header = Paragraph("<b>Key Benefits for Administrators:</b>", self.styles['SubsectionHeader'])
        self.elements.append(benefits_header)
        
        benefits = [
            "✓ Complete control and oversight of entire placement ecosystem",
            "✓ Bulk operations enable efficient management at scale",
            "✓ Real-time analytics provide actionable insights",
            "✓ Comprehensive audit trail ensures accountability and compliance",
            "✓ Flexible data export enables external reporting and analysis",
            "✓ System monitoring ensures high availability and performance",
            "✓ Centralized dashboard provides 360° view of placement activities",
        ]
        
        for benefit in benefits:
            self.elements.append(Paragraph(benefit, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())

    def add_public_role(self):
        """Add Public/Unauthenticated user features"""
        self.elements.append(Paragraph("Role 4: PUBLIC (Unauthenticated Users)", self.styles['SectionHeader']))
        
        intro = """
        Public users (visitors who haven't logged in) have access to basic informational pages 
        and the ability to register as either a student or company. The public interface serves 
        as the entry point to the placement system.
        """
        self.elements.append(Paragraph(intro, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Public Pages
        self.elements.append(Paragraph("Public Pages & Features", self.styles['SubsectionHeader']))
        
        public_features = [
            "• <b>Landing Page:</b> Attractive homepage with system overview and key features",
            "• <b>About Page:</b> Information about the placement system and institution",
            "• <b>Contact Form:</b> Submit inquiries, feedback, or support requests",
            "• <b>Login Page:</b> Authentication interface for all user roles",
            "• <b>Student Registration:</b> Self-service registration for students",
            "• <b>Company Registration:</b> Self-service registration for companies/recruiters",
            "• <b>Password Recovery:</b> Forgot password and reset password functionality",
            "• <b>System Information:</b> Public information about placement process and policies",
        ]
        
        for feature in public_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Error Pages
        self.elements.append(Paragraph("Custom Error Pages", self.styles['SubsectionHeader']))
        
        error_features = [
            "• <b>403 Forbidden:</b> User-friendly error page for access denied scenarios",
            "• <b>404 Not Found:</b> Helpful error page for missing resources with navigation",
            "• <b>500 Server Error:</b> Professional error page for server failures",
            "• <b>Error Logging:</b> All errors logged for admin review and debugging",
        ]
        
        for feature in error_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Security Features
        self.elements.append(Paragraph("Security Features for Public Access", self.styles['SubsectionHeader']))
        
        security_features = [
            "• <b>CSRF Protection:</b> All forms protected against cross-site request forgery",
            "• <b>Rate Limiting:</b> Protection against brute force attacks and spam",
            "• <b>Input Validation:</b> All user inputs validated and sanitized",
            "• <b>SQL Injection Prevention:</b> Database queries use parameterized statements",
            "• <b>Password Security:</b> Strong password requirements and secure hashing (PBKDF2+SHA256)",
            "• <b>Account Lockout:</b> Automatic lockout after multiple failed login attempts",
            "• <b>Email Verification:</b> Verify email addresses during registration",
            "• <b>Security Headers:</b> HTTP security headers for protection",
        ]
        
        for feature in security_features:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Key Characteristics
        characteristics_header = Paragraph("<b>Key Characteristics:</b>", self.styles['SubsectionHeader'])
        self.elements.append(characteristics_header)
        
        characteristics = [
            "✓ Clean and professional user interface",
            "✓ Mobile-responsive design works on all devices",
            "✓ Clear call-to-action for registration and login",
            "✓ Comprehensive information without requiring authentication",
            "✓ Secure registration process with validation",
            "✓ Helpful error messages and user guidance",
        ]
        
        for char in characteristics:
            self.elements.append(Paragraph(char, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())

    def add_technical_architecture(self):
        """Add technical architecture section"""
        self.elements.append(Paragraph("Technical Architecture", self.styles['SectionHeader']))
        
        intro = """
        The College Placement Management System is built on a modern, scalable architecture using 
        industry-standard technologies and best practices. The system follows a layered architecture 
        pattern with clear separation of concerns.
        """
        self.elements.append(Paragraph(intro, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.3*inch))
        
        # Technology Stack Table
        tech_data = [
            ['Component', 'Technology', 'Version'],
            ['Web Framework', 'Flask', '3.1'],
            ['Database', 'PostgreSQL / SQLite', '15 / 3.x'],
            ['ORM', 'SQLAlchemy', '2.0'],
            ['Cache', 'Redis', '7.0'],
            ['Task Queue', 'Celery', '5.3'],
            ['Web Server', 'Gunicorn + Nginx', '-'],
            ['Containerization', 'Docker + Docker Compose', '-'],
            ['Frontend', 'Bootstrap 5 + Vanilla JS', '5.3'],
            ['Template Engine', 'Jinja2', '-'],
            ['Authentication', 'Flask-Login', '-'],
        ]
        
        tech_table = Table(tech_data, colWidths=[2*inch, 2.5*inch, 1.5*inch])
        tech_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0D6EFD')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ]))
        
        self.elements.append(tech_table)
        self.elements.append(Spacer(1, 0.3*inch))
        
        # Architecture Components
        self.elements.append(Paragraph("Architecture Components", self.styles['SubsectionHeader']))
        
        components = [
            "<b>1. Presentation Layer (Frontend)</b>",
            "   • Bootstrap 5 responsive UI framework",
            "   • Jinja2 templating engine for dynamic content",
            "   • Vanilla JavaScript for client-side interactivity",
            "   • AJAX for asynchronous operations",
            "",
            "<b>2. Application Layer (Backend)</b>",
            "   • Flask blueprints for modular code organization",
            "   • Service layer for business logic separation",
            "   • Route handlers for HTTP request processing",
            "   • Decorators for authentication and authorization",
            "",
            "<b>3. Data Access Layer</b>",
            "   • SQLAlchemy ORM for database abstraction",
            "   • Repository pattern for data access",
            "   • Database migrations with Flask-Migrate",
            "   • Connection pooling for performance",
            "",
            "<b>4. Security Layer</b>",
            "   • Flask-Login for session management",
            "   • PBKDF2+SHA256 password hashing",
            "   • CSRF protection on all forms",
            "   • Role-based access control (RBAC)",
            "   • Rate limiting with Flask-Limiter",
            "",
            "<b>5. Caching Layer</b>",
            "   • Redis for session storage",
            "   • Query result caching",
            "   • Rate limit data storage",
            "",
            "<b>6. Background Tasks</b>",
            "   • Celery for asynchronous task processing",
            "   • Email sending in background",
            "   • Report generation tasks",
            "   • Database maintenance tasks",
        ]
        
        for comp in components:
            self.elements.append(Paragraph(comp, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())
        
        # Database Schema
        self.elements.append(Paragraph("Database Schema", self.styles['SubsectionHeader']))
        
        db_info = """
        The system uses 15+ database tables with proper relationships and constraints. 
        Key tables include:
        """
        self.elements.append(Paragraph(db_info, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.1*inch))
        
        db_tables = [
            "• <b>user:</b> Core user authentication table (email, password hash, role)",
            "• <b>student_profile:</b> Student-specific information (roll number, CGPA, degree, branch)",
            "• <b>company_profile:</b> Company details (name, industry, website, contact info)",
            "• <b>job:</b> Job postings (title, description, CTC, requirements, eligibility)",
            "• <b>application:</b> Job applications (student-job mapping, status, timeline)",
            "• <b>application_history:</b> Audit trail of all application status changes",
            "• <b>skill:</b> Master skill catalog",
            "• <b>student_skill:</b> Student-skill mapping with proficiency levels",
            "• <b>placement:</b> Final placement records",
            "• <b>notification:</b> System notifications for users",
            "• <b>contact_message:</b> Contact form submissions",
            "• <b>audit_log:</b> System-wide audit trail",
            "• <b>degree:</b> Normalized degree types",
            "• <b>branch:</b> Normalized branch/specialization data",
            "• <b>job_type:</b> Normalized job type data",
        ]
        
        for table in db_tables:
            self.elements.append(Paragraph(table, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # API & Integration
        self.elements.append(Paragraph("API & Integration", self.styles['SubsectionHeader']))
        
        api_info = [
            "• <b>RESTful API Design:</b> Clean REST endpoints for all operations",
            "• <b>API Documentation:</b> Swagger UI and ReDoc for interactive API docs",
            "• <b>JSON Responses:</b> Structured JSON responses for AJAX calls",
            "• <b>HTTP Status Codes:</b> Proper status codes (200, 201, 400, 401, 403, 404, 500)",
            "• <b>Error Handling:</b> Consistent error response format",
            "• <b>CORS Support:</b> Cross-origin resource sharing for external integrations",
            "• <b>Webhook Support:</b> Ready for webhook integrations (email, notifications)",
        ]
        
        for api in api_info:
            self.elements.append(Paragraph(api, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())

    def add_security_features(self):
        """Add security features section"""
        self.elements.append(Paragraph("Security & Compliance", self.styles['SectionHeader']))
        
        intro = """
        Security is a top priority in the College Placement Management System. The application 
        implements multiple layers of security controls to protect user data, prevent unauthorized 
        access, and ensure compliance with best practices.
        """
        self.elements.append(Paragraph(intro, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Authentication & Authorization
        self.elements.append(Paragraph("Authentication & Authorization", self.styles['SubsectionHeader']))
        
        auth_security = [
            "• <b>Password Security:</b> PBKDF2+SHA256 hashing with salt (industry standard)",
            "• <b>Strong Password Policy:</b> Minimum length, complexity requirements",
            "• <b>Session Management:</b> Secure session handling with Flask-Login",
            "• <b>Remember Me:</b> Optional persistent login with secure cookie",
            "• <b>Account Lockout:</b> Automatic lockout after 5 failed login attempts",
            "• <b>Password Reset:</b> Secure token-based password recovery",
            "• <b>Token Expiration:</b> Reset tokens expire after 1 hour",
            "• <b>Role-Based Access Control (RBAC):</b> Granular permission system",
            "• <b>Route Protection:</b> Decorators enforce authentication on protected routes",
            "• <b>Session Timeout:</b> Automatic logout after inactivity period",
        ]
        
        for feature in auth_security:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Input Validation & Sanitization
        self.elements.append(Paragraph("Input Validation & Protection", self.styles['SubsectionHeader']))
        
        input_security = [
            "• <b>CSRF Protection:</b> All forms protected with CSRF tokens (Flask-WTF)",
            "• <b>SQL Injection Prevention:</b> Parameterized queries via SQLAlchemy ORM",
            "• <b>XSS Prevention:</b> Jinja2 auto-escaping prevents cross-site scripting",
            "• <b>File Upload Validation:</b> Whitelist of allowed file extensions",
            "• <b>File Size Limits:</b> Maximum 5MB upload size enforced",
            "• <b>Input Sanitization:</b> All user inputs sanitized before processing",
            "• <b>Email Validation:</b> Proper email format validation",
            "• <b>URL Validation:</b> LinkedIn and portfolio URLs validated",
            "• <b>CGPA Validation:</b> Range checks for academic data",
            "• <b>Date Validation:</b> DateValidator utility ensures valid dates",
        ]
        
        for feature in input_security:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Rate Limiting & DoS Protection
        self.elements.append(Paragraph("Rate Limiting & DDoS Protection", self.styles['SubsectionHeader']))
        
        rate_security = [
            "• <b>Flask-Limiter:</b> Rate limiting on all public endpoints",
            "• <b>Login Rate Limiting:</b> Prevent brute force password attacks",
            "• <b>API Rate Limiting:</b> Per-IP and per-user rate limits",
            "• <b>Registration Throttling:</b> Prevent bulk account creation",
            "• <b>Redis-Backed:</b> Distributed rate limiting with Redis",
            "• <b>Configurable Limits:</b> Adjustable rate limits per endpoint",
        ]
        
        for feature in rate_security:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Audit & Logging
        self.elements.append(Paragraph("Audit Logging & Monitoring", self.styles['SubsectionHeader']))
        
        audit_security = [
            "• <b>Comprehensive Audit Trail:</b> All admin actions logged with timestamps",
            "• <b>User Activity Logging:</b> Track login/logout, profile changes, applications",
            "• <b>Security Event Logging:</b> Failed login attempts, password resets, lockouts",
            "• <b>Data Change Tracking:</b> Before/after values for data modifications",
            "• <b>IP Address Logging:</b> Record IP addresses for security events",
            "• <b>Log Rotation:</b> Automatic log file rotation to prevent disk filling",
            "• <b>Tamper-Proof Logs:</b> Logs written to append-only files",
            "• <b>Log Analysis:</b> Search and filter audit logs for investigation",
        ]
        
        for feature in audit_security:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Data Protection
        self.elements.append(Paragraph("Data Protection & Privacy", self.styles['SubsectionHeader']))
        
        data_security = [
            "• <b>Data Encryption:</b> HTTPS/TLS encryption for data in transit",
            "• <b>Database Encryption:</b> Sensitive data encrypted at rest",
            "• <b>Secure File Storage:</b> Uploaded files stored outside web root",
            "• <b>Access Control:</b> Users can only access their own data",
            "• <b>Privacy Controls:</b> Students control resume visibility",
            "• <b>Data Minimization:</b> Only collect necessary information",
            "• <b>Right to Deletion:</b> Users can request data deletion",
            "• <b>Data Export:</b> Users can export their data",
        ]
        
        for feature in data_security:
            self.elements.append(Paragraph(feature, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())

    def add_deployment_guide(self):
        """Add deployment and installation guide"""
        self.elements.append(Paragraph("Deployment & Installation", self.styles['SectionHeader']))
        
        intro = """
        The system supports multiple deployment options from local development to production 
        environments. Below are the key deployment methods and configurations.
        """
        self.elements.append(Paragraph(intro, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Prerequisites
        self.elements.append(Paragraph("System Requirements", self.styles['SubsectionHeader']))
        
        requirements = [
            "• <b>Python:</b> Version 3.11 or higher",
            "• <b>Database:</b> PostgreSQL 15+ (production) or SQLite 3.x (development)",
            "• <b>Cache (Optional):</b> Redis 7.0+ for caching and rate limiting",
            "• <b>Operating System:</b> Linux, macOS, or Windows",
            "• <b>Docker:</b> Docker 20.x+ and Docker Compose (for containerized deployment)",
            "• <b>Memory:</b> Minimum 2GB RAM (4GB recommended for production)",
            "• <b>Storage:</b> Minimum 10GB free disk space",
        ]
        
        for req in requirements:
            self.elements.append(Paragraph(req, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Installation Options
        self.elements.append(Paragraph("Installation Options", self.styles['SubsectionHeader']))
        
        install_options = [
            "<b>1. Local Development Setup</b>",
            "   • Clone repository from GitHub",
            "   • Create Python virtual environment",
            "   • Install dependencies: pip install -r requirements.txt",
            "   • Configure environment variables (.env file)",
            "   • Initialize database: flask db upgrade",
            "   • Run development server: python run.py",
            "",
            "<b>2. Docker Development Setup</b>",
            "   • Use docker-compose.dev.yml for development",
            "   • Automatic hot-reloading of code changes",
            "   • Isolated PostgreSQL and Redis containers",
            "   • Command: docker-compose -f docker-compose.dev.yml up",
            "",
            "<b>3. Docker Production Deployment</b>",
            "   • Use docker-compose.yml for production",
            "   • Gunicorn WSGI server with multiple workers",
            "   • Nginx reverse proxy for load balancing",
            "   • Persistent volumes for database and uploads",
            "   • Command: docker-compose up -d",
            "",
            "<b>4. Kubernetes Deployment</b>",
            "   • Kubernetes manifests in k8s/ directory",
            "   • Scalable multi-pod deployment",
            "   • Load balancing and auto-scaling",
            "   • ConfigMaps and Secrets for configuration",
            "   • See k8s/README.md for details",
        ]
        
        for option in install_options:
            self.elements.append(Paragraph(option, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.2*inch))
        
        # Configuration
        self.elements.append(Paragraph("Configuration", self.styles['SubsectionHeader']))
        
        config_info = [
            "• <b>Environment Variables:</b> Configure via .env file or system environment",
            "• <b>Database URL:</b> Set DATABASE_URL for PostgreSQL connection",
            "• <b>Secret Key:</b> Generate strong SECRET_KEY for session security",
            "• <b>Redis URL:</b> Set REDIS_URL for cache and rate limiting",
            "• <b>Email Configuration:</b> SMTP settings for email notifications",
            "• <b>Admin Credentials:</b> Set default admin email and password",
            "• <b>File Upload Limits:</b> Configure MAX_CONTENT_LENGTH",
            "• <b>Debug Mode:</b> Set FLASK_ENV to development or production",
        ]
        
        for config in config_info:
            self.elements.append(Paragraph(config, self.styles['FeatureText']))
        
        self.elements.append(PageBreak())

    def add_support_contact(self):
        """Add support and contact information"""
        self.elements.append(Paragraph("Support & Contact", self.styles['SectionHeader']))
        
        support_text = """
        For technical support, feature requests, or bug reports, please use the following channels:
        """
        self.elements.append(Paragraph(support_text, self.styles['CustomBodyText']))
        self.elements.append(Spacer(1, 0.2*inch))
        
        contact_data = [
            ['Support Channel', 'Contact Information'],
            ['GitHub Issues', 'https://github.com/yourusername/placement_system/issues'],
            ['Email Support', 'support@university.edu'],
            ['Documentation', 'See README.md and documentation files in repository'],
            ['System Admin', 'Contact your system administrator for user account issues'],
        ]
        
        contact_table = Table(contact_data, colWidths=[2.5*inch, 3.5*inch])
        contact_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0D6EFD')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ]))
        
        self.elements.append(contact_table)
        self.elements.append(Spacer(1, 0.3*inch))
        
        # Additional Resources
        self.elements.append(Paragraph("Additional Resources", self.styles['SubsectionHeader']))
        
        resources = [
            "• <b>README.md:</b> Comprehensive project overview and quick start guide",
            "• <b>QUICK_START_GUIDE.md:</b> Step-by-step setup instructions",
            "• <b>PROJECT_FEATURE_ANALYSIS_REPORT.md:</b> Detailed feature analysis with status",
            "• <b>DEPLOYMENT_GUIDE.md:</b> Production deployment best practices",
            "• <b>API Documentation:</b> Interactive Swagger UI at /api/docs endpoint",
            "• <b>CONTRIBUTING.md:</b> Guidelines for contributing to the project",
            "• <b>LICENSE:</b> MIT License - open source and free to use",
        ]
        
        for resource in resources:
            self.elements.append(Paragraph(resource, self.styles['FeatureText']))
        
        self.elements.append(Spacer(1, 0.5*inch))
        
        # Footer
        footer_text = """
        <i>This report was auto-generated on {date}. For the most up-to-date information, 
        please refer to the project repository and documentation.</i>
        """.format(date=datetime.now().strftime('%B %d, %Y at %I:%M %p'))
        
        self.elements.append(Paragraph(footer_text, self.styles['CustomBodyText']))

    def generate(self):
        """Generate the complete PDF report"""
        print("Generating College Placement System Report...")
        
        # Add all sections
        self.add_cover_page()
        print("✓ Cover page added")
        
        self.add_executive_summary()
        print("✓ Executive summary added")
        
        self.add_student_role()
        print("✓ Student role features added")
        
        self.add_company_role()
        print("✓ Company role features added")
        
        self.add_admin_role()
        print("✓ Admin role features added")
        
        self.add_public_role()
        print("✓ Public role features added")
        
        self.add_technical_architecture()
        print("✓ Technical architecture added")
        
        self.add_security_features()
        print("✓ Security features added")
        
        self.add_deployment_guide()
        print("✓ Deployment guide added")
        
        self.add_support_contact()
        print("✓ Support information added")
        
        # Build PDF
        self.doc.build(self.elements)
        print(f"\n✓ Report generated successfully: {self.filename}")
        print(f"  File size: {os.path.getsize(self.filename) / 1024:.2f} KB")
        return self.filename


def main():
    """Main function to generate the report"""
    report = PlacementSystemReport()
    filename = report.generate()
    print(f"\nPDF Report: {os.path.abspath(filename)}")


if __name__ == "__main__":
    main()
