"""
Launcher for prototype_app.py that loads .env first (no python-dotenv required)
and patches in AI router + CSRF compatibility so the proven monolith keeps
working while gaining the new multi-provider AI + triage features.

Usage: python run_app.py
"""
import os
import sys

# Manual .env loader (same approach as test_ai_router.py)
_env_path = os.path.join(os.path.dirname(__file__) or ".", ".env")
if os.path.exists(_env_path):
    with open(_env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

import prototype_app  # noqa: E402

# ---------------------------------------------------------------------------
# Patch 1: CSRF compatibility
# Antigravity added {{ csrf_token() }} to login.html / base.html, but the
# proven monolith has no Flask-WTF. Provide a no-op token so templates render.
# ---------------------------------------------------------------------------
@prototype_app.app.context_processor
def _inject_csrf_token():
    return {"csrf_token": lambda: ""}


# ---------------------------------------------------------------------------
# Patch 2: AI router integration
# Expose the provider-agnostic router so the monolith can use it for triage /
# severity scoring (the doctor priority-queue feature). We attach helpers to
# the app object so routes can opt-in without rewriting the whole monolith.
# ---------------------------------------------------------------------------
try:
    from app import ai_router  # noqa: E402
    prototype_app.AI_ROUTER = ai_router
    prototype_app.ai_triage = ai_router.triage
    prototype_app.ai_generate = ai_router.generate
    prototype_app.ai_status = ai_router.status
    _cfg = [p.provider for p in ai_router.status() if p.configured]
    print("[run_app] AI router integrated - providers:", _cfg or "none configured (mock mode)")
except Exception as exc:  # noqa: BLE001
    print(f"[run_app] WARNING: ai_router not available ({exc}). Falling back to inline calls.")
    prototype_app.AI_ROUTER = None


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    print("=" * 64)
    print("MEDORA AI - merged prototype (monolith + AI router)")
    print(f"Running on http://127.0.0.1:{port}")
    print("=" * 64)
    prototype_app.app.run(host="0.0.0.0", port=port, debug=False)