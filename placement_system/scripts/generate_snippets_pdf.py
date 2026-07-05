from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm

OUTPUT_FILE = "important_code_snippets.pdf"

SNIPPETS = [
    {
        "title": "Snippet 1: Flask App Factory (Initialization)",
        "source": "app/__init__.py:119",
        "code": '''def create_app(config_name=None):
    app = Flask(
        __name__,
        template_folder='../templates',
        static_folder='../static'
    )

    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    config_class = get_config()
    app.config.from_object(config_class)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    setup_logging(app)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)

    from app.utils.rate_limiter import rate_limiter
    rate_limiter.init_app(app)'''
    },
    {
        "title": "Snippet 2: Login Route with Rate Limiting",
        "source": "app/auth/routes.py:14",
        "code": '''@auth_bp.route('/login', methods=['GET', 'POST'])
@rate_limiter.limit("5 per minute")
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
        elif current_user.role == 'company':
            return redirect(url_for('company.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        success, user, error = AuthService.authenticate_user(email, password)

        if success:
            login_user(user, remember=bool(remember))
            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user.role == 'student':
                return redirect(url_for('student.dashboard'))
            elif user.role == 'company':
                return redirect(url_for('company.dashboard'))'''
    },
    {
        "title": "Snippet 3: Password Hashing and Verification",
        "source": "app/models/user.py:79",
        "code": '''def set_password(self, password: str) -> None:
    self.password_hash = generate_password_hash(password)

def check_password(self, password: str) -> bool:
    return check_password_hash(self.password_hash, password)'''
    },
    {
        "title": "Snippet 4: Eligibility Engine Core Logic",
        "source": "app/services/eligibility_engine.py:103",
        "code": '''def check_eligibility(student: StudentProfile, job: Job) -> EligibilityResult:
    hard_constraints = EligibilityEngine._check_hard_constraints(student, job)
    is_eligible = all(hard_constraints.values())

    score_breakdown = EligibilityEngine._calculate_soft_scores(student, job)

    eligibility_score = EligibilityEngine._calculate_weighted_score(
        score_breakdown, job
    )

    recommendations = EligibilityEngine._generate_recommendations(
        student, job, hard_constraints, score_breakdown
    )

    return EligibilityResult(
        is_eligible=is_eligible,
        eligibility_score=round(eligibility_score, 2),
        hard_constraints=hard_constraints,
        score_breakdown=score_breakdown,
        recommendations=recommendations
    )'''
    },
    {
        "title": "Snippet 5: Application Submission Validation Flow",
        "source": "app/services/application_service.py:25",
        "code": '''def submit_application(student_id: int, job_id: int, ...):
    student = StudentProfile.query.get(student_id)
    if not student:
        return False, None, "Student profile not found"

    if not student.user.approved:
        return False, None, "Student not approved yet. Await admin approval."

    job = Job.query.get(job_id)
    if not job:
        return False, None, "Job not found"

    if not job.is_active:
        return False, None, "Job is no longer active"

    if not JobService.is_student_eligible(student, job):
        return False, None, "You are not eligible for this job"

    existing = Application.query.filter_by(
        student_id=student_id,
        job_id=job_id
    ).first()

    if existing:
        return False, None, "Already applied to this job"'''
    }
]


def draw_page(pdf, title, source, code):
    width, height = A4
    margin = 1.8 * cm

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(margin, height - margin, title)

    pdf.setFont("Helvetica", 10)
    pdf.drawString(margin, height - margin - 0.7 * cm, f"Source: {source}")

    # Code block region
    top = height - margin - 1.3 * cm
    left = margin
    block_width = width - 2 * margin
    block_height = height - 2 * margin - 1.5 * cm

    pdf.rect(left, margin, block_width, block_height)

    text = pdf.beginText()
    text.setTextOrigin(left + 0.3 * cm, top - 0.5 * cm)
    text.setFont("Courier", 9)

    max_chars = 96
    for raw_line in code.splitlines():
        line = raw_line.rstrip("\n")
        if not line:
            text.textLine("")
            continue

        while len(line) > max_chars:
            text.textLine(line[:max_chars])
            line = line[max_chars:]
        text.textLine(line)

    pdf.drawText(text)


def main():
    pdf = canvas.Canvas(OUTPUT_FILE, pagesize=A4)

    for snippet in SNIPPETS:
        draw_page(pdf, snippet["title"], snippet["source"], snippet["code"])
        pdf.showPage()

    pdf.save()
    print(f"Created: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
