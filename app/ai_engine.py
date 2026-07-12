import json
from datetime import datetime
from typing import Dict, List, Optional, Any

from . import ai_router

# =====================================================================
# SYSTEM PROMPTS
# =====================================================================

STUDENT_CHAT_SYSTEM_PROMPT = (
    "You are MedBot, a helpful AI assistant for medical students. "
    "You help students learn medicine, pharmacology, clinical reasoning, anatomy, "
    "pathophysiology, and evidence-based practice. "
    "You explain complex medical concepts clearly, suggest relevant study resources, "
    "and answer questions about diseases, drugs, procedures, and clinical cases. "
    "Always remind students that your answers are for educational purposes only "
    "and should not replace clinical judgment or professional medical advice. "
    "Be concise but thorough. Use bullet points and structured explanations where helpful."
)

# =====================================================================
# MOCK FALLBACKS
# =====================================================================

def _mock_doctor_response(prompt: str) -> Dict[str, Any]:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lower_prompt = prompt.lower()
    urgency = "HIGH" if any(x in lower_prompt for x in ["bleeding", "trauma", "fracture", "stroke", "severe"]) else "MEDIUM"
    return {
        "summary": "AI assistant suggests immediate clinical review with structured triage.",
        "urgency": urgency,
        "recommendations": [
            "Confirm vitals and neurological status immediately.",
            "Prioritize imaging review and specialist escalation.",
            "Document differential diagnosis and reassess in 30 minutes.",
        ],
        "disclaimer": "Prototype output only. Final decision must be made by licensed clinician.",
        "generatedAt": now,
        "mode": "mock",
    }

def _mock_patient_response(prompt: str) -> Dict[str, Any]:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lower_prompt = prompt.lower()
    return {
        "summary": "Weekly wellness review generated from provided metrics.",
        "riskLevel": "LOW" if "normal" in lower_prompt else "MODERATE",
        "recommendations": [
            "Maintain consistent sleep and hydration.",
            "Track food timing for heart-rate spikes.",
            "Share this report with your personal doctor for trend review.",
        ],
        "disclaimer": "Wellness guidance only. Not a medical diagnosis.",
        "generatedAt": now,
        "mode": "mock",
    }

def _mock_student_response(prompt: str) -> Dict[str, Any]:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return {
        "summary": "Case-based learning plan generated for medical student training.",
        "learningPlan": [
            "Review the chief complaint and triage category.",
            "List top 3 differential diagnoses with rationale.",
            "Compare final treatment pathway and outcomes.",
        ],
        "quizQuestions": [
            "What finding increased urgency in this case?",
            "Which specialist referral should be prioritized and why?",
        ],
        "generatedAt": now,
        "mode": "mock",
    }

def _mock_doctor_consult_reply(doctor_name: str, diagnosis: str, message: str) -> str:
    return (
        f"Dr. {doctor_name.split('Dr. ')[-1] if doctor_name else 'Consultant'}: "
        f"Based on the current context ({diagnosis or 'general follow-up'}), I suggest we first "
        "review symptom trend, medication adherence, and warning signs. "
        "Please share latest vitals/tests if available so I can refine the plan. "
        f"Regarding your message: '{message[:140]}', we can proceed with a structured follow-up approach."
    )

def _mock_student_chat_reply(last_user: str) -> str:
    return (
        "I'm **MedBot** \u2013 your medical education assistant!\n\n"
        "I can help you with:\n"
        "\u2022 Disease pathophysiology & clinical features\n"
        "\u2022 Pharmacology & drug mechanisms\n"
        "\u2022 Diagnostic workup & clinical reasoning\n"
        "\u2022 Lab interpretation & ECG basics\n"
        "\u2022 Exam preparation tips\n\n"
        "_Note: AI may be temporarily unavailable \u2013 showing built-in responses._"
    )

# =====================================================================
# ENGINE FUNCTIONS
# =====================================================================

def _resolve_prefer(prefer_provider: str) -> Optional[str]:
    """"auto"/""/None means "no explicit preference" -> let ai_router's
    TASK_DEFAULTS pick the provider for the task. Any other value is passed
    through as an explicit provider override."""
    mode = (prefer_provider or "").lower().strip()
    return None if mode in ("", "auto") else mode


