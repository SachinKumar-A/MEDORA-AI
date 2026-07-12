from datetime import datetime
from flask import Blueprint, jsonify, request, session

from ..models import db, DoctorRequest, AccessRequest, DoctorAccessGrant, HealthProfile, DoctorSuggestion, PatientCase
from ..helpers import (
    auth_required,
    clean_text,
    find_doctor,
    MOCK_DOCTORS,
    diagnosis_to_doctor_category
)
from ..ai_engine import generate_doctor_analysis, generate_triage_routing
from .. import report_intelligence
import PyPDF2
from io import BytesIO

doctor_bp = Blueprint("doctor", __name__)


def _severity_band(score: int) -> str:
    """Maps a 0-100 AI severity score to a display urgency band.
    Single source of truth so doctor.py and the frontend agree."""
    if score >= 80:
        return "EMERGENCY"
    if score >= 60:
        return "HIGH"
    if score >= 35:
        return "MODERATE"
    return "LOW"


@doctor_bp.route("/api/prototype/doctor-assist", methods=["POST"])
def doctor_assist():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401

    payload = request.get_json(silent=True) or {}
    provider = clean_text(payload.get("provider", "auto")).lower()
    case_note = clean_text(payload.get("caseNote", ""))
    doctor_name = clean_text(payload.get("doctorName", ""))

    if not case_note:
        return jsonify({"error": "caseNote is required"}), 400

    result = generate_doctor_analysis(case_note, provider)

    req_record = DoctorRequest(
        doctor_name=doctor_name or "Unknown",
        provider=provider,
        case_note=case_note,
        result_json=str(result),
        created_at=datetime.now().isoformat()
    )
    db.session.add(req_record)
    db.session.commit()

    return jsonify(result)


@doctor_bp.route("/api/prototype/doctor/upload", methods=["POST"])
def doctor_upload():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    text = ""
    try:
        if file.filename.lower().endswith(".pdf"):
            reader = PyPDF2.PdfReader(BytesIO(file.read()))
            for page in reader.pages:
                text += page.extract_text() + "\n"
        else:
            text = file.read().decode("utf-8", errors="ignore")
    except Exception as e:
        return jsonify({"error": f"Failed to read file: {str(e)}"}), 400

    if not text.strip():
        return jsonify({"error": "Extracted text is empty"}), 400
        
    # Provider fallback is built into generate_triage_routing
    try:
        triage_result = generate_triage_routing(text, prefer_provider="claude")
    except Exception as e:
        return jsonify({"error": f"Triage generation failed: {str(e)}"}), 500

    import random
    patient_id = f"PID-{random.randint(1000, 9999)}"
    severity_score = int(triage_result.get("severity_score", 0) or 0)
    band = _severity_band(severity_score)

    diagnosis_guess = triage_result.get("department_routing") or triage_result.get("summary", "")
    intelligence = report_intelligence.get_full_report_intelligence(
        diagnosis=diagnosis_guess, context=text[:3000], audience="clinical",
    )

    case = PatientCase(
        case_ref=patient_id,
        diagnosis_summary=triage_result.get("summary", ""),
        severity_score=severity_score,
        urgency=band,
        emergency_alert=bool(triage_result.get("emergency_alert", False)),
        department_routing=triage_result.get("department_routing", ""),
        source="upload",
    )
    db.session.add(case)
    db.session.commit()

    return jsonify({
        "patientId": patient_id,
        "triage": triage_result,
        "urgency": band,
        "reportIntelligence": intelligence,
        "extractedText": text[:500] + "..." if len(text) > 500 else text
    })


@doctor_bp.route("/api/prototype/doctor/access-queue", methods=["GET"])
def doctor_access_queue():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    requests_db = AccessRequest.query.order_by(AccessRequest.id.desc()).all()
    items = []
    
    for req in requests_db:
        profile = HealthProfile.query.filter_by(public_id=req.public_id).first()
        grant = DoctorAccessGrant.query.filter_by(public_id=req.public_id).first()
        
        # We need to construct dict representation like original
        req_dict = {
            "requestId": req.request_id,
            "publicId": req.public_id,
            "patientEmail": req.patient_email,
            "doctorId": req.doctor_id,
            "doctorName": req.doctor_name,
            "note": req.note,
            "status": req.status,
            "requestedAt": req.requested_at,
        }
        
        metrics = {}
        riskLevel = None
        if profile:
            import json
            metrics = json.loads(profile.metrics_json) if profile.metrics_json else {}
            try:
                report = json.loads(profile.report_json) if profile.report_json else {}
                riskLevel = report.get("riskLevel")
            except:
                pass
                
        grant_dict = None
        if grant:
            grant_dict = {
                "granted": True,
                "doctor": grant.doctor_name,
                "doctorName": grant.doctor_name,
                "doctorId": grant.doctor_id,
                "specialty": grant.specialty,
                "onlineMeetingId": grant.online_meeting_id,
                "doctorNote": grant.doctor_note,
                "grantedAt": grant.granted_at,
            }

        items.append({
            **req_dict,
            "metrics": metrics,
            "riskLevel": riskLevel,
            "doctorGrant": grant_dict,
        })
        
    return jsonify({"requests": items, "doctors": MOCK_DOCTORS})


