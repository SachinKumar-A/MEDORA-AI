"""
MEDORA AI — Seed Data & Constants
==================================
Mock data and predefined constants used across the application.
"""
from typing import Dict, List

# ── Doctor Portal: the ONLY hospitals doctors can register/login under ──
DOCTOR_HOSPITALS: Dict[str, str] = {
    "HOSPID001": "SRM Medical Hospital",
    "HOSPID002": "Velammal Medical College",
    "HOSPID003": "Dhanalaxmi Srinivasan Medical College",
}

# Doctor-portal hospital IDs alias onto the legacy hospital-record universe
# (MOCK_HOSPITAL_PATIENT_REPORTS / MOCK_PATIENTS use HOSP1001-style IDs), so
# report search by HOSPID001 + patient ID resolves against existing records.
DOCTOR_HOSPITAL_ALIASES: Dict[str, str] = {
    "HOSPID001": "HOSP1001",
    "HOSPID002": "HOSP1002",
    "HOSPID003": "HOSP003",
}

# Initial emergency-queue patients per doctor-portal hospital (adapted from the
# mediflow frontend's clinical cases; avatars are generated, not hotlinked).
def _avatar(name: str) -> str:
    return "https://ui-avatars.com/api/?background=0ea5e9&color=fff&name=" + name.replace(" ", "+")


SEED_QUEUE_PATIENTS: List[Dict] = [
    {
        "patient_ref": "P-2034", "hospital_id": "HOSPID001", "name": "John Smith", "age": 62, "gender": "Male",
        "disease": "Myocardial Infarction",
        "symptoms": ["Crushing chest pain", "Shortness of breath", "Diaphoresis", "Radiation to left arm"],
        "severity_score": 92, "status": "In Treatment", "assigned_doctor": None,
        "vitals": {"bp": "160/95", "heartRate": 105, "temp": 98.6, "o2": 89},
        "history": ["Hypertension", "Hyperlipidemia", "Type 2 Diabetes"],
        "notes": "Severe chest pain. EKG shows ST-segment elevation. Administered aspirin and oxygen. Cardiology consult ordered.",
        "emergency_contact": {"name": "Mary Smith", "relation": "Spouse", "phone": "+91 90000 23456"},
    },
    {
        "patient_ref": "P-2045", "hospital_id": "HOSPID001", "name": "Sarah Connor", "age": 45, "gender": "Female",
        "disease": "Diabetic Ketoacidosis",
        "symptoms": ["Nausea/Vomiting", "Kussmaul breathing", "Fruity odor breath", "Confusion"],
        "severity_score": 84, "status": "In Treatment", "assigned_doctor": None,
        "vitals": {"bp": "110/70", "heartRate": 112, "temp": 99.1, "o2": 94},
        "history": ["Type 1 Diabetes (diagnosed 2018)", "Celiac Disease"],
        "notes": "Severe dehydration. IV insulin protocol initiated. Hourly glucose checks scheduled.",
        "emergency_contact": {"name": "John Connor", "relation": "Son", "phone": "+91 90000 34567"},
    },
    {
        "patient_ref": "P-1045", "hospital_id": "HOSPID001", "name": "Emily Watson", "age": 28, "gender": "Female",
        "disease": "Severe Asthma Exacerbation",
        "symptoms": ["Wheezing", "Inability to speak in full sentences", "Accessory muscle use"],
        "severity_score": 78, "status": "Waiting", "assigned_doctor": None,
        "vitals": {"bp": "122/78", "heartRate": 98, "temp": 98.4, "o2": 91},
        "history": ["Chronic Asthma", "Environmental Allergies"],
        "notes": "Administered Albuterol nebulizer x2. Decreased breath sounds bilaterally.",
        "emergency_contact": {"name": "David Watson", "relation": "Father", "phone": "+91 90000 45678"},
    },
    {
        "patient_ref": "P-1022", "hospital_id": "HOSPID002", "name": "David Miller", "age": 38, "gender": "Male",
        "disease": "Acute Appendicitis",
        "symptoms": ["Right lower quadrant abdominal pain", "Nausea", "Low-grade fever"],
        "severity_score": 74, "status": "In Treatment", "assigned_doctor": None,
        "vitals": {"bp": "130/85", "heartRate": 92, "temp": 101.2, "o2": 97},
        "history": ["None significant"],
        "notes": "Positive McBurney's sign. Scheduled for emergency laparoscopic appendectomy.",
        "emergency_contact": {"name": "Jane Miller", "relation": "Sister", "phone": "+91 90000 56789"},
    },
    {
        "patient_ref": "P-1033", "hospital_id": "HOSPID002", "name": "James Bennett", "age": 50, "gender": "Male",
        "disease": "Fractured Femur",
        "symptoms": ["Severe right thigh pain", "Deformity", "Inability to bear weight"],
        "severity_score": 65, "status": "Waiting", "assigned_doctor": None,
        "vitals": {"bp": "135/88", "heartRate": 88, "temp": 98.9, "o2": 98},
        "history": ["Osteopenia", "Mild Hypertension"],
        "notes": "Leg placed in traction. IV Fentanyl for pain. Needs Orthopedic Surgery consultation.",
        "emergency_contact": {"name": "Sarah Bennett", "relation": "Spouse", "phone": "+91 90000 67890"},
    },
    {
        "patient_ref": "P-3011", "hospital_id": "HOSPID002", "name": "Robert Chen", "age": 29, "gender": "Male",
        "disease": "Nephrolithiasis (Kidney Stones)",
        "symptoms": ["Severe left flank pain", "Hematuria", "Nausea/Vomiting"],
        "severity_score": 55, "status": "Waiting", "assigned_doctor": None,
        "vitals": {"bp": "140/90", "heartRate": 85, "temp": 99.0, "o2": 99},
        "history": ["Prior kidney stones (2024)"],
        "notes": "Administered Toradol IV. CT KUB shows 4mm left ureterovesical junction stone.",
        "emergency_contact": {"name": "Lily Chen", "relation": "Mother", "phone": "+91 90000 78901"},
    },
    {
        "patient_ref": "P-3045", "hospital_id": "HOSPID003", "name": "Lisa Rinna", "age": 54, "gender": "Female",
        "disease": "Migraine Headache",
        "symptoms": ["Unilateral throbbing head pain", "Photophobia", "Aura"],
        "severity_score": 38, "status": "Waiting", "assigned_doctor": None,
        "vitals": {"bp": "118/75", "heartRate": 72, "temp": 98.2, "o2": 100},
        "history": ["Chronic Migraines"],
        "notes": "Patient resting in dark room. Administered Sumatriptan. Pain currently 7/10.",
        "emergency_contact": {"name": "Harry Hamlin", "relation": "Spouse", "phone": "+91 90000 89012"},
    },
    {
        "patient_ref": "P-4002", "hospital_id": "HOSPID003", "name": "Michael Johnson", "age": 19, "gender": "Male",
        "disease": "Mild Concussion",
        "symptoms": ["Headache", "Mild dizziness", "No loss of consciousness"],
        "severity_score": 28, "status": "In Treatment", "assigned_doctor": None,
        "vitals": {"bp": "120/80", "heartRate": 68, "temp": 98.6, "o2": 98},
        "history": ["Seasonal Allergies"],
        "notes": "Sports concussion protocol initiated. Normal pupillary reflex.",
        "emergency_contact": {"name": "Barbara Johnson", "relation": "Mother", "phone": "+91 90000 90123"},
    },
    {
        "patient_ref": "P-4015", "hospital_id": "HOSPID003", "name": "Sophia Lopez", "age": 7, "gender": "Female",
        "disease": "Acute Tonsillitis",
        "symptoms": ["Sore throat", "Difficulty swallowing", "Fever"],
        "severity_score": 22, "status": "Waiting", "assigned_doctor": None,
        "vitals": {"bp": "95/60", "heartRate": 90, "temp": 102.1, "o2": 97},
        "history": ["Frequent strep infections"],
        "notes": "Throat swab positive for Group A Strep. First dose of Amoxicillin administered.",
        "emergency_contact": {"name": "Elena Lopez", "relation": "Mother", "phone": "+91 90000 01234"},
    },
]

