"""
MEDORA AI — Unified LLM Provider Router
=======================================
Provider-agnostic text / chat generation with automatic failover.

Supported providers (set the relevant keys in .env):
  - claude   : Anthropic Claude (Sonnet family)        ANTHROPIC_API_KEY
  - nvidia   : NVIDIA NIM (cloud OR self-hosted)       NVIDIA_NIM_API_KEY + NVIDIA_NIM_BASE_URL
  - gemini   : Google Gemini (2.5 Pro/Flash)           GEMINI_API_KEY
  - groq     : Groq (Llama 3.3 70B)                    GROQ_API_KEY
  - snapdragon: Qualcomm Snapdragon AI Hub (Local/Edge) SNAPDRAGON_BASE_URL (e.g., http://localhost:8080/v1)
  - local    : On-device / Local (OpenAI-compat)       LOCAL_LLM_BASE_URL

Design goals:
  1. One stable surface area for the rest of MEDORA (generate / chat).
  2. Per-task default provider + ordered failover chain (configurable via env).
  3. Strict-JSON generation with schema hint + repair retries.
  4. Graceful degradation: never crash a request because one provider is down.
  5. Privacy-friendly: prefer `nvidia` / `local` for tasks flagged sensitive.

This module is intentionally dependency-light. Provider SDKs are imported lazily so
the router imports cleanly even if only a subset of providers is configured.
"""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import requests

# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------

DEFAULT_TIMEOUT = 45  # seconds

# Resilient HTTPS session: trust system CAs (handles corporate proxies /
# AV intercepting TLS on Windows). If certifi is present, pin to it so we
# have a known-good CA bundle as a fallback when the system store is blocked.
try:
    import certifi  # type: ignore
    _CA_BUNDLE = certifi.where()
except Exception:  # pragma: no cover
    _CA_BUNDLE = None


def _new_session() -> requests.Session:
    s = requests.Session()
    s.trust_env = True  # honor HTTP_PROXY/HTTPS_PROXY and system CAs
    if _CA_BUNDLE:
        s.verify = _CA_BUNDLE
    return s


_SESSION = _new_session()


def _env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


def _key(name: str) -> str:
    return _env(name)


# Per-provider model overrides (env-configurable so you can upgrade without code changes)
MODEL_OVERRIDES = {
    "claude": _env("CLAUDE_MODEL", "claude-sonnet-4-20250514"),  # Sonnet family
    "nvidia": _env("NVIDIA_NIM_MODEL", "meta/llama-3.1-405b-instruct"),
    "gemini": _env("GEMINI_MODEL", "gemini-2.5-flash"),
    "groq":   _env("GROQ_MODEL", "llama-3.3-70b-versatile"),
    "snapdragon": _env("SNAPDRAGON_MODEL", "llama-3.2-1b-instruct-q4_k_m"),
    "local":  _env("LOCAL_LLM_MODEL", "llama-3.2-1b-instruct-q4_k_m"),
}


# Task → preferred provider (used by generate(..., task="...") if prefer not given)
TASK_DEFAULTS = {
    "triage":          "claude",
    "report_extract":  "claude",
    "doctor_reply":    "claude",
    "patient_explain":"claude",
    "student_summary": "groq",
    "student_chat":    "groq",
    "contest":         "gemini",
    "wellness":        "gemini",
    "report_analysis": "claude",
    "study_material":  "gemini",
    "notes_qa":        "local",
    "default":         "groq",
}

# Task → ordered failover chain (used when preferred provider fails / not configured)
TASK_FAILOVER = {
    "triage":          ["snapdragon", "claude", "nvidia", "gemini", "groq", "local"],
    "report_extract":  ["snapdragon", "claude", "gemini", "nvidia", "groq", "local"],
    "doctor_reply":    ["snapdragon", "claude", "groq", "nvidia", "gemini", "local"],
    "patient_explain": ["snapdragon", "claude", "gemini", "groq", "nvidia", "local"],
    "student_summary": ["groq", "gemini", "claude", "nvidia", "snapdragon", "local"],
    "student_chat":    ["groq", "gemini", "nvidia", "claude", "snapdragon", "local"],
    "contest":         ["gemini", "groq", "claude", "nvidia", "snapdragon", "local"],
    "wellness":        ["gemini", "groq", "claude", "nvidia", "snapdragon", "local"],
    # Scoped to exactly Claude + Gemini per product requirement: deep report analysis
    # and study-material curation must only ever switch between these two models.
    "report_analysis": ["claude", "gemini"],
    "study_material":  ["gemini", "claude"],
    # Study-with-AI over student notes: on-device first (Ollama/Genie on the
    # Snapdragon host), cloud only as fallback when the edge box is offline.
    "notes_qa":        ["local", "snapdragon", "groq", "gemini", "claude"],
    "default":         ["groq", "gemini", "claude", "nvidia", "snapdragon", "local"],
}


