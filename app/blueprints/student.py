import re
from datetime import datetime
from urllib.parse import quote
from flask import Blueprint, jsonify, request, session, render_template, redirect, url_for, Response

import json as _json

from ..models import db, StudentSession, StudentNote, StudentContestLog, StudentTask, StudentContestState
from ..helpers import (
    auth_required, clean_text,
    MOCK_PATIENTS, MOCK_PATIENT_CASES, LEARNING_RESOURCES,
    resolve_learning_case, build_hospital_style_report_from_patient,
    get_answer_key,
)
from ..ai_engine import (
    generate_student_tutor, generate_student_summary,
    generate_student_patient_learning, chat_with_student,
    generate_contest_questions, study_with_note
)
from .. import report_intelligence

student_bp = Blueprint("student", __name__)


@student_bp.route("/app/student")
def student_dashboard():
    if auth_required():
        return redirect(url_for("auth.home"))
    if session.get("user_role") != "student":
        return redirect(url_for("auth.prototype_app"))
    return render_template(
        "student_dashboard.html",
        user_email=session.get("user_email"),
        demo_cases=list(MOCK_PATIENT_CASES.keys()),
        demo_patient_ids=sorted(MOCK_PATIENTS.keys()),
    )


@student_bp.route("/api/student/process-qr", methods=["POST"])
def student_process_qr():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    payload = request.get_json(silent=True) or {}
    qr_data = clean_text(payload.get("qr_data", "")).upper()
    provider = clean_text(payload.get("provider", "auto")).lower()

    if not qr_data:
        return jsonify({"error": "qr_data is required"}), 400

    patient = MOCK_PATIENTS.get(qr_data)
    case = {}
    qr_type = "case"
    patient_id = ""
    if patient:
        patient_id = patient.get("patient_id", qr_data)
        case = MOCK_PATIENT_CASES.get(patient.get("primary_case", ""), {})
        qr_type = "patient"
    else:
        case = MOCK_PATIENT_CASES.get(qr_data)
        if case:
            qr_type = "case"

    if not case:
        return jsonify({"error": f"ID '{qr_data}' not found. Use patient IDs PAT001 - PAT010 or CASE001 - CASE005."}), 404

    resolved = resolve_learning_case(case.get("case_id", ""), patient.get("diagnosis", "") if patient else case.get("disease", ""))
    if resolved.get("case"):
        case = resolved["case"]

    study = report_intelligence.fetch_study_material(
        diagnosis=case.get("disease", ""), category=case.get("category", ""),
    )
    resources = {
        "articles": study["papers"],   # kept for backward-compat with existing frontend
        "youtube": study["videos"],    # kept for backward-compat with existing frontend
        "books": study["books"],
        "studySummary": study["studySummary"],
        "videosNote": study["videosNote"],
    }
    if not study["papers"] and not study["books"]:
        # All external study-material APIs failed - fall back to the static offline set.
        resources.update(LEARNING_RESOURCES.get(case.get("category", ""), {}))

    hospital_style_report = build_hospital_style_report_from_patient(patient_id, patient, []) if patient else {}

    ai_summary = generate_student_summary(case, provider)
    analysis = report_intelligence.analyze_diagnosis(
        case.get("disease", ""), context=str(case), audience="student",
    )

    s_session = StudentSession(
        email=session["user_email"],
        case_id=case["case_id"],
        category=case["category"],
        scanned_at=datetime.now().isoformat()
    )
    db.session.add(s_session)
    db.session.commit()

    return jsonify({
        "inputId": qr_data,
        "inputType": qr_type,
        "patientId": patient_id,
        "patient": patient,
        "case": case,
        "hospitalStyleReport": hospital_style_report,
        "ai_summary": ai_summary,
        "analysis": analysis,
        "resources": resources,
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })


