"""
MEDORA AI — Doctor Portal (React SPA backend)
==============================================
Serves the built mediflow-derived React app at /doctor and provides its APIs:
hospital-gated doctor registration/login (DOCID + HOSPID), the live per-hospital
emergency queue, and hospital-record search with AI report summary + emergency
ranking/scheduling.
"""
import json
import os
from datetime import datetime

from flask import Blueprint, jsonify, request, session, send_from_directory
from flask_wtf.csrf import generate_csrf
from werkzeug.security import check_password_hash, generate_password_hash

from ..models import db, User, DoctorProfile, QueuePatient
from ..helpers import clean_text, valid_email, auth_required
from ..seed_data import (
    DOCTOR_HOSPITALS, DOCTOR_HOSPITAL_ALIASES, SEED_QUEUE_PATIENTS, _avatar,
    MOCK_HOSPITAL_PATIENT_REPORTS, MOCK_PATIENTS,
)
from ..helpers import build_hospital_style_report_from_patient
from ..ai_engine import generate_triage_routing, chat_with_doctor_assistant
from .. import report_intelligence

doctor_portal_bp = Blueprint("doctor_portal", __name__)

_DIST_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "frontend", "doctor", "dist",
)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _severity_details(score: int):
    """Same thresholds the React frontend uses - single source of truth server-side."""
    if score >= 80:
        return "Critical", 0
    if score >= 60:
        return "High", 15
    if score >= 30:
        return "Medium", 45
    return "Low", 90


def _portal_guard():
    """Portal APIs require a portal doctor session (not just any doctor role)."""
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor" or not session.get("portal_doctor_id"):
        return jsonify({"error": "Doctor portal login required"}), 403
    return None


def _serialize_patient(p: QueuePatient) -> dict:
    """QueuePatient row -> the React frontend's Patient shape."""
    def _load(raw, default):
        try:
            return json.loads(raw) if raw else default
        except Exception:
            return default
    return {
        "id": p.patient_ref,
        "name": p.name,
        "age": p.age,
        "gender": p.gender,
        "disease": p.disease,
        "symptoms": _load(p.symptoms_json, []),
        "severityScore": p.severity_score,
        "riskLevel": p.risk_level,
        "arrivalTime": p.arrival_time,
        "estimatedWaitingTime": p.est_wait_minutes,
        "assignedDoctor": p.assigned_doctor,
        "status": p.status,
        "vitals": _load(p.vitals_json, {}),
        "medicalHistory": _load(p.history_json, []),
        "timeline": _load(p.timeline_json, []),
        "notes": p.notes or "",
        "emergencyContact": _load(p.emergency_contact_json, {}),
        "photoUrl": p.photo_url or _avatar(p.name),
        "hasReport": bool(p.has_report),
    }


def _append_timeline(p: QueuePatient, event: str, ev_type: str):
    try:
        timeline = json.loads(p.timeline_json) if p.timeline_json else []
    except Exception:
        timeline = []
    timeline.append({
        "id": f"t-{datetime.now().timestamp()}",
        "time": datetime.now().isoformat(),
        "event": event,
        "type": ev_type,
    })
    p.timeline_json = json.dumps(timeline)


def _seed_hospital_queue(hospital_id: str):
    """First login for a hospital seeds its starting queue (idempotent)."""
    if QueuePatient.query.filter_by(hospital_id=hospital_id).count() > 0:
        return
    for seed in SEED_QUEUE_PATIENTS:
        if seed["hospital_id"] != hospital_id:
            continue
        if QueuePatient.query.filter_by(patient_ref=seed["patient_ref"]).first():
            continue
        band, wait = _severity_details(seed["severity_score"])
        row = QueuePatient(
            patient_ref=seed["patient_ref"],
            hospital_id=hospital_id,
            name=seed["name"], age=seed["age"], gender=seed["gender"],
            disease=seed["disease"],
            symptoms_json=json.dumps(seed["symptoms"]),
            severity_score=seed["severity_score"],
            risk_level=band, est_wait_minutes=wait,
            assigned_doctor=seed.get("assigned_doctor"),
            status=seed["status"],
            vitals_json=json.dumps(seed["vitals"]),
            history_json=json.dumps(seed["history"]),
            timeline_json="[]",
            notes=seed.get("notes", ""),
            emergency_contact_json=json.dumps(seed["emergency_contact"]),
            photo_url=_avatar(seed["name"]),
            has_report=True,  # seeded cases carry documented tests/scans
        )
        _append_timeline(row, f"Admitted with {seed['disease']}", "admission")
        db.session.add(row)
    db.session.commit()


