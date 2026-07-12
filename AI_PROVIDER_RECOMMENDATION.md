# MEDORA AI — LLM Provider Recommendation & Integration Plan

> Decision document: which API key(s) to use for Patient / Doctor / Student AI features.
> Scope: report understanding, AI triage & priority, student case generation, study material + notes, AI chat, contest generation.

---

## 1. TL;DR Recommendation

| Use case | Primary | Fallback | Why |
|---|---|---|---|
| **Report understanding & structured extraction** (labs, diagnosis, meds) | **Claude Sonnet** | Gemini | Best at long, structured, high-precision extraction from messy clinical text/PDFs |
| **AI triage / severity / priority scoring** (e.g. rib fracture poking lung → prioritized over clavicle fracture) | **Claude Sonnet** | Gemini | Best reasoning + instruction-following for safety-critical triage logic |
| **Student case summary + mechanism + recovery notes** | **Groq (Llama 3.3 70B)** | Gemini | Extremely fast, free tier, good enough for structured educational summaries |
| **Student medical AI chat (doubts)** | **Groq** | Gemini | Low latency (~ms) makes chat feel instant; cheap/free |
| **Contest Q generation from scanned reports** | **Gemini** | Groq | Good multi-lingual / templated MCQ generation, generous free quota |
| **Doctor consult reply (empathetic, safe)** | **Claude Sonnet** | Groq | Best bedside-tone + cautious refusal behaviour for clinical chat |
| **High-volume / low-latency batch** | **Groq** | NVIDIA NIM | Fastest tokens/sec; NVIDIA NIM if self-hosting for data residency |

**Bottom line for MEDORA right now:**
- Start with **Claude Sonnet** as the *reasoning brain* (triage, report analysis, consult replies, emergency alerts).
- Use **Groq** as the *fast/free workhorse* (student summaries, chat, contests).
- Keep **Gemini** as a *multi-modal fallback* (X-ray image understanding, PDFs) since MEDORA already has a DenseNet121 X-ray model and Gemini can read images natively.
- Treat **NVIDIA NIM** as the *self-hosted / on-prem* path for hospitals that demand patient data never leaves their network (HIPAA/DPDP compliance).
- Treat **Snapdragon / on-device** as the *edge* path for offline triage on field devices / ambulances (rules + tiny fine-tuned model).

A single key will **not** satisfy every condition. MEDORA should use a **router** that picks the right provider per task and fails over automatically (see `ai_router.py`).

---

## 2. Provider-by-provider comparison

| Criterion | Claude Sonnet (Anthropic) | NVIDIA NIM | Gemini (Google) | Groq (Llama 3.3 70B) |
|---|---|---|---|---|
| Reasoning quality (clinical triage, differentials) | Excellent | Depends on hosted model (Llama 3.1 405B / Mistral Large) | Very good | Good (70B Llama) |
| Instruction following (strict JSON schema, "return ONLY JSON") | Excellent | Good | Very good | Fair–Good (can drift) |
| Long context (full discharge summaries, multi-page reports) | 200K–1M tokens | Model-dependent | 1M+ tokens (Gemini 1.5/2.5 Pro/Flash) | 128K (Llama 3.3) |
| Multi-modal (X-ray/ECG/PDF image input) | Yes (Sonnet reads images) | Some models | Yes (native, strong) | No (text only) |
| Latency | Medium (~1–3s first token) | Low–Medium (GPU server) | Medium | Very low (~ms, fastest hosted) |
| Throughput / cost | Higher cost | Pay-per-token on NIM cloud; free if self-hosted | Generous free tier, cheap paid | Free tier very generous; paid very cheap |
| Data residency / privacy control | Cloud (Anthropic retention short-lived; BAAs available) | Best — can run **on your own GPU** / private NIM endpoint | Cloud (Google, DPA available) | Cloud (Groq, DPA on request) |
| Indian regulatory fit (DPDP Act 2023) | Cloud — needs DPA | **On-prem option** best for sensitive hospital data | Cloud — needs DPA | Cloud — needs DPA |
| Free tier for prototyping | $5 free credit; then paid | Free endpoints for some models; then paid | Yes (15 RPM free) | Yes (generous free) |
| Best single feature | Top-tier reasoning + safety | Self-hosted private inference | Multi-modal + huge context | Speed + cost |

### Notes on each
- **Claude Sonnet 4 / 3.7 / "Sonnet 5" family**: Anthropic’s strongest balance of reasoning + speed + long context. It is the only option that reliably returns *strict structured JSON* needed for the triage engine (`urgency`, `priorityScore`, `recommendedDepartment`, `alertDoctors[]`). Use it as the brain behind emergency alerts and doctor-side analysis.
- **NVIDIA NIM**: NIM is *not a single model* — it is a hosted/self-hosted inference server exposing many open models (Llama 3.1, Mistral Large, Qwen, Phi, etc.) via an OpenAI-compatible API. Its superpower is **private self-hosted inference** — perfect for hospitals that insist patient reports never leave their campus. You can deploy NIM on an NVIDIA GPU server and point MEDORA’s router to `http://hospital-gpu:8000/v1`.
- **Gemini (2.5 Pro / Flash)**: Best native multi-modal + 1M-token context. Ideal for re-using the existing **DenseNet121 X-ray pipeline** and for *confirming* chest X-ray findings from an uploaded image, and for parsing large PDFs. Flash is cheap and fast enough for student contests.
- **Groq (Llama 3.3 70B)**: The fastest hosted text API. Great for high-volume, low-cost text tasks: student chat, contest MCQ generation, study summaries. Not multi-modal, weaker at strict JSON than Claude.

