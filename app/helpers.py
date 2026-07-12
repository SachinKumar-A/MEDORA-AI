"""
MEDORA AI — Shared Helper Functions
=====================================
Utility functions used across multiple blueprints.
Extracted from prototype_app.py to avoid duplication.
"""
import json
import os
import re
from datetime import datetime
from typing import Dict, List
from markupsafe import escape

from flask import session

from .seed_data import (
    MOCK_DOCTORS,
    MOCK_HOSPITALS,
    MOCK_PATIENT_CASES,
    MOCK_PATIENTS,
    MOCK_HOSPITAL_PATIENT_REPORTS,
    MOCK_CONTEST_QUESTIONS,
    GENERIC_QUESTIONS,
    LEARNING_RESOURCES,
    CHAT_SYSTEM_PROMPT,
)


# ── Text Utilities ────────────────────────────────────────────────

def clean_text(value: str) -> str:
    text = "" if value is None else str(value)
    return str(escape(re.sub(r"\s+", " ", text.strip())))


def valid_email(email: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email))


def parse_int(value: str, default: int = 0) -> int:
    digits = re.findall(r"\d+", value or "")
    return int(digits[0]) if digits else default


# ── Auth Helpers ──────────────────────────────────────────────────

def auth_required():
    return not session.get("user_email")


# ── AI Key Checks ────────────────────────────────────────────────

def find_doctor_name(doctor_id: str) -> str:
    for doctor in MOCK_DOCTORS:
        if doctor["id"] == doctor_id:
            return doctor["name"]
    return "Assigned Doctor"


def find_doctor(doctor_id: str) -> Dict:
    for doctor in MOCK_DOCTORS:
        if doctor.get("id") == doctor_id:
            return doctor
    return {}


def doctor_exists(doctor_id: str) -> bool:
    return any(d["id"] == doctor_id for d in MOCK_DOCTORS)


# ── Hospital Helpers ─────────────────────────────────────────────

def find_hospital(hospital_id: str = "", hospital_name: str = "", custom_hospitals: list = None) -> Dict:
    hospital_id = clean_text(hospital_id).upper()
    hospital_name = clean_text(hospital_name).lower()
    all_hospitals = [*MOCK_HOSPITALS, *(custom_hospitals or [])]
    for hospital in all_hospitals:
        if hospital_id and hospital["hospitalId"].upper() == hospital_id:
            return hospital
        if hospital_name and hospital["hospitalName"].lower() == hospital_name:
            return hospital
    return {}


def find_hospital_by_name(hospital_name: str, custom_hospitals: list = None) -> Dict:
    name = clean_text(hospital_name).lower()
    all_hospitals = [*MOCK_HOSPITALS, *(custom_hospitals or [])]
    for hospital in all_hospitals:
        if clean_text(hospital.get("hospitalName", "")).lower() == name:
            return hospital
    return {}


def hospital_personal_ids(hospital_id: str) -> List[str]:
    hid = clean_text(hospital_id).upper()
    return sorted([
        pid for pid, rec in MOCK_HOSPITAL_PATIENT_REPORTS.items()
        if clean_text(rec.get("hospitalId", "")).upper() == hid
    ])


# ── Diagnosis Helpers ────────────────────────────────────────────

def diagnosis_to_case_id(diagnosis: str) -> str:
    diag = clean_text(diagnosis).lower()
    if "diabetes" in diag:
        return "CASE001"
    if "pneumonia" in diag:
        return "CASE002"
    if "stemi" in diag or "myocardial" in diag or "pci" in diag:
        return "CASE004"
    if "kidney" in diag or "ckd" in diag or "hypertension" in diag:
        return "CASE003"
    if "depress" in diag:
        return "CASE005"
    return ""


def diagnosis_to_doctor_category(diagnosis: str) -> str:
    case_id = diagnosis_to_case_id(diagnosis)
    case = MOCK_PATIENT_CASES.get(case_id, {})
    return case.get("category", "")


# ── Treatment Category Detection ────────────────────────────────