def generate_doctor_analysis(case_context: str, prefer_provider: str = "auto") -> Dict[str, Any]:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        return _mock_doctor_response(case_context)

    system_prompt = (
        "Return ONLY valid JSON. "
        "For doctor role include: summary, urgency, recommendations(array), disclaimer."
    )
    prompt = f"Role: doctor\nInput: {case_context}\n{system_prompt}"

    try:
        res = ai_router.generate(prompt, system_prompt, task="triage", prefer=_resolve_prefer(prefer_provider), want_json=True)
        parsed = res.json
        if not parsed:
            raise ValueError("Empty JSON response")
        parsed["mode"] = res.provider
        parsed["generatedAt"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return parsed
    except Exception as e:
        fallback = _mock_doctor_response(case_context)
        fallback["summary"] = f"Live LLM reply failed. Fallback used. Error: {str(e)}"
        return fallback

def generate_patient_wellness_report(metrics: Dict[str, Any], prefer_provider: str = "auto") -> Dict[str, Any]:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        return _mock_patient_response(str(metrics))

    system_prompt = (
        "Return ONLY valid JSON. "
        "For patient role include: summary, riskLevel, recommendations(array), disclaimer."
    )
    prompt = f"Role: patient\nInput: {json.dumps(metrics)}\n{system_prompt}"

    try:
        res = ai_router.generate(prompt, system_prompt, task="wellness", prefer=_resolve_prefer(prefer_provider), want_json=True)
        parsed = res.json
        if not parsed:
             raise ValueError("Empty JSON response")
        parsed["mode"] = res.provider
        parsed["generatedAt"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return parsed
    except Exception as e:
        fallback = _mock_patient_response(str(metrics))
        fallback["summary"] = f"Live LLM reply failed. Fallback used. Error: {str(e)}"
        return fallback

def generate_student_tutor(case_data: str, prefer_provider: str = "auto") -> Dict[str, Any]:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        return _mock_student_response(case_data)

    system_prompt = (
        "Return ONLY valid JSON. "
        "For student role include: summary, learningPlan(array), quizQuestions(array)."
    )
    prompt = f"Role: student\nInput: {case_data}\n{system_prompt}"

    try:
        res = ai_router.generate(prompt, system_prompt, task="student_summary", prefer=_resolve_prefer(prefer_provider), want_json=True)
        parsed = res.json
        if not parsed:
            raise ValueError("Empty JSON response")
        parsed["mode"] = res.provider
        parsed["generatedAt"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return parsed
    except Exception as e:
        fallback = _mock_student_response(case_data)
        fallback["summary"] = f"Live LLM reply failed. Fallback used. Error: {str(e)}"
        return fallback

def generate_student_summary(case: Dict[str, Any], prefer_provider: str = "auto") -> str:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        # Fallback to simple formatting if mock
        from .helpers import medicine_mechanism_hint
        drug = case["medicines"][0] if case.get("medicines") else "the primary medication"
        mechanism = medicine_mechanism_hint(drug)
        return (
            f"This case illustrates {case.get('disease')} managed with a structured approach involving "
            f"{case.get('treatment_done', '').split('+')[0].strip()}. "
            f"The primary agent {drug} exerts its effect by {mechanism}. "
            f"The {case.get('success_rate', '')} success rate highlights the critical importance of early diagnosis, "
            f"treatment adherence, and regular monitoring of outcome biomarkers. "
            f"Key learning: Track {', '.join(case.get('tags', [])[:2])} parameters throughout treatment to "
            f"optimize therapeutic response and prevent complications."
        )

    prompt = (
        f"Medical education case for student learning.\n"
        f"Disease: {case.get('disease')}\n"
        f"Treatment: {case.get('treatment_done')}\n"
        f"Medicines: {', '.join(case.get('medicines', []))}\n"
        f"Outcome: {case.get('outcome')}\n"
        f"Success Rate: {case.get('success_rate')}\n\n"
        "Provide a 3-4 sentence educational summary explaining: "
        "1) why this treatment was chosen, 2) how the primary medicine works, "
        "3) key clinical lessons from the treatment outcome. For educational use only."
    )

    try:
        res = ai_router.generate(prompt, STUDENT_CHAT_SYSTEM_PROMPT, task="student_summary", prefer=_resolve_prefer(prefer_provider))
        return res.text
    except Exception:
        from .helpers import medicine_mechanism_hint
        drug = case["medicines"][0] if case.get("medicines") else "the primary medication"
        mechanism = medicine_mechanism_hint(drug)
        return f"Fallback Summary: {case.get('disease')} managed with {drug} ({mechanism})."

def generate_student_patient_learning(prompt: str, prefer_provider: str = "auto") -> Dict[str, str]:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        return {"summary": "Mock educational summary.", "source": "mock"}

    try:
        res = ai_router.generate(prompt, STUDENT_CHAT_SYSTEM_PROMPT, task="student_summary", prefer=_resolve_prefer(prefer_provider))
        return {"summary": res.text, "source": f"{res.provider.capitalize()} AI (via Router)"}
    except Exception:
        return {"summary": "Mock educational summary (fallback).", "source": "mock fallback"}


def generate_patient_wellness_summary(prompt: str, prefer_provider: str = "auto") -> Dict[str, str]:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        return {"summary": "Wellness guidance generated from mock.", "source": "Built-in"}

    try:
        res = ai_router.generate(prompt, "", task="wellness", prefer=_resolve_prefer(prefer_provider))
        return {"summary": res.text, "source": f"{res.provider.capitalize()} AI (via Router)"}
    except Exception:
        return {"summary": "Your current wellness snapshot pattern suggests focusing on routine consistency. (Fallback)", "source": "Built-in (Fallback)"}


def chat_with_patient(doctor_name: str, specialty: str, diagnosis: str, message: str, prefer_provider: str = "auto") -> Dict[str, str]:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        return {"reply": _mock_doctor_consult_reply(doctor_name, diagnosis, message), "source": "mock"}

    prompt = (
        "You are an experienced doctor responding in a tele-consultation chat. "
        "Keep response practical, empathetic, concise (5-7 lines), and clinically safe. "
        "Do not claim definitive diagnosis, suggest next checks and caution signs.\n\n"
        f"Doctor: {doctor_name} ({specialty})\n"
        f"Known diagnosis/context: {diagnosis}\n"
        f"Patient message: {message}\n"
    )

    try:
        res = ai_router.generate(prompt, "", task="doctor_reply", prefer=_resolve_prefer(prefer_provider))
        return {"reply": res.text, "source": f"{res.provider.capitalize()} AI (via Router)"}
    except Exception:
        return {"reply": _mock_doctor_consult_reply(doctor_name, diagnosis, message), "source": "mock fallback"}

def chat_with_student(messages: List[Dict[str, str]], prefer_provider: str = "auto") -> Dict[str, str]:
    mode = (prefer_provider or "").lower().strip()

    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")

    if mode == "mock":
        return {"reply": _mock_student_chat_reply(last_user), "source": "Built-in"}

    try:
        res = ai_router.chat(messages, task="student_chat", prefer=_resolve_prefer(prefer_provider), system_prompt=STUDENT_CHAT_SYSTEM_PROMPT)
        return {"reply": res.text, "source": f"{res.provider.capitalize()} AI (via Router)"}
    except Exception:
        return {"reply": _mock_student_chat_reply(last_user), "source": "Built-in (Fallback)"}

def study_with_note(note_title: str, note_content: str,
                    messages: List[Dict[str, str]],
                    prefer_provider: str = "auto") -> Dict[str, str]:
    """NotebookLM-style Q&A grounded in one saved student note.
    Routes local-first (task='notes_qa' -> Ollama/Genie on the edge host),
    falling back to cloud providers when no local model is reachable."""
    system_prompt = (
        "You are a study assistant helping a medical student learn from their own note. "
        "Answer ONLY using the note below as your primary source; you may add brief "
        "clarifying medical context, but clearly mark it as 'beyond the note'. "
        "Quote or reference the relevant part of the note when you answer. "
        "If the note doesn't cover the question, say so plainly. "
        "Be concise and educational. For educational use only.\n\n"
        f"=== STUDENT NOTE: {note_title} ===\n{note_content[:6000]}\n=== END NOTE ==="
    )
    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    try:
        res = ai_router.chat(messages, task="notes_qa",
                             prefer=_resolve_prefer(prefer_provider),
                             system_prompt=system_prompt, max_tokens=700)
        source = res.provider
        if source in ("local", "snapdragon"):
            source = f"On-Device AI ({source})"
        else:
            source = f"{source.capitalize()} AI (via Router)"
        return {"reply": res.text, "source": source}
    except Exception:
        return {
            "reply": (
                f"I couldn't reach any AI model right now. Your note '{note_title}' is still "
                f"safe - try again in a moment. (Your question was: '{last_user[:120]}')"
            ),
            "source": "Built-in (Fallback)",
        }


CONTEST_SCHEMA = (
    '{"questions":[{"q":"string","options":["A","B","C","D"],'
    '"answer":"exact text of the correct option","explanation":"string"}]}'
)


def generate_contest_questions(categories: List[str], count: int,
                               prefer_provider: str = "auto",
                               case_context: str = "") -> List[Dict[str, Any]]:
    """AI-generated MCQ contest. When case_context is given (the patient cases
    the student actually scanned/loaded), every question must be grounded in
    those cases only - that's the product rule: you study it, you get quizzed
    on it. Raises on failure - caller decides the fallback (static bank)."""
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        raise RuntimeError("mock mode requested - use static question bank")

    cats = ", ".join(categories) or "general medicine"
    system_prompt = (
        "You are a medical education quiz generator for medical students. "
        "Return ONLY valid JSON matching the schema. Each question must have exactly 4 "
        "plausible options, one correct answer (copied verbatim from options), and a "
        "1-2 sentence explanation. Vary difficulty. Never repeat questions."
    )
    if case_context:
        prompt = (
            f"Generate {count} multiple-choice questions based STRICTLY on the following "
            f"patient cases the student has studied. Every question must test knowledge "
            f"about these specific cases - their diseases, treatments, medicines, outcomes "
            f"or directly related clinical reasoning. Do NOT ask about unrelated topics.\n\n"
            f"STUDIED CASES:\n{case_context}"
        )
    else:
        prompt = (
            f"Generate {count} multiple-choice questions covering these clinical categories: {cats}. "
            "Mix pathophysiology, pharmacology, diagnostics and management."
        )
    res = ai_router.generate(
        prompt, system_prompt, task="contest", prefer=_resolve_prefer(prefer_provider),
        want_json=True, json_schema_hint=CONTEST_SCHEMA,
        temperature=0.7, max_tokens=2500,
    )
    parsed = res.json or {}
    questions = parsed.get("questions") or []
    cleaned = []
    for q in questions:
        text = (q.get("q") or "").strip()
        options = [str(o).strip() for o in (q.get("options") or []) if str(o).strip()]
        answer = (q.get("answer") or "").strip()
        if not text or len(options) != 4 or answer not in options:
            continue
        cleaned.append({
            "q": text,
            "options": options,
            "answer": answer,
            "explanation": (q.get("explanation") or "").strip(),
        })
    if len(cleaned) < min(count, 3):
        raise RuntimeError(f"AI returned only {len(cleaned)} usable questions")
    return cleaned[:count]


DOCTOR_ASSIST_SYSTEM_PROMPT = (
    "You are MedBot, a clinical support assistant for licensed doctors inside the MEDORA "
    "hospital workspace. Assist with differential diagnoses, drug dosing and interactions, "
    "guideline summaries, triage reasoning, lab/imaging interpretation, and workflow questions. "
    "Use precise clinical language - your user is a physician. Be concise and structured; "
    "use bullet points for lists. Always note that your output is decision support and the "
    "final clinical judgment rests with the treating clinician."
)


def chat_with_doctor_assistant(messages: List[Dict[str, str]], prefer_provider: str = "auto") -> Dict[str, str]:
    """MedBot support chat for the doctor portal - Claude-first (clinical chain)."""
    mode = (prefer_provider or "").lower().strip()
    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")

    if mode == "mock":
        return {"reply": "MedBot is in offline mode. Configure an AI provider to enable live clinical support.", "source": "Built-in"}

    try:
        res = ai_router.chat(messages, task="doctor_reply",
                             prefer=_resolve_prefer(prefer_provider),
                             system_prompt=DOCTOR_ASSIST_SYSTEM_PROMPT, max_tokens=900)
        return {"reply": res.text, "source": f"{res.provider.capitalize()} AI (via Router)"}
    except Exception:
        return {
            "reply": (
                "I couldn't reach any AI model right now - please try again in a moment. "
                f"(Your question was: '{last_user[:120]}')"
            ),
            "source": "Built-in (Fallback)",
        }


def generate_triage_routing(report_text: str, prefer_provider: str = "auto") -> Dict[str, Any]:
    mode = (prefer_provider or "").lower().strip()
    if mode == "mock":
        score = 85 if "fracture" in report_text.lower() and "rib" in report_text.lower() else 40
        return {
            "severity_score": score,
            "department_routing": "Orthopedics",
            "appointment_suggestion": "Immediate ER transfer" if score > 70 else "Next-day consult",
            "emergency_alert": score > 70,
            "summary": "Mock triage generated from report.",
            "mode": "mock"
        }

    system_prompt = (
        "You are an expert AI medical triage system. Extract the key details from the report and return ONLY valid JSON with exactly these keys: "
        "'severity_score' (integer 0-100 where >70 is an emergency), 'department_routing' (string, e.g. Orthopedics, Cardiology, etc.), "
        "'appointment_suggestion' (string, e.g. Immediate ER transfer, Next-day consult), "
        "'emergency_alert' (boolean true/false based on severity), and 'summary' (brief 2 sentence summary of report)."
    )
    prompt = f"Extract triage details from this report:\n{report_text}\n{system_prompt}"

    try:
        res = ai_router.generate(prompt, system_prompt, task="triage", prefer=_resolve_prefer(prefer_provider), want_json=True)
        parsed = res.json
        if not parsed:
             raise ValueError("Empty JSON response")
        parsed["mode"] = res.provider
        return parsed
    except Exception as e:
        score = 85 if "fracture" in report_text.lower() and "rib" in report_text.lower() else 40
        return {
            "severity_score": score,
            "department_routing": "General Practice (Fallback)",
            "appointment_suggestion": "Routine checkup",
            "emergency_alert": score > 70,
            "summary": f"Live LLM failed, fallback used. Error: {str(e)}",
            "mode": "mock"
        }

