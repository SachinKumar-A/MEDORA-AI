"""Claude + Gemini auto-switching helpers for the MEDORA AI student learning endpoint."""
import os
import requests
from typing import Dict, List


def _has_claude_key() -> bool:
    return bool((os.getenv("CLAUDE_API_KEY", "") or os.getenv("ANTHROPIC_API_KEY", "")).strip())


def _has_gemini_key() -> bool:
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


def _has_grok_key() -> bool:
    return bool(os.getenv("GROQ_API_KEY", "").strip())


def _claude_generate(prompt: str) -> str:
    """Generate text using Claude (claude-sonnet-4) via OpenRouter (sk-or key)."""
    api_key = (os.getenv("CLAUDE_API_KEY", "") or os.getenv("ANTHROPIC_API_KEY", "")).strip()
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")
    base_model = (os.getenv("CLAUDE_MODEL", "") or "claude-sonnet-4").strip()
    if base_model.startswith("anthropic/"):
        base_model = base_model.split("/", 1)[1]
    candidate_models = [f"anthropic/{base_model}", "anthropic/claude-sonnet-4", "anthropic/claude-3.5-sonnet"]
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload_base = {
        "messages": [
            {"role": "system", "content": "You are a careful medical education assistant. Provide clear, evidence-based educational content. Do not provide definitive clinical diagnosis."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 900,
    }
    last_error = None
    for model in candidate_models:
        try:
            payload = dict(payload_base, model=model)
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            if response.status_code != 200:
                last_error = RuntimeError("Claude HTTP " + str(response.status_code) + ": " + response.text[:160])
                continue
            data = response.json()
            choices = data.get("choices") or []
            if not choices:
                last_error = RuntimeError("Claude returned no choices")
                continue
            content = choices[0].get("message", {}).get("content", "").strip()
            if not content:
                last_error = RuntimeError("Claude returned empty content")
                continue
            return content
        except requests.RequestException as exc:
            last_error = exc
            continue
    if last_error:
        raise last_error
    raise RuntimeError("Claude request failed")


def _gemini_generate(prompt: str) -> str:
    """Generate text using Gemini (gemini-2.5-flash + fallbacks)."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    models = [os.getenv("GEMINI_MODEL", "") or "gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.0-flash-lite"]
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.2, "maxOutputTokens": 900}}
    last_error = None
    for model in models:
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent?key=" + api_key
        try:
            response = requests.post(url, json=payload, timeout=45)
            if response.status_code == 404:
                continue
            response.raise_for_status()
            data = response.json()
            cands = data.get("candidates", [])
            if not cands:
                raise RuntimeError("Gemini returned no candidates")
            parts = cands[0].get("content", {}).get("parts", [])
            text = "\n".join(p.get("text", "") for p in parts if "text" in p).strip()
            if not text:
                raise RuntimeError("Gemini returned empty content")
            return text
        except requests.HTTPError as exc:
            last_error = exc
            raise
    if last_error:
        raise last_error
    raise RuntimeError("Gemini request failed")


def _grok_generate_local(prompt: str) -> str:
    """Generate text using Groq (llama-3.3-70b-versatile)."""
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set")
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.2, "max_tokens": 900}
    headers = {"Authorization": "Bearer " + api_key, "Content-Type": "application/json"}
    response = requests.post(url, headers=headers, json=payload, timeout=45)
    response.raise_for_status()
    data = response.json()
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("Groq returned no choices")
    content = choices[0].get("message", {}).get("content", "").strip()
    if not content:
        raise RuntimeError("Groq returned empty content")
    return content


def _pick_student_learning_provider(diagnosis: str, treatment_done: List[str], case_data: Dict) -> str:
    """Auto-switch between Claude and Gemini based on clinical case complexity.

    Claude (Sonnet 4) -> deep reasoning for complex/multi-system/serious cases.
    Gemini (2.5 Flash) -> fast, broad answers for straightforward/solo cases.
    """
    diag = (diagnosis or "").lower()
    tx = " ".join(treatment_done or []).lower()
    combo_terms = [" with ", " and ", "+", " dual", " combo"]
    red_flag = any(term in diag or term in tx for term in
                   ["stemi", "nstemi", "pci", "infarction", "fracture", "trauma",
                    "ckd", "neuropathy", "sepsis", "icu", "ventilat", "stroke"])
    multi_system = any(t in diag for t in combo_terms)
    dur = case_data.get("duration_months", 0) or 0
    high_complexity = red_flag or multi_system or dur >= 6
    if high_complexity and _has_claude_key():
        return "claude"
    if _has_gemini_key():
        return "gemini"
    if _has_claude_key():
        return "claude"
    if _has_grok_key():
        return "groq"
    return "mock"


def _student_learning_generate(provider: str, prompt: str) -> str:
    if provider == "claude":
        return _claude_generate(prompt)
    if provider == "gemini":
        return _gemini_generate(prompt)
    if provider == "groq":
        return _grok_generate_local(prompt)
    raise RuntimeError("Unknown provider: " + provider)