@student_bp.route("/api/student/patient-qr-list", methods=["GET"])
def student_patient_qr_list():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    items = []
    for pid in sorted(MOCK_PATIENTS.keys()):
        p = MOCK_PATIENTS[pid]
        qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=160x160&data={quote(pid)}"
        items.append({
            "patient_id": pid,
            "name": p.get("name"),
            "diagnosis": p.get("diagnosis"),
            "qr_data": pid,
            "qr_url": qr_url,
        })
    return jsonify({"patients": items, "count": len(items)})


def get_student_recent_categories(email: str, days: int = 1) -> list:
    from datetime import timedelta
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    sessions = StudentSession.query.filter(StudentSession.email == email, StudentSession.scanned_at >= cutoff).all()
    cats = {s.category for s in sessions}
    return list(cats)


def _recent_scanned_cases(email: str, days: int, cap: int):
    """Distinct cases the student actually loaded (QR/ID scans) in the window.
    days=0 means 'today' (calendar day). Returns (case_context, categories,
    case_ids) - contests are generated ONLY from these, capped at `cap`."""
    from datetime import timedelta, date
    if days == 0:
        cutoff = date.today().isoformat()
    else:
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    sessions = (StudentSession.query
                .filter(StudentSession.email == email, StudentSession.scanned_at >= cutoff)
                .order_by(StudentSession.id.asc())
                .all())
    seen, case_ids = set(), []
    for s in sessions:
        if s.case_id and s.case_id not in seen:
            seen.add(s.case_id)
            case_ids.append(s.case_id)
        if len(case_ids) >= cap:
            break

    contexts, categories = [], []
    for cid in case_ids:
        case = MOCK_PATIENT_CASES.get(cid)
        if not case:
            continue
        if case.get("category") and case["category"] not in categories:
            categories.append(case["category"])
        contexts.append(
            f"- Case {cid}: {case.get('disease')} | Treatment: {case.get('treatment_done')} | "
            f"Medicines: {', '.join(case.get('medicines', []))} | Outcome: {case.get('outcome')} | "
            f"Success rate: {case.get('success_rate')}"
        )
    return "\n".join(contexts), categories, case_ids


def _build_contest(email: str, contest_type: str, categories: list, count: int,
                   case_context: str = ""):
    """AI-first contest generation (task='contest' -> Gemini, Claude fallback),
    grounded ONLY in the cases the student scanned (case_context).
    The full question set (with answers) is persisted server-side in
    StudentContestState so submit-contest grades against exactly what was asked.
    Static question bank remains only as an offline fallback."""
    source = "ai"
    try:
        full_questions = generate_contest_questions(categories, count, case_context=case_context)
    except Exception:
        full_questions = get_answer_key(categories, count)
        source = "static"

    state = StudentContestState(
        email=email,
        contest_type=contest_type,
        questions_json=_json.dumps(full_questions),
        source=source,
        created_at=datetime.now().isoformat(),
    )
    db.session.add(state)
    db.session.commit()

    sanitized = [{"id": i, "q": q["q"], "options": q["options"]}
                 for i, q in enumerate(full_questions)]
    return sanitized, source


@student_bp.route("/api/student/contest-status", methods=["GET"])
def student_contest_status():
    """Lock state for the contest cards - lets the UI show 'locked' visually
    instead of only erroring after a click."""
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    email = session["user_email"]
    _, _, today_cases = _recent_scanned_cases(email, days=0, cap=5)
    _, _, week_cases = _recent_scanned_cases(email, days=7, cap=35)
    return jsonify({
        "dailyLocked": len(today_cases) == 0,
        "weeklyLocked": len(week_cases) == 0,
        "casesToday": today_cases,
        "casesWeek": len(week_cases),
    })


@student_bp.route("/api/student/daily-contest", methods=["GET"])
def student_daily_contest():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    email = session["user_email"]
    # Daily contest rule: only unlocked by loading patient data TODAY (QR/ID scan),
    # questions come ONLY from those cases, max 5 cases counted per day.
    case_context, categories, case_ids = _recent_scanned_cases(email, days=0, cap=5)
    if not case_ids:
        return jsonify({
            "error": "Daily contest is locked. Scan at least one patient QR / ID in Search & Learn today to unlock it.",
            "locked": True,
        }), 400
    questions, source = _build_contest(email, "daily", categories, count=5, case_context=case_context)
    return jsonify({"questions": questions, "type": "daily", "categories": categories,
                    "source": source, "basedOnCases": case_ids})


