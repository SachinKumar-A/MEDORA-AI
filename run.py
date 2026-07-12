"""
MEDORA AI — Application Entry Point
====================================
Loads environment variables and runs the Flask application using the factory pattern.
"""
import os
from dotenv import load_dotenv

# Try to load custom env file if present, otherwise default to .env
env_file = os.getenv("ENV_FILE", ".env")
load_dotenv(env_file)

from app import create_app
from app.models import db

# Create the application
app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    print("=" * 64)
    print("Medical AI Prototype Server - Modular Architecture")
    print(f"Running on http://127.0.0.1:{port}")
    print("Use provider=mock for demo without API keys")
    print("Set GEMINI_API_KEY or GROQ_API_KEY for live LLM")
    print("=" * 64)
    app.run(host="0.0.0.0", port=port, debug=True)
