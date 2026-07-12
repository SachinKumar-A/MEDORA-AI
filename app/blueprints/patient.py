import json
import re
from datetime import datetime
from flask import Blueprint, jsonify, request, session

from ..models import (
    db, PatientReport, HealthProfile, AccessRequest, DoctorAccessGrant, ChatMessage, CustomHospital
)
from ..helpers import (
    auth_required, clean_text,
    MOCK_DOCTORS, MOCK_HOSPITALS, MOCK_HOSPITAL_PATIENT_REPORTS, MOCK_PATIENTS,
    build_public_metrics_snapshot, build_public_report, build_public_fake_reports,
    doctor_exists, find_doctor_name, find_hospital, find_hospital_by_name,
    hospital_personal_ids, build_hospital_style_report_from_patient,
    treatment_categories_from_lines, diagnosis_to_doctor_category
)
from ..ai_engine import generate_patient_wellness_report, chat_with_patient
from .. import report_intelligence

patient_bp = Blueprint("patient", __name__)


@patient_bp.route("/api/prototype/patient-report", methods=["POST"])
def patient_report():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401

    payload = request.get_json(silent=True) or {}
    provider = clean_text(payload.get("provider", "auto")).lower()
    hospital_id = clean_text(payload.get("hospitalId", ""))
    metrics = clean_text(payload.get("metrics", ""))

    if not hospital_id:
        return jsonify({"error": "hospitalId is required"}), 400
    if not metrics:
        return jsonify({"error": "metrics is required"}), 400

    # Assume metrics is a JSON string or dict
    try:
        metrics_dict = json.loads(metrics) if isinstance(metrics, str) else metrics
    except:
        metrics_dict = {"raw": metrics}

    result = generate_patient_wellness_report(metrics_dict, provider)

    report = PatientReport.query.filter_by(hospital_id=hospital_id).first()
    if not report:
        report = PatientReport(hospital_id=hospital_id)
        db.session.add(report)
        
    report.metrics = metrics
    report.ai_report_json = json.dumps(result)
    report.updated_at = datetime.now().isoformat()
    db.session.commit()

    return jsonify(result)


@patient_bp.route("/api/prototype/public/my-records", methods=["GET"])
def public_my_records():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    email = session.get("user_email")
    profiles = HealthProfile.query.filter_by(email=email).order_by(HealthProfile.created_at.desc()).all()
    
    records = []
    for p in profiles:
        try:
            report_data = json.loads(p.report_json) if p.report_json else {}
        except:
            report_data = {}
            
        records.append({
            "publicId": p.public_id,
            "createdAt": p.created_at,
            "riskLevel": report_data.get("riskLevel"),
            "accessStatus": p.access_status,
            "doctorAssigned": p.doctor_assigned,
        })
        
    return jsonify({
        "records": records,
        "doctors": MOCK_DOCTORS,
        "doctorCategories": sorted({d["category"] for d in MOCK_DOCTORS}),
    })


@patient_bp.route("/api/prototype/public/search-doctors", methods=["GET"])
def public_search_doctors():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    query = clean_text(request.args.get("q", "")).lower()
    category = clean_text(request.args.get("category", "")).lower()
    sort_by = clean_text(request.args.get("sort", "top")).lower()

    results = []
    for doctor in MOCK_DOCTORS:
        if query and query not in doctor["id"].lower() and query not in doctor["name"].lower():
            continue
        if category and category != "all" and category != doctor["category"].lower():
            continue
        results.append(doctor)

    if sort_by == "new":
        results.sort(key=lambda d: d.get("joinedAt", ""), reverse=True)
    else:
        results.sort(key=lambda d: d.get("rating", 0), reverse=True)

    return jsonify({"doctors": results, "count": len(results)})