@dataclass
class ProviderConfig:
    provider: str
    model: str
    configured: bool


def status() -> List[ProviderConfig]:
    """Return which providers are configured (keys/urls present)."""
    return [
        ProviderConfig("claude", MODEL_OVERRIDES["claude"], bool(_key("ANTHROPIC_API_KEY"))),
        ProviderConfig("nvidia", MODEL_OVERRIDES["nvidia"],
                        bool(_key("NVIDIA_NIM_API_KEY") or _key("NVIDIA_NIM_BASE_URL"))),
        ProviderConfig("gemini", MODEL_OVERRIDES["gemini"], bool(_key("GEMINI_API_KEY"))),
        ProviderConfig("groq",   MODEL_OVERRIDES["groq"],   bool(_key("GROQ_API_KEY"))),
        ProviderConfig("snapdragon", MODEL_OVERRIDES["snapdragon"], bool(_key("SNAPDRAGON_BASE_URL"))),
        ProviderConfig("local",  MODEL_OVERRIDES["local"],
                        bool(_key("LOCAL_LLM_BASE_URL"))),
    ]


def _resolve_chain(prefer: Optional[str], task: Optional[str]) -> List[str]:
    """Build an ordered list of providers to try for a given task/preference."""
    task = task or "default"
    base = TASK_FAILOVER.get(task, TASK_FAILOVER["default"])

    if prefer:
        # Keep preferred first, then the rest of the chain (deduped, order preserved)
        seen = {prefer}
        chain = [prefer]
        for p in base:
            if p not in seen:
                seen.add(p)
                chain.append(p)
        return chain
    # No explicit preference → use task default first then failover chain
    default_first = TASK_DEFAULTS.get(task, TASK_DEFAULTS["default"])
    seen = {default_first}
    chain = [default_first]
    for p in base:
        if p not in seen:
            seen.add(p)
            chain.append(p)
    return chain


# ---------------------------------------------------------------------------
# JSON repair / parsing
# ---------------------------------------------------------------------------

def _strip_code_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _parse_json_lenient(raw: str) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(raw)
    except Exception:
        pass
    # Find the outermost {...} block
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(raw[start:end + 1])
        except Exception:
            return None
    return None


# ---------------------------------------------------------------------------
# Providers
# ---------------------------------------------------------------------------

