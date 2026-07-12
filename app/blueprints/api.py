import os
from flask import Blueprint, jsonify, session, request

from ..models import db, DoctorRequest, PatientReport, StudentTask, OfflineTriageSync
from ..helpers import auth_required, clean_text
from .. import ai_router

api_bp = Blueprint("api", __name__)


@api_bp.route("/api/prototype/health", methods=["GET"])
def health():
    return jsonify(
        {
            "status": "ok",
            "service": "prototype_app",
            "session": {
                "loggedIn": bool(session.get("user_email")),
                "role": session.get("user_role"),
                "email": session.get("user_email"),
            },
            "providers": [
                {
                    "provider": p.provider,
                    "model": p.model,
                    "configured": p.configured
                }
                for p in ai_router.status()
            ],
        }
    )


@api_bp.route("/api/prototype/demo-stats", methods=["GET"])
def demo_stats():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401

    # Return counts from the database tables instead of in-memory lists
    doctor_req_count = DoctorRequest.query.count()
    patient_rep_count = PatientReport.query.count()
    student_task_count = StudentTask.query.count()

    return jsonify(
        {
            "doctorRequests": doctor_req_count,
            "patientReports": patient_rep_count,
            "studentTasks": student_task_count,
        }
    )

@api_bp.route("/api/prototype/offline/sync-triage", methods=["POST"])
def offline_sync_triage():
    # Public endpoint meant for edge devices (ambulances) to push data when they hit internet
    payload = request.get_json(silent=True) or {}
    
    patient_id = clean_text(payload.get("patient_id", ""))
    raw_report = clean_text(payload.get("raw_report", ""))
    snapdragon_severity = payload.get("snapdragon_severity", 0)
    department = clean_text(payload.get("department", "Emergency"))
    
    if not patient_id:
        return jsonify({"error": "patient_id required"}), 400
        
    import datetime
    sync_record = OfflineTriageSync(
        patient_id=patient_id,
        raw_report=raw_report,
        snapdragon_severity=int(snapdragon_severity),
        department=department,
        synced=True,
        timestamp=datetime.datetime.now().isoformat()
    )
    db.session.add(sync_record)
    db.session.commit()
    
    return jsonify({
        "status": "success",
        "message": "Offline triage data synced successfully",
        "record_id": sync_record.id
    })
