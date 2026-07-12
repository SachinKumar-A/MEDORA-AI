<div align="center">

# 🩺 MEDORA AI

### Smart Medical Intelligence Platform — Hybrid Cloud + On-Device Healthcare AI

*One platform · Two AI systems · Three role-based portals*

Built for the **Qualcomm Edge AI Developer Hackathon**

![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.x-black.svg)
![React](https://img.shields.io/badge/react-19-61dafb.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

</div>

---

## 📌 Overview

**MEDORA AI** is a unified medical-intelligence platform that connects **doctors, patients, and medical students** in a single ecosystem powered by a **hybrid AI engine**. It ranks emergencies by true clinical intensity, explains medical reports in plain language, turns real hospital cases into study material, and keeps working **even without an internet connection** by routing to on-device models.

The core idea: **care should never stop for a network outage.** MEDORA delivers frontier-model accuracy when online, and falls back to on-device edge models (Gemma 3n / Llama on Snapdragon) when offline — automatically, with no change in the user experience.

---

## 🧠 The Two AI Systems

Every AI request is auto-routed by **task type**, with **automatic failover** so a single provider outage never breaks the app.

### System 1 — Cloud AI (online, high accuracy)
| Model | Role |
|-------|------|
| **Claude Sonnet 4** | Deep clinical report analysis, triage severity scoring |
| **Gemini 2.5 Flash** | Study-material curation, contest generation, wellness reports |
| **Llama 3.3 70B (Groq)** | Fast conversational assistants (MedBot chat) |

### System 2 — On-Device Edge AI (offline, private)
| Model | Runtime | Role |
|-------|---------|------|
| **Gemma 3n E4B** | Ollama (Snapdragon X Elite) | Study-with-AI notes (NotebookLM-style) |
| **Llama 3.1 8B** | Qualcomm Genie / Hexagon NPU | Offline triage & clinical support |

> Patient data never leaves the building in edge mode — private by design, and fully functional in an air-gapped ward.

---

## ✨ Key Features

### 🩻 Doctor Portal (`/doctor`) — React SPA
- **Hospital-gated access** — 3 fixed hospitals (`HOSPID001` SRM Medical Hospital, `HOSPID002` Velammal Medical College, `HOSPID003` Dhanalaxmi Srinivasan Medical College); doctors register under one hospital and receive an auto-assigned **Doctor ID** (`DOCID001`, `DOCID002`…). Login = **Hospital ID + Doctor ID + password**.
- **AI Triage Priority Queue** — patients sorted by true emergency intensity (never by room/tier), hospital-scoped and live.
- **Report-driven emergency alerts** — admission alone stays quiet; only when a patient's **report is AI-assessed as critical** does every on-duty doctor of that hospital get a red alert + sound within seconds.
- **Hospital Records Lookup** — search by Hospital ID + Patient ID → AI report summary + emergency ranking (severity score, queue position, recommended schedule slot) → one-click Admit to Queue.
- **MedBot** — a clinical support assistant (drug dosing, differentials, guideline summaries, lab interpretation).

### 🎓 Student Portal
- **Case scanning** — scan a patient QR / enter an ID → AI teaching summary + deep clinical analysis.
- **Live study material** — real research papers from **PubMed + Europe PMC + Semantic Scholar** (merged & deduplicated), books from **Google Books / Open Library**, and videos from the **YouTube Data API v3**. No fabricated links.
- **Scan-gated contests** — quizzes are **locked until you scan cases**, then generated *only from the cases you studied* (daily = today's, max 5; weekly = the week's, max 35). Graded server-side; scores exportable to **Excel**.
- **MedBot chat** + **Study with AI** — NotebookLM-style Q&A grounded in your own saved notes, answered by the on-device model first.

### 🏥 Patient Portal
- **AI wellness reports** from health metrics (risk level + recommendations).
- **Understand My Hospital Report** — look up your record → plain-language 8-field AI breakdown (treatment history, success rate, side effects, drug resistance, comorbidities…) + related study material.
- **Request Doctor Access** and **Tele-consult AI chat**.

---

## 🏗️ Architecture

```
                         ┌─────────────────────────────────────────┐
   Browser  ── HTTP ──►  │            Flask App (run.py)            │
                         │        application factory + blueprints  │
                         └──────────────────┬──────────────────────┘
                                            │
        ┌───────────────────────────────────┼───────────────────────────────────┐
        │                                    │                                    │
   Jinja templates                    app/ai_router.py                    frontend/doctor/ (React SPA)
   (landing, login,                 task-based LLM routing               served at /doctor
    student, patient)               + automatic failover
        │                                    │
        │                          ┌─────────┴──────────┐
        │                          │                    │
        │                 app/ai_engine.py     app/report_intelligence.py
        │                 (role wrappers)      (analysis + study material:
        │                                       PubMed, Europe PMC,
        │                                       Semantic Scholar, Google
        │                                       Books, Open Library, YouTube)
        │                                    │
        └──────────── app/models.py (SQLAlchemy / SQLite) ──────────────┘
                                            │
                    ┌───────────────────────┴───────────────────────┐
              Cloud providers                              On-device providers
        Claude · Gemini · Groq · NVIDIA               Ollama (Gemma) · Genie/NPU (Llama)
```

### Repository layout
```
MEDORA AI/
├── run.py                     # Entry point → app.create_app()
├── start.bat                  # One-click launcher (Windows)
├── requirements.txt
├── .env.example               # Copy to .env and add your keys
│
├── app/                       # Flask application package
│   ├── __init__.py            #   create_app() factory
│   ├── config.py              #   env-driven config
│   ├── models.py              #   SQLAlchemy models
│   ├── ai_router.py           #   ⭐ multi-provider LLM router (task routing + failover)
│   ├── ai_engine.py           #   role-specific AI wrappers (doctor/patient/student)
│   ├── report_intelligence.py #   ⭐ deep analysis + real study-material fetchers
│   ├── helpers.py, seed_data.py
│   └── blueprints/            #   auth, patient, doctor, doctor_portal, student, api
│
├── templates/                 # Jinja pages (landing, login, student, patient)
├── static/css/                # Light "glass" design system
│
├── frontend/doctor/           # Doctor portal — React 19 + Vite + TS + Tailwind
│   ├── src/                    #   source (Login, QueueContext, MedBot, …)
│   └── dist/                   #   pre-built bundle (served by Flask; no Node needed to run)
│
└── test_ai_router.py, verify_*.py, test_api.py   # Verification scripts (see below)
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** — *only* if you plan to modify the doctor React UI (the pre-built bundle ships in the repo, so running needs no Node)

### 1. Clone & install
```bash
git clone https://github.com/SachinKumar-A/MEDORA-AI.git
cd MEDORA-AI
pip install -r requirements.txt
```

### 2. Configure API keys
```bash
cp .env.example .env
```
Edit `.env` and fill in the keys you have. The app **still runs with no keys** (AI features degrade gracefully to labeled offline/mock output).

| Variable | Purpose | Required? |
|----------|---------|-----------|
| `ANTHROPIC_API_KEY` | Claude — report analysis & triage | Recommended |
| `GEMINI_API_KEY` | Gemini — study material & contests | Recommended |
| `GROQ_API_KEY` | Groq Llama — chat assistants | Recommended |
| `YOUTUBE_API_KEY` | YouTube Data API v3 — study videos | Optional |
| `GOOGLE_BOOKS_API_KEY` | Higher Google Books quota | Optional |
| `LOCAL_LLM_BASE_URL` | On-device Ollama endpoint (e.g. `http://<host>:11434/v1`) | Optional |
| `NVIDIA_NIM_API_KEY` | NVIDIA NIM provider | Optional |
| `FLASK_SECRET_KEY` | Flask session secret | Recommended |

### 3. Run
```bash
python run.py
```
…or on Windows just **double-click `start.bat`** (checks deps, launches, opens the browser).

Then open **http://127.0.0.1:5001**. The SQLite database auto-creates on first launch.

### Demo logins
| Portal | Where | Credentials |
|--------|-------|-------------|
| Student | `/` → Student | `student.demo@medora.ai` / `MedoraDemo123!` |
| Patient | `/` → Patient | `patient.demo@medora.ai` / `MedoraDemo123!` |
| Doctor  | `/doctor` | Hospital `HOSPID001` + Doctor `DOCID001` + `DocPass123!` |

*(Or register a fresh account from any portal.)*

### (Optional) Enable on-device AI
1. On your Snapdragon device, install **Ollama** and `ollama pull gemma3n:e4b`.
2. Expose it (`OLLAMA_HOST=0.0.0.0`) and set `LOCAL_LLM_BASE_URL=http://<device-ip>:11434/v1` in `.env`.
3. MEDORA auto-detects it and routes **Study-with-AI** to the edge model — cloud remains the fallback.

### Rebuilding the doctor UI (only if you edit its React source)
```bash
cd frontend/doctor && npx vite build
```

---

## 🔄 End-to-End Working Flow

```
Landing (/)  →  Login selection (/login)  →  Role login  →  Portal
```

**Doctor:** register under a hospital → get DOCID → login (HOSPID + DOCID) → live triage queue →
open a patient → **paste report** → AI assesses intensity → *critical* fires alerts to all hospital
doctors + re-ranks queue → Search tab → Hospital Records Lookup → AI ranking → Admit to Queue.

**Student:** scan a case (e.g. `PAT001`) → AI summary + deep analysis + real papers/books/videos →
Contests unlock (questions only from scanned cases) → take quiz → export scores to Excel →
save notes → Study with AI (edge-first Q&A on your notes).

**Patient:** generate AI wellness report → Understand My Hospital Report (`PAT001` + `HOSP1001`) →
plain-language analysis → request doctor access → tele-consult AI chat.

### AI task-routing table
| Task | Primary | Failover chain |
|------|---------|----------------|
| `report_analysis` | Claude | → Gemini |
| `study_material`  | Gemini | → Claude |
| `triage`          | Claude | → Snapdragon → NVIDIA → Gemini → Groq |
| `doctor_reply` / MedBot | Claude/Groq | → Gemini → NVIDIA |
| `student_chat`    | Groq   | → Gemini → Claude |
| `contest`         | Gemini | → Groq → Claude |
| `notes_qa` (Study with AI) | **Local (edge)** | → Snapdragon → Groq → Gemini → Claude |

---

## 🧪 Testing & Verification

MEDORA ships with runnable verification scripts. Start the server (`python run.py`) before running the API-level ones.

### AI provider + routing smoke test
```bash
python test_ai_router.py
```
Prints which providers are configured (booleans/models only — **never key values**) and makes one live call routed to **Claude** (`report_analysis`) and one to **Gemini** (`study_material`), reporting `[provider] elapsed_ms`. This is the direct proof both keys work.

### Focused verification scripts
| Script | Verifies |
|--------|----------|
| `python verify_keys.py` | Every configured API key responds |
| `python verify_ai.py` | Core AI generation paths |
| `python verify_triage.py` | Triage severity scoring (0–100) |
| `python verify_snapdragon.py` | On-device / edge provider reachability |
| `python verify_security.py` | CSRF + session guards on protected routes |
| `python verify_ui.py` | Pages render and routes resolve |
| `python test_api.py`, `python quick_test.py` | API endpoint smoke tests |

### Manual end-to-end checklist
1. **Entry** — `/` renders the landing page; `/login` shows 3 role cards; `/login/doctor` redirects to `/doctor`.
2. **Doctor** — register → DOCID assigned → login → seeded triage queue loads → admit a patient (quiet) → paste a critical report → **red alert fires + queue re-ranks** → Records Lookup returns AI ranking.
3. **Student** — scan `PAT001` → AI summary + real papers/books/videos → contest unlocks after scan → submit → Excel downloads → Study-with-AI answers from your note.
4. **Patient** — generate wellness report → Understand My Hospital Report (`PAT001`+`HOSP1001`) → plain-language analysis renders.

> The full flow has been validated at **17/17 end-to-end checks passing** across all three portals.

---

## 🛠️ Tech Stack

**Backend:** Python 3.10 · Flask (application factory + blueprints) · SQLAlchemy (SQLite) · Flask-WTF (CSRF) · Flask-Limiter
**Frontend:** Jinja2 + Tailwind (landing/student/patient) · React 19 + Vite + TypeScript + Tailwind + Framer Motion (doctor portal)
**AI:** Anthropic Claude · Google Gemini · Groq (Llama) · NVIDIA NIM · Ollama & Qualcomm Genie/NPU (on-device)
**Live data APIs:** PubMed E-utilities · Europe PMC · Semantic Scholar · Google Books · Open Library · YouTube Data API v3
**Docs:** `openpyxl` (Excel export) · `PyPDF2` (report extraction)

---

## 🔒 Security & Privacy
- **CSRF protection** on all state-changing requests (Flask-WTF); session-based auth with role guards on every protected route.
- **Rate limiting** via Flask-Limiter.
- **No secrets in the repo** — API keys live only in a git-ignored `.env`; the database (with user accounts / password hashes) is git-ignored and regenerated at runtime.
- **On-device mode** keeps patient data local — nothing leaves the network.
- All AI output is **decision support only** — the final clinical judgment always rests with a licensed clinician. Every AI response is labeled with its source; when all providers fail, output is explicitly marked as fallback (never silently fabricated).

---

## 👥 Team
- **Sachin Kumar A** — Development & AI Integration
- **R Srinivas** — R&D and Documentation
- **R Ranjitha** — R&D

---

## 📄 License & Disclaimer

This project is a hackathon prototype for educational and demonstration purposes. It is **not a certified medical device** and must not be used for actual clinical decision-making without appropriate validation and regulatory approval.

<div align="center">

**MEDORA AI** · Built for the Qualcomm Edge AI Developer Hackathon · © 2026

</div>