def _claude_generate(user_prompt: str, system_prompt: str = "", *, temperature: float = 0.2,
                     max_tokens: int = 1024, timeout: int = DEFAULT_TIMEOUT) -> str:
    api_key = _key("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
        
    # Support for OpenRouter Claude keys
    if api_key.startswith("sk-or"):
        # OpenRouter uses the OpenAI compatible chat API
        model = MODEL_OVERRIDES["claude"]
        if not model.startswith("anthropic/"):
            model = f"anthropic/{model}" # OpenRouter requires the provider prefix
        return _openai_compatible_chat("https://openrouter.ai/api/v1", api_key, model,
                                       user_prompt, system_prompt, 
                                       temperature=temperature, max_tokens=max_tokens, timeout=timeout)

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": MODEL_OVERRIDES["claude"],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": [{"role": "user", "content": user_prompt}],
    }
    if system_prompt:
        payload["system"] = system_prompt
    resp = _SESSION.post("https://api.anthropic.com/v1/messages",
                         headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    parts = data.get("content", [])
    text = "".join(b.get("text", "") for b in parts if b.get("type") == "text").strip()
    if not text:
        raise RuntimeError("Claude returned empty content")
    return text


def _openai_compatible_chat(base_url: str, api_key: str, model: str,
                            user_prompt: str, system_prompt: str = "",
                            *, temperature: float = 0.2, max_tokens: int = 1024,
                            timeout: int = DEFAULT_TIMEOUT) -> str:
    """Generic OpenAI-compatible chat completion (used by NVIDIA NIM, Groq, local)."""
    url = base_url.rstrip("/") + "/chat/completions"
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})
    headers = {"content-type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    resp = _SESSION.post(url, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError(f"{base_url} returned no choices")
    content = choices[0].get("message", {}).get("content", "").strip()
    if not content:
        raise RuntimeError(f"{base_url} returned empty content")
    return content


def _nvidia_generate(user_prompt: str, system_prompt: str = "", **kw) -> str:
    base_url = _key("NVIDIA_NIM_BASE_URL") or "https://integrate.api.nvidia.com/v1"
    api_key = _key("NVIDIA_NIM_API_KEY")
    if not (api_key or base_url):
        raise RuntimeError("NVIDIA NIM not configured")
    return _openai_compatible_chat(base_url, api_key, MODEL_OVERRIDES["nvidia"],
                                   user_prompt, system_prompt, **kw)


def _groq_generate(user_prompt: str, system_prompt: str = "", **kw) -> str:
    return _openai_compatible_chat("https://api.groq.com/openai/v1",
                                   _key("GROQ_API_KEY"), MODEL_OVERRIDES["groq"],
                                   user_prompt, system_prompt, **kw)


def _local_generate(user_prompt: str, system_prompt: str = "", **kw) -> str:
    base_url = _key("LOCAL_LLM_BASE_URL")
    if not base_url:
        raise RuntimeError("LOCAL_LLM_BASE_URL not set")
    return _openai_compatible_chat(base_url, "", MODEL_OVERRIDES["local"],
                                   user_prompt, system_prompt, **kw)


def _snapdragon_generate(user_prompt: str, system_prompt: str = "", **kw) -> str:
    # Connects to Snapdragon AI Hub / local inference edge server
    base_url = _key("SNAPDRAGON_BASE_URL") or "http://localhost:8080/v1"
    return _openai_compatible_chat(base_url, "", MODEL_OVERRIDES["snapdragon"],
                                   user_prompt, system_prompt, **kw)


def _gemini_generate(user_prompt: str, system_prompt: str = "", *, temperature: float = 0.2,
                     max_tokens: int = 1024, timeout: int = DEFAULT_TIMEOUT) -> str:
    api_key = _key("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set")
    model = MODEL_OVERRIDES["gemini"]
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{model}:generateContent?key={api_key}")
    contents = [{"role": "user", "parts": [{"text": user_prompt}]}]
    payload = {
        "contents": contents,
        "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
    }
    if system_prompt:
        # Gemini REST has no system role; prepend as a model-primed user turn.
        payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
    resp = _SESSION.post(url, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    candidates = data.get("candidates", [])
    if not candidates:
        raise RuntimeError("Gemini returned no candidates")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "\n".join(p.get("text", "") for p in parts if "text" in p).strip()
    if not text:
        raise RuntimeError("Gemini returned empty content")
    return text


_PROVIDER_FUNCS = {
    "claude": _claude_generate,
    "nvidia": _nvidia_generate,
    "gemini": _gemini_generate,
    "groq":   _groq_generate,
    "snapdragon": _snapdragon_generate,
    "local":  _local_generate,
}


def _provider_configured(provider: str) -> bool:
    if provider == "claude": return bool(_key("ANTHROPIC_API_KEY"))
    if provider == "nvidia": return bool(_key("NVIDIA_NIM_API_KEY") or _key("NVIDIA_NIM_BASE_URL"))
    if provider == "gemini": return bool(_key("GEMINI_API_KEY"))
    if provider == "groq":   return bool(_key("GROQ_API_KEY"))
    if provider == "snapdragon": return bool(_key("SNAPDRAGON_BASE_URL") or True) # mock enabled by default for prototype
    if provider == "local":  return bool(_key("LOCAL_LLM_BASE_URL"))
    return False


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

@dataclass
class GenResult:
    text: str
    provider: str
    json: Optional[Dict[str, Any]] = None
    elapsed_ms: int = 0


def generate(user_prompt: str,
             system_prompt: str = "",
             *,
             task: Optional[str] = None,
             prefer: Optional[str] = None,
             want_json: bool = False,
             json_schema_hint: str = "",
             temperature: float = 0.2,
             max_tokens: int = 1024,
             retries: int = 1) -> GenResult:
    """
    Generate a completion from the best available provider for `task`.

    Parameters
    ----------
    task : str
        One of: triage, report_extract, doctor_reply, patient_explain,
        student_summary, student_chat, contest, wellness, default.
    prefer : str
        Force a provider for this call ("claude","nvidia","gemini","groq","local").
        Failover still applies if the preferred provider is unconfigured/errors.
    want_json : bool
        If True, forces JSON-only output + parses it; retries with a repair prompt
        if parsing fails.
    json_schema_hint : str
        Short description of the expected JSON shape (helps providers comply).
    """
    chain = _resolve_chain(prefer, task)
    last_error: Optional[Exception] = None
    tried: List[str] = []

    for provider in chain:
        if not _provider_configured(provider):
            tried.append(f"{provider}(unconfigured)")
            continue
        func = _PROVIDER_FUNCS[provider]

        # Augment prompt for strict JSON when requested
        effective_system = system_prompt
        effective_prompt = user_prompt
        if want_json:
            json_instr = (
                "Return ONLY valid minified JSON. "
                "No markdown, no prose outside the JSON object. "
            )
            if json_schema_hint:
                json_instr += f"Schema: {json_schema_hint} "
            effective_system = (effective_system + "\n\n" if effective_system else "") + json_instr
            effective_prompt = (
                effective_prompt +
                "\n\nRespond with a single JSON object and nothing else."
            )

        for attempt in range(retries + 1):
            try:
                t0 = time.time()
                text = func(effective_prompt, effective_system,
                            temperature=temperature, max_tokens=max_tokens)
                elapsed_ms = int((time.time() - t0) * 1000)

                if not want_json:
                    return GenResult(text=text, provider=provider, elapsed_ms=elapsed_ms)

                cleaned = _strip_code_fences(text)
                parsed = _parse_json_lenient(cleaned)
                if parsed is not None:
                    return GenResult(text=cleaned, provider=provider,
                                     json=parsed, elapsed_ms=elapsed_ms)

                # Repair retry: ask the provider to fix its own JSON
                if attempt < retries:
                    repair_prompt = (
                        "Your previous reply was not valid JSON. "
                        "Return ONLY the corrected JSON object now.\n\n"
                        f"Previous reply:\n{text[:2000]}"
                    )
                    text = func(repair_prompt,
                                "You output ONLY JSON. No commentary.",
                                temperature=0.0, max_tokens=max_tokens)
                    continue
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                tried.append(f"{provider}(err:{str(exc)[:60]})")
                break  # move to next provider
        else:
            continue
        # If we got here without returning, continue failover
    raise RuntimeError(
        f"All providers failed for task={task!r}. Tried: {tried}. "
        f"Last error: {last_error}"
    )


def chat(messages: List[Dict[str, str]],
         *,
         task: Optional[str] = "student_chat",
         prefer: Optional[str] = None,
         system_prompt: str = "",
         temperature: float = 0.3,
         max_tokens: int = 800,
         timeout: int = DEFAULT_TIMEOUT) -> GenResult:
    """
    Multi-turn chat. `messages` is [{"role":"user"|"assistant","content":"..."}].
    Backed by OpenAI-compatible providers (nvidia/groq/local) and Claude/Gemini.
    """
    chain = _resolve_chain(prefer, task)
    last_error: Optional[Exception] = None
    tried: List[str] = []

    for provider in chain:
        if not _provider_configured(provider):
            tried.append(f"{provider}(unconfigured)")
            continue
        try:
            t0 = time.time()
            if provider in ("nvidia", "groq", "local", "snapdragon"):
                base_url = {
                    "nvidia": _key("NVIDIA_NIM_BASE_URL") or "https://integrate.api.nvidia.com/v1",
                    "groq":   "https://api.groq.com/openai/v1",
                    "local":  _key("LOCAL_LLM_BASE_URL"),
                    "snapdragon": _key("SNAPDRAGON_BASE_URL") or "http://localhost:8080/v1",
                }[provider]
                api_key = {
                    "nvidia": _key("NVIDIA_NIM_API_KEY"),
                    "groq":   _key("GROQ_API_KEY"),
                    "local":  "",
                    "snapdragon": "",
                }[provider]
                msgs = []
                if system_prompt:
                    msgs.append({"role": "system", "content": system_prompt})
                msgs.extend(messages)
                url = base_url.rstrip("/") + "/chat/completions"
                headers = {"content-type": "application/json"}
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                payload = {"model": MODEL_OVERRIDES[provider], "messages": msgs,
                           "temperature": temperature, "max_tokens": max_tokens}
                resp = _SESSION.post(url, headers=headers, json=payload, timeout=timeout)
                resp.raise_for_status()
                data = resp.json()
                content = data["choices"][0]["message"]["content"].strip()
            elif provider == "claude":
                api_key = _key("ANTHROPIC_API_KEY")
                
                if api_key.startswith("sk-or"):
                    # Route OpenRouter Claude requests through the OpenAI-compatible path
                    model = MODEL_OVERRIDES["claude"]
                    if not model.startswith("anthropic/"):
                        model = f"anthropic/{model}"
                    msgs = []
                    if system_prompt:
                        msgs.append({"role": "system", "content": system_prompt})
                    msgs.extend(messages)
                    headers = {"content-type": "application/json", "Authorization": f"Bearer {api_key}"}
                    payload = {"model": model, "messages": msgs, "temperature": temperature, "max_tokens": max_tokens}
                    resp = _SESSION.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=timeout)
                    resp.raise_for_status()
                    content = resp.json()["choices"][0]["message"]["content"].strip()
                else:
                    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01",
                               "content-type": "application/json"}
                    payload = {"model": MODEL_OVERRIDES["claude"], "max_tokens": max_tokens,
                               "temperature": temperature, "messages": messages}
                    if system_prompt:
                        payload["system"] = system_prompt
                    resp = _SESSION.post("https://api.anthropic.com/v1/messages",
                                         headers=headers, json=payload, timeout=timeout)
                    resp.raise_for_status()
                    content = "".join(b.get("text", "") for b in resp.json().get("content", [])
                                       if b.get("type") == "text").strip()
            else:  # gemini
                api_key = _key("GEMINI_API_KEY")
                model = MODEL_OVERRIDES["gemini"]
                url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
                       f"{model}:generateContent?key={api_key}")
                contents = []
                for m in messages:
                    role = "user" if m["role"] == "user" else "model"
                    contents.append({"role": role, "parts": [{"text": m["content"]}]})
                payload = {"contents": contents,
                           "generationConfig": {"temperature": temperature,
                                                "maxOutputTokens": max_tokens}}
                if system_prompt:
                    payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
                resp = _SESSION.post(url, json=payload, timeout=timeout)
                resp.raise_for_status()
                parts = resp.json()["candidates"][0]["content"]["parts"]
                content = "\n".join(p.get("text", "") for p in parts if "text" in p).strip()

            if not content:
                raise RuntimeError(f"{provider} returned empty content")
            return GenResult(text=content, provider=provider,
                             elapsed_ms=int((time.time() - t0) * 1000))
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            tried.append(f"{provider}(err:{str(exc)[:60]})")

    raise RuntimeError(f"Chat failed via all providers. Tried: {tried}. Last: {last_error}")


