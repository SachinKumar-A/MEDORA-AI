"""Quick live verification of Claude (OpenRouter) and Gemini API keys."""
import os, requests
from dotenv import load_dotenv
load_dotenv()

CLAUDE_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

print("=" * 60)
print("MEDORA AI - live API key verification")
print("=" * 60)

# --- Claude (OpenRouter, since key starts with sk-or) ---
print("\n[1] Claude (claude-sonnet-4-20250514) via OpenRouter...")
if not CLAUDE_KEY:
    print("  ANTHROPIC_API_KEY is NOT set -> FAIL")
else:
    model = CLAUDE_MODEL if CLAUDE_MODEL.startswith("anthropic/") else f"anthropic/{CLAUDE_MODEL}"
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {CLAUDE_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "Reply with only the word: OK"}],
        "max_tokens": 10,
        "temperature": 0,
    }
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f"  HTTP {r.status_code}")
        if r.status_code == 200:
            txt = r.json().get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            print(f"  Claude reply: {txt!r} -> SUCCESS")
        else:
            print(f"  Body: {r.text[:200]} -> FAIL")
    except Exception as e:
        print(f"  Exception: {e} -> FAIL")

# --- Gemini ---
print(f"\n[2] Gemini ({GEMINI_MODEL}) via Google generativelanguage API...")
if not GEMINI_KEY:
    print("  GEMINI_API_KEY is NOT set -> FAIL")
else:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_KEY}"
    payload = {"contents": [{"parts": [{"text": "Reply with only the word: OK"}]}],
               "generationConfig": {"temperature": 0, "maxOutputTokens": 10}}
    try:
        r = requests.post(url, json=payload, timeout=30)
        print(f"  HTTP {r.status_code}")
        if r.status_code == 200:
            cands = r.json().get("candidates", [])
            txt = cands[0].get("content", {}).get("parts", [{}])[0].get("text", "").strip() if cands else ""
            print(f"  Gemini reply: {txt!r} -> SUCCESS")
        else:
            print(f"  Body: {r.text[:200]} -> FAIL")
    except Exception as e:
        print(f"  Exception: {e} -> FAIL")

print("\n" + "=" * 60)
print("Verification complete")