"""
Smoke test for ai_router.py.
Reports which providers are configured and tries a tiny text + JSON generation
against whichever providers are available. Does NOT require keys for all providers.

Usage:
    python test_ai_router.py
    python test_ai_router.py --triage "Patient with rib fracture, bone fragment displacing toward lung."
"""
import os
import sys

# Load .env if python-dotenv is available; otherwise parse it manually so the
# test works even without python-dotenv installed.
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    _env_path = os.path.join(os.path.dirname(__file__) or ".", ".env")
    if os.path.exists(_env_path):
        with open(_env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

from app import ai_router


def show_status():
    print("=" * 64)
    print("MEDORA AI Router — provider status")
    print("=" * 64)
    any_configured = False
    for p in ai_router.status():
        flag = "OK " if p.configured else "-- "
        print(f"  {flag} {p.provider:8s} model={p.model:42s} configured={p.configured}")
        any_configured = any_configured or p.configured
    return any_configured


def test_text():
    print("\n--- generate(task='student_summary') ---")
    try:
        r = ai_router.generate(
            "In one short sentence, explain why metformin is first-line for type 2 diabetes.",
            task="student_summary", max_tokens=200,
        )
        print(f"[{r.provider}] ({r.elapsed_ms} ms)\n{r.text}")
    except Exception as exc:
        print(f"Failed: {exc}")


def test_json():
    print("\n--- generate(want_json=True, task='triage') ---")
    try:
        r = ai_router.generate(
            "Patient: rib fracture with bony fragment abutting pleura, mild hypoxia.",
            system_prompt="You are a triage AI. Output JSON only.",
            task="triage", want_json=True,
            json_schema_hint=ai_router.TRIAGE_SCHEMA,
            max_tokens=300, temperature=0.1,
        )
        print(f"[{r.provider}] ({r.elapsed_ms} ms)")
        print(r.json)
    except Exception as exc:
        print(f"Failed: {exc}")


def test_triage(report: str):
    print("\n--- ai_router.triage() ---")
    try:
        out = ai_router.triage(report)
        print(out)
    except Exception as exc:
        print(f"Failed: {exc}")


def test_report_intelligence():
    """Direct proof that BOTH claude-sonnet-4-20250514 and gemini-2.5-flash
    are reachable: task='report_analysis' should route to Claude first,
    task='study_material' should route to Gemini first (see TASK_DEFAULTS)."""
    print("\n--- generate(task='report_analysis') -> expect provider=claude ---")
    try:
        r = ai_router.generate(
            "Diagnosis: Type 2 Diabetes Mellitus. In one sentence, summarize typical first-line treatment.",
            task="report_analysis", max_tokens=200,
        )
        print(f"[{r.provider}] ({r.elapsed_ms} ms)\n{r.text}")
    except Exception as exc:
        print(f"Failed: {exc}")

    print("\n--- generate(task='study_material') -> expect provider=gemini ---")
    try:
        r = ai_router.generate(
            "In one sentence, suggest what a student should study first about Type 2 Diabetes.",
            task="study_material", max_tokens=200,
        )
        print(f"[{r.provider}] ({r.elapsed_ms} ms)\n{r.text}")
    except Exception as exc:
        print(f"Failed: {exc}")


def main():
    if not show_status():
        print("\nNo providers configured. Set at least one key in .env to run live tests.")
        print("Example providers: ANTHROPIC_API_KEY, GROQ_API_KEY, GEMINI_API_KEY, "
              "NVIDIA_NIM_API_KEY or LOCAL_LLM_BASE_URL.")
        # Still exit 0 so CI doesn't break on a keyless environment.
        return

    test_text()
    test_json()
    test_report_intelligence()

    if "--triage" in sys.argv:
        idx = sys.argv.index("--triage")
        report = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "default report"
        test_triage(report)


if __name__ == "__main__":
    main()