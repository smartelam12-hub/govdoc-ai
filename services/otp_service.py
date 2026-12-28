"""OTP Generation, Validation & Email/Mobile Delivery Service."""
import hashlib
import json
import re
import secrets
import smtplib
import urllib.error
import urllib.request
from email.message import EmailMessage
from typing import Tuple, Dict, Any

from config import Config

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
_PHONE_DIGITS_RE = re.compile(r"\D")


def classify_identifier(raw: str) -> Tuple[str, str]:
    """
    Detect whether user entered an email/Gmail address or a mobile number.
    Returns (channel, normalized_value) where channel in {'email', 'phone', ''}.
    """
    text = (raw or "").strip()
    if not text:
        return "", ""

    if "@" in text:
        if _EMAIL_RE.match(text):
            return "email", text.lower()
        return "", ""

    digits = _PHONE_DIGITS_RE.sub("", text)
    # Normalize 10-digit Indian mobile numbers or 91XXXXXXXXXX
    if len(digits) == 10 and digits[0] in "6789":
        return "phone", f"+91{digits}"
    if len(digits) == 12 and digits.startswith("91") and digits[2] in "6789":
        return "phone", f"+{digits}"
    if 10 <= len(digits) <= 15:
        return "phone", f"+{digits}"

    return "", ""


def generate_otp_code(length: int = 6) -> str:
    """Generate a cryptographically secure numeric OTP."""
    return "".join(str(secrets.randbelow(10)) for _ in range(length))


def hash_otp(code: str, identifier: str) -> str:
    """Store only a salted SHA-256 hash of the OTP in the database."""
    payload = f"{identifier.lower()}:{code}:{Config.SECRET_KEY}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def verify_otp_hash(code: str, identifier: str, expected_hash: str) -> bool:
    actual = hash_otp((code or "").strip(), identifier)
    return secrets.compare_digest(actual, expected_hash or "")


def _otp_body(code: str) -> str:
    return (
        f"Your GovDoc AI one-time verification code is: {code}\n\n"
        f"This code expires in {Config.OTP_EXPIRY_MINUTES} minutes.\n"
        "Do not share this code with anyone.\n\n"
        f"உங்கள் GovDoc AI சரிபார்ப்பு OTP எண்: {code}\n"
        f"இந்த எண் {Config.OTP_EXPIRY_MINUTES} நிமிடங்களில் காலாவதியாகும்."
    )


def _send_via_brevo(destination: str, code: str) -> Tuple[bool, str]:
    payload = json.dumps({
        "sender": {"name": "GovDoc AI", "email": Config.BREVO_SENDER_EMAIL},
        "to": [{"email": destination}],
        "subject": f"GovDoc AI Verification Code: {code}",
        "textContent": _otp_body(code),
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=payload,
        method="POST",
        headers={
            "api-key": Config.BREVO_API_KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if 200 <= resp.status < 300:
                return True, ""
            return False, f"Brevo HTTP {resp.status}"
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")[:200]
        return False, f"Brevo HTTP {exc.code}: {detail}"
    except Exception as exc:
        return False, f"Brevo error: {exc}"


def _send_via_resend(destination: str, code: str) -> Tuple[bool, str]:
    payload = json.dumps({
        "from": Config.RESEND_FROM,
        "to": [destination],
        "subject": f"GovDoc AI Verification Code: {code}",
        "text": _otp_body(code),
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.resend.com/emails",
        data=payload,
        method="POST",
        headers={
            "Authorization": f"Bearer {Config.RESEND_API_KEY}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if 200 <= resp.status < 300:
                return True, ""
            return False, f"Resend HTTP {resp.status}"
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")[:200]
        return False, f"Resend HTTP {exc.code}: {detail}"
    except Exception as exc:
        return False, f"Resend error: {exc}"


def send_otp(channel: str, destination: str, code: str) -> Dict[str, Any]:
    """
    Deliver OTP via:
      1. Brevo HTTPS API (port 443 — works on Render Free Tier)
      2. Resend HTTPS API (port 443 — works on Render Free Tier)
      3. Gmail SMTP (port 587 — works locally)
      4. Local demo_mode fallback when no provider succeeds
    """
    if channel == "email":
        last_error = ""

        # 1. Brevo HTTPS API (recommended for Render Free Tier)
        if Config.brevo_configured():
            ok, err = _send_via_brevo(destination, code)
            if ok:
                return {
                    "sent": True,
                    "delivery": "brevo_api",
                    "demo_mode": False,
                    "message": f"OTP sent to {destination}. Please check your inbox (and spam folder).",
                }
            last_error = err

        # 2. Resend HTTPS API (alternative for Render Free Tier)
        if Config.resend_configured():
            ok, err = _send_via_resend(destination, code)
            if ok:
                return {
                    "sent": True,
                    "delivery": "resend_api",
                    "demo_mode": False,
                    "message": f"OTP sent to {destination}. Please check your inbox (and spam folder).",
                }
            last_error = err

        # 3. Gmail SMTP (works locally; Render Free blocks outbound port 587)
        if Config.smtp_configured():
            try:
                msg = EmailMessage()
                msg["Subject"] = f"GovDoc AI Verification Code: {code}"
                msg["From"] = Config.SMTP_FROM or Config.SMTP_USER
                msg["To"] = destination
                msg.set_content(_otp_body(code))
                with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT, timeout=10) as server:
                    server.starttls()
                    server.login(Config.SMTP_USER, Config.SMTP_PASS)
                    server.send_message(msg)
                return {
                    "sent": True,
                    "delivery": "smtp_email",
                    "demo_mode": False,
                    "message": f"OTP sent to {destination}. Please check your inbox (and spam folder).",
                }
            except Exception as exc:
                last_error = f"SMTP error: {exc}"

        if last_error:
            return {
                "sent": False,
                "delivery": "email_error",
                "demo_mode": True,
                "demo_code": code,
                "message": f"Email delivery failed ({last_error}). Showing code so you can continue.",
            }

    if channel == "phone":
        return {
            "sent": True,
            "delivery": "demo_sms",
            "demo_mode": True,
            "demo_code": code,
            "message": (
                f"SMS OTP generated for {destination}. "
                "Configure a live SMS provider (e.g. Supabase Phone Auth / Twilio) for real SMS delivery."
            ),
        }

    return {
        "sent": True,
        "delivery": "demo_email",
        "demo_mode": True,
        "demo_code": code,
        "message": (
            f"Email OTP generated for {destination}. "
            "Configure SMTP_USER and SMTP_PASS (Gmail App Password) in .env to send real emails."
        ),
    }