def _current_doctor() -> dict:
    profile = DoctorProfile.query.filter_by(doctor_id=session.get("portal_doctor_id")).first()
    if not profile:
        return {}
    return {
        "name": profile.name,
        "email": profile.email,
        "doctorId": profile.doctor_id,
        "hospitalId": profile.hospital_id,
        "hospitalName": DOCTOR_HOSPITALS.get(profile.hospital_id, profile.hospital_id),
        "specialty": profile.specialty,
        "avatar": _avatar(profile.name),
    }


def _build_recommendations(patients):
    """Rule-based AI recommendation cards (replaces the frontend's static mocks)."""
    recs = []
    now = datetime.now()
    for p in patients:
        if p["status"] == "Completed":
            continue
        try:
            waited_min = int((now - datetime.fromisoformat(p["arrivalTime"])).total_seconds() // 60)
        except Exception:
            waited_min = 0
        if p["riskLevel"] == "Critical" and p["status"] == "Waiting":
            recs.append({
                "id": f"rec-crit-{p['id']}", "patientId": p["id"],
                "message": f"Move {p['name']} ({p['id']}) to immediate treatment - Critical severity {p['severityScore']} while still Waiting.",
                "urgency": "high", "type": "immediate_treatment",
                "timestamp": now.isoformat(),
            })
        elif waited_min > 60 and p["severityScore"] >= 60 and p["status"] == "Waiting":
            recs.append({
                "id": f"rec-wait-{p['id']}", "patientId": p["id"],
                "message": f"{p['name']} ({p['id']}) has waited {waited_min} min - exceeds the 60-minute limit for high-severity cases.",
                "urgency": "high", "type": "waiting_time_exceeded",
                "timestamp": now.isoformat(),
            })
        elif not p["assignedDoctor"] and p["status"] == "Waiting" and p["severityScore"] >= 30:
            recs.append({
                "id": f"rec-assign-{p['id']}", "patientId": p["id"],
                "message": f"Assign a practitioner to {p['name']} ({p['id']}) - {p['riskLevel']} severity with no doctor assigned.",
                "urgency": "medium", "type": "assign_doctor",
                "timestamp": now.isoformat(),
            })
    return recs[:6]


# ---------------------------------------------------------------------------
# SPA serving + CSRF bootstrap
# ---------------------------------------------------------------------------

@doctor_portal_bp.route("/api/csrf-token", methods=["GET"])
def csrf_token():
    return jsonify({"token": generate_csrf()})


@doctor_portal_bp.route("/doctor")
@doctor_portal_bp.route("/doctor/")
@doctor_portal_bp.route("/doctor/<path:subpath>")
def doctor_spa(subpath: str = ""):
    """Serve the built React app; unknown paths fall back to index.html (SPA router)."""
    if subpath:
        full = os.path.join(_DIST_DIR, subpath)
        if os.path.isfile(full):
            return send_from_directory(_DIST_DIR, subpath)
    return send_from_directory(_DIST_DIR, "index.html")


# ---------------------------------------------------------------------------
# Auth: hospital-gated registration + DOCID login
# ---------------------------------------------------------------------------

@doctor_portal_bp.route("/api/doctor-portal/hospitals", methods=["GET"])
def portal_hospitals():
    return jsonify({
        "hospitals": [{"hospitalId": hid, "hospitalName": name}
                      for hid, name in DOCTOR_HOSPITALS.items()]
    })


@doctor_portal_bp.route("/api/doctor-portal/register", methods=["POST"])
def portal_register():
    payload = request.get_json(silent=True) or {}
    name = clean_text(payload.get("name", ""))
    email = clean_text(payload.get("email", "")).lower()
    password = payload.get("password", "")
    specialty = clean_text(payload.get("specialty", "")) or "General Medicine"
    hospital_id = clean_text(payload.get("hospitalId", "")).upper()

    if not name or not email or not password or not hospital_id:
        return jsonify({"error": "name, email, password and hospitalId are required"}), 400
    if not valid_email(email):
        return jsonify({"error": "Enter a valid email address"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    if hospital_id not in DOCTOR_HOSPITALS:
        return jsonify({"error": f"Unknown hospital ID '{hospital_id}'. Valid IDs: {', '.join(DOCTOR_HOSPITALS)}"}), 400
    if User.query.filter_by(email=email).first() or DoctorProfile.query.filter_by(email=email).first():
        return jsonify({"error": "Account already exists for this email"}), 400

    doctor_id = f"DOCID{DoctorProfile.query.count() + 1:03d}"
    # Guard against gaps/races on the sequential ID
    while DoctorProfile.query.filter_by(doctor_id=doctor_id).first():
        doctor_id = f"DOCID{int(doctor_id[5:]) + 1:03d}"

    db.session.add(User(email=email, password_hash=generate_password_hash(password), role="doctor"))
    db.session.add(DoctorProfile(
        doctor_id=doctor_id, email=email, name=name,
        specialty=specialty, hospital_id=hospital_id,
    ))
    db.session.commit()

    return jsonify({
        "message": "Registration successful",
        "doctorId": doctor_id,
        "hospitalId": hospital_id,
        "hospitalName": DOCTOR_HOSPITALS[hospital_id],
    })


@doctor_portal_bp.route("/api/doctor-portal/login", methods=["POST"])
def portal_login():
    payload = request.get_json(silent=True) or {}
    hospital_id = clean_text(payload.get("hospitalId", "")).upper()
    doctor_id = clean_text(payload.get("doctorId", "")).upper()
    password = payload.get("password", "")

    if not hospital_id or not doctor_id or not password:
        return jsonify({"error": "hospitalId, doctorId and password are required"}), 400
    if hospital_id not in DOCTOR_HOSPITALS:
        return jsonify({"error": f"Unknown hospital ID '{hospital_id}'"}), 400

    profile = DoctorProfile.query.filter_by(doctor_id=doctor_id).first()
    if not profile:
        return jsonify({"error": f"Doctor ID '{doctor_id}' is not registered"}), 401
    if profile.hospital_id != hospital_id:
        return jsonify({
            "error": (f"{doctor_id} is registered at {DOCTOR_HOSPITALS.get(profile.hospital_id, profile.hospital_id)} "
                      f"({profile.hospital_id}), not {DOCTOR_HOSPITALS[hospital_id]}.")
        }), 403

    user = User.query.filter_by(email=profile.email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401

    session["user_email"] = profile.email
    session["user_role"] = "doctor"
    session["portal_doctor_id"] = profile.doctor_id
    session["portal_hospital_id"] = profile.hospital_id

    _seed_hospital_queue(profile.hospital_id)

    return jsonify({"message": "Login successful", "user": _current_doctor()})


@doctor_portal_bp.route("/api/doctor-portal/logout", methods=["POST"])
def portal_logout():
    session.clear()
    return jsonify({"message": "Logged out"})


# ---------------------------------------------------------------------------
# Workspace: queue + doctors + recommendations for the session hospital
# ---------------------------------------------------------------------------

@doctor_portal_bp.route("/api/doctor-portal/workspace", methods=["GET"])
def portal_workspace():
    guard = _portal_guard()
    if guard:
        return guard

    hospital_id = session["portal_hospital_id"]
    _seed_hospital_queue(hospital_id)

    rows = QueuePatient.query.filter_by(hospital_id=hospital_id).all()
    patients = [_serialize_patient(p) for p in rows]

    profiles = DoctorProfile.query.filter_by(hospital_id=hospital_id).all()
    active_counts = {}
    for p in patients:
        if p["assignedDoctor"] and p["status"] == "In Treatment":
            active_counts[p["assignedDoctor"]] = active_counts.get(p["assignedDoctor"], 0) + 1
    doctors = [{
        "id": d.doctor_id,
        "name": d.name,
        "specialty": d.specialty,
        "department": DOCTOR_HOSPITALS.get(d.hospital_id, ""),
        "status": "On Call" if active_counts.get(d.name) else "Available",
        "activePatients": active_counts.get(d.name, 0),
    } for d in profiles]

    return jsonify({
        "currentUser": _current_doctor(),
        "hospital": {"hospitalId": hospital_id, "hospitalName": DOCTOR_HOSPITALS[hospital_id]},
        "patients": patients,
        "doctors": doctors,
        "recommendations": _build_recommendations(patients),
    })


# ---------------------------------------------------------------------------
# Queue mutations
# ---------------------------------------------------------------------------

def _get_own_patient(patient_ref: str):
    return QueuePatient.query.filter_by(
        patient_ref=clean_text(patient_ref).upper(),
        hospital_id=session["portal_hospital_id"],
    ).first()


@doctor_portal_bp.route("/api/doctor-portal/queue/severity", methods=["POST"])
def portal_update_severity():
    guard = _portal_guard()
    if guard:
        return guard
    payload = request.get_json(silent=True) or {}
    p = _get_own_patient(payload.get("patientRef", ""))
    if not p:
        return jsonify({"error": "Patient not found in your hospital queue"}), 404
    try:
        score = max(0, min(100, int(payload.get("score"))))
    except (TypeError, ValueError):
        return jsonify({"error": "score (0-100) is required"}), 400

    old_band = p.risk_level
    p.severity_score = score
    p.risk_level, p.est_wait_minutes = _severity_details(score)
    _append_timeline(p, f"Severity score updated to {score} ({old_band} -> {p.risk_level})", "severity")
    db.session.commit()
    return jsonify({"patient": _serialize_patient(p)})


@doctor_portal_bp.route("/api/doctor-portal/queue/assign", methods=["POST"])
def portal_assign_doctor():
    guard = _portal_guard()
    if guard:
        return guard
    payload = request.get_json(silent=True) or {}
    p = _get_own_patient(payload.get("patientRef", ""))
    if not p:
        return jsonify({"error": "Patient not found in your hospital queue"}), 404
    doctor_name = clean_text(payload.get("doctorName") or "") or None

    p.assigned_doctor = doctor_name
    p.status = "In Treatment" if doctor_name else "Waiting"
    _append_timeline(p, f"Assigned to {doctor_name}" if doctor_name else "Doctor assignment removed", "doctor")
    db.session.commit()
    return jsonify({"patient": _serialize_patient(p)})


@doctor_portal_bp.route("/api/doctor-portal/queue/status", methods=["POST"])
def portal_update_status():
    guard = _portal_guard()
    if guard:
        return guard
    payload = request.get_json(silent=True) or {}
    p = _get_own_patient(payload.get("patientRef", ""))
    if not p:
        return jsonify({"error": "Patient not found in your hospital queue"}), 404
    status = clean_text(payload.get("status", ""))
    if status not in ("Waiting", "In Treatment", "Completed"):
        return jsonify({"error": "status must be Waiting | In Treatment | Completed"}), 400

    p.status = status
    if status == "Completed":
        p.assigned_doctor = None
    _append_timeline(p, f"Patient status changed to {status}",
                     "completed" if status == "Completed" else "status")
    db.session.commit()
    return jsonify({"patient": _serialize_patient(p)})


@doctor_portal_bp.route("/api/doctor-portal/queue/admit", methods=["POST"])
def portal_admit():
    guard = _portal_guard()
    if guard:
        return guard
    payload = request.get_json(silent=True) or {}
    name = clean_text(payload.get("name", ""))
    disease = clean_text(payload.get("disease", ""))
    if not name or not disease:
        return jsonify({"error": "name and disease are required"}), 400

    symptoms = [clean_text(s) for s in payload.get("symptoms", []) if clean_text(s)]
    vitals = payload.get("vitals") or {}

    score = payload.get("severityScore")
    ai_scored = False
    if not isinstance(score, int):
        # No manual score - let the AI triage engine assess it (Claude-first chain).
        triage = generate_triage_routing(
            f"Patient: {name}. Condition: {disease}. Symptoms: {', '.join(symptoms)}. Vitals: {vitals}")
        score = int(triage.get("severity_score", 40) or 40)
        ai_scored = True
    score = max(0, min(100, score))
    band, wait = _severity_details(score)

    import random
    ref = f"P-{random.randint(1000, 9999)}"
    while QueuePatient.query.filter_by(patient_ref=ref).first():
        ref = f"P-{random.randint(1000, 9999)}"

    row = QueuePatient(
        patient_ref=ref,
        hospital_id=session["portal_hospital_id"],
        name=name,
        age=int(payload.get("age") or 0),
        gender=clean_text(payload.get("gender", "Other")) or "Other",
        disease=disease,
        symptoms_json=json.dumps(symptoms),
        severity_score=score, risk_level=band, est_wait_minutes=wait,
        status="Waiting",
        vitals_json=json.dumps({
            "bp": clean_text(str(vitals.get("bp", "120/80"))),
            "heartRate": int(vitals.get("heartRate") or 75),
            "temp": float(vitals.get("temp") or 98.6),
            "o2": int(vitals.get("o2") or 98),
        }),
        history_json=json.dumps([clean_text(h) for h in payload.get("medicalHistory", []) if clean_text(h)]),
        timeline_json="[]",
        notes=clean_text(payload.get("notes", "")),
        emergency_contact_json=json.dumps(payload.get("emergencyContact") or {}),
        photo_url=_avatar(name),
    )
    _append_timeline(row, f"Admission logged: {disease} (awaiting report for emergency assessment)", "admission")
    if ai_scored:
        _append_timeline(row, f"Provisional AI severity from symptoms: {score} ({band})", "severity")
    db.session.add(row)
    db.session.commit()
    return jsonify({"patient": _serialize_patient(row)})


@doctor_portal_bp.route("/api/doctor-portal/assistant", methods=["POST"])
def portal_assistant():
    """MedBot clinical support chat for logged-in doctors."""
    guard = _portal_guard()
    if guard:
        return guard

    payload = request.get_json(silent=True) or {}
    messages = payload.get("messages", [])
    if not messages:
        return jsonify({"error": "messages array is required"}), 400

    cleaned = []
    for m in messages:
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") \
                or not isinstance(m.get("content"), str):
            return jsonify({"error": "Invalid message format"}), 400
        cleaned.append({"role": m["role"], "content": m["content"][:2000]})

    result = chat_with_doctor_assistant(cleaned[-16:])
    return jsonify({
        "reply": result["reply"],
        "source": result["source"],
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@doctor_portal_bp.route("/api/doctor-portal/queue/notes", methods=["POST"])
def portal_save_notes():
    guard = _portal_guard()
    if guard:
        return guard
    payload = request.get_json(silent=True) or {}
    p = _get_own_patient(payload.get("patientRef", ""))
    if not p:
        return jsonify({"error": "Patient not found in your hospital queue"}), 404
    notes = clean_text(payload.get("notes", ""))
    p.notes = notes
    _append_timeline(p, f"Practitioner updated medical notes: \"{notes[:60]}{'...' if len(notes) > 60 else ''}\"", "status")
    db.session.commit()
    return jsonify({"patient": _serialize_patient(p)})


@doctor_portal_bp.route("/api/doctor-portal/queue/report", methods=["POST"])
def portal_analyze_report():
    """Attach/analyze a patient's report (pasted text or PDF/TXT upload).
    THIS is what drives the emergency alert: the AI triages the report's
    intensity, re-scores the patient, and flips has_report so connected
    doctors' clients raise the alert."""
    guard = _portal_guard()
    if guard:
        return guard

    report_text = ""
    patient_ref = ""
    if request.files.get("file"):
        f = request.files["file"]
        patient_ref = clean_text(request.form.get("patientRef", ""))
        try:
            if (f.filename or "").lower().endswith(".pdf"):
                import PyPDF2
                from io import BytesIO
                reader = PyPDF2.PdfReader(BytesIO(f.read()))
                report_text = "\n".join((page.extract_text() or "") for page in reader.pages)
            else:
                report_text = f.read().decode("utf-8", errors="ignore")
        except Exception as e:  # noqa: BLE001
            return jsonify({"error": f"Failed to read file: {e}"}), 400
    else:
        payload = request.get_json(silent=True) or {}
        patient_ref = clean_text(payload.get("patientRef", ""))
        report_text = (payload.get("reportText") or "").strip()

    if not patient_ref:
        return jsonify({"error": "patientRef is required"}), 400
    if not report_text.strip():
        return jsonify({"error": "Report text is empty"}), 400

    p = _get_own_patient(patient_ref)
    if not p:
        return jsonify({"error": "Patient not found in your hospital queue"}), 404

    triage = generate_triage_routing(
        f"Patient: {p.name}, {p.age} y/o. Admitted with: {p.disease}.\n\nReport:\n{report_text[:6000]}")
    score = max(0, min(100, int(triage.get("severity_score", p.severity_score) or p.severity_score)))
    band, wait = _severity_details(score)

    old_band = p.risk_level
    p.severity_score = score
    p.risk_level, p.est_wait_minutes = band, wait
    p.has_report = True
    summary = clean_text(triage.get("summary", ""))[:400]
    if summary:
        p.notes = ((p.notes or "") + f"\n[Report AI] {summary}").strip()
    _append_timeline(p, f"Report analyzed - AI intensity {score} ({old_band} -> {band}). {summary[:120]}", "severity")
    db.session.commit()

    return jsonify({
        "patient": _serialize_patient(p),
        "triage": {
            "severityScore": score,
            "riskLevel": band,
            "emergencyAlert": bool(triage.get("emergency_alert", score > 70)),
            "departmentRouting": triage.get("department_routing", ""),
            "summary": summary,
        },
    })


# ---------------------------------------------------------------------------
# Hospital-record search + AI report summary with emergency ranking/scheduling
# ---------------------------------------------------------------------------

def _schedule_slot(band: str) -> str:
    return {
        "Critical": "Immediate - treat now",
        "High": "Within 15 minutes",
        "Medium": "Within 45 minutes",
        "Low": "Routine - within 90 minutes",
    }.get(band, "Routine")


@doctor_portal_bp.route("/api/doctor-portal/search-report", methods=["GET"])
def portal_search_report():
    guard = _portal_guard()
    if guard:
        return guard

    hospital_id = clean_text(request.args.get("hospitalId", "")).upper()
    patient_id = clean_text(request.args.get("patientId", "")).upper()
    if not hospital_id or not patient_id:
        return jsonify({"error": "hospitalId and patientId are required"}), 400
    if hospital_id not in DOCTOR_HOSPITALS:
        return jsonify({"error": f"Unknown hospital ID '{hospital_id}'. Valid IDs: {', '.join(DOCTOR_HOSPITALS)}"}), 400

    legacy_hid = DOCTOR_HOSPITAL_ALIASES.get(hospital_id, hospital_id)

    # Resolve the record from the hospital-record universe (same data the
    # patient/student dashboards use).
    record = MOCK_HOSPITAL_PATIENT_REPORTS.get(patient_id)
    report = None
    if record:
        expected = clean_text(record.get("hospitalId", "")).upper()
        if expected and expected != legacy_hid:
            return jsonify({"error": f"Patient {patient_id} is not registered under {DOCTOR_HOSPITALS[hospital_id]}."}), 404
        report = {
            "patientName": record["patientName"],
            "age": record.get("age"),
            "diagnosis": record["diagnosis"],
            "medicalTests": record["medicalTests"],
            "treatmentDone": record["treatmentDone"],
        }
    elif patient_id in MOCK_PATIENTS:
        pat_report = build_hospital_style_report_from_patient(patient_id, MOCK_PATIENTS[patient_id], [])
        report = {
            "patientName": pat_report.get("patientName"),
            "age": pat_report.get("age"),
            "diagnosis": pat_report.get("diagnosis"),
            "medicalTests": pat_report.get("medicalTests", {}),
            "treatmentDone": pat_report.get("treatmentDone", []),
        }
    if not report:
        return jsonify({"error": f"No record found for patient ID '{patient_id}'. Try PAT001-PAT010."}), 404

    context = (f"Diagnosis: {report['diagnosis']}. Tests: {report['medicalTests']}. "
               f"Treatment done: {report['treatmentDone']}")

    # Deep clinical analysis (Claude -> Gemini) - the doctor-facing counterpart
    # of the student section's summary.
    analysis = report_intelligence.analyze_diagnosis(
        report["diagnosis"], context, audience="clinical")

    # Emergency-intensity scoring + scheduling vs. the live hospital queue.
    triage = generate_triage_routing(context)
    score = int(triage.get("severity_score", 40) or 40)
    band, wait = _severity_details(score)

    my_hospital = session["portal_hospital_id"]
    open_queue = QueuePatient.query.filter(
        QueuePatient.hospital_id == my_hospital,
        QueuePatient.status != "Completed",
    ).all()
    outranked = sum(1 for q in open_queue if q.severity_score < score)
    position = len(open_queue) - outranked + 1

    return jsonify({
        "patientId": patient_id,
        "hospitalId": hospital_id,
        "hospitalName": DOCTOR_HOSPITALS[hospital_id],
        "report": report,
        "analysis": analysis,
        "ranking": {
            "severityScore": score,
            "riskLevel": band,
            "emergencyAlert": bool(triage.get("emergency_alert", score > 70)),
            "departmentRouting": triage.get("department_routing", ""),
            "queuePosition": position,
            "queueSize": len(open_queue),
            "wouldRankAbove": outranked,
            "estimatedWaitMinutes": wait,
            "recommendedSlot": _schedule_slot(band),
            "triageSummary": triage.get("summary", ""),
        },
    })


@doctor_portal_bp.route("/api/doctor-portal/queue/admit-from-report", methods=["POST"])
def portal_admit_from_report():
    """One click: put a searched hospital-record patient into the live queue
    with the AI-assessed severity."""
    guard = _portal_guard()
    if guard:
        return guard
    payload = request.get_json(silent=True) or {}
    name = clean_text(payload.get("patientName", ""))
    disease = clean_text(payload.get("diagnosis", ""))
    score = payload.get("severityScore")
    if not name or not disease or not isinstance(score, int):
        return jsonify({"error": "patientName, diagnosis and severityScore are required"}), 400

    band, wait = _severity_details(score)
    import random
    ref = f"P-{random.randint(1000, 9999)}"
    while QueuePatient.query.filter_by(patient_ref=ref).first():
        ref = f"P-{random.randint(1000, 9999)}"

    row = QueuePatient(
        patient_ref=ref,
        hospital_id=session["portal_hospital_id"],
        name=name,
        age=int(payload.get("age") or 0),
        gender=clean_text(payload.get("gender", "Other")) or "Other",
        disease=disease,
        symptoms_json="[]",
        severity_score=max(0, min(100, score)), risk_level=band, est_wait_minutes=wait,
        status="Waiting",
        vitals_json=json.dumps({"bp": "120/80", "heartRate": 75, "temp": 98.6, "o2": 98}),
        history_json="[]",
        timeline_json="[]",
        notes=f"Admitted from hospital-record search ({clean_text(payload.get('sourcePatientId', ''))}).",
        emergency_contact_json="{}",
        photo_url=_avatar(name),
        has_report=True,  # severity came from an AI-analyzed hospital report
    )
    _append_timeline(row, f"Admitted from record search: {disease}", "admission")
    _append_timeline(row, f"AI triage severity: {row.severity_score} ({band})", "severity")
    db.session.add(row)
    db.session.commit()
    return jsonify({"patient": _serialize_patient(row)})
