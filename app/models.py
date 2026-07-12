"""
MEDORA AI — Database Models (SQLAlchemy)
=========================================
Replaces raw sqlite3 tables and in-memory dicts from prototype_app.py.
All application state is now persisted here.
"""
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# ── User & Authentication ─────────────────────────────────────────

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(512), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # doctor | public | student
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


# ── Public/Patient Health Profiles (was PUBLIC_HEALTH_PROFILES dict) ──

class HealthProfile(db.Model):
    """Replaces the in-memory PUBLIC_HEALTH_PROFILES dict.
    Stores FIT reports generated from fitness metrics."""
    __tablename__ = "health_profiles"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    public_id = db.Column(db.String(20), unique=True, nullable=False, index=True)  # e.g. FIT001
    email = db.Column(db.String(255), nullable=False, index=True)
    metrics_json = db.Column(db.Text, nullable=False, default="{}")  # JSON of health metrics
    report_json = db.Column(db.Text, nullable=False, default="{}")   # JSON of AI-generated report
    fake_reports_json = db.Column(db.Text, nullable=False, default="{}")  # JSON of lab/scan data
    doctor_assigned = db.Column(db.String(255), nullable=True)
    access_status = db.Column(db.String(20), nullable=False, default="PRIVATE")  # PRIVATE|PENDING|GRANTED
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


# ── Patient Reports (was PATIENT_REPORTS dict) ────────────────────

class PatientReport(db.Model):
    """Replaces the in-memory PATIENT_REPORTS dict."""
    __tablename__ = "patient_reports"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    hospital_id = db.Column(db.String(50), nullable=False, index=True)
    metrics = db.Column(db.Text, nullable=True)
    ai_report_json = db.Column(db.Text, nullable=False, default="{}")
    updated_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


# ── Access Requests (was PUBLIC_ACCESS_REQUESTS list) ─────────────

class AccessRequest(db.Model):
    """Replaces the in-memory PUBLIC_ACCESS_REQUESTS list."""
    __tablename__ = "access_requests"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    request_id = db.Column(db.String(20), unique=True, nullable=False)  # e.g. REQ-001
    public_id = db.Column(db.String(20), nullable=False, index=True)
    patient_email = db.Column(db.String(255), nullable=False)
    doctor_id = db.Column(db.String(20), nullable=False)
    doctor_name = db.Column(db.String(255), nullable=False)
    note = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="PENDING")  # PENDING|GRANTED
    requested_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


# ── Doctor Access Grants (was DOCTOR_ACCESS_GRANTS dict) ──────────

class DoctorAccessGrant(db.Model):
    """Replaces the in-memory DOCTOR_ACCESS_GRANTS dict."""
    __tablename__ = "doctor_access_grants"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    public_id = db.Column(db.String(20), unique=True, nullable=False, index=True)
    doctor_name = db.Column(db.String(255), nullable=False)
    doctor_id = db.Column(db.String(20), nullable=True)
    specialty = db.Column(db.String(100), nullable=True, default="General Medicine")
    online_meeting_id = db.Column(db.String(100), nullable=True)
    doctor_note = db.Column(db.Text, nullable=True)
    granted_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    meeting_updated_at = db.Column(db.String(50), nullable=True)


# ── Doctor Requests / AI Consults (was DOCTOR_REQUESTS list) ──────

class DoctorRequest(db.Model):
    """Replaces the in-memory DOCTOR_REQUESTS list."""
    __tablename__ = "doctor_requests"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_name = db.Column(db.String(255), nullable=True)
    provider = db.Column(db.String(50), nullable=True)
    case_note = db.Column(db.Text, nullable=True)
    result_json = db.Column(db.Text, nullable=False, default="{}")
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


# ── Doctor Treatment Suggestions (was DOCTOR_SUGGESTIONS list) ────

class DoctorSuggestion(db.Model):
    """Replaces the in-memory DOCTOR_SUGGESTIONS list."""
    __tablename__ = "doctor_suggestions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    suggestion_id = db.Column(db.String(50), unique=True, nullable=False)
    public_id = db.Column(db.String(20), nullable=False, index=True)
    doctor_id = db.Column(db.String(20), nullable=True)
    doctor_name = db.Column(db.String(255), nullable=True)
    doctor_specialty = db.Column(db.String(100), nullable=True, default="General Medicine")
    category = db.Column(db.String(100), nullable=True)
    treatment_plan = db.Column(db.Text, nullable=False)
    medications = db.Column(db.Text, nullable=True)
    followup_date = db.Column(db.String(50), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="ACTIVE")
    sent_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


# ── Online Chat Threads (was ONLINE_CHAT_THREADS dict) ────────────

class ChatMessage(db.Model):
    """Replaces the in-memory ONLINE_CHAT_THREADS dict."""
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    public_id = db.Column(db.String(20), nullable=False, index=True)
    role = db.Column(db.String(20), nullable=False)  # patient | doctor
    author = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    source = db.Column(db.String(50), nullable=True)  # mock | grok | gemini (for doctor msgs)
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


# ── Student Tables (already in SQLite, now in SQLAlchemy) ─────────

class StudentSession(db.Model):
    __tablename__ = "student_sessions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    case_id = db.Column(db.String(20), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    scanned_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


class StudentNote(db.Model):
    __tablename__ = "student_notes"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    case_id = db.Column(db.String(20), nullable=True)
    title = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(100), nullable=False, default="General")
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


