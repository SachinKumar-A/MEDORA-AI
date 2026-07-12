import os
from flask import Blueprint, jsonify, request, session, render_template, redirect, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from ..models import db, User
from ..helpers import clean_text, valid_email, auth_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def home():
    if session.get("user_email"):
        return redirect(url_for("auth.prototype_app"))
    return render_template("landing.html")


@auth_bp.route("/login")
def login_select():
    if session.get("user_email"):
        return redirect(url_for("auth.prototype_app"))
    return render_template("login_select.html")


_ROLE_LOGIN_CONFIG = {
    "student": {
        "role_key": "student", "role_name": "Student", "role_title": "Student Login",
        "role_subtitle": "Access your cases, contests, and AI study tools",
        "role_color": "#0A84FF", "role_icon": "\U0001F393",
    },
    "patient": {
        "role_key": "public", "role_name": "Patient", "role_title": "Patient Login",
        "role_subtitle": "View your wellness and hospital reports",
        "role_color": "#00C7BE", "role_icon": "\U0001F3E5",
    },
}


@auth_bp.route("/login/<role>")
def role_login(role: str):
    if session.get("user_email"):
        return redirect(url_for("auth.prototype_app"))
    role = role.lower()
    if role == "doctor":
        # Doctors authenticate in the React portal (HOSPID + DOCID)
        return redirect("/doctor")
    config = _ROLE_LOGIN_CONFIG.get(role)
    if not config:
        return redirect(url_for("auth.login_select"))
    return render_template("role_login.html", **config)


@auth_bp.route("/app")
def prototype_app():
    if auth_required():
        return redirect(url_for("auth.home"))
    role = session.get("user_role")
    email = session.get("user_email")
    
    if role == "student":
        return render_template("student_dashboard.html", user_email=email, user_role=role, active_nav="dashboard")
    elif role == "doctor":
        # Doctors use the React portal (its login requires DOCID + HOSPID).
        return redirect("/doctor")
    else:
        return render_template("patient_dashboard.html", user_email=email, user_role=role, active_nav="dashboard")


@auth_bp.route("/auth/register", methods=["POST"])
def auth_register():
    from ..config import Config
    
    payload = request.get_json(silent=True) or {}
    email = clean_text(payload.get("email", "")).lower()
    password = payload.get("password", "")
    role = clean_text(payload.get("role", "")).lower()

    if not email or not password or not role:
        return jsonify({"error": "email, password, and role are required"}), 400
    if not valid_email(email):
        return jsonify({"error": "Enter a valid email address"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400
    if role not in Config.VALID_ROLES:
        return jsonify({"error": "Invalid category selected"}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        portal = {"doctor": "Doctor portal (/doctor)", "student": "Student login", "public": "Patient login"}
        return jsonify({
            "error": (f"Account already exists for this email (registered as {existing_user.role.capitalize()}). "
                      f"Sign in from the {portal.get(existing_user.role, existing_user.role)}.")
        }), 400

    new_user = User(
        email=email,
        password_hash=generate_password_hash(password),
        role=role
    )
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "Registration successful"})


@auth_bp.route("/auth/login", methods=["POST"])
def auth_login():
    from ..config import Config
    
    payload = request.get_json(silent=True) or {}
    email = clean_text(payload.get("email", "")).lower()
    password = payload.get("password", "")
    role = clean_text(payload.get("role", "")).lower()

    if not email or not password or not role:
        return jsonify({"error": "email, password, and role are required"}), 400
    if not valid_email(email):
        return jsonify({"error": "Enter a valid email address"}), 400
    if role not in Config.VALID_ROLES:
        return jsonify({"error": "Invalid category selected"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "No account found for this email. Use 'Create account' below to register."}), 401

    if user.role != role:
        portal = {"doctor": "Doctor portal (/doctor)", "student": "Student login", "public": "Patient login"}
        return jsonify({
            "error": (f"This email is registered as a {user.role.capitalize()} account - "
                      f"please sign in from the {portal.get(user.role, user.role)} instead.")
        }), 401

    if not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid password"}), 401

    session["user_email"] = user.email
    session["user_role"] = user.role
    return jsonify({"message": "Login successful", "redirect": "/app"})


@auth_bp.route("/auth/logout", methods=["GET"])
def auth_logout():
    session.clear()
    return redirect(url_for("auth.home"))