@student_bp.route("/api/student/weekly-contest", methods=["GET"])
def student_weekly_contest():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    email = session["user_email"]
    # Weekly contest rule: based on everything loaded during the week -
    # up to 35 cases (7 days x 5/day). Locked until something was scanned.
    case_context, categories, case_ids = _recent_scanned_cases(email, days=7, cap=35)
    if not case_ids:
        return jsonify({
            "error": "Weekly contest is locked. Scan patient QR / IDs in Search & Learn during the week to unlock it.",
            "locked": True,
        }), 400
    questions, source = _build_contest(email, "weekly", categories, count=10, case_context=case_context)
    return jsonify({"questions": questions, "type": "weekly", "categories": categories,
                    "source": source, "basedOnCases": case_ids})


@student_bp.route("/api/student/submit-contest", methods=["POST"])
def student_submit_contest():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    payload = request.get_json(silent=True) or {}
    contest_type = clean_text(payload.get("type", "daily"))
    answers = payload.get("answers", {})
    categories = payload.get("categories", [])

    if contest_type not in ("daily", "weekly"):
        return jsonify({"error": "Invalid contest type"}), 400

    count = 5 if contest_type == "daily" else 10

    # Grade against the exact question set served to this student (AI-generated,
    # stored server-side). Static answer key only if no stored contest exists.
    state = (StudentContestState.query
             .filter_by(email=session["user_email"], contest_type=contest_type)
             .order_by(StudentContestState.id.desc())
             .first())
    full_questions = None
    if state:
        try:
            full_questions = _json.loads(state.questions_json)
        except Exception:
            full_questions = None
    if not full_questions:
        full_questions = get_answer_key(categories, count)

    results = []
    score = 0
    for i, q in enumerate(full_questions):
        options = q.get("options", [])
        answer_text = q.get("answer", "")
        try:
            correct_idx = options.index(answer_text)
        except ValueError:
            correct_idx = 0

        # The quiz UI submits option indexes; accept option text too for robustness.
        raw = answers.get(str(i))
        selected_idx = None
        if isinstance(raw, int) and 0 <= raw < len(options):
            selected_idx = raw
        elif isinstance(raw, str):
            if raw in options:
                selected_idx = options.index(raw)
            elif raw.isdigit() and 0 <= int(raw) < len(options):
                selected_idx = int(raw)

        is_correct = selected_idx == correct_idx
        if is_correct:
            score += 1
        results.append({
            "q": q.get("q", ""),
            "options": options,
            "correct": correct_idx,
            "selected": selected_idx,
            "isCorrect": is_correct,
            "explanation": q.get("explanation", ""),
        })

    clog = StudentContestLog(
        email=session["user_email"],
        contest_type=contest_type,
        score=score,
        total=len(full_questions),
        taken_at=datetime.now().isoformat()
    )
    db.session.add(clog)
    db.session.commit()

    return jsonify({"score": score, "total": len(full_questions), "results": results})


@student_bp.route("/api/student/save-note", methods=["POST"])
def student_save_note():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    payload = request.get_json(silent=True) or {}
    case_id = clean_text(payload.get("case_id", ""))
    title = clean_text(payload.get("title", ""))
    category = clean_text(payload.get("category", "General"))
    content = payload.get("content", "")

    if not title or not content:
        return jsonify({"error": "title and content are required"}), 400

    note = StudentNote(
        email=session["user_email"],
        case_id=case_id,
        title=title,
        category=category,
        content=content,
        created_at=datetime.now().isoformat()
    )
    db.session.add(note)
    db.session.commit()

    return jsonify({"message": "Note saved successfully"})