MOCK_DOCTORS: List[Dict] = [
    {
        "id": "DOC001",
        "name": "Dr. Asha Menon",
        "specialty": "General Medicine",
        "category": "General",
        "rating": 4.8,
        "joinedAt": "2022-01-10",
        "scope": "national",
        "interactionModes": ["treatment", "online", "video"],
        "country": "India",
    },
    {
        "id": "DOC002",
        "name": "Dr. Rahul Iyer",
        "specialty": "Cardiology",
        "category": "Cardiology",
        "rating": 4.9,
        "joinedAt": "2024-08-18",
        "scope": "international",
        "interactionModes": ["treatment", "online", "video"],
        "country": "United Kingdom",
    },
    {
        "id": "DOC003",
        "name": "Dr. Neha Kapoor",
        "specialty": "Endocrinology",
        "category": "Endocrinology",
        "rating": 4.7,
        "joinedAt": "2025-02-03",
        "scope": "national",
        "interactionModes": ["treatment", "online"],
        "country": "India",
    },
    {
        "id": "DOC004",
        "name": "Dr. Kunal Arora",
        "specialty": "Pulmonology",
        "category": "Pulmonology",
        "rating": 4.6,
        "joinedAt": "2025-11-20",
        "scope": "international",
        "interactionModes": ["treatment", "online", "video"],
        "country": "Singapore",
    },
]

MOCK_HOSPITALS: List[Dict] = [
    {
        "hospitalId": "HOSP1001",
        "hospitalName": "Central Medical Hospital",
        "city": "Bengaluru",
    },
    {
        "hospitalId": "HOSP1002",
        "hospitalName": "Metro Heart and Wellness Institute",
        "city": "Chennai",
    },
    {
        "hospitalId": "HOSP003",
        "hospitalName": "SRM",
        "city": "Chennai",
    },
]

CUSTOM_HOSPITALS: List[Dict] = []

MOCK_HOSPITAL_PATIENT_REPORTS: Dict[str, Dict] = {
    "PID1001": {
        "hospitalId": "HOSP1001",
        "hospitalName": "Central Medical Hospital",
        "patientName": "Anita Verma",
        "age": 46,
        "diagnosis": "Type 2 Diabetes Mellitus",
        "medicalTests": {
            "HbA1c": "7.8%",
            "Fasting Glucose": "132 mg/dL",
            "Lipid Profile": "LDL 112 mg/dL",
        },
        "treatmentDone": [
            "Metformin 500mg BD",
            "Diet counseling and weekly activity plan",
            "Follow-up every 6 weeks",
        ],
    },
    "PID1002": {
        "hospitalId": "HOSP1001",
        "hospitalName": "Central Medical Hospital",
        "patientName": "Rohit Sen",
        "age": 59,
        "diagnosis": "Post-PCI STEMI recovery",
        "medicalTests": {
            "Troponin": "Down-trending",
            "2D Echo": "LVEF 48%",
            "ECG": "Improving ST changes",
        },
        "treatmentDone": [
            "Primary PCI completed",
            "Dual antiplatelet therapy",
            "Cardiac rehab protocol started",
        ],
    },
    "PID2001": {
        "hospitalId": "HOSP1002",
        "hospitalName": "Metro Heart and Wellness Institute",
        "patientName": "Farah Khan",
        "age": 38,
        "diagnosis": "Community Acquired Pneumonia",
        "medicalTests": {
            "Chest X-ray": "Right lower lobe infiltrate",
            "CRP": "3.4 mg/dL",
            "WBC": "11.9 K/uL",
        },
        "treatmentDone": [
            "Oral antibiotic course 7 days",
            "Hydration and respiratory physiotherapy",
            "Repeat X-ray advised after 2 weeks",
        ],
    },
    "PID1003": {
        "hospitalId": "HOSP1001",
        "hospitalName": "Central Medical Hospital",
        "patientName": "Arjun Patel",
        "age": 38,
        "diagnosis": "Hypertension with CKD Stage 3",
        "medicalTests": {
            "Serum Creatinine": "1.8 mg/dL",
            "eGFR": "42 mL/min/1.73m2",
            "Urine Protein": "0.8 g/24h",
        },
        "treatmentDone": [
            "ACE inhibitor optimization",
            "Low sodium renal diet counseling",
            "Nephrology follow-up every 4 weeks",
        ],
    },
    "PID1004": {
        "hospitalId": "HOSP1001",
        "hospitalName": "Central Medical Hospital",
        "patientName": "Meera Singh",
        "age": 48,
        "diagnosis": "Type 2 Diabetes Mellitus",
        "medicalTests": {
            "HbA1c": "6.9%",
            "Fasting Glucose": "108 mg/dL",
            "Microalbumin": "28 mg/24h",
        },
        "treatmentDone": [
            "Metformin + DPP4 inhibitor continuation",
            "Quarterly diabetic panel review",
            "Retinal screening advised",
        ],
    },
    "PID1005": {
        "hospitalId": "HOSP1001",
        "hospitalName": "Central Medical Hospital",
        "patientName": "Vikram Reddy",
        "age": 35,
        "diagnosis": "Major Depressive Disorder (Moderate)",
        "medicalTests": {
            "PHQ-9": "8",
            "TSH": "2.1 mIU/L",
            "Sleep Score": "Low restorative pattern",
        },
        "treatmentDone": [
            "Escitalopram 10mg OD",
            "Weekly CBT sessions",
            "Sleep hygiene protocol",
        ],
    },
    "PID2002": {
        "hospitalId": "HOSP1002",
        "hospitalName": "Metro Heart and Wellness Institute",
        "patientName": "Sana Ali",
        "age": 29,
        "diagnosis": "Atypical Community Acquired Pneumonia",
        "medicalTests": {
            "Chest X-ray": "Patchy right middle lobe opacity",
            "CRP": "4.0 mg/dL",
            "Procalcitonin": "0.38 ng/mL",
        },
        "treatmentDone": [
            "Macrolide-based oral therapy",
            "Nebulization support",
            "Radiology follow-up in 10 days",
        ],
    },
    "PID2003": {
        "hospitalId": "HOSP1002",
        "hospitalName": "Metro Heart and Wellness Institute",
        "patientName": "Nisha Das",
        "age": 57,
        "diagnosis": "Type 2 Diabetes Mellitus with Peripheral Neuropathy",
        "medicalTests": {
            "HbA1c": "7.4%",
            "Fasting Glucose": "124 mg/dL",
            "Vitamin B12": "265 pg/mL",
        },
        "treatmentDone": [
            "Metformin-based glycemic control",
            "Neuropathy symptom management",
            "Foot-care and metabolic follow-up",
        ],
    },
}