---

## 3. How this maps to MEDORA’s features (the user’s questions)

### 3.1 Patient section
- Patient registers → uploads hospital report.
- AI **extracts** structured fields (diagnosis, labs, meds, procedures) → **Claude Sonnet** (best precision; fallback Gemini for image/PDF-only reports).
- AI **scores severity / urgency** and maps to a department → **Claude Sonnet** (safety-critical reasoning).
- AI **schedules daily doctor visits** by intensity; in emergencies it **alerts the right department + doctors** → Claude for decision; Snap for offline alert dispatch.
- Patient can ask the AI to explain their report in plain language → **Claude** (best bedside tone + caution).

### 3.2 Doctor section
- Doctor login with hospital credentials.
- Sees a **priority-sorted queue** (rib-fracture-poking-lung patient above clavicle-fracture patient) driven by Claude’s severity score, not by "who came first / who looks louder in pain".
- Doctor-side AI suggestions / consult replies → **Claude Sonnet**, fallback **Groq**.

### 3.3 Student section
- AI fetches patient report (from hospital server / QR / ID) → feeds to AI → generates:
  - **Case summary**: why this treatment, what meds, why those meds, mechanism, how they work, recovery rate, body-response → **Groq** (fast, cheap, sufficient), fallback **Gemini**.
  - **Study materials + research papers** links → static curated set + Gemini/Groq query expansion.
  - **Saveable notes** → stored in SQLite (already implemented: `student_notes`).
  - **AI chat** for medical doubts → **Groq** (instant latency), fallback **Gemini**, fallback mock.
- **Contest**: daily/weekly, based on reports the student scanned (QR / ID) → **Gemini** for MCQ generation (multilingual + templated), fallback **Groq**.

### 3.4 Fitness section
- Deferred as per the brief; when built, **Gemini** (multi-modal for body scans) + **Groq** for trend summaries.

### 3.5 Snapdragon / on-device AI (screenshot could not be viewed)
- Snapdragon NPU (Hexagon + Qualcomm AI Engine) supports on-device inference via **ONNX Runtime Mobile / QNN / TFLite**.
- Practical use in MEDORA: an **offline triage micro-model** (distilled/quantized ~1–3B model, e.g., Llama-3.2-1B Q4 or a small custom clinical classifier) running on a phone/Snapdragon edge device so an ambulance or a rural camp with no internet can still:
  - Capture a report photo, OCR it ( Snapdragon’s OCR / existing Tesseract).
  - Run a rules + tiny-LLM triage to flag EMERGENCY / department.
  - Queue the alert to sync the moment connectivity returns.
- It is **not** a replacement for Claude in the cloud; it is a **resilience layer** for offline/edge triage. Recommended model form: a small fine-tuned classifier for `condition → (urgency, department)` paired with an on-device Llama-3.2-1B-Instruct (Q4_K_M) for natural-language explanation.
- Integration: add a `local` provider in the router that calls an on-device endpoint (e.g., `http://localhost:11434/v1` via QNN/llama.cpp or an ONNX session) so the rest of MEDORA code does not change.

---

## 4. Concrete next-step implementation (already scaffolded in this repo)

- `ai_router.py` — provider-agnostic router with:
  - `generate(user_prompt, system_prompt, json_schema, prefer)` returning text or parsed JSON.
  - `chat(messages, prefer)` for multi-turn.
  - Providers: `claude`, `nvidia`, `gemini`, `groq`, `local`, with automatic failover chain.
  - JSON enforcement + retries, timeouts, provider health, and safe fallback.
- `.env.example` — all five provider keys + model overrides + per-task default provider.
- `requirements.txt` — adds `anthropic`, `openai` (for NIM/Groq-compatible chat), `google-generativeai`.
- `test_ai_router.py` — smoke test that reports which providers are configured and reachable.

To wire into the existing Flask app, replace internal calls like `_llm_json`, `_grok_chat`, `_gemini_chat`, `_doctor_consult_reply` with `ai_router.generate(...)` / `ai_router.chat(...)` in a follow-up refactor (kept separate to avoid breaking the running prototype).

---

## 5. Why not just one provider?

The brief is a mix of **safety-critical reasoning** (triage: rib-vs-clavicle) and **high-volume low-stakes content** (student chat/contests). Using the strongest-and-priciest model for chat wastes budget; using the cheapest for triage risks patient safety. A **task-aware router** is the correct engineering answer, and that is what `ai_router.py` delivers.