# ---------------------------------------------------------------------------
# Triage-specialised helper (the rib-vs-clavicle use case)
# ---------------------------------------------------------------------------

TRIAGE_SCHEMA = (
    '{"urgency":"EMERGENCY|HIGH|MEDIUM|LOW",'
    '"priorityScore":0-100,'
    '"recommendedDepartment":"string",'
    '"alertDoctors":["..."],'
    '"summary":"string",'
    '"reasoning":"string",'
    '"disclaimer":"string"}'
)


def triage(report_text: str, prefer: Optional[str] = None) -> Dict[str, Any]:
    system = (
        "You are a clinical triage AI for MEDORA. Given a patient report, classify "
        "urgency and assign a priority score. PRIORITIZE LIFE/ORGAN-THREATENING "
        "conditions (e.g. rib fragment puncturing lung) over more visibly painful "
        "but less dangerous conditions (e.g. simple clavicle fracture). Be concise. "
        "This is decision-support only, not a diagnosis."
    )
    user = f"Patient report:\n{report_text}\n\nReturn the triage JSON."
    res = generate(user, system, task="triage", prefer=prefer,
                   want_json=True, json_schema_hint=TRIAGE_SCHEMA,
                   temperature=0.1, max_tokens=512)
    return res.json or {"urgency": "UNKNOWN", "summary": res.text, "provider": res.provider}


if __name__ == "__main__":
    # Quick self-test
    print("Configured providers:")
    for p in status():
        print(f"  - {p.provider:8s} model={p.model:40s} configured={p.configured}")