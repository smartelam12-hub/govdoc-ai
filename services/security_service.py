"""Security & File Validation Utilities.

Enforces:
  - Magic-byte file signature validation (PDF, PNG, JPEG)
  - SHA-256 hashing for duplicate document detection
  - Strict filename sanitization
  - Werkzeug PBKDF2 password hashing
  - Route authentication & authorization decorators
"""
import hashlib
import re
import uuid
from functools import wraps
from typing import Tuple
from flask import session, redirect, url_for, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash


_SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._\-]")

# Magic byte signatures for permitted formats
_MAGIC_SIGNATURES = {
    "pdf": (b"%PDF-",),
    "png": (b"\x89PNG\r\n\x1a\n",),
    "jpg": (b"\xff\xd8\xff",),
    "jpeg": (b"\xff\xd8\xff",),
}

_MIME_BY_EXT = {
    "pdf": "application/pdf",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
}


def hash_password(plain_password: str) -> str:
    return generate_password_hash(plain_password, method="pbkdf2:sha256", salt_length=16)


def verify_password(plain_password: str, hashed: str) -> bool:
    if not plain_password or not hashed:
        return False
    return check_password_hash(hashed, plain_password)


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sanitize_filename(original_name: str, ext: str) -> str:
    raw = (original_name or "document").replace("\\", "/").split("/")[-1]
    stem = raw.rsplit(".", 1)[0]
    base = _SAFE_NAME_RE.sub("_", stem).replace("..", "")
    base = base[:40].strip("_.") or "document"
    return f"{uuid.uuid4().hex[:12]}_{base}.{ext}"


def validate_uploaded_file(
    filename: str,
    file_bytes: bytes,
    allowed_extensions: set[str],
    max_size_bytes: int,
) -> Tuple[bool, str, str, str]:
    """
    Validate file extension, size, and actual magic-byte header.
    Returns (is_valid, error_message, ext, mime_type).
    """
    if not filename or "." not in filename:
        return False, "Invalid filename. Please upload a PDF, JPG, or PNG file.", "", ""

    ext = filename.rsplit(".", 1)[1].lower().strip()
    if ext not in allowed_extensions:
        return False, f"File type '.{ext}' is not supported. Allowed: PDF, JPG, PNG.", "", ""

    if not file_bytes:
        return False, "Uploaded file is empty.", "", ""

    if len(file_bytes) > max_size_bytes:
        limit_mb = round(max_size_bytes / (1024 * 1024), 1)
        return False, f"File exceeds the maximum allowed size of {limit_mb} MB.", "", ""

    expected_sigs = _MAGIC_SIGNATURES.get(ext, ())
    if not any(file_bytes.startswith(sig) for sig in expected_sigs):
        return (
            False,
            f"File content does not match a valid {ext.upper()} signature. Upload rejected for security.",
            "",
            "",
        )

    return True, "", ext, _MIME_BY_EXT.get(ext, "application/octet-stream")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required."}), 401
            return redirect(url_for("auth.login_page", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required."}), 401
            return redirect(url_for("auth.login_page", next=request.path))
        if session.get("role") != "admin":
            if request.path.startswith("/api/"):
                return jsonify({"error": "Admin privileges required."}), 403
            return redirect(url_for("applications.dashboard"))
        return view(*args, **kwargs)
    return wrapped