def treatment_categories_from_lines(lines: List[str]) -> List[str]:
    categories = []
    joined = " ".join([clean_text(x).lower() for x in lines if x])
    if any(k in joined for k in ["mg", "od", "bd", "tds", "therapy", "antibiotic", "metformin", "aspirin", "escitalopram"]):
        categories.append("Medication")
    if any(k in joined for k in ["pci", "stent", "procedure", "catheter", "ecg", "x-ray", "ultrasound"]):
        categories.append("Procedural and Diagnostic")
    if any(k in joined for k in ["diet", "counsel", "rehab", "exercise", "sleep", "cbt", "physio"]):
        categories.append("Lifestyle and Rehabilitation")
    if any(k in joined for k in ["follow-up", "review", "monitor", "screen", "weekly", "monthly"]):
        categories.append("Follow-up and Monitoring")
    if not categories:
        categories.append("General Medical Management")
    return categories


# ── Student Helpers ──────────────────────────────────────────────

def medicine_mechanism_hint(medicine: str) -> str:
    m = medicine.lower()
    if "metformin" in m:
        return "reducing hepatic glucose production and improving peripheral insulin sensitivity"
    if "ramipril" in m or "lisinopril" in m:
        return "inhibiting ACE to reduce angiotensin II, lowering BP and protecting kidney glomeruli"
    if "amlodipine" in m:
        return "blocking L-type calcium channels causing smooth muscle relaxation and vasodilation"
    if "escitalopram" in m or "fluoxetine" in m:
        return "selectively inhibiting serotonin reuptake, increasing synaptic serotonin levels"
    if "aspirin" in m:
        return "irreversibly inhibiting COX-1/COX-2, blocking thromboxane A2-mediated platelet aggregation"
    if "atorvastatin" in m or "statin" in m:
        return "inhibiting HMG-CoA reductase, the rate-limiting enzyme in hepatic cholesterol synthesis"
    if "amoxicillin" in m:
        return "inhibiting bacterial cell wall synthesis by binding penicillin-binding proteins (PBPs)"
    if "clopidogrel" in m:
        return "irreversibly blocking P2Y12 ADP receptors on platelets, preventing platelet activation"
    return "targeting disease-specific biological pathways to modulate the underlying pathophysiology"


def mock_student_summary(case: Dict) -> str:
    drug = case["medicines"][0] if case.get("medicines") else "the primary medication"
    mechanism = medicine_mechanism_hint(drug)
    return (
        f"This case illustrates {case['disease']} managed with a structured approach involving "
        f"{case['treatment_done'].split('+')[0].strip()}. "
        f"The primary agent {drug} exerts its effect by {mechanism}. "
        f"The {case['success_rate']} success rate highlights the critical importance of early diagnosis, "
        f"treatment adherence, and regular monitoring of outcome biomarkers. "
        f"Key learning: Track {', '.join(case['tags'][:2])} parameters throughout treatment to "
        f"optimize therapeutic response and prevent complications."
    )


def resolve_learning_case(qr_case_id: str, diagnosis: str) -> Dict:
    case_id = clean_text(qr_case_id).upper()
    if case_id and case_id in MOCK_PATIENT_CASES:
        case = MOCK_PATIENT_CASES[case_id].copy()
        resources = LEARNING_RESOURCES.get(case.get("category", ""), {"articles": [], "youtube": []})
        return {"caseId": case_id, "case": case, "resources": resources, "source": "qr"}

    mapped_case_id = diagnosis_to_case_id(diagnosis)
    if mapped_case_id and mapped_case_id in MOCK_PATIENT_CASES:
        case = MOCK_PATIENT_CASES[mapped_case_id].copy()
        resources = LEARNING_RESOURCES.get(case.get("category", ""), {"articles": [], "youtube": []})
        return {"caseId": mapped_case_id, "case": case, "resources": resources, "source": "diagnosis-map"}

    return {"caseId": "", "case": {}, "resources": {"articles": [], "youtube": []}, "source": "none"}


