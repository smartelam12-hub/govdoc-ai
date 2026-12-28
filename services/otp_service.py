"""OTP Generation, Validation & Email/Mobile Delivery Service."""
import hashlib
import re
import secrets
import smtplib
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


def send_otp(channel: str, destination: str, code: str) -> Dict[str, Any]:
    """
    Deliver OTP via Gmail SMTP (for email) or SMS gateway.
    When SMTP/SMS credentials are not configured in .env, returns demo_mode=True
    with the OTP code so local academic testing still works end-to-end.
    """
    if channel == "email" and Config.smtp_configured():
        try:
            msg = EmailMessage()
            msg["Subject"] = f"GovDoc AI Verification Code: {code}"
            msg["From"] = Config.SMTP_FROM or Config.SMTP_USER
            msg["To"] = destination
            msg.set_content(
                f"Your GovDoc AI one-time verification code is: {code}\n\n"
                f"This code expires in {Config.OTP_EXPIRY_MINUTES} minutes.\n"
                "Do not share this code with anyone.\n\n"
                f"உங்கள் GovDoc AI சரிபார்ப்பு OTP எண்: {code}\n"
                f"இந்த எண் {Config.OTP_EXPIRY_MINUTES} நிமிடங்களில் காலாவதியாகும்."
            )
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
            return {
                "sent": False,
                "delivery": "smtp_error",
                "demo_mode": True,
                "demo_code": code,
                "message": f"SMTP send failed ({exc}). Showing local demo OTP so you can continue testing.",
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