# â”€â”€ MOCK PATIENT DATABASE (Hospital Network Access) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
MOCK_PATIENTS: Dict = {
    "PAT001": {
        "patient_id": "PAT001",
        "name": "Rajesh Kumar",
        "age": 52,
        "gender": "M",
        "mrn": "MRN-2026-0001",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-03-08",
        "primary_case": "CASE004",
        "diagnosis": "Acute ST-Elevation Myocardial Infarction (STEMI)",
        "treatment_status": "In-hospital recovery",
        "vital_signs": {
            "bp": "130/80 mmHg",
            "hr": "72 bpm",
            "rr": "18/min",
            "o2_sat": "98% on room air",
        },
        "recent_labs": {
            "troponin": "3.2 ng/mL (elevated)",
            "creatine_kinase": "850 U/L",
            "ejection_fraction": "45%",
            "hemoglobin": "13.1 g/dL",
        },
        "current_medications": ["Aspirin 75mg OD", "Clopidogrel 75mg OD", "Atorvastatin 80mg OD", "Metoprolol 25mg BD", "Ramipril 2.5mg OD"],
        "procedures": ["Primary PCI with stent placement (day 1)", "12-lead ECG", "Cardiac catheterization"],
    },
    "PAT002": {
        "patient_id": "PAT002",
        "name": "Priya Sharma",
        "age": 42,
        "gender": "F",
        "mrn": "MRN-2026-0002",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-03-05",
        "primary_case": "CASE002",
        "diagnosis": "Community Acquired Pneumonia (CAP)",
        "treatment_status": "Improving, discharged in 2 days",
        "vital_signs": {
            "bp": "118/76 mmHg",
            "hr": "78 bpm",
            "rr": "20/min",
            "o2_sat": "96% on room air",
            "temp": "37.2Â°C (afebrile)",
        },
        "recent_labs": {
            "wbc": "7.8 K/Î¼L",
            "crp": "2.1 mg/dL (decreasing)",
            "chest_xray": "Right middle lobe infiltrate, improving",
        },
        "current_medications": ["Amoxicillin-Clavulanate 625mg TDS", "Azithromycin 500mg OD", "Paracetamol PRN"],
        "procedures": ["Chest X-Ray", "Sputum culture", "Blood cultures"],
    },
    "PAT003": {
        "patient_id": "PAT003",
        "name": "Arjun Patel",
        "age": 38,
        "gender": "M",
        "mrn": "MRN-2026-0003",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-02-20",
        "primary_case": "CASE003",
        "diagnosis": "Hypertension with Chronic Kidney Disease Stage 3",
        "treatment_status": "Out-patient follow-up",
        "vital_signs": {
            "bp": "132/82 mmHg",
            "hr": "68 bpm",
            "rr": "16/min",
            "o2_sat": "99% on room air",
        },
        "recent_labs": {
            "creatinine": "1.8 mg/dL",
            "egfr": "42 mL/min/1.73mÂ²",
            "potassium": "4.5 mEq/L",
            "urine_protein": "0.8 g/24h",
        },
        "current_medications": ["Ramipril 5mg OD", "Amlodipine 5mg OD", "Furosemide 20mg OD", "Atorvastatin 20mg OD"],
        "procedures": ["24-hour ambulatory BP monitoring", "Renal ultrasound", "Urinalysis"],
    },
    "PAT004": {
        "patient_id": "PAT004",
        "name": "Meera Singh",
        "age": 48,
        "gender": "F",
        "mrn": "MRN-2026-0004",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-02-28",
        "primary_case": "CASE001",
        "diagnosis": "Type 2 Diabetes Mellitus",
        "treatment_status": "Out-patient management",
        "vital_signs": {
            "bp": "128/78 mmHg",
            "hr": "76 bpm",
            "rr": "18/min",
            "o2_sat": "98% on room air",
        },
        "recent_labs": {
            "fasting_glucose": "108 mg/dL",
            "hba1c": "6.9%",
            "ldl": "98 mg/dL",
            "urine_microalbumin": "28 mg/24h",
        },
        "current_medications": ["Metformin 500mg BD", "Sitagliptin 50mg OD", "Atorvastatin 20mg OD"],
        "procedures": ["HbA1c test", "Lipid profile", "Urine microalbumin", "Retinal screening"],
    },
    "PAT005": {
        "patient_id": "PAT005",
        "name": "Vikram Reddy",
        "age": 35,
        "gender": "M",
        "mrn": "MRN-2026-0005",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-03-01",
        "primary_case": "CASE005",
        "diagnosis": "Major Depressive Disorder (MDD) â€“ Moderate Severity",
        "treatment_status": "Out-patient therapy",
        "vital_signs": {
            "bp": "122/80 mmHg",
            "hr": "72 bpm",
            "rr": "16/min",
            "o2_sat": "99% on room air",
        },
        "recent_labs": {
            "phq9_score": "8 (mild-moderate)",
            "tsh": "2.1 mIU/L",
        },
        "current_medications": ["Escitalopram 10mg OD", "Multivitamin OD"],
        "procedures": ["PHQ-9 screening", "Thyroid function test", "Weekly CBT sessions"],
    },
    "PAT006": {
        "patient_id": "PAT006",
        "name": "Nisha Das",
        "age": 57,
        "gender": "F",
        "mrn": "MRN-2026-0006",
        "hospital": "Metro Heart and Wellness Institute",
        "admitted_date": "2026-03-02",
        "primary_case": "CASE001",
        "diagnosis": "Type 2 Diabetes Mellitus with Peripheral Neuropathy",
        "treatment_status": "Medication titration ongoing",
        "vital_signs": {
            "bp": "126/80 mmHg",
            "hr": "74 bpm",
            "rr": "18/min",
            "o2_sat": "98% on room air",
        },
        "recent_labs": {
            "fasting_glucose": "124 mg/dL",
            "hba1c": "7.4%",
            "vit_b12": "265 pg/mL",
        },
        "current_medications": ["Metformin 500mg BD", "Sitagliptin 50mg OD", "Pregabalin 75mg HS"],
        "procedures": ["Monofilament neuropathy testing", "HbA1c monitoring", "Foot care counseling"],
    },
    "PAT007": {
        "patient_id": "PAT007",
        "name": "Karthik Nair",
        "age": 63,
        "gender": "M",
        "mrn": "MRN-2026-0007",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-03-03",
        "primary_case": "CASE004",
        "diagnosis": "NSTEMI under post-acute monitoring",
        "treatment_status": "Stable in telemetry ward",
        "vital_signs": {
            "bp": "134/84 mmHg",
            "hr": "69 bpm",
            "rr": "17/min",
            "o2_sat": "97% on room air",
        },
        "recent_labs": {
            "troponin": "0.26 ng/mL (downtrend)",
            "ldl": "86 mg/dL",
            "creatinine": "1.1 mg/dL",
        },
        "current_medications": ["Aspirin 75mg OD", "Clopidogrel 75mg OD", "Rosuvastatin 20mg HS", "Bisoprolol 2.5mg OD"],
        "procedures": ["Serial ECG", "Telemetry monitoring", "Coronary CT angiography"],
    },
    "PAT008": {
        "patient_id": "PAT008",
        "name": "Sana Ali",
        "age": 29,
        "gender": "F",
        "mrn": "MRN-2026-0008",
        "hospital": "Metro Heart and Wellness Institute",
        "admitted_date": "2026-03-07",
        "primary_case": "CASE002",
        "diagnosis": "Atypical Community Acquired Pneumonia",
        "treatment_status": "Improving on oral antibiotics",
        "vital_signs": {
            "bp": "112/70 mmHg",
            "hr": "82 bpm",
            "rr": "21/min",
            "o2_sat": "95% on room air",
            "temp": "37.6C",
        },
        "recent_labs": {
            "wbc": "10.1 K/uL",
            "crp": "4.0 mg/dL",
            "procalcitonin": "0.38 ng/mL",
        },
        "current_medications": ["Azithromycin 500mg OD", "Doxycycline 100mg BD", "Paracetamol 650mg PRN"],
        "procedures": ["Chest X-ray", "Respiratory viral panel", "Nebulization support"],
    },
    "PAT009": {
        "patient_id": "PAT009",
        "name": "Dev Malhotra",
        "age": 47,
        "gender": "M",
        "mrn": "MRN-2026-0009",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-02-25",
        "primary_case": "CASE003",
        "diagnosis": "CKD Stage 3 with uncontrolled hypertension",
        "treatment_status": "Renal clinic follow-up",
        "vital_signs": {
            "bp": "146/92 mmHg",
            "hr": "73 bpm",
            "rr": "16/min",
            "o2_sat": "98% on room air",
        },
        "recent_labs": {
            "creatinine": "2.0 mg/dL",
            "egfr": "38 mL/min/1.73m2",
            "urine_protein": "1.1 g/24h",
        },
        "current_medications": ["Telmisartan 40mg OD", "Amlodipine 10mg OD", "Furosemide 40mg OD"],
        "procedures": ["Renal ultrasound", "24-hour urine protein", "Dietician counseling"],
    },
    "PAT010": {
        "patient_id": "PAT010",
        "name": "Ira Chatterjee",
        "age": 33,
        "gender": "F",
        "mrn": "MRN-2026-0010",
        "hospital": "Central Medical Hospital",
        "admitted_date": "2026-03-04",
        "primary_case": "CASE005",
        "diagnosis": "Major Depressive Disorder with insomnia",
        "treatment_status": "Psychiatry day-care follow-up",
        "vital_signs": {
            "bp": "118/76 mmHg",
            "hr": "70 bpm",
            "rr": "15/min",
            "o2_sat": "99% on room air",
        },
        "recent_labs": {
            "phq9_score": "11 (moderate)",
            "gad7_score": "8 (mild)",
            "tsh": "1.9 mIU/L",
        },
        "current_medications": ["Escitalopram 10mg OD", "Melatonin 3mg HS"],
        "procedures": ["CBT weekly sessions", "Sleep hygiene counseling", "Psychiatry review"],
    },
}