def build_hospital_style_report_from_patient(patient_id: str, patient: Dict, custom_hospitals: list = None) -> Dict:
    hospital = find_hospital_by_name(patient.get("hospital", ""), custom_hospitals)
    hospital_id = hospital.get("hospitalId") or "HOSP1001"
    hospital_name = hospital.get("hospitalName") or patient.get("hospital") or "Central Medical Hospital"

    medical_tests = patient.get("recent_labs", {}) or {}
    treatment_done = []
    treatment_done.extend(patient.get("current_medications", []) or [])
    treatment_done.extend(patient.get("procedures", []) or [])
    if patient.get("treatment_status"):
        treatment_done.append(f"Current status: {patient.get('treatment_status')}")

    cats = treatment_categories_from_lines(treatment_done)
    personal_id = f"PID-{patient_id}"

    return {
        "hospId": hospital_id,
        "hospReportId": f"HOSP-REP-{hospital_id}-{personal_id}",
        "hospitalName": hospital_name,
        "personalId": personal_id,
        "patientId": patient_id,
        "patientName": patient.get("name", "Unknown"),
        "age": patient.get("age"),
        "diagnosis": patient.get("diagnosis", "Not specified"),
        "medicalTests": medical_tests,
        "treatmentDone": treatment_done,
        "treatmentCategories": cats,
        "currentStatus": patient.get("treatment_status", "Under review"),
        "aiReportFormat": {
            "overview": (
                f"Hospital-style educational report for {patient.get('name', 'patient')} "
                f"with diagnosis: {patient.get('diagnosis', 'Not specified')}."
            ),
            "keyFindings": [
                f"Primary diagnosis: {patient.get('diagnosis', 'Not specified')}",
                f"Current status: {patient.get('treatment_status', 'Under review')}",
                f"Treatment categories: {', '.join(cats)}",
            ],
            "carePlan": treatment_done,
            "followUp": "Educational demo only. Final decisions should be made by licensed clinicians.",
        },
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


# ── Risk Scoring ─────────────────────────────────────────────────

def build_public_risk(metrics: Dict) -> Dict:
    score = 0
    resting_hr = parse_int(metrics.get("restingHeartRate", "0"))
    sleep_hours = parse_int(metrics.get("sleepHours", "0"))
    steps = parse_int(metrics.get("stepsPerDay", "0"))
    exercise = parse_int(metrics.get("exerciseMinutes", "0"))
    glucose = parse_int(metrics.get("fastingGlucose", "0"))

    systolic = 0
    bp_raw = metrics.get("bloodPressure", "")
    if "/" in bp_raw:
        systolic = parse_int(bp_raw.split("/")[0])

    if resting_hr and resting_hr < 45: score += 3
    if resting_hr >= 95: score += 2
    elif resting_hr >= 85: score += 1

    if sleep_hours and sleep_hours < 4: score += 3
    elif sleep_hours and sleep_hours < 6: score += 2
    elif sleep_hours and sleep_hours < 7: score += 1

    if steps and steps < 1000: score += 2
    elif steps and steps < 5000: score += 2
    elif steps and steps < 8000: score += 1

    if exercise == 0: score += 2
    elif exercise and exercise < 20: score += 1

    if systolic and systolic < 85: score += 3
    if systolic >= 140: score += 2
    elif systolic >= 130: score += 1

    if glucose and glucose < 70: score += 2
    if glucose >= 126: score += 2
    elif glucose >= 100: score += 1

    if score >= 12: level = "EMERGENCY"
    elif score >= 9: level = "DANGER"
    elif score >= 7: level = "HIGH"
    elif score >= 4: level = "MODERATE"
    else: level = "LOW"

    return {"score": score, "level": level}


def build_public_metrics_snapshot(payload: Dict) -> Dict:
    return {
        "restingHeartRate": clean_text(str(payload.get("restingHeartRate", ""))),
        "bloodPressure": clean_text(str(payload.get("bloodPressure", ""))),
        "sleepHours": clean_text(str(payload.get("sleepHours", ""))),
        "stepsPerDay": clean_text(str(payload.get("stepsPerDay", ""))),
        "exerciseMinutes": clean_text(str(payload.get("exerciseMinutes", ""))),
        "waterIntake": clean_text(str(payload.get("waterIntake", ""))),
        "weight": clean_text(str(payload.get("weight", ""))),
        "fastingGlucose": clean_text(str(payload.get("fastingGlucose", ""))),
    }


def build_public_recommendations(metrics: Dict, risk: Dict) -> List[str]:
    recommendations = []
    sleep_hours = parse_int(metrics.get("sleepHours", "0"))
    steps = parse_int(metrics.get("stepsPerDay", "0"))
    water = parse_int(metrics.get("waterIntake", "0"))
    glucose = parse_int(metrics.get("fastingGlucose", "0"))

    if sleep_hours and sleep_hours < 7:
        recommendations.append("Increase sleep duration toward 7-8 hours and reduce late-night screen time.")
    if steps and steps < 8000:
        recommendations.append("Raise daily movement volume gradually toward 8,000-10,000 steps.")
    if water and water < 2:
        recommendations.append("Improve hydration consistency across the day, especially around workouts.")
    if glucose >= 100:
        recommendations.append("Track carbohydrate timing and discuss fasting glucose trends with a doctor.")
    if not recommendations:
        recommendations.append("Maintain the current routine and continue weekly monitoring for trend changes.")
    if risk["level"] != "LOW":
        recommendations.append("Share this report with an assigned doctor for review before making major health changes.")
    return recommendations[:4]


def build_public_fake_reports(public_id: str, metrics: Dict, risk: Dict) -> Dict:
    resting_hr = metrics.get("restingHeartRate") or "74 bpm"
    glucose = metrics.get("fastingGlucose") or "96 mg/dL"
    bp = metrics.get("bloodPressure") or "118/76 mmHg"
    risk_level = risk.get("level") or risk.get("riskLevel") or "MODERATE"
    return {
        "reportId": f"REP-{public_id}",
        "scanSummary": [
            "Wearable trend review: 7-day resting heart-rate curve uploaded",
            "Smartwatch sleep analysis: fragmented deep sleep on 3/7 nights",
            "Body composition scan: hydration and recovery score estimated",
        ],
        "labSummary": {
            "fasting_glucose": glucose,
            "resting_heart_rate": resting_hr,
            "blood_pressure": bp,
            "wellness_risk": risk_level,
        },
        "doctorViewNote": "Temporary prototype values only. Final hospital integration is intentionally deferred.",
    }


def build_public_report(metrics: Dict, provider: str) -> Dict:
    risk = build_public_risk(metrics)
    prompt = (
        "You are a wellness AI assistant for a patient-facing fitness dashboard. "
        "Summarize these health metrics in 4 short sentences, focusing on trends, lifestyle guidance, "
        "and when the user should follow up with a doctor. Avoid diagnosis.\n\n"
        f"Metrics: {json.dumps(metrics)}"
    )

    from .ai_engine import generate_patient_wellness_summary
    ai_resp = generate_patient_wellness_summary(prompt, provider)
    summary = ai_resp["summary"]
    source = ai_resp["source"]

    recommendations = build_public_recommendations(metrics, risk)
    return {
        "summary": summary,
        "riskLevel": risk["level"],
        "riskScore": risk["score"],
        "recommendations": recommendations,
        "aiSource": source,
        "disclaimer": "Fitness and wellness guidance only. This is not a diagnosis or hospital record.",
        "aiReportFormat": {
            "overview": summary,
            "riskBand": f"{risk['level']} (score {risk['score']})",
            "actionPlan": recommendations,
            "followUp": "Discuss persistent abnormalities with an assigned doctor before changing treatment.",
        },
    }


# ── Contest Helpers──────────────────────────────────────────────

def build_contest_questions(categories: List[str], count: int) -> List[Dict]:
    questions: List[Dict] = []
    for cat in categories:
        questions.extend(MOCK_CONTEST_QUESTIONS.get(cat, []))
    seen: set = set()
    unique: List[Dict] = []
    for q in questions:
        if q["q"] not in seen:
            seen.add(q["q"])
            unique.append(q)
    for gq in GENERIC_QUESTIONS:
        if gq["q"] not in seen:
            unique.append(gq)
            seen.add(gq["q"])
    result = []
    for i, q in enumerate(unique[:count]):
        result.append({"id": i, "q": q["q"], "options": q["options"]})
    return result


def get_answer_key(categories: List[str], count: int) -> List[Dict]:
    questions: List[Dict] = []
    for cat in categories:
        questions.extend(MOCK_CONTEST_QUESTIONS.get(cat, []))
    seen: set = set()
    unique: List[Dict] = []
    for q in questions:
        if q["q"] not in seen:
            seen.add(q["q"])
            unique.append(q)
    for gq in GENERIC_QUESTIONS:
        if gq["q"] not in seen:
            unique.append(gq)
            seen.add(gq["q"])
    return unique[:count]