class StudentContestState(db.Model):
    """The active AI-generated contest per (student, type): full questions with
    answers/explanations live server-side so grading can't be spoofed and works
    across requests. Latest row per (email, contest_type) is authoritative."""
    __tablename__ = "student_contest_state"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    contest_type = db.Column(db.String(20), nullable=False)  # daily | weekly
    questions_json = db.Column(db.Text, nullable=False, default="[]")
    source = db.Column(db.String(20), nullable=False, default="ai")  # ai | static
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


class StudentContestLog(db.Model):
    __tablename__ = "student_contest_log"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(255), nullable=False, index=True)
    contest_type = db.Column(db.String(20), nullable=False)  # daily | weekly
    score = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    taken_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


# ── Student Tasks (was STUDENT_TASKS list) ────────────────────────

class StudentTask(db.Model):
    __tablename__ = "student_tasks"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    student_id = db.Column(db.String(255), nullable=True)
    provider = db.Column(db.String(50), nullable=True)
    case_data = db.Column(db.Text, nullable=True)
    result_json = db.Column(db.Text, nullable=False, default="{}")
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


# ── Custom Hospitals (was CUSTOM_HOSPITALS list) ──────────────────

class CustomHospital(db.Model):
    __tablename__ = "custom_hospitals"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    hospital_id = db.Column(db.String(20), unique=True, nullable=False)
    hospital_name = db.Column(db.String(255), nullable=False)
    city = db.Column(db.String(100), nullable=True, default="Custom")

class OfflineTriageSync(db.Model):
    __tablename__ = "offline_triage_sync"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.String(50), nullable=False)
    raw_report = db.Column(db.Text, nullable=True)
    snapdragon_severity = db.Column(db.Integer, nullable=False)
    department = db.Column(db.String(100), nullable=True)
    synced = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.String(50), nullable=False)


# ── Doctor Portal (React SPA): profiles + live hospital emergency queue ──

class DoctorProfile(db.Model):
    """A registered portal doctor. doctor_id is sequential (DOCID001...) and a
    doctor belongs to exactly one of the fixed DOCTOR_HOSPITALS."""
    __tablename__ = "doctor_profiles"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_id = db.Column(db.String(20), unique=True, nullable=False, index=True)  # DOCID001
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)     # joins users.email
    name = db.Column(db.String(255), nullable=False)
    specialty = db.Column(db.String(100), nullable=False, default="General Medicine")
    hospital_id = db.Column(db.String(20), nullable=False, index=True)             # HOSPID001..003
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())


class QueuePatient(db.Model):
    """Live emergency-queue patient for the doctor portal, one row per patient
    per hospital. JSON columns mirror the React frontend's Patient shape."""
    __tablename__ = "queue_patients"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_ref = db.Column(db.String(20), unique=True, nullable=False, index=True)  # P-2034
    hospital_id = db.Column(db.String(20), nullable=False, index=True)
    name = db.Column(db.String(255), nullable=False)
    age = db.Column(db.Integer, nullable=False, default=0)
    gender = db.Column(db.String(20), nullable=False, default="Other")
    disease = db.Column(db.String(255), nullable=False, default="")
    symptoms_json = db.Column(db.Text, nullable=False, default="[]")
    severity_score = db.Column(db.Integer, nullable=False, default=0)
    risk_level = db.Column(db.String(20), nullable=False, default="Low")  # Critical|High|Medium|Low
    arrival_time = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().isoformat())
    est_wait_minutes = db.Column(db.Integer, nullable=False, default=90)
    assigned_doctor = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="Waiting")  # Waiting|In Treatment|Completed
    vitals_json = db.Column(db.Text, nullable=False, default="{}")
    history_json = db.Column(db.Text, nullable=False, default="[]")
    timeline_json = db.Column(db.Text, nullable=False, default="[]")
    notes = db.Column(db.Text, nullable=True)
    emergency_contact_json = db.Column(db.Text, nullable=False, default="{}")
    photo_url = db.Column(db.String(512), nullable=True)
    # Emergency alerts fire only from REPORT-assessed intensity, never from the
    # mere fact of admission - this flag flips when a report has been analyzed.
    has_report = db.Column(db.Boolean, nullable=False, default=False)


# ── Doctor Priority Queue (AI triage severity, not room/floor/tier) ──

class PatientCase(db.Model):
    """Persists per-case triage severity for the doctor priority queue.
    Deliberately has no room/floor/tier/amenity field anywhere - queue
    ordering is (nurse_escalated, severity_score) only, so a patient's
    hospital-stay tier can never influence how urgently they're seen."""
    __tablename__ = "patient_cases"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    case_ref = db.Column(db.String(20), unique=True, nullable=False, index=True)  # e.g. PID-1234
    public_id = db.Column(db.String(20), nullable=True, index=True)  # optional link to HealthProfile.public_id
    patient_name = db.Column(db.String(255), nullable=True)
    diagnosis_summary = db.Column(db.Text, nullable=True)
    severity_score = db.Column(db.Integer, nullable=False, default=0)
    urgency = db.Column(db.String(20), nullable=True)  # EMERGENCY|HIGH|MODERATE|LOW
    emergency_alert = db.Column(db.Boolean, nullable=False, default=False)
    department_routing = db.Column(db.String(100), nullable=True)
    nurse_escalated = db.Column(db.Boolean, nullable=False, default=False)
    escalated_by = db.Column(db.String(255), nullable=True)
    escalated_note = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="OPEN")  # OPEN|CLOSED
    source = db.Column(db.String(20), nullable=False, default="upload")  # upload|analyze-report
    created_at = db.Column(db.String(50), nullable=False, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    updated_at = db.Column(db.String(50), nullable=True)
