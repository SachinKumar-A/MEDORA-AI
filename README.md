<div align="center">

# 🩺 MEDORA AI

### An AI Learning & Support Platform for Medical Students and Doctors

*Learn from real cases. Support real decisions. Works online and offline.*

Built for the **Qualcomm Edge AI Developer Hackathon**

![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.x-black.svg)
![React](https://img.shields.io/badge/react-19-61dafb.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

</div>

---

## 📌 What is MEDORA AI?

**MEDORA AI helps medical students learn from real hospital cases, and helps doctors make faster, safer decisions.**

It has three logins — **Student**, **Doctor**, and **Patient** — each with its own AI tools. The platform uses AI both from the **cloud** (when online) and **on the device itself** (when offline), so it keeps working even with no internet.

Two simple ideas drive the whole project:

1. **Turn real cases into learning.** A medical student can scan a patient case and instantly get an AI teaching summary, real research papers, books, and videos — plus quizzes built from the exact cases they studied.
2. **Give doctors an AI second opinion.** A doctor gets patients auto-ranked by how urgent they really are, an AI reading of each report, and a clinical chat assistant for quick questions.

---

## 🎓 1. Student Portal — Learn From Real Cases *(the heart of MEDORA)*

The student side turns everyday hospital cases into a personal AI tutor.

**How a student uses it:**

1. **Scan a case** — scan a patient's QR code or type an ID (e.g. `PAT001`).
2. **Get an instant AI lesson** — the AI explains the case: what the disease is, why this treatment was chosen, how the medicine works, and the key clinical takeaways.
3. **Get real study material** — automatically pulled from trusted sources:
   - 📄 **Research papers** — from PubMed, Europe PMC, and Semantic Scholar
   - 📚 **Books & e-books** — from Google Books and Open Library
   - ▶️ **Videos** — from YouTube
   - *(All links are real — nothing is made up.)*
4. **Test yourself** — quizzes are **locked until you scan cases**, then the questions come **only from the cases you actually studied** (up to 5 cases/day, 35/week). Scores can be **downloaded as an Excel file**.
5. **Save notes & Study with AI** — save any case as a note, then chat with an AI that answers **using your own notes** (like a private NotebookLM). This runs on the **on-device model first**, so it works offline.
6. **MedBot** — a friendly AI chat for any medical study question.

> Everything a student learns is grounded in a real case — so learning stays practical, not just theoretical.

---

## 🩻 2. Doctor Portal — AI Support Assistant

The doctor side is a clinical workspace that acts as an AI "second pair of eyes."

**How a doctor uses it:**

1. **Log in by hospital** — MEDORA supports 3 hospitals (`HOSPID001` SRM Medical Hospital, `HOSPID002` Velammal Medical College, `HOSPID003` Dhanalaxmi Srinivasan Medical College). Each doctor registers under one hospital and gets an auto-assigned **Doctor ID** (`DOCID001`, `DOCID002`…). Login = **Hospital ID + Doctor ID + password**.
2. **See a smart priority queue** — patients are automatically sorted by **how urgent they really are** (AI severity score), not by who arrived first or which room they're in.
3. **Get report-driven emergency alerts** — simply admitting a patient does *not* raise an alarm. Only when a patient's **report is read by the AI and found to be critical** does every on-duty doctor get an instant red alert — so the truly urgent cases rise to the top.
4. **Look up any report** — search by Hospital ID + Patient ID and the AI summarizes the report and tells you where that patient should rank in the queue and when they should be seen.
5. **Ask MedBot** — a clinical support assistant for quick questions on drug doses, differentials, guidelines, and lab values.

> The AI helps rank and explain — but the final decision always stays with the doctor.

---

## 🏥 3. Patient Portal — Understand Your Own Health

- **AI wellness report** from your health metrics (a simple risk level + advice).
- **Understand My Hospital Report** — look up your record and get a **plain-language explanation** of your diagnosis, treatment, side effects, and more.
- **Request doctor access** and **chat with a tele-consult AI**.

---

## 🧠 How the AI Works (Two Systems)

Every request is sent to the **best AI for that job**, and if one AI is busy or down, it **automatically switches to another** — so the app never breaks.

**☁️ Cloud AI (online — highest accuracy)**
- **Claude Sonnet 4** → reads and analyzes medical reports, scores urgency
- **Gemini 2.5 Flash** → builds study material and quizzes
- **Llama 3.3 70B (Groq)** → powers the fast chat assistants

**📱 On-Device AI (offline — private, no internet needed)**
- **Gemma 3n** (via Ollama) and **Llama 3.1 8B** (via Qualcomm Genie on the Snapdragon NPU) → power "Study with AI" notes and offline support.

This is the key strength: **when the internet is down, MEDORA keeps working on-device, and patient data never leaves the building.**

---

## 🚀 Getting Started

### You need
- **Python 3.10+**
- Node.js is **not** needed to run it (the doctor app is pre-built and included).

### Steps
```bash
# 1. Clone
git clone https://github.com/SachinKumar-A/MEDORA-AI.git
cd MEDORA-AI

# 2. Install
pip install -r requirements.txt

# 3. Add your API keys
cp .env.example .env      # then open .env and paste your keys

# 4. Run
python run.py
```
…or on Windows, just **double-click `start.bat`** — it installs, launches, and opens the browser for you.

Then open **http://127.0.0.1:5001**. The database is created automatically on first run.

> The app runs even with **no API keys** — AI features simply fall back to a clearly-labeled offline mode.

### API keys (in `.env`)
| Key | Used for | Needed? |
|-----|----------|---------|
| `ANTHROPIC_API_KEY` | Claude (report analysis, triage) | Recommended |
| `GEMINI_API_KEY` | Gemini (study material, quizzes) | Recommended |
| `GROQ_API_KEY` | Groq Llama (chat) | Recommended |
| `YOUTUBE_API_KEY` | Study videos | Optional |
| `LOCAL_LLM_BASE_URL` | On-device Ollama (e.g. `http://<device-ip>:11434/v1`) | Optional |

### Demo logins
| Portal | Where | Login |
|--------|-------|-------|
| 🎓 Student | `/` → Student | `student.demo@medora.ai` / `MedoraDemo123!` |
| 🩻 Doctor | `/doctor` | Hospital `HOSPID001` + Doctor `DOCID001` + `DocPass123!` |
| 🏥 Patient | `/` → Patient | `patient.demo@medora.ai` / `MedoraDemo123!` |

*(Or register a new account from any portal.)*

### Turn on offline AI (optional)
1. Install **Ollama** on your Snapdragon device and run `ollama pull gemma3n:e4b`.
2. Set `LOCAL_LLM_BASE_URL=http://<device-ip>:11434/v1` in `.env`.
3. "Study with AI" now runs on-device — cloud stays as the backup.

---

## 🧪 Testing & Verification

Run these to confirm everything works. Start the server first (`python run.py`) for the API tests.

### Quick AI check
```bash
python test_ai_router.py
```
Shows which AI providers are connected (it **never prints your keys**) and makes one live call to **Claude** and one to **Gemini** to prove both work.

### Other checks
| Command | Checks |
|---------|--------|
| `python verify_keys.py` | Every API key responds |
| `python verify_ai.py` | Core AI features |
| `python verify_triage.py` | Urgency scoring (0–100) |
| `python verify_snapdragon.py` | On-device AI is reachable |
| `python verify_security.py` | Login + CSRF protection |
| `python verify_ui.py` | All pages load |

### Try it yourself (manual)
1. **Student:** log in → scan `PAT001` → see the AI lesson + real papers/books/videos → the quiz unlocks → take it → download your Excel scores → save a note → "Study with AI".
2. **Doctor:** register → get your Doctor ID → log in → see the priority queue → open a patient → paste a serious report → **watch the emergency alert fire and the queue re-order**.
3. **Patient:** generate a wellness report → look up a hospital report (`PAT001` + `HOSP1001`) → read the plain-language explanation.

> The full flow has been tested at **17/17 checks passing** across all three portals.

---

## 🛠️ Built With

- **Backend:** Python · Flask · SQLAlchemy (SQLite) · Flask-WTF (security)
- **Frontend:** HTML/Tailwind (student, patient, landing) · React + TypeScript (doctor portal)
- **AI:** Claude · Gemini · Groq (Llama) · NVIDIA · **Ollama & Qualcomm Genie/NPU (on-device)**
- **Live data:** PubMed · Europe PMC · Semantic Scholar · Google Books · Open Library · YouTube

---

## 🔒 Safety & Privacy
- Your API keys and the database (with user logins) are **kept out of this repo** and stay on your machine.
- Login sessions are protected (CSRF + rate limiting).
- In offline mode, **patient data never leaves the device**.
- All AI output is **for support and learning only** — the final medical decision always belongs to a qualified clinician. Every answer shows which AI produced it; if all AIs are unavailable, the app clearly says so instead of guessing.

---

## 👥 Team
- **Sachin Kumar A** — Development & AI Integration
- **R Srinivas** — R&D and Documentation
- **R Ranjitha** — R&D

---

## 📄 Disclaimer

MEDORA AI is a hackathon prototype for **education and demonstration**. It is **not a certified medical device** and must not be used for real clinical decisions without proper validation and approval.

<div align="center">

**MEDORA AI** · Built for the Qualcomm Edge AI Developer Hackathon · © 2026

</div>