@patient_bp.route("/api/prototype/public/generate-report", methods=["POST"])
def public_generate_report():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    payload = request.get_json(silent=True) or {}
    provider = clean_text(payload.get("provider", "auto")).lower()
    metrics = build_public_metrics_snapshot(payload)

    if not any(metrics.values()):
        # "Sync Wearables" sends no explicit metrics - simulate a 7-day device pull
        # so the flow works without manual entry (prototype wearable integration).
        import random
        metrics = {
            "restingHeartRate": str(random.randint(58, 88)),
            "bloodPressure": f"{random.randint(105, 135)}/{random.randint(68, 88)}",
            "sleepHours": str(random.randint(5, 9)),
            "stepsPerDay": str(random.randint(3000, 12000)),
            "exerciseMinutes": str(random.randint(0, 60)),
            "waterIntake": str(random.randint(1, 4)),
            "weight": str(random.randint(55, 90)),
            "fastingGlucose": str(random.randint(80, 130)),
        }

    public_id = f"FIT{HealthProfile.query.count() + 1:03d}"
    report = build_public_report(metrics, provider)
    report["fitId"] = public_id
    report["fitReportId"] = f"FIT-REP-{public_id}"
    
    fake_reports = build_public_fake_reports(public_id, metrics, report)
    
    profile = HealthProfile(
        public_id=public_id,
        email=session["user_email"],
        metrics_json=json.dumps(metrics),
        report_json=json.dumps(report),
        fake_reports_json=json.dumps(fake_reports),
        doctor_assigned=None,
        access_status="PRIVATE",
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.session.add(profile)
    db.session.commit()
    
    return jsonify({
        "publicId": public_id,
        "email": profile.email,
        "metrics": metrics,
        "report": report,
        "fakeReports": fake_reports,
        "createdAt": profile.created_at,
        "doctorAssigned": profile.doctor_assigned,
        "accessStatus": profile.access_status,
    })


@patient_bp.route("/api/prototype/public/request-access", methods=["POST"])
def public_request_access():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    payload = request.get_json(silent=True) or {}
    public_id = clean_text(payload.get("publicId", "")).upper()
    doctor_id = clean_text(payload.get("doctorId", "")).upper()
    note = clean_text(payload.get("note", ""))

    profile = HealthProfile.query.filter_by(public_id=public_id).first()
    if not profile or profile.email != session.get("user_email"):
        return jsonify({"error": "Record not found"}), 404
    if not doctor_id:
        return jsonify({"error": "doctorId is required"}), 400
    if not doctor_exists(doctor_id):
        return jsonify({"error": "Invalid doctorId. Use a listed doctor ID."}), 400

    request_id = f"REQ-{AccessRequest.query.count() + 1:03d}"
    doctor_name = find_doctor_name(doctor_id)
    
    req_item = AccessRequest(
        request_id=request_id,
        public_id=public_id,
        patient_email=session.get("user_email"),
        doctor_id=doctor_id,
        doctor_name=doctor_name,
        note=note or "Requesting doctor review and access enablement.",
        status="PENDING",
        requested_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.session.add(req_item)
    
    profile.access_status = "PENDING"
    profile.doctor_assigned = doctor_name
    db.session.commit()
    
    return jsonify({
        "requestId": request_id,
        "publicId": public_id,
        "patientEmail": req_item.patient_email,
        "doctorId": doctor_id,
        "doctorName": doctor_name,
        "note": req_item.note,
        "status": "PENDING",
        "requestedAt": req_item.requested_at,
    })


@patient_bp.route("/api/prototype/public/notifications", methods=["GET"])
def public_notifications():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    email = session.get("user_email")
    profiles = HealthProfile.query.filter_by(email=email).all()
    user_public_ids = [p.public_id for p in profiles]
    
    items = []
    
    if user_public_ids:
        # Access requests
        reqs = AccessRequest.query.filter(AccessRequest.public_id.in_(user_public_ids)).all()
        for req in reqs:
            items.append({
                "type": "DOCTOR_ACCESS_REQUEST",
                "publicId": req.public_id,
                "requestId": req.request_id,
                "status": req.status,
                "message": f"Doctor access request {req.status.lower()} for {req.public_id} ({req.doctor_name}).",
                "createdAt": req.requested_at,
            })
            
        # Grants
        grants = DoctorAccessGrant.query.filter(DoctorAccessGrant.public_id.in_(user_public_ids)).all()
        for grant in grants:
            items.append({
                "type": "DOCTOR_ACCESS_GRANTED",
                "publicId": grant.public_id,
                "status": "GRANTED",
                "message": f"Access granted by {grant.doctor_name} for {grant.public_id}. You can now view detailed report sections.",
                "createdAt": grant.granted_at,
                "doctorNote": grant.doctor_note,
            })

    items.sort(key=lambda i: i.get("createdAt", ""), reverse=True)
    return jsonify({"notifications": items, "count": len(items)})


@patient_bp.route("/api/prototype/public/save-hospital-session", methods=["POST"])
def public_save_hospital_session():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    payload = request.get_json(silent=True) or {}
    hospital_id = clean_text(payload.get("hospitalId", "")).upper()
    hospital_name = clean_text(payload.get("hospitalName", ""))

    if not hospital_id and not hospital_name:
        return jsonify({"error": "Provide hospitalId or hospitalName"}), 400

    custom_db = CustomHospital.query.all()
    custom_list = [{"hospitalId": h.hospital_id, "hospitalName": h.hospital_name, "city": h.city} for h in custom_db]

    by_id = find_hospital(hospital_id=hospital_id, hospital_name="", custom_hospitals=custom_list) if hospital_id else {}
    by_name = find_hospital(hospital_id="", hospital_name=hospital_name, custom_hospitals=custom_list) if hospital_name else {}
    if by_id and by_name and by_id.get("hospitalId") != by_name.get("hospitalId"):
        return jsonify({
            "error": "Hospital ID and hospital name refer to different hospitals. Please use a matching pair.",
            "hospitalById": by_id,
            "hospitalByName": by_name,
        }), 400

    existing = find_hospital(hospital_id=hospital_id, hospital_name=hospital_name, custom_hospitals=custom_list)
    if existing:
        return jsonify({
            "alreadyExists": True,
            "status": "ACTIVE",
            "hospital": existing,
            "message": "Hospital session already exists. Synced with lookup fields.",
        })

    new_hosp_id = hospital_id or f"HOSP{len(MOCK_HOSPITALS) + len(custom_list) + 1:04d}"
    new_hospital = CustomHospital(
        hospital_id=new_hosp_id,
        hospital_name=hospital_name or "Unnamed Hospital",
        city="Custom"
    )
    db.session.add(new_hospital)
    db.session.commit()
    
    return jsonify({
        "alreadyExists": False,
        "status": "ACTIVE",
        "hospital": {"hospitalId": new_hosp_id, "hospitalName": new_hospital.hospital_name, "city": "Custom"},
        "message": "Hospital session saved successfully.",
    })


@patient_bp.route("/api/prototype/public/hospital-report", methods=["POST"])
def public_hospital_report():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    payload = request.get_json(silent=True) or {}
    hospital_id = clean_text(payload.get("hospitalId", "")).upper()
    hospital_name = clean_text(payload.get("hospitalName", ""))
    personal_id = clean_text(payload.get("personalId", "")).upper()

    if not personal_id:
        return jsonify({"error": "personalId is required"}), 400
    if not hospital_id and not hospital_name:
        return jsonify({"error": "Provide hospitalId or hospitalName"}), 400

    record = MOCK_HOSPITAL_PATIENT_REPORTS.get(personal_id)
    
    custom_db = CustomHospital.query.all()
    custom_list = [{"hospitalId": h.hospital_id, "hospitalName": h.hospital_name, "city": h.city} for h in custom_db]
    
    selected_hospital = find_hospital(hospital_id=hospital_id, hospital_name=hospital_name, custom_hospitals=custom_list)

    if not record and personal_id.startswith("PAT") and personal_id in MOCK_PATIENTS:
        pat_report = build_hospital_style_report_from_patient(personal_id, MOCK_PATIENTS[personal_id], custom_list)
        report_hospital = find_hospital(hospital_id=pat_report.get("hospId", ""), custom_hospitals=custom_list)
        if selected_hospital and report_hospital and selected_hospital.get("hospitalId") != report_hospital.get("hospitalId"):
            return jsonify({
                "error": (
                    f"Selected hospital does not match patient ID {personal_id}. "
                    f"Use hospital {report_hospital.get('hospitalName')} ({report_hospital.get('hospitalId')})."
                )
            }), 400
        pat_report["hospitalAccessResponse"] = {
            "sessionStatus": "ACTIVE",
            "accessType": "Temporary Prototype Access",
            "checkedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Hospital access validated using shared PAT ID demo data.",
            "warning": "",
        }
        pat_report["reportIntelligence"] = report_intelligence.get_full_report_intelligence(
            diagnosis=pat_report.get("diagnosis", ""),
            context=str(pat_report.get("treatmentDone", "")),
            audience="patient",
        )
        return jsonify(pat_report)

    if not record:
        if not selected_hospital:
            return jsonify({"error": "Hospital not found. Use valid hospital name or hospital ID."}), 404
        return jsonify({
            "error": "Personal ID not found in temporary hospital records",
            "availablePersonalIds": hospital_personal_ids(selected_hospital.get("hospitalId", "")),
            "hospitalId": selected_hospital.get("hospitalId"),
            "hospitalName": selected_hospital.get("hospitalName"),
        }), 404

    expected_hid = clean_text(record.get("hospitalId", "")).upper()
    expected_hospital = find_hospital(hospital_id=expected_hid, custom_hospitals=custom_list)
    report_hospital = expected_hospital or selected_hospital
    warning = ""

    if not report_hospital:
        return jsonify({"error": "Hospital data is incomplete for this personal ID."}), 500

    if selected_hospital and selected_hospital.get("hospitalId") != expected_hid:
        warning = (
            f"Selected hospital did not match personal ID. Auto-loaded from "
            f"{report_hospital.get('hospitalName')} ({report_hospital.get('hospitalId')})."
        )

    treatment_categories = treatment_categories_from_lines(record["treatmentDone"])
    report = {
        "hospId": report_hospital["hospitalId"],
        "hospReportId": f"HOSP-REP-{report_hospital['hospitalId']}-{personal_id}",
        "hospitalName": report_hospital["hospitalName"],
        "personalId": personal_id,
        "patientName": record["patientName"],
        "age": record.get("age"),
        "diagnosis": record["diagnosis"],
        "medicalTests": record["medicalTests"],
        "treatmentDone": record["treatmentDone"],
        "treatmentCategories": treatment_categories,
        "currentStatus": "Under active clinical management",
        "aiReportFormat": {
            "overview": f"Hospital report review for {record['patientName']} indicates ongoing management for {record['diagnosis']}.",
            "keyFindings": [
                f"Primary diagnosis: {record['diagnosis']}",
                f"Test panel includes {', '.join(record['medicalTests'].keys())}",
                "Treatment progression appears consistent with current care pathway.",
            ],
            "carePlan": record["treatmentDone"],
            "followUp": "For prototype use only. Confirm all decisions with the hospital care team.",
        },
        "hospitalAccessResponse": {
            "sessionStatus": "ACTIVE",
            "accessType": "Temporary Prototype Access",
            "checkedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "message": "Hospital access validated. You can review report data and launch learning/doctor collaboration tools.",
            "warning": warning,
        },
        "reportIntelligence": report_intelligence.get_full_report_intelligence(
            diagnosis=record["diagnosis"],
            context=str(record["treatmentDone"]),
            audience="patient",
        ),
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    return jsonify(report)


@patient_bp.route("/api/prototype/public/hospital-doctors", methods=["GET"])
def public_hospital_doctors():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    query = clean_text(request.args.get("q", "")).lower()
    scope = clean_text(request.args.get("scope", "all")).lower()
    mode = clean_text(request.args.get("mode", "treatment")).lower()
    diagnosis = clean_text(request.args.get("diagnosis", ""))
    preferred_category = diagnosis_to_doctor_category(diagnosis)

    supported_modes = {"treatment", "online", "video"}
    if mode not in supported_modes:
        mode = "treatment"

    results = []
    for doctor in MOCK_DOCTORS:
        if query and query not in doctor.get("id", "").lower() and query not in doctor.get("name", "").lower() and query not in doctor.get("specialty", "").lower():
            continue
        if scope != "all" and doctor.get("scope", "").lower() != scope:
            continue
        if mode not in [m.lower() for m in doctor.get("interactionModes", [])]:
            continue

        doctor_copy = doctor.copy()
        doctor_copy["recommendedForDiagnosis"] = bool(preferred_category and doctor.get("category") == preferred_category)
        if mode == "video":
            doctor_copy["collaborationLabel"] = "Video Interaction Ready"
        elif mode == "online":
            doctor_copy["collaborationLabel"] = "Online Advisory Ready"
        else:
            doctor_copy["collaborationLabel"] = "Treatment Discussion Ready"
        results.append(doctor_copy)

    results.sort(
        key=lambda d: (
            0 if d.get("recommendedForDiagnosis") else 1,
            -float(d.get("rating", 0)),
            d.get("joinedAt", ""),
        )
    )

    return jsonify({
        "count": len(results),
        "diagnosis": diagnosis,
        "preferredCategory": preferred_category or "General",
        "interactionMode": mode,
        "scope": scope,
        "doctors": results,
    })


@patient_bp.route("/api/prototype/public/online-sessions", methods=["GET"])
def public_online_sessions():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    email = session.get("user_email")
    sessions = []
    
    profiles = HealthProfile.query.filter_by(email=email).all()
    for profile in profiles:
        grant = DoctorAccessGrant.query.filter_by(public_id=profile.public_id).first()
        if not grant:
            continue
            
        try:
            report_data = json.loads(profile.report_json) if profile.report_json else {}
        except:
            report_data = {}
            
        sessions.append({
            "publicId": profile.public_id,
            "doctorId": grant.doctor_id,
            "doctorName": grant.doctor_name or profile.doctor_assigned or "Assigned Doctor",
            "specialty": grant.specialty or "General Medicine",
            "meetingId": grant.online_meeting_id,
            "grantedAt": grant.granted_at,
            "riskLevel": report_data.get("riskLevel"),
            "diagnosisHint": report_data.get("summary", ""),
        })
        
    sessions.sort(key=lambda s: s.get("grantedAt", ""), reverse=True)
    return jsonify({"sessions": sessions, "count": len(sessions)})


@patient_bp.route("/api/prototype/public/online-chat", methods=["POST"])
def public_online_chat():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    payload = request.get_json(silent=True) or {}
    public_id = clean_text(payload.get("publicId", "")).upper()
    message = clean_text(payload.get("message", ""))
    provider = clean_text(payload.get("provider", "auto")).lower()

    if not public_id:
        return jsonify({"error": "publicId is required"}), 400
    if not message:
        return jsonify({"error": "message is required"}), 400
    if len(message) > 1500:
        return jsonify({"error": "message is too long"}), 400

    profile = HealthProfile.query.filter_by(public_id=public_id).first()
    if not profile or profile.email != session.get("user_email"):
        return jsonify({"error": "Record not found"}), 404

    grant = DoctorAccessGrant.query.filter_by(public_id=public_id).first()
    if not grant:
        return jsonify({"error": "Doctor has not accepted this request yet."}), 400

    doctor_name = grant.doctor_name or profile.doctor_assigned or "Assigned Doctor"
    specialty = grant.specialty or "General Medicine"
    try:
        report_data = json.loads(profile.report_json) if profile.report_json else {}
        diagnosis = report_data.get("summary", "General wellness follow-up")
    except:
        diagnosis = "General wellness follow-up"
        
    ai = chat_with_patient(doctor_name, specialty, diagnosis, message, provider)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    msg_patient = ChatMessage(public_id=public_id, role="patient", author=session.get("user_email"), message=message, created_at=now)
    msg_doctor = ChatMessage(public_id=public_id, role="doctor", author=doctor_name, message=ai["reply"], source=ai["source"], created_at=now)
    
    db.session.add(msg_patient)
    db.session.add(msg_doctor)
    db.session.commit()

    # Fetch history
    history = ChatMessage.query.filter_by(public_id=public_id).order_by(ChatMessage.id.asc()).all()
    # cap to 100 
    history = history[-100:]
    
    messages = []
    for m in history:
        messages.append({
            "role": m.role,
            "author": m.author,
            "message": m.message,
            "time": m.created_at,
            "source": m.source
        })

    return jsonify({
        "publicId": public_id,
        "doctorName": doctor_name,
        "messages": messages,
    })


@patient_bp.route("/api/prototype/public/connect-online-meeting", methods=["POST"])
def public_connect_online_meeting():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    payload = request.get_json(silent=True) or {}
    public_id = clean_text(payload.get("publicId", "")).upper()
    meeting_id = clean_text(payload.get("meetingId", ""))

    if not public_id:
        return jsonify({"error": "publicId is required"}), 400
    if not meeting_id:
        return jsonify({"error": "meetingId is required"}), 400

    profile = HealthProfile.query.filter_by(public_id=public_id).first()
    if not profile or profile.email != session.get("user_email"):
        return jsonify({"error": "Record not found"}), 404

    grant = DoctorAccessGrant.query.filter_by(public_id=public_id).first()
    if not grant:
        return jsonify({"error": "Doctor has not accepted this request yet."}), 400

    expected = clean_text(grant.online_meeting_id or "")
    if expected and expected.lower() != meeting_id.lower():
        return jsonify({
            "error": "Meeting ID does not match doctor provided session.",
            "expectedMeetingId": expected,
        }), 400

    normalized = re.sub(r"[^A-Za-z0-9-]", "", meeting_id)
    meeting_url = f"https://meet.google.com/lookup/{normalized}"
    return jsonify({
        "connected": True,
        "publicId": public_id,
        "doctorName": grant.doctor_name or "Assigned Doctor",
        "meetingId": expected or meeting_id,
        "meetingUrl": meeting_url,
        "message": "Online consultation session is ready. Open the meeting link to continue.",
    })


@patient_bp.route("/api/prototype/public/report/<public_id>", methods=["GET"])
def public_view_report(public_id: str):
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") not in {"public", "doctor"}:
        return jsonify({"error": "Access restricted"}), 403

    public_id = clean_text(public_id.upper())
    profile = HealthProfile.query.filter_by(public_id=public_id).first()
    if not profile:
        return jsonify({"error": "Record not found"}), 404

    if session.get("user_role") == "public" and profile.email != session.get("user_email"):
        return jsonify({"error": "You can only view your own records"}), 403

    grant = DoctorAccessGrant.query.filter_by(public_id=public_id).first()
    full_access = session.get("user_role") == "doctor" or bool(grant)
    
    try:
        metrics = json.loads(profile.metrics_json) if profile.metrics_json else {}
    except:
        metrics = {}
    try:
        report = json.loads(profile.report_json) if profile.report_json else {}
    except:
        report = {}
        
    response = {
        "publicId": profile.public_id,
        "createdAt": profile.created_at,
        "metrics": metrics,
        "report": report,
        "accessStatus": profile.access_status,
        "doctorAssigned": profile.doctor_assigned,
        "grant": {
            "doctorName": grant.doctor_name,
            "specialty": grant.specialty,
            "doctorNote": grant.doctor_note,
        } if grant else None,
    }
    if full_access:
        try:
            fake_reports = json.loads(profile.fake_reports_json) if profile.fake_reports_json else {}
        except:
            fake_reports = {}
        response["fakeReports"] = fake_reports
        
    return jsonify(response)


@patient_bp.route("/api/prototype/public/my-suggestions", methods=["GET"])
def public_my_suggestions():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401
    if session.get("user_role") != "public":
        return jsonify({"error": "Access restricted to public users"}), 403

    email = session.get("user_email")
    profiles = HealthProfile.query.filter_by(email=email).all()
    user_public_ids = [p.public_id for p in profiles]

    if not user_public_ids:
        return jsonify({"suggestions": [], "count": 0})
        
    from ..models import DoctorSuggestion
    suggs = DoctorSuggestion.query.filter(DoctorSuggestion.public_id.in_(user_public_ids), DoctorSuggestion.status == "ACTIVE").order_by(DoctorSuggestion.sent_at.desc()).all()

    suggestions = []
    for sugg in suggs:
        suggestions.append({
            "suggestionId": sugg.suggestion_id,
            "publicId": sugg.public_id,
            "doctorId": sugg.doctor_id,
            "doctorName": sugg.doctor_name,
            "doctorSpecialty": sugg.doctor_specialty,
            "category": sugg.category,
            "treatmentPlan": sugg.treatment_plan,
            "medications": sugg.medications,
            "followupDate": sugg.followup_date,
            "status": sugg.status,
            "sentAt": sugg.sent_at,
        })

    return jsonify({
        "suggestions": suggestions,
        "count": len(suggestions),
    })