# â”€â”€ MOCK PATIENT CASES (educational demo data â€“ no personal identifiers) â”€â”€â”€â”€â”€â”€â”€â”€
MOCK_PATIENT_CASES: Dict = {
    "CASE001": {
        "case_id": "CASE001",
        "disease": "Type 2 Diabetes Mellitus",
        "treatment_done": "Lifestyle modification + Metformin 500mg BD for 3 months, escalated to Metformin + Sitagliptin combo",
        "medicines": ["Metformin 500mg BD", "Sitagliptin (Januvia) 50mg OD"],
        "outcome": "HbA1c reduced from 9.2% to 6.8% in 6 months. Fasting glucose normalized to <110 mg/dL.",
        "success_rate": "87%",
        "duration_months": 6,
        "category": "Endocrinology",
        "tags": ["diabetes", "insulin resistance", "HbA1c", "metformin"],
    },
    "CASE002": {
        "case_id": "CASE002",
        "disease": "Community Acquired Pneumonia (CAP)",
        "treatment_done": "Amoxicillin-Clavulanate 625mg TDS Ã— 7 days + supplemental oxygen therapy",
        "medicines": ["Amoxicillin-Clavulanate 625mg TDS", "Azithromycin 500mg OD", "Paracetamol 650mg PRN"],
        "outcome": "Fever resolved day 3. CXR clearance at day 14. Complete clinical recovery.",
        "success_rate": "92%",
        "duration_months": 1,
        "category": "Pulmonology",
        "tags": ["pneumonia", "antibiotic", "community-acquired", "respiratory"],
    },
    "CASE003": {
        "case_id": "CASE003",
        "disease": "Hypertension with Chronic Kidney Disease Stage 3",
        "treatment_done": "Ramipril 5mg OD (ACE inhibitor) + Amlodipine 5mg OD + Dietary sodium restriction <2g/day",
        "medicines": ["Ramipril 5mg OD", "Amlodipine 5mg OD", "Furosemide 20mg OD"],
        "outcome": "BP maintained 130/80 mmHg. eGFR stabilized at 45 mL/min/1.73mÂ². No CKD progression at 12 months.",
        "success_rate": "78%",
        "duration_months": 12,
        "category": "Nephrology",
        "tags": ["hypertension", "CKD", "ACE inhibitor", "renal protection"],
    },
    "CASE004": {
        "case_id": "CASE004",
        "disease": "Acute ST-Elevation Myocardial Infarction (STEMI)",
        "treatment_done": "Primary PCI within 90 min + dual antiplatelet therapy (Aspirin + Clopidogrel) + high-intensity statin",
        "medicines": ["Aspirin 325mg stat â†’ 75mg OD", "Clopidogrel 600mg stat â†’ 75mg OD", "Atorvastatin 80mg OD", "Metoprolol 25mg BD", "Ramipril 2.5mg OD"],
        "outcome": "TIMI 3 flow restored. LVEF improved 35% â†’ 52% at 3 months. No re-infarction.",
        "success_rate": "81%",
        "duration_months": 3,
        "category": "Cardiology",
        "tags": ["STEMI", "primary PCI", "antiplatelet", "statin", "cardiac rehab"],
    },
    "CASE005": {
        "case_id": "CASE005",
        "disease": "Major Depressive Disorder (MDD) â€“ Moderate Severity",
        "treatment_done": "Escitalopram 10mg OD (SSRI) + weekly CBT sessions for 12 weeks",
        "medicines": ["Escitalopram 10mg OD", "Clonazepam 0.5mg ON (short-term, tapered off week 4)"],
        "outcome": "PHQ-9 score reduced 19 â†’ 5 within 12 weeks. Patient resumed work and social activities.",
        "success_rate": "74%",
        "duration_months": 3,
        "category": "Psychiatry",
        "tags": ["depression", "SSRI", "CBT", "PHQ-9", "mental health"],
    },
}

