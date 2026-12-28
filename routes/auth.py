"""Authentication Routes: Password, Gmail/Mobile OTP Verification & Direct Google Sign-In."""
import json
import secrets
import urllib.parse
import urllib.request
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify

from config import Config
from services.supabase_service import repo
from services.otp_service import classify_identifier, generate_otp_code, send_otp

auth_bp = Blueprint("auth", __name__)


def _start_user_session(user: dict) -> None:
    session["user_id"] = user["id"]
    session["full_name"] = user["full_name"]
    session["email"] = user["email"]
    session["role"] = user.get("role", "citizen")
    session["lang"] = user.get("preferred_language", "ta")
    # Clean up transient OTP state
    session.pop("otp_identifier", None)
    session.pop("otp_channel", None)
    session.pop("otp_demo_code", None)
    session.pop("otp_message", None)


@auth_bp.route("/login", methods=["GET", "POST"])
def login_page():
    if session.get("user_id"):
        return redirect(url_for("applications.dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = repo.authenticate_user(email, password)
        if user:
            _start_user_session(user)
            repo.log_audit(user["id"], "LOGIN", "user", user["id"])
            next_url = request.args.get("next") or ""
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("applications.dashboard"))
        flash("Invalid email or password. Try OTP login with your Gmail or mobile number.", "error")

    return render_template("login.html", google_ready=Config.google_oauth_configured() or repo.mode == "supabase")


@auth_bp.route("/register", methods=["GET", "POST"])
def register_page():
    if session.get("user_id"):
        return redirect(url_for("applications.dashboard"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        identifier_raw = request.form.get("identifier", "").strip()
        lang = request.form.get("preferred_language", "ta")

        channel, normalized = classify_identifier(identifier_raw)
        if not full_name:
            flash("Please enter your full name.", "error")
            return render_template("register.html", google_ready=Config.google_oauth_configured() or repo.mode == "supabase")
        if not channel:
            flash("Please enter a valid Gmail/email address or a 10-digit mobile number.", "error")
            return render_template("register.html", google_ready=Config.google_oauth_configured() or repo.mode == "supabase")

        code = generate_otp_code(6)
        repo.create_otp_challenge(
            normalized,
            channel,
            code,
            purpose="register",
            full_name=full_name,
            preferred_language=lang,
            expiry_minutes=Config.OTP_EXPIRY_MINUTES,
        )
        delivery = send_otp(channel, normalized, code)
        session["otp_identifier"] = normalized
        session["otp_channel"] = channel
        session["otp_message"] = delivery["message"]
        if delivery.get("demo_mode"):
            session["otp_demo_code"] = delivery.get("demo_code", code)
        else:
            session.pop("otp_demo_code", None)
        return redirect(url_for("auth.verify_otp_page"))

    return render_template("register.html", google_ready=Config.google_oauth_configured() or repo.mode == "supabase")


@auth_bp.route("/auth/otp/send", methods=["POST"])
def otp_send_page():
    identifier_raw = request.form.get("identifier", "").strip()
    channel, normalized = classify_identifier(identifier_raw)
    if not channel:
        flash("Please enter a valid Gmail/email address or 10-digit mobile number.", "error")
        return redirect(url_for("auth.login_page"))

    code = generate_otp_code(6)
    repo.create_otp_challenge(
        normalized,
        channel,
        code,
        purpose="login",
        preferred_language=session.get("lang", "ta"),
        expiry_minutes=Config.OTP_EXPIRY_MINUTES,
    )
    delivery = send_otp(channel, normalized, code)
    session["otp_identifier"] = normalized
    session["otp_channel"] = channel
    session["otp_message"] = delivery["message"]
    if delivery.get("demo_mode"):
        session["otp_demo_code"] = delivery.get("demo_code", code)
    else:
        session.pop("otp_demo_code", None)
    return redirect(url_for("auth.verify_otp_page"))


@auth_bp.route("/auth/otp/verify", methods=["GET", "POST"])
def verify_otp_page():
    identifier = session.get("otp_identifier", "")
    channel = session.get("otp_channel", "")
    if not identifier or not channel:
        flash("Please enter your Gmail or mobile number first to receive an OTP.", "info")
        return redirect(url_for("auth.login_page"))

    if request.method == "POST":
        otp_code = request.form.get("otp_code", "").strip()
        check = repo.verify_otp_challenge(identifier, otp_code, max_attempts=Config.OTP_MAX_ATTEMPTS)
        if not check["ok"]:
            flash(check["error"], "error")
            return render_template(
                "verify_otp.html",
                identifier=identifier,
                channel=channel,
                otp_message=session.get("otp_message", ""),
                demo_code=session.get("otp_demo_code"),
                expiry_minutes=Config.OTP_EXPIRY_MINUTES,
            )

        ch = check["challenge"]
        user = repo.get_or_create_otp_user(
            channel=ch["channel"],
            identifier=ch["identifier"],
            full_name=ch.get("full_name") or "",
            preferred_language=ch.get("preferred_language") or "ta",
        )
        _start_user_session(user)
        repo.log_audit(user["id"], f"OTP_LOGIN_{channel.upper()}", "user", user["id"])
        flash("OTP verified! Welcome to GovDoc AI.", "success")
        return redirect(url_for("applications.dashboard"))

    return render_template(
        "verify_otp.html",
        identifier=identifier,
        channel=channel,
        otp_message=session.get("otp_message", ""),
        demo_code=session.get("otp_demo_code"),
        expiry_minutes=Config.OTP_EXPIRY_MINUTES,
    )


@auth_bp.route("/auth/otp/resend", methods=["POST"])
def resend_otp():
    identifier = session.get("otp_identifier", "")
    channel = session.get("otp_channel", "")
    if not identifier or not channel:
        return redirect(url_for("auth.login_page"))
    code = generate_otp_code(6)
    repo.create_otp_challenge(identifier, channel, code, expiry_minutes=Config.OTP_EXPIRY_MINUTES)
    delivery = send_otp(channel, identifier, code)
    session["otp_message"] = delivery["message"]
    if delivery.get("demo_mode"):
        session["otp_demo_code"] = delivery.get("demo_code", code)
    else:
        session.pop("otp_demo_code", None)
    flash("A new 6-digit OTP has been generated.", "success")
    return redirect(url_for("auth.verify_otp_page"))


# ---- Direct Google (Gmail) OAuth 2.0 Sign-In ----
@auth_bp.route("/auth/google")
def google_login():
    if Config.google_oauth_configured():
        state = secrets.token_urlsafe(24)
        session["google_oauth_state"] = state
        redirect_uri = Config.GOOGLE_REDIRECT_URI or url_for("auth.google_callback", _external=True)
        params = urllib.parse.urlencode({
            "client_id": Config.GOOGLE_CLIENT_ID,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "state": state,
            "prompt": "select_account",
        })
        return redirect(f"https://accounts.google.com/o/oauth2/v2/auth?{params}")

    if repo.mode == "supabase" and repo.supabase is not None:
        try:
            redirect_to = url_for("applications.dashboard", _external=True)
            resp = repo.supabase.auth.sign_in_with_oauth({
                "provider": "google",
                "options": {"redirect_to": redirect_to},
            })
            if getattr(resp, "url", None):
                return redirect(resp.url)
        except Exception as exc:
            flash(f"Google Sign-In via Supabase is not enabled yet: {exc}", "warning")
            return redirect(url_for("auth.login_page"))

    flash(
        "Direct Google Sign-In requires GOOGLE_CLIENT_ID & GOOGLE_CLIENT_SECRET in .env (or Google Auth enabled in Supabase). "
        "Please use Gmail / Mobile OTP Login below to sign in right now.",
        "info",
    )
    return redirect(url_for("auth.login_page"))


@auth_bp.route("/auth/google/callback")
def google_callback():
    state = request.args.get("state", "")
    code = request.args.get("code", "")
    expected = session.pop("google_oauth_state", None)
    if not state or not expected or not secrets.compare_digest(state, expected):
        flash("Invalid Google Sign-In state. Please try again.", "error")
        return redirect(url_for("auth.login_page"))
    if not code:
        flash("Google Sign-In was cancelled.", "warning")
        return redirect(url_for("auth.login_page"))

    redirect_uri = Config.GOOGLE_REDIRECT_URI or url_for("auth.google_callback", _external=True)
    token_data = urllib.parse.urlencode({
        "code": code,
        "client_id": Config.GOOGLE_CLIENT_ID,
        "client_secret": Config.GOOGLE_CLIENT_SECRET,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }).encode("utf-8")

    try:
        req = urllib.request.Request(
            "https://oauth2.googleapis.com/token",
            data=token_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            tokens = json.loads(resp.read().decode("utf-8"))
        access_token = tokens.get("access_token")
        if not access_token:
            raise ValueError("Missing access token from Google.")

        ureq = urllib.request.Request(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        with urllib.request.urlopen(ureq, timeout=10) as uresp:
            info = json.loads(uresp.read().decode("utf-8"))

        email = (info.get("email") or "").lower().strip()
        if not email:
            raise ValueError("Google account did not return an email address.")
        user = repo.get_or_create_otp_user(
            channel="email",
            identifier=email,
            full_name=info.get("name") or "",
            preferred_language=session.get("lang", "ta"),
        )
        _start_user_session(user)
        repo.log_audit(user["id"], "GOOGLE_OAUTH_LOGIN", "user", user["id"])
        flash("Signed in with Google successfully!", "success")
        return redirect(url_for("applications.dashboard"))
    except Exception as exc:
        flash(f"Google Sign-In failed: {exc}", "error")
        return redirect(url_for("auth.login_page"))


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
        _start_user_session(user)
        return jsonify({"user": user}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@auth_bp.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    user = repo.authenticate_user(data.get("email", ""), data.get("password", ""))
    if not user:
        return jsonify({"error": "Invalid email or password."}), 401
    _start_user_session(user)
    return jsonify({"user": user})


@auth_bp.route("/api/auth/send-otp", methods=["POST"])
def api_send_otp():
    data = request.get_json(silent=True) or {}
    identifier_raw = data.get("identifier", "")
    full_name = data.get("full_name", "")
    purpose = data.get("purpose", "login")
    lang = data.get("preferred_language", "ta")

    channel, normalized = classify_identifier(identifier_raw)
    if not channel:
        return jsonify({"error": "Enter a valid Gmail/email address or 10-digit mobile number."}), 400

    code = generate_otp_code(6)
    repo.create_otp_challenge(
        normalized,
        channel,
        code,
        purpose=purpose,
        full_name=full_name,
        preferred_language=lang,
        expiry_minutes=Config.OTP_EXPIRY_MINUTES,
    )
    delivery = send_otp(channel, normalized, code)
    payload = {
        "identifier": normalized,
        "channel": channel,
        "expires_in_minutes": Config.OTP_EXPIRY_MINUTES,
        "delivery": delivery["delivery"],
        "message": delivery["message"],
        "demo_mode": delivery.get("demo_mode", False),
    }
    if delivery.get("demo_mode"):
        payload["demo_otp"] = delivery.get("demo_code", code)
    return jsonify(payload), 200


@auth_bp.route("/api/auth/verify-otp", methods=["POST"])
def api_verify_otp():
    data = request.get_json(silent=True) or {}
    identifier_raw = data.get("identifier", "")
    otp_code = data.get("otp_code", "")
    channel, normalized = classify_identifier(identifier_raw)
    if not channel or not otp_code:
        return jsonify({"error": "identifier and otp_code are required."}), 400

    check = repo.verify_otp_challenge(normalized, otp_code, max_attempts=Config.OTP_MAX_ATTEMPTS)
    if not check["ok"]:
        return jsonify({"error": check["error"]}), 400

    ch = check["challenge"]
    user = repo.get_or_create_otp_user(
        channel=ch["channel"],
        identifier=ch["identifier"],
        full_name=ch.get("full_name") or "",
        preferred_language=ch.get("preferred_language") or "ta",
    )
    _start_user_session(user)
    repo.log_audit(user["id"], f"OTP_LOGIN_{channel.upper()}", "user", user["id"])
    return jsonify({"user": user, "verified": True}), 200
