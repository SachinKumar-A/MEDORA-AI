"""
MEDORA AI — Centralized Configuration
======================================
Loads all settings from environment variables / .env file.
"""
import os


class Config:
    """Base configuration loaded from environment."""

    # ── Flask ──────────────────────────────────────────────
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "prototype-secret-key-change-me")
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() in ("true", "1", "yes")

    # ── Database ───────────────────────────────────────────
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'medora.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── AI Provider API Keys ───────────────────────────────
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    NVIDIA_NIM_API_KEY = os.getenv("NVIDIA_NIM_API_KEY", "")
    NVIDIA_NIM_BASE_URL = os.getenv("NVIDIA_NIM_BASE_URL", "https://integrate.api.nvidia.com/v1")
    LOCAL_LLM_BASE_URL = os.getenv("LOCAL_LLM_BASE_URL", "")

    # ── Study Material APIs ─────────────────────────────────
    # Optional: real YouTube Data API v3 search. Absent -> video results are
    # omitted with a clear "not configured yet" note (never a fabricated link).
    YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")

    # ── Upload ─────────────────────────────────────────────
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

    # ── Valid Roles ────────────────────────────────────────
    VALID_ROLES = {"doctor", "public", "student"}