LEARNING_RESOURCES: Dict = {
    "Endocrinology": {
        "articles": [
            {"title": "ADA Standards of Medical Care in Diabetes 2024", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=ADA+standards+diabetes+2024"},
            {"title": "Metformin mechanisms and therapeutic uses in Type 2 DM", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=metformin+mechanism+type2+diabetes"},
            {"title": "HbA1c as glycemic control target â€“ clinical review", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=HbA1c+glycemic+target+review"},
        ],
        "youtube": [
            {"title": "Type 2 Diabetes â€“ Pathophysiology & Management", "url": "https://www.youtube.com/results?search_query=type+2+diabetes+pathophysiology+management"},
            {"title": "Metformin Mechanism of Action â€“ Pharmacology", "url": "https://www.youtube.com/results?search_query=metformin+mechanism+of+action+pharmacology"},
            {"title": "Insulin Resistance Explained", "url": "https://www.youtube.com/results?search_query=insulin+resistance+explained+medical"},
        ],
    },
    "Pulmonology": {
        "articles": [
            {"title": "Community-Acquired Pneumonia: Diagnosis and Management 2024", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=community+acquired+pneumonia+management+guidelines+2024"},
            {"title": "Antibiotic Selection in CAP â€“ IDSA Guidelines", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=antibiotic+selection+community+acquired+pneumonia+IDSA"},
        ],
        "youtube": [
            {"title": "Pneumonia â€“ Pathophysiology, Signs & Symptoms", "url": "https://www.youtube.com/results?search_query=pneumonia+pathophysiology+signs+symptoms+medical"},
            {"title": "Chest X-Ray Interpretation in Pneumonia", "url": "https://www.youtube.com/results?search_query=chest+x+ray+interpretation+pneumonia"},
        ],
    },
    "Nephrology": {
        "articles": [
            {"title": "KDIGO Guidelines for CKD Management 2024", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=KDIGO+CKD+management+guidelines+2024"},
            {"title": "ACE Inhibitors in Hypertensive CKD â€“ Renoprotection Review", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=ACE+inhibitor+hypertension+CKD+renoprotection"},
        ],
        "youtube": [
            {"title": "Chronic Kidney Disease â€“ Stages & Pathophysiology", "url": "https://www.youtube.com/results?search_query=chronic+kidney+disease+stages+pathophysiology"},
            {"title": "ACE Inhibitors â€“ Mechanism & Renal Protection", "url": "https://www.youtube.com/results?search_query=ACE+inhibitors+mechanism+renal+protection+medical"},
        ],
    },
    "Cardiology": {
        "articles": [
            {"title": "STEMI Management â€“ ESC/ACC Guidelines 2024", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=STEMI+management+primary+PCI+guidelines+2024"},
            {"title": "Dual Antiplatelet Therapy in ACS â€“ Evidence Review", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=dual+antiplatelet+therapy+ACS+review"},
        ],
        "youtube": [
            {"title": "STEMI â€“ Diagnosis and Primary PCI Explained", "url": "https://www.youtube.com/results?search_query=STEMI+diagnosis+primary+PCI+explained+medical"},
            {"title": "Myocardial Infarction â€“ ECG Changes & Pathophysiology", "url": "https://www.youtube.com/results?search_query=myocardial+infarction+ECG+changes+pathophysiology"},
        ],
    },
    "Psychiatry": {
        "articles": [
            {"title": "Major Depressive Disorder â€“ NICE Clinical Guidelines", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=major+depressive+disorder+NICE+guidelines+treatment"},
            {"title": "SSRI Efficacy in MDD â€“ Systematic Review & Meta-Analysis", "url": "https://pubmed.ncbi.nlm.nih.gov/?term=SSRI+major+depressive+disorder+meta+analysis"},
        ],
        "youtube": [
            {"title": "Major Depression â€“ DSM-5 Criteria & Treatment Options", "url": "https://www.youtube.com/results?search_query=major+depressive+disorder+DSM5+treatment+options"},
            {"title": "CBT Techniques Explained â€“ Depression & Anxiety", "url": "https://www.youtube.com/results?search_query=cognitive+behavioral+therapy+CBT+techniques+depression"},
        ],
    },
}

MOCK_CONTEST_QUESTIONS: Dict = {
    "Endocrinology": [
        {
            "q": "Which first-line oral hypoglycemic agent is recommended for Type 2 Diabetes Mellitus?",
            "options": ["Glibenclamide", "Metformin", "Pioglitazone", "Sitagliptin"],
            "answer": 1,
            "explanation": "Metformin is the preferred first-line agent per ADA/WHO guidelines due to proven efficacy, safety, and cardiovascular benefit.",
        },
        {
            "q": "What HbA1c target is recommended for most non-pregnant adults with Type 2 DM?",
            "options": ["< 5.5%", "< 6.5%", "< 7.0%", "< 8.0%"],
            "answer": 2,
            "explanation": "ADA guidelines target HbA1c < 7.0% for most non-pregnant adults to prevent microvascular complications while minimizing hypoglycemia risk.",
        },
        {
            "q": "Which clinical sign best indicates insulin resistance in Type 2 DM?",
            "options": ["Polyuria + polydipsia only", "Fasting glucose > 200 mg/dL alone", "Acanthosis nigricans + obesity", "Weight loss with ketonuria"],
            "answer": 2,
            "explanation": "Acanthosis nigricans (velvety dark skin folds) combined with obesity are classic clinical markers of insulin resistance.",
        },
    ],
    "Pulmonology": [
        {
            "q": "Most common causative organism of Community-Acquired Pneumonia (CAP)?",
            "options": ["Klebsiella pneumoniae", "Streptococcus pneumoniae", "Pseudomonas aeruginosa", "Legionella pneumophila"],
            "answer": 1,
            "explanation": "Streptococcus pneumoniae (pneumococcus) is the most common bacterial cause of CAP across all age groups worldwide.",
        },
        {
            "q": "Which scoring tool guides hospitalization decision in Community-Acquired Pneumonia?",
            "options": ["SOFA score", "CURB-65 score", "APACHE II", "Child-Pugh score"],
            "answer": 1,
            "explanation": "CURB-65 (Confusion, Urea, Respiratory rate, BP, Age â‰¥65) guides CAP severity assessment and admission thresholds.",
        },
    ],
    "Nephrology": [
        {
            "q": "At what eGFR is CKD classified as Stage 3b (KDIGO)?",
            "options": ["60-89 mL/min", "45-59 mL/min", "30-44 mL/min", "15-29 mL/min"],
            "answer": 2,
            "explanation": "CKD Stage 3b = eGFR 30-44 mL/min/1.73mÂ² per KDIGO. Stage 3a = 45-59. Stage 4 = 15-29.",
        },
        {
            "q": "Which drug class provides BP control + renoprotection in hypertensive CKD?",
            "options": ["Beta-blockers", "Calcium channel blockers", "ACE inhibitors / ARBs", "Loop diuretics"],
            "answer": 2,
            "explanation": "ACE inhibitors and ARBs reduce intraglomerular pressure and proteinuria, slowing CKD progression beyond blood pressure lowering.",
        },
    ],
    "Cardiology": [
        {
            "q": "What is the target door-to-balloon time for primary PCI in STEMI?",
            "options": ["30 minutes", "60 minutes", "90 minutes", "120 minutes"],
            "answer": 2,
            "explanation": "ACC/AHA guidelines mandate door-to-balloon time â‰¤90 minutes for primary PCI in STEMI to minimize myocardial damage.",
        },
        {
            "q": "Which ECG finding indicates inferior STEMI (leads II, III, aVF)?",
            "options": ["ST depression + T-wave inversion", "ST elevation â‰¥1mm in â‰¥2 leads", "Left bundle branch block", "Prolonged QT interval"],
            "answer": 1,
            "explanation": "ST elevation â‰¥1mm in â‰¥2 contiguous inferior leads with Q-wave development indicates inferior MI (RCA territory).",
        },
    ],
    "Psychiatry": [
        {
            "q": "How many weeks of symptoms are required for MDD diagnosis per DSM-5?",
            "options": ["1 week", "2 weeks", "4 weeks", "6 months"],
            "answer": 1,
            "explanation": "DSM-5 requires â‰¥5 depressive symptoms for â‰¥2 continuous weeks, with depressed mood or anhedonia as a core feature.",
        },
        {
            "q": "Which PHQ-9 score range indicates moderate depression?",
            "options": ["1-4", "5-9", "10-14", "15-19"],
            "answer": 2,
            "explanation": "PHQ-9: 1-4 minimal, 5-9 mild, 10-14 moderate, 15-19 moderately severe, 20-27 severe depression.",
        },
    ],
}

GENERIC_QUESTIONS: List[Dict] = [
    {
        "q": "Which best describes evidence-based medicine (EBM)?",
        "options": ["Using the newest drugs available", "Integrating clinical expertise with best research evidence", "Following hospital protocols only", "Treating based on patient demand"],
        "answer": 1,
        "explanation": "EBM integrates individual clinical expertise, best available research, and patient preferences to guide clinical decisions.",
    },
    {
        "q": "What does NNT (Number Needed to Treat) represent?",
        "options": ["Number of drug doses in a course", "Patients treated to prevent one adverse outcome vs control", "Drug efficacy percentage", "Side effect severity index"],
        "answer": 1,
        "explanation": "NNT = number of patients who need treatment to prevent one additional bad outcome. Lower NNT = more effective treatment.",
    },
    {
        "q": "What does a Randomized Controlled Trial (RCT) primarily control for?",
        "options": ["Sample size", "Selection bias", "Confounding variables", "Publication bias"],
        "answer": 2,
        "explanation": "Random allocation to treatment/control groups controls for confounding variables, making RCT the gold standard for causal inference.",
    },
]


def _init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS student_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                case_id TEXT NOT NULL,
                category TEXT NOT NULL,
                scanned_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS student_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                case_id TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS student_contest_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                contest_type TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                taken_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _valid_email(email: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email))


def _auth_required():
    return not session.get("user_email")


def _create_user(email: str, password: str, role: str) -> Dict:
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            return {"ok": False, "error": "Email already registered"}

        cursor.execute(
            "INSERT INTO users (email, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            (email, generate_password_hash(password), role, datetime.now().isoformat()),
        )
        conn.commit()
        return {"ok": True}
    finally:
        conn.close()


def _login_user(email: str, password: str, role: str) -> Dict:
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT email, password_hash, role FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        if not row:
            return {"ok": False, "error": "Account not found"}

        db_email, db_hash, db_role = row
        if db_role != role:
            return {"ok": False, "error": "Selected category does not match account"}

        if not check_password_hash(db_hash, password):
            return {"ok": False, "error": "Invalid password"}

        session["user_email"] = db_email
        session["user_role"] = db_role
        return {"ok": True}
    finally:
        conn.close()


def _clean_text(value: str) -> str:
    text = "" if value is None else str(value)
    return re.sub(r"\s+", " ", text.strip())


def _has_gemini_key() -> bool:
    return bool((GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")).strip())


def _has_grok_key() -> bool:
    return bool((GROQ_API_KEY or os.getenv("GROQ_API_KEY", "")).strip())


def _has_claude_key() -> bool:
    return bool((CLAUDE_API_KEY or os.getenv("CLAUDE_API_KEY", "")).strip())


# â”€â”€ STUDENT HELPER FUNCTIONS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def _medicine_mechanism_hint(medicine: str) -> str:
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


def _mock_student_summary(case: Dict) -> str:
    drug = case["medicines"][0] if case["medicines"] else "the primary medication"
    mechanism = _medicine_mechanism_hint(drug)
    return (
        f"This case illustrates {case['disease']} managed with a structured approach involving "
        f"{case['treatment_done'].split('+')[0].strip()}. "
        f"The primary agent {drug} exerts its effect by {mechanism}. "
        f"The {case['success_rate']} success rate highlights the critical importance of early diagnosis, "
        f"treatment adherence, and regular monitoring of outcome biomarkers. "
        f"Key learning: Track {', '.join(case['tags'][:2])} parameters throughout treatment to "
        f"optimize therapeutic response and prevent complications."
    )


def _log_student_session(email: str, case_id: str, category: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO student_sessions (email, case_id, category, scanned_at) VALUES (?, ?, ?, ?)",
            (email, case_id, category, datetime.now().isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def _get_student_recent_categories(email: str, days: int = 1) -> List[str]:
    from datetime import timedelta
    cutoff = (datetime.now() - timedelta(days=days)).isoformat()
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT DISTINCT category FROM student_sessions WHERE email = ? AND scanned_at >= ?",
            (email, cutoff),
        )
        return [row[0] for row in cursor.fetchall()]
    finally:
        conn.close()


def _build_contest_questions(categories: List[str], count: int) -> List[Dict]:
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
    # Return only question text + options (no answer), server-side answer key used on submit
    result = []
    for i, q in enumerate(unique[:count]):
        result.append({"id": i, "q": q["q"], "options": q["options"]})
    return result


def _get_answer_key(categories: List[str], count: int) -> List[Dict]:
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


def _mock_response(role: str, prompt: str) -> Dict:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lower_prompt = prompt.lower()

    if role == "doctor":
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

    if role == "patient":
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


def _next_public_id() -> str:
    return f"FIT{len(PUBLIC_HEALTH_PROFILES) + 1:03d}"


def _find_doctor_name(doctor_id: str) -> str:
    for doctor in MOCK_DOCTORS:
        if doctor["id"] == doctor_id:
            return doctor["name"]
    return "Assigned Doctor"


def _find_doctor(doctor_id: str) -> Dict:
    for doctor in MOCK_DOCTORS:
        if doctor.get("id") == doctor_id:
            return doctor
    return {}


def _doctor_exists(doctor_id: str) -> bool:
    return any(d["id"] == doctor_id for d in MOCK_DOCTORS)


def _mock_doctor_consult_reply(doctor_name: str, diagnosis: str, message: str) -> str:
    return (
        f"Dr. {doctor_name.split('Dr. ')[-1] if doctor_name else 'Consultant'}: "
        f"Based on the current context ({diagnosis or 'general follow-up'}), I suggest we first "
        "review symptom trend, medication adherence, and warning signs. "
        "Please share latest vitals/tests if available so I can refine the plan. "
        f"Regarding your message: '{message[:140]}', we can proceed with a structured follow-up approach."
    )


def _doctor_consult_reply(doctor_name: str, specialty: str, diagnosis: str, message: str, provider: str = "grok") -> Dict:
    prompt = (
        "You are an experienced doctor responding in a tele-consultation chat. "
        "Keep response practical, empathetic, concise (5-7 lines), and clinically safe. "
        "Do not claim definitive diagnosis, suggest next checks and caution signs.\n\n"
        f"Doctor: {doctor_name} ({specialty})\n"
        f"Known diagnosis/context: {diagnosis}\n"
        f"Patient message: {message}\n"
    )

    use_mock = provider == "mock" or (not _has_grok_key() and not _has_gemini_key())
    if use_mock:
        return {"reply": _mock_doctor_consult_reply(doctor_name, diagnosis, message), "source": "mock"}

    try:
        if provider == "gemini" and _has_gemini_key():
            return {"reply": _gemini_generate(prompt), "source": "gemini"}
        if _has_grok_key():
            return {"reply": _grok_generate(prompt), "source": "grok"}
        if _has_gemini_key():
            return {"reply": _gemini_generate(prompt), "source": "gemini"}
    except Exception:
        pass

    return {"reply": _mock_doctor_consult_reply(doctor_name, diagnosis, message), "source": "mock"}


def _find_hospital(hospital_id: str = "", hospital_name: str = "") -> Dict:
    hospital_id = _clean_text(hospital_id).upper()
    hospital_name = _clean_text(hospital_name).lower()
    for hospital in [*MOCK_HOSPITALS, *CUSTOM_HOSPITALS]:
        if hospital_id and hospital["hospitalId"].upper() == hospital_id:
            return hospital
        if hospital_name and hospital["hospitalName"].lower() == hospital_name:
            return hospital
    return {}


def _hospital_personal_ids(hospital_id: str) -> List[str]:
    hid = _clean_text(hospital_id).upper()
    return sorted([
        pid for pid, rec in MOCK_HOSPITAL_PATIENT_REPORTS.items()
        if _clean_text(rec.get("hospitalId", "")).upper() == hid
    ])


def _treatment_categories_from_lines(lines: List[str]) -> List[str]:
    categories = []
    joined = " ".join([_clean_text(x).lower() for x in lines if x])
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


def _find_hospital_by_name(hospital_name: str) -> Dict:
    name = _clean_text(hospital_name).lower()
    for hospital in [*MOCK_HOSPITALS, *CUSTOM_HOSPITALS]:
        if _clean_text(hospital.get("hospitalName", "")).lower() == name:
            return hospital
    return {}


def _build_hospital_style_report_from_patient(patient_id: str, patient: Dict) -> Dict:
    hospital = _find_hospital_by_name(patient.get("hospital", ""))
    hospital_id = hospital.get("hospitalId") or "HOSP1001"
    hospital_name = hospital.get("hospitalName") or patient.get("hospital") or "Central Medical Hospital"

    medical_tests = patient.get("recent_labs", {}) or {}
    treatment_done = []
    treatment_done.extend(patient.get("current_medications", []) or [])
    treatment_done.extend(patient.get("procedures", []) or [])
    if patient.get("treatment_status"):
        treatment_done.append(f"Current status: {patient.get('treatment_status')}")

    treatment_categories = _treatment_categories_from_lines(treatment_done)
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
        "treatmentCategories": treatment_categories,
        "currentStatus": patient.get("treatment_status", "Under review"),
        "aiReportFormat": {
            "overview": (
                f"Hospital-style educational report for {patient.get('name', 'patient')} "
                f"with diagnosis: {patient.get('diagnosis', 'Not specified')}."
            ),
            "keyFindings": [
                f"Primary diagnosis: {patient.get('diagnosis', 'Not specified')}",
                f"Current status: {patient.get('treatment_status', 'Under review')}",
                f"Treatment categories: {', '.join(treatment_categories)}",
            ],
            "carePlan": treatment_done,
            "followUp": "Educational demo only. Final decisions should be made by licensed clinicians.",
        },
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def _diagnosis_to_case_id(diagnosis: str) -> str:
    diag = _clean_text(diagnosis).lower()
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


def _resolve_learning_case(qr_case_id: str, diagnosis: str) -> Dict:
    case_id = _clean_text(qr_case_id).upper()
    if case_id and case_id in MOCK_PATIENT_CASES:
        case = MOCK_PATIENT_CASES[case_id].copy()
        resources = LEARNING_RESOURCES.get(case.get("category", ""), {"articles": [], "youtube": []})
        return {"caseId": case_id, "case": case, "resources": resources, "source": "qr"}

    mapped_case_id = _diagnosis_to_case_id(diagnosis)
    if mapped_case_id and mapped_case_id in MOCK_PATIENT_CASES:
        case = MOCK_PATIENT_CASES[mapped_case_id].copy()
        resources = LEARNING_RESOURCES.get(case.get("category", ""), {"articles": [], "youtube": []})
        return {"caseId": mapped_case_id, "case": case, "resources": resources, "source": "diagnosis-map"}

    return {
        "caseId": "",
        "case": {},
        "resources": {"articles": [], "youtube": []},
        "source": "none",
    }


def _diagnosis_to_doctor_category(diagnosis: str) -> str:
    case_id = _diagnosis_to_case_id(diagnosis)
    case = MOCK_PATIENT_CASES.get(case_id, {})
    return case.get("category", "")


def _build_public_metrics_snapshot(payload: Dict) -> Dict:
    return {
        "restingHeartRate": _clean_text(str(payload.get("restingHeartRate", ""))),
        "bloodPressure": _clean_text(str(payload.get("bloodPressure", ""))),
        "sleepHours": _clean_text(str(payload.get("sleepHours", ""))),
        "stepsPerDay": _clean_text(str(payload.get("stepsPerDay", ""))),
        "exerciseMinutes": _clean_text(str(payload.get("exerciseMinutes", ""))),
        "waterIntake": _clean_text(str(payload.get("waterIntake", ""))),
        "weight": _clean_text(str(payload.get("weight", ""))),
        "fastingGlucose": _clean_text(str(payload.get("fastingGlucose", ""))),
    }


def _parse_int(value: str, default: int = 0) -> int:
    digits = re.findall(r"\d+", value or "")
    return int(digits[0]) if digits else default


def _build_public_risk(metrics: Dict) -> Dict:
    score = 0
    resting_hr = _parse_int(metrics.get("restingHeartRate", "0"))
    sleep_hours = _parse_int(metrics.get("sleepHours", "0"))
    steps = _parse_int(metrics.get("stepsPerDay", "0"))
    exercise = _parse_int(metrics.get("exerciseMinutes", "0"))
    glucose = _parse_int(metrics.get("fastingGlucose", "0"))

    systolic = 0
    bp_raw = metrics.get("bloodPressure", "")
    if "/" in bp_raw:
        systolic = _parse_int(bp_raw.split("/")[0])

    # Critical low/high values should escalate risk quickly.
    if resting_hr and resting_hr < 45:
        score += 3
    if resting_hr >= 95:
        score += 2
    elif resting_hr >= 85:
        score += 1

    if sleep_hours and sleep_hours < 4:
        score += 3
    elif sleep_hours and sleep_hours < 6:
        score += 2
    elif sleep_hours and sleep_hours < 7:
        score += 1

    if steps and steps < 1000:
        score += 2
    elif steps and steps < 5000:
        score += 2
    elif steps and steps < 8000:
        score += 1

    if exercise == 0:
        score += 2
    elif exercise and exercise < 20:
        score += 1

    if systolic and systolic < 85:
        score += 3
    if systolic >= 140:
        score += 2
    elif systolic >= 130:
        score += 1

    if glucose and glucose < 70:
        score += 2
    if glucose >= 126:
        score += 2
    elif glucose >= 100:
        score += 1

    if score >= 12:
        level = "EMERGENCY"
    elif score >= 9:
        level = "DANGER"
    elif score >= 7:
        level = "HIGH"
    elif score >= 4:
        level = "MODERATE"
    else:
        level = "LOW"

    return {"score": score, "level": level}


def _build_public_fake_reports(public_id: str, metrics: Dict, risk: Dict) -> Dict:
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


def _build_public_recommendations(metrics: Dict, risk: Dict) -> List[str]:
    recommendations = []
    sleep_hours = _parse_int(metrics.get("sleepHours", "0"))
    steps = _parse_int(metrics.get("stepsPerDay", "0"))
    water = _parse_int(metrics.get("waterIntake", "0"))
    glucose = _parse_int(metrics.get("fastingGlucose", "0"))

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


def _build_public_report(metrics: Dict, provider: str) -> Dict:
    risk = _build_public_risk(metrics)
    prompt = (
        "You are a wellness AI assistant for a patient-facing fitness dashboard. "
        "Summarize these health metrics in 4 short sentences, focusing on trends, lifestyle guidance, "
        "and when the user should follow up with a doctor. Avoid diagnosis.\n\n"
        f"Metrics: {json.dumps(metrics)}"
    )

    try:
        if provider == "gemini":
            summary = _gemini_generate(prompt)
            source = "Gemini AI"
        elif provider == "grok":
            summary = _grok_generate(prompt)
            source = "Groq AI"
        else:
            raise RuntimeError("mock requested")
    except Exception:
        summary = (
            f"Your current wellness snapshot is marked as {risk['level'].lower()} risk based on activity, sleep, "
            f"and basic home metrics. The pattern suggests focusing on routine consistency rather than emergency care. "
            "Use this as a fitness trend review only and seek medical review for persistent abnormal readings."
        )
        source = "Built-in"

    recommendations = _build_public_recommendations(metrics, risk)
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


def _seed_public_profile(email: str, metrics: Dict, provider: str) -> Dict:
    public_id = _next_public_id()
    report = _build_public_report(metrics, provider)
    report["fitId"] = public_id
    report["fitReportId"] = f"FIT-REP-{public_id}"
    record = {
        "publicId": public_id,
        "email": email,
        "metrics": metrics,
        "report": report,
        "fakeReports": _build_public_fake_reports(public_id, metrics, report),
        "createdAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "doctorAssigned": None,
        "accessStatus": "PRIVATE",
    }
    PUBLIC_HEALTH_PROFILES[public_id] = record
    PATIENT_REPORTS[public_id] = record
    return record


def _gemini_generate(prompt: str) -> str:
    api_key = (GEMINI_API_KEY or os.getenv("GEMINI_API_KEY", "")).strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")

    models = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
    ]
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 600},
    }

    last_error = None
    for model in models:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={api_key}"
        )
        try:
            response = requests.post(url, json=payload, timeout=45)
            response.raise_for_status()
            data = response.json()

            candidates = data.get("candidates", [])
            if not candidates:
                raise RuntimeError("Gemini returned no candidates")

            parts = candidates[0].get("content", {}).get("parts", [])
            text = "\n".join(part.get("text", "") for part in parts if "text" in part).strip()
            if not text:
                raise RuntimeError("Gemini returned empty content")
            return text
        except requests.HTTPError as exc:
            last_error = exc
            status = getattr(exc.response, "status_code", None)
            if status == 404:
                continue
            raise

    if last_error:
        raise last_error
    raise RuntimeError("Gemini request failed")


def _grok_generate(prompt: str) -> str:
    """Generate text using Groq API (llama-3.3-70b-versatile)."""
    api_key = (GROQ_API_KEY or os.getenv("GROQ_API_KEY", "")).strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set")

    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": "You are a careful medical education assistant. Provide clear, evidence-based educational content. Do not provide definitive clinical diagnosis."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 600,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    response = requests.post(url, headers=headers, json=payload, timeout=45)
    response.raise_for_status()
    data = response.json()

    choices = data.get("choices", [])
    if not choices:
        raise RuntimeError("Groq returned no choices")

    content = choices[0].get("message", {}).get("content", "").strip()
    if not content:
        raise RuntimeError("Groq returned empty content")
    return content


def _llm_json(role: str, user_input: str, provider: str, use_mock: bool) -> Dict:
    system_prompt = (
        "Return ONLY valid JSON. "
        "For doctor role include: summary, urgency, recommendations(array), disclaimer. "
        "For patient role include: summary, riskLevel, recommendations(array), disclaimer. "
        "For student role include: summary, learningPlan(array), quizQuestions(array)."
    )
    prompt = f"Role: {role}\nInput: {user_input}\n{system_prompt}"

    if use_mock:
        return _mock_response(role, user_input)

    if provider == "gemini":
        raw = _gemini_generate(prompt)
    elif provider == "grok":
        raw = _grok_generate(prompt)
    else:
        raise RuntimeError("Unsupported provider")

    # Parse LLM output as JSON; fallback to mock if parsing fails.
    try:
        parsed = json.loads(raw)
        parsed["mode"] = provider
        parsed["generatedAt"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return parsed
    except Exception:
        fallback = _mock_response(role, user_input)
        fallback["summary"] = f"Live LLM reply could not be parsed as JSON. Fallback used. Raw starts: {raw[:120]}"
        return fallback



CHAT_SYSTEM_PROMPT = 'You are MedBot, a helpful AI assistant for medical students. You help students learn medicine, pharmacology, clinical reasoning, anatomy, pathophysiology, and evidence-based practice. You explain complex medical concepts clearly, suggest relevant study resources, and answer questions about diseases, drugs, procedures, and clinical cases. Always remind students that your answers are for educational purposes only and should not replace clinical judgment or professional medical advice. Be concise but thorough. Use bullet points and structured explanations where helpful.'