@student_bp.route("/api/student/download-results", methods=["GET"])
def student_download_results():
    """Excel export of this week's contest attempts - every daily test taken
    plus the weekly test (e.g. 3 dailies + 1 weekly = 4 result rows)."""
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    from datetime import timedelta
    from io import BytesIO
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill

    cutoff = (datetime.now() - timedelta(days=7)).isoformat()
    logs = (StudentContestLog.query
            .filter(StudentContestLog.email == session["user_email"],
                    StudentContestLog.taken_at >= cutoff)
            .order_by(StudentContestLog.taken_at.asc())
            .all())

    wb = Workbook()
    ws = wb.active
    ws.title = "Weekly Test Results"

    header_fill = PatternFill(start_color="0EA5E9", end_color="0EA5E9", fill_type="solid")
    headers = ["Test #", "Date", "Time", "Contest Type", "Score", "Total Questions", "Percentage"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill

    total_score, total_qs = 0, 0
    for i, log in enumerate(logs, start=1):
        taken = log.taken_at[:19].replace("T", " ")
        date_part, time_part = (taken.split(" ") + [""])[:2]
        pct = round(log.score / log.total * 100, 1) if log.total else 0.0
        ws.append([i, date_part, time_part, log.contest_type.capitalize(),
                   log.score, log.total, f"{pct}%"])
        total_score += log.score
        total_qs += log.total

    if logs:
        overall = round(total_score / total_qs * 100, 1) if total_qs else 0.0
        ws.append([])
        summary = ws.max_row + 1
        ws.cell(row=summary, column=4, value="OVERALL").font = Font(bold=True)
        ws.cell(row=summary, column=5, value=total_score).font = Font(bold=True)
        ws.cell(row=summary, column=6, value=total_qs).font = Font(bold=True)
        ws.cell(row=summary, column=7, value=f"{overall}%").font = Font(bold=True)
    else:
        ws.append(["No contests taken in the last 7 days."])

    for col, width in zip("ABCDEFG", [8, 12, 10, 14, 8, 16, 12]):
        ws.column_dimensions[col].width = width

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    stamp = datetime.now().strftime("%Y-%m-%d")
    return Response(
        buf.read(),
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=medlearn_test_results_{stamp}.xlsx"},
    )


@student_bp.route("/api/student/study-note-chat", methods=["POST"])
def student_study_note_chat():
    """NotebookLM-style 'Study with AI' grounded in one of the student's own
    saved notes. Local/edge model first, cloud fallback."""
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    payload = request.get_json(silent=True) or {}
    note_id = payload.get("note_id")
    messages = payload.get("messages", [])

    if not isinstance(note_id, int):
        return jsonify({"error": "note_id (integer) is required"}), 400
    if not messages:
        return jsonify({"error": "messages array is required"}), 400

    cleaned_messages = []
    for m in messages:
        if not isinstance(m, dict) or m.get("role") not in ("user", "assistant") \
                or not isinstance(m.get("content"), str):
            return jsonify({"error": "Invalid message format"}), 400
        cleaned_messages.append({"role": m["role"], "content": m["content"][:2000]})

    note = StudentNote.query.filter_by(id=note_id, email=session["user_email"]).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    result = study_with_note(note.title, note.content, cleaned_messages[-12:])
    return jsonify({
        "reply": result["reply"],
        "source": result["source"],
        "noteTitle": note.title,
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@student_bp.route("/api/student/get-notes", methods=["GET"])
def student_get_notes():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    notes_db = StudentNote.query.filter_by(email=session["user_email"]).order_by(StudentNote.created_at.desc()).all()
    notes = [
        {"id": n.id, "case_id": n.case_id, "title": n.title, "category": n.category, "content": n.content, "created_at": n.created_at}
        for n in notes_db
    ]
    return jsonify({"notes": notes})


@student_bp.route("/api/student/download-note/<int:note_id>", methods=["GET"])
def student_download_note(note_id: int):
    if auth_required():
        return redirect(url_for("auth.home"))
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    note = StudentNote.query.filter_by(id=note_id, email=session["user_email"]).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    text_out = (
        f"MedLearn Student Note\n"
        f"{'=' * 50}\n"
        f"Title   : {note.title}\n"
        f"Category: {note.category}\n"
        f"Date    : {note.created_at[:10]}\n"
        f"{'=' * 50}\n\n"
        f"{note.content}\n"
    )
    safe_name = re.sub(r"[^A-Za-z0-9_-]", "_", f"{note.category}_{note.title[:25]}")
    return Response(
        text_out,
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment; filename={safe_name}.txt"},
    )


@student_bp.route("/api/student/delete-note/<int:note_id>", methods=["DELETE"])
def student_delete_note(note_id: int):
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    note = StudentNote.query.filter_by(id=note_id, email=session["user_email"]).first()
    if not note:
        return jsonify({"error": "Note not found"}), 404

    db.session.delete(note)
    db.session.commit()
    return jsonify({"message": "Note deleted"})


@student_bp.route("/api/prototype/student-tutor", methods=["POST"])
def student_tutor():
    if auth_required():
        return jsonify({"error": "Unauthorized. Please login."}), 401

    payload = request.get_json(silent=True) or {}
    provider = clean_text(payload.get("provider", "auto")).lower()
    case_data = clean_text(payload.get("caseData", ""))
    student_id = clean_text(payload.get("studentId", ""))

    if not case_data:
        return jsonify({"error": "caseData is required"}), 400

    result = generate_student_tutor(case_data, provider)

    task = StudentTask(
        student_id=student_id or "Unknown",
        provider=provider,
        case_data=case_data,
        result_json=str(result),
        created_at=datetime.now().isoformat()
    )
    db.session.add(task)
    db.session.commit()

    return jsonify(result)


@student_bp.route("/api/student/chat", methods=["POST"])
def student_chat():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    payload = request.get_json(silent=True) or {}
    messages = payload.get("messages", [])

    if not messages:
        return jsonify({"error": "messages array is required"}), 400

    cleaned_messages = []
    for m in messages:
        if not isinstance(m, dict):
            return jsonify({"error": "Invalid message format"}), 400
        role = m.get("role", "")
        content = m.get("content", "")
        if role not in ("user", "assistant"):
            return jsonify({"error": "Message role must be user or assistant"}), 400
        if not isinstance(content, str):
            return jsonify({"error": "Message content must be a string"}), 400
        # Long earlier replies in the history are trimmed, not rejected - otherwise
        # one verbose assistant answer would permanently break the conversation.
        cleaned_messages.append({"role": role, "content": content[:2000]})

    messages = cleaned_messages[-20:]

    last_user = next(
        (m["content"] for m in reversed(messages) if m["role"] == "user"), ""
    )

    provider = clean_text(payload.get("provider", "auto")).lower()
    ai_resp = chat_with_student(messages, provider)

    return jsonify({
        "reply": ai_resp["reply"],
        "source": ai_resp["source"],
        "timestamp": datetime.now().strftime("%H:%M"),
    })


@student_bp.route("/api/student/get-patient/<patient_id>", methods=["GET"])
def student_get_patient(patient_id: str):
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403

    patient_id = clean_text(patient_id.upper())
    
    if patient_id not in MOCK_PATIENTS:
        return jsonify({"error": "Patient not found in hospital database"}), 404
    
    patient = MOCK_PATIENTS[patient_id]
    case_id = patient.get("primary_case")
    case_data = MOCK_PATIENT_CASES.get(case_id, {})
    hospital_style_report = build_hospital_style_report_from_patient(patient_id, patient, [])
    
    return jsonify({
        "patient": patient,
        "case": case_data,
        "hospital_style_report": hospital_style_report,
        "access_timestamp": datetime.now().isoformat(),
        "hospital_network": "Central Medical Hospital Network",
    })


@student_bp.route("/api/student/search-patients", methods=["GET"])
def student_search_patients():
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403
    
    query = request.args.get("q", "").lower().strip()
    
    if not query:
        patients_list = [
            {
                "patient_id": p.get("patient_id"),
                "name": p.get("name"),
                "mrn": p.get("mrn"),
                "age": p.get("age"),
                "diagnosis": p.get("diagnosis"),
            }
            for p in MOCK_PATIENTS.values()
        ]
        return jsonify({"patients": patients_list})
    
    results = []
    for patient in MOCK_PATIENTS.values():
        name_match = query in patient.get("name", "").lower()
        mrn_match = query in patient.get("mrn", "").lower()
        
        if name_match or mrn_match:
            results.append({
                "patient_id": patient.get("patient_id"),
                "name": patient.get("name"),
                "mrn": patient.get("mrn"),
                "age": patient.get("age"),
                "diagnosis": patient.get("diagnosis"),
            })
    
    return jsonify({"patients": results, "query": query, "count": len(results)})


@student_bp.route("/api/student/patient-learning/<patient_id>", methods=["GET"])
def student_patient_learning(patient_id: str):
    if auth_required():
        return jsonify({"error": "Unauthorized"}), 401
    if session.get("user_role") != "student":
        return jsonify({"error": "Access restricted to students"}), 403
    
    patient_id = clean_text(patient_id.upper())
    
    if patient_id not in MOCK_PATIENTS:
        return jsonify({"error": "Patient not found"}), 404
    
    patient = MOCK_PATIENTS[patient_id]
    case_id = patient.get("primary_case")
    case_data = MOCK_PATIENT_CASES.get(case_id, {})
    hospital_style_report = build_hospital_style_report_from_patient(patient_id, patient, [])
    
    prompt = f"""You are a medical education expert. Provide a concise clinical learning summary for:

Patient: {patient.get('name')}, {patient.get('age')} y/o {patient.get('gender')}
Diagnosis: {hospital_style_report.get('diagnosis')}
Treatment Categories: {', '.join(hospital_style_report.get('treatmentCategories', []))}
Medical Tests: {str(hospital_style_report.get('medicalTests', {}))}
Treatment Done: {str(hospital_style_report.get('treatmentDone', []))}
Current Status: {hospital_style_report.get('currentStatus')}

Focus on:
1. Clinical reasoning (why this treatment?)
2. Key learning points for medical students
3. Important lab value interpretation
4. Next steps in management

Keep it educational and concise (max 300 words)."""
    
    provider = request.args.get("provider", "auto")
    ai_resp = generate_student_patient_learning(prompt, provider)
    ai_summary = ai_resp["summary"]
    source = ai_resp["source"]

    study = report_intelligence.fetch_study_material(
        diagnosis=hospital_style_report.get("diagnosis", patient.get("diagnosis", "")),
        category=case_data.get("category", "General"),
    )
    resources = {
        "articles": study["papers"],
        "youtube": study["videos"],
        "books": study["books"],
        "studySummary": study["studySummary"],
        "videosNote": study["videosNote"],
    }
    if not study["papers"] and not study["books"]:
        resources.update(LEARNING_RESOURCES.get(case_data.get("category", "General"), {}))

    analysis = report_intelligence.analyze_diagnosis(
        hospital_style_report.get("diagnosis", patient.get("diagnosis", "")),
        context=str(hospital_style_report), audience="student",
    )

    s_session = StudentSession(
        email=session["user_email"],
        case_id=case_id,
        category=case_data.get("category", "General"),
        scanned_at=datetime.now().isoformat()
    )
    db.session.add(s_session)
    db.session.commit()

    return jsonify({
        "patient_id": patient_id,
        "diagnosis": patient.get("diagnosis"),
        "hospital_style_report": hospital_style_report,
        "treatment_categories": hospital_style_report.get("treatmentCategories", []),
        "current_status": hospital_style_report.get("currentStatus"),
        "ai_summary": ai_summary,
        "ai_source": source,
        "analysis": analysis,
        "vital_signs": patient.get("vital_signs"),
        "recent_labs": patient.get("recent_labs"),
        "current_medications": patient.get("current_medications"),
        "procedures": patient.get("procedures"),
        "case_id": case_id,
        "case_data": case_data,
        "resources": resources,
    })
