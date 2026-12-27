"""Authentication & Language Preference Routes."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from services.supabase_service import repo

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login_page():
    if session.get("user_id"):
        return redirect(url_for("applications.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = repo.authenticate_user(email, password)
        if user:
            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["email"] = user["email"]
            session["role"] = user["role"]
            session["lang"] = user.get("preferred_language", "ta")
            repo.log_audit(user["id"], "LOGIN", "user", user["id"])
            next_url = request.args.get("next") or ""
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("applications.dashboard"))
        flash("Invalid email or password. Please try again.", "error")

    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register_page():
    if session.get("user_id"):
        return redirect(url_for("applications.dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        lang = request.form.get("preferred_language", "ta")

        if not full_name or not email or len(password) < 6:
            flash("Please provide your full name, valid email, and a password of at least 6 characters.", "error")
            return render_template("register.html")

        try:
            user = repo.register_user(full_name, email, password, phone, lang)
            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["email"] = user["email"]
            session["role"] = user.get("role", "citizen")
            session["lang"] = user.get("preferred_language", "ta")
            repo.log_audit(user["id"], "REGISTER", "user", user["id"])
            flash("Account created successfully! Welcome to GovDoc AI.", "success")
            return redirect(url_for("applications.dashboard"))
        except ValueError as exc:
            flash(str(exc), "error")
        except Exception:
            flash("Could not create account. Please try again.", "error")

    return render_template("register.html")


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    uid = session.get("user_id")
    if uid:
        repo.log_audit(uid, "LOGOUT", "user", uid)
    session.clear()
    return redirect(url_for("index"))


@auth_bp.route("/set-language/<lang>", methods=["POST", "GET"])
def set_language(lang: str):
    if lang in ("ta", "en"):
        session["lang"] = lang
        if session.get("user_id"):
            try:
                repo.update_user_language(session["user_id"], lang)
            except Exception:
                pass
    ref = request.referrer or url_for("index")
    return redirect(ref)


# ---- REST API Endpoints ----
@auth_bp.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    try:
        user = repo.register_user(
            data.get("full_name", ""),
            data.get("email", ""),
            data.get("password", ""),
            data.get("phone", ""),
            data.get("preferred_language", "ta"),
        )
        session["user_id"] = user["id"]
        session["full_name"] = user["full_name"]
        session["email"] = user["email"]
        session["role"] = user.get("role", "citizen")
        session["lang"] = user.get("preferred_language", "ta")
        return jsonify({"user": user}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@auth_bp.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    user = repo.authenticate_user(data.get("email", ""), data.get("password", ""))
    if not user:
        return jsonify({"error": "Invalid email or password."}), 401
    session["user_id"] = user["id"]
    session["full_name"] = user["full_name"]
    session["email"] = user["email"]
    session["role"] = user["role"]
    session["lang"] = user.get("preferred_language", "ta")
    return jsonify({"user": user})
