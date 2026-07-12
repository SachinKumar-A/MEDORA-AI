# MEDORA AI - Production Documentation

MEDORA AI is a multi-agent, edge-compute capable healthcare platform built with a modular Flask architecture and premium glassmorphism frontend.

## Architecture

The system uses a **Blueprint Factory Pattern**:
- `app/`
  - `__init__.py`: App factory, initializes CSRF & Limiter.
  - `models.py`: SQLAlchemy schema (Users, Sync Queues, Doctor Requests).
  - `ai_engine.py`: Core business logic for Triage, Education, and Reporting.
  - `ai_router.py`: Advanced failover load-balancer pointing to multiple LLMs.
  - `blueprints/`: Decoupled route controllers for Auth, Patient, Doctor, Student, and API.

## Frontend
The UI uses a custom Vanilla CSS framework (`static/css/medora.css`) featuring GPU-accelerated Dark Glassmorphism.
Templates inherit from `templates/base.html` and are secured via global CSRF `fetch` interceptors.

## The AI Router
The AI Router guarantees 100% uptime by failing over across:
1. **Snapdragon (Edge)**: Primary for offline ambulances (`http://localhost:8080/v1`)
2. **Claude (Cloud)**: Primary for complex Triage extraction.
3. **Groq (Cloud)**: Primary for fast Student tutoring.
4. **Gemini (Cloud)**: General purpose fallback.

## Environment Variables

Create a `.env` file with the following configurations:

```env
FLASK_APP=run.py
FLASK_ENV=production
FLASK_SECRET_KEY="your-secure-secret-key"

# Database
DATABASE_URL=sqlite:///medora.db

# API Keys
ANTHROPIC_API_KEY="..."
GEMINI_API_KEY="..."
GROQ_API_KEY="..."

# Edge Configuration
SNAPDRAGON_BASE_URL="http://localhost:8080/v1"
```

## Security
- **CSRF Protection**: Flask-WTF protects all `POST` state-changing requests.
- **Rate Limiting**: Flask-Limiter enforces max `1000/day` and `200/hour` limits per IP to protect API tokens.
- **XSS Sanitization**: All inputs passed through `helpers.clean_text()` are safely HTML-escaped.

## Deployment

### Local Development
```bash
pip install -r requirements.txt
python run.py
# Server runs on http://127.0.0.1:5001
```

### Google Cloud (App Engine / Cloud Run)
An `app.yaml` is provided. To deploy:
```bash
gcloud app deploy
```

### Vercel
A `vercel.json` is provided pointing to `run.py`. Simply push to GitHub and connect to Vercel, or use the Vercel CLI:
```bash
vercel --prod
```