@doctor_bp.route("/api/prototype/doctor/grant-access", methods=["POST"])
def doctor_grant_access():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    payload = request.get_json(silent=True) or {}
    public_id = clean_text(payload.get("publicId", "")).upper()
    doctor_note = clean_text(payload.get("doctorNote", ""))
    provided_meeting_id = clean_text(payload.get("onlineMeetingId", ""))

    profile = HealthProfile.query.filter_by(public_id=public_id).first()
    if not profile:
        return jsonify({"error": "Record not found"}), 404

    linked_request = AccessRequest.query.filter_by(public_id=public_id).filter(AccessRequest.status.in_(["PENDING", "GRANTED"])).order_by(AccessRequest.id.desc()).first()
    
    doctor_id = clean_text(linked_request.doctor_id).upper() if linked_request else ""
    doctor_meta = find_doctor(doctor_id) if doctor_id else {}
    doctor_name = (
        (linked_request.doctor_name if linked_request else None)
        or doctor_meta.get("name")
        or session.get("user_email")
        or "Doctor"
    )
    online_meeting_id = provided_meeting_id or f"CONSULT-{public_id}-{(doctor_id or 'DOC')[-3:]}"
    
    grant = DoctorAccessGrant(
        public_id=public_id,
        doctor_name=doctor_name,
        doctor_id=doctor_id,
        specialty=doctor_meta.get("specialty", "General Medicine"),
        online_meeting_id=online_meeting_id,
        doctor_note=doctor_note or "Access enabled for fitness report discussion and follow-up.",
        granted_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.session.add(grant)
    
    profile.access_status = "GRANTED"
    profile.doctor_assigned = doctor_name

    # Update PENDING requests to GRANTED
    pending_reqs = AccessRequest.query.filter_by(public_id=public_id, status="PENDING").all()
    for req in pending_reqs:
        req.status = "GRANTED"

    db.session.commit()

    return jsonify({"publicId": public_id, "grant": {
        "granted": True,
        "doctor": doctor_name,
        "doctorName": doctor_name,
        "doctorId": doctor_id,
        "specialty": grant.specialty,
        "onlineMeetingId": online_meeting_id,
        "doctorNote": grant.doctor_note,
        "grantedAt": grant.granted_at,
    }})


@doctor_bp.route("/api/prototype/doctor/update-meeting-session", methods=["POST"])
def doctor_update_meeting_session():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    payload = request.get_json(silent=True) or {}
    public_id = clean_text(payload.get("publicId", "")).upper()
    meeting_id = clean_text(payload.get("meetingId", ""))

    if not public_id:
        return jsonify({"error": "publicId is required"}), 400

    grant = DoctorAccessGrant.query.filter_by(public_id=public_id).first()
    if not grant:
        return jsonify({"error": "No accepted/granted record found for this FIT ID."}), 404

    doctor_id = clean_text(grant.doctor_id).upper() or "DOC"
    final_meeting_id = meeting_id or f"CONSULT-{public_id}-{doctor_id[-3:]}"

    grant.online_meeting_id = final_meeting_id
    grant.meeting_updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db.session.commit()

    return jsonify({
        "publicId": public_id,
        "meetingId": final_meeting_id,
        "doctorName": grant.doctor_name or session.get("user_email") or "Doctor",
        "updatedAt": grant.meeting_updated_at,
    })


@doctor_bp.route("/api/prototype/doctor/analyze-report", methods=["POST"])
def doctor_analyze_report():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    payload = request.get_json(silent=True) or {}
    public_id = clean_text(payload.get("publicId", "")).upper()
    provider = clean_text(payload.get("provider", "auto")).lower()

    if not public_id:
        return jsonify({"error": "publicId is required"}), 400

    profile = HealthProfile.query.filter_by(public_id=public_id).first()
    if not profile:
        return jsonify({"error": "Record not found"}), 404

    import json
    try:
        report_data = json.loads(profile.report_json) if profile.report_json else {}
    except:
        report_data = {}
    try:
        metrics_data = json.loads(profile.metrics_json) if profile.metrics_json else {}
    except:
        metrics_data = {}
        
    case_context = f"Patient ID: {public_id}\nRisk Level: {report_data.get('riskLevel', 'MODERATE')}\nSummary: {report_data.get('summary', '')}\nMetrics: {str(metrics_data)}"

    ai_analysis = generate_doctor_analysis(case_context, provider)
    intelligence = report_intelligence.get_full_report_intelligence(
        diagnosis=report_data.get("summary", "(unspecified)"),
        context=case_context,
        audience="clinical",
        prefer_analysis=None if provider in ("auto", "mock") else provider,
    )

    return jsonify({
        "publicId": public_id,
        "patientReport": {
            "riskLevel": report_data.get("riskLevel"),
            "summary": report_data.get("summary"),
            "metrics": metrics_data,
        },
        "aiSuggestions": ai_analysis,
        "reportIntelligence": intelligence,
        "analyzedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })


@doctor_bp.route("/api/prototype/doctor/send-treatment-suggestion", methods=["POST"])
def doctor_send_treatment_suggestion():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    payload = request.get_json(silent=True) or {}
    public_id = clean_text(payload.get("publicId", "")).upper()
    doctor_id = clean_text(payload.get("doctorId", "")).upper()
    treatment_plan = clean_text(payload.get("treatmentPlan", ""))
    medications = clean_text(payload.get("medications", ""))
    followup_date = clean_text(payload.get("followupDate", ""))
    category = clean_text(payload.get("category", ""))

    if not public_id or not treatment_plan:
        return jsonify({"error": "publicId and treatmentPlan are required"}), 400

    profile = HealthProfile.query.filter_by(public_id=public_id).first()
    if not profile:
        return jsonify({"error": "Patient record not found"}), 404

    if not category:
        import json
        try:
            report_data = json.loads(profile.report_json) if profile.report_json else {}
            summary = report_data.get("summary", "")
        except:
            summary = ""
        category = diagnosis_to_doctor_category(summary) or "General"

    doctor_meta = find_doctor(doctor_id) if doctor_id else {}
    doctor_name = doctor_meta.get("name") or session.get("user_email") or "Doctor"

    suggestion_id = f"SUGG-{public_id}-{DoctorSuggestion.query.count() + 1:04d}"

    sugg = DoctorSuggestion(
        suggestion_id=suggestion_id,
        public_id=public_id,
        doctor_id=doctor_id,
        doctor_name=doctor_name,
        doctor_specialty=doctor_meta.get("specialty", "General Medicine"),
        category=category,
        treatment_plan=treatment_plan,
        medications=medications,
        followup_date=followup_date,
        status="ACTIVE",
        sent_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.session.add(sugg)
    db.session.commit()

    return jsonify({
        "suggestionId": suggestion_id,
        "publicId": public_id,
        "message": f"Treatment suggestion sent to patient by {doctor_name}",
        "suggestion": {
            "suggestionId": suggestion_id,
            "publicId": public_id,
            "doctorId": doctor_id,
            "doctorName": doctor_name,
            "doctorSpecialty": sugg.doctor_specialty,
            "category": category,
            "treatmentPlan": treatment_plan,
            "medications": medications,
            "followupDate": followup_date,
            "status": "ACTIVE",
            "sentAt": sugg.sent_at
        },
    })


@doctor_bp.route("/api/prototype/doctor/priority-queue", methods=["GET"])
def doctor_priority_queue():
    """Cases ordered by true clinical severity only - nurse escalation first,
    then AI severity score. No room/floor/stay-tier field exists on PatientCase,
    so a patient's hospital-stay tier can never affect this ordering."""
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    cases = PatientCase.query.filter_by(status="OPEN").order_by(
        PatientCase.nurse_escalated.desc(), PatientCase.severity_score.desc()
    ).all()

    queue = [{
        "caseRef": c.case_ref,
        "publicId": c.public_id,
        "patientName": c.patient_name,
        "diagnosisSummary": c.diagnosis_summary,
        "severityScore": c.severity_score,
        "urgency": c.urgency,
        "emergencyAlert": c.emergency_alert,
        "departmentRouting": c.department_routing,
        "nurseEscalated": c.nurse_escalated,
        "escalatedNote": c.escalated_note,
        "createdAt": c.created_at,
    } for c in cases]

    return jsonify({"queue": queue, "count": len(queue)})


@doctor_bp.route("/api/prototype/doctor/escalate-case", methods=["POST"])
def doctor_escalate_case():
    """Lets a nurse/doctor manually flag a case as an emergency - the only
    way to jump the queue besides a higher AI severity score."""
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "doctor":
        return jsonify({"error": "Access restricted to doctors"}), 403

    payload = request.get_json(silent=True) or {}
    case_ref = clean_text(payload.get("caseRef", "")).upper()
    note = clean_text(payload.get("note", ""))

    if not case_ref:
        return jsonify({"error": "caseRef is required"}), 400

    case = PatientCase.query.filter_by(case_ref=case_ref).first()
    if not case:
        return jsonify({"error": "Case not found"}), 404

    case.nurse_escalated = True
    case.escalated_by = session.get("user_email")
    case.escalated_note = note
    case.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    db.session.commit()

    return jsonify({
        "caseRef": case.case_ref,
        "nurseEscalated": case.nurse_escalated,
        "escalatedBy": case.escalated_by,
        "escalatedNote": case.escalated_note,
        "updatedAt": case.updated_at,
    })
