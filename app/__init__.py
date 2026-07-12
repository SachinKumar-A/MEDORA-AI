"""
MEDORA AI — Application Factory
================================
Initializes the Flask application, configures the database,
and registers all blueprints.
"""
import os
from flask import Flask

from .config import Config
from .models import db
from .extensions import csrf, limiter


def create_app(config_class=Config):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Ensure database tables exist
    with app.app_context():
        db.create_all()

    # Import and register blueprints
    from .blueprints.auth import auth_bp
    from .blueprints.patient import patient_bp
    from .blueprints.doctor import doctor_bp
    from .blueprints.doctor_portal import doctor_portal_bp
    from .blueprints.student import student_bp
    from .blueprints.api import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(doctor_portal_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(api_bp)

    return app
