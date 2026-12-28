"""Unified Data Repository for GovDoc AI.

Supports:
  1. Cloud Mode: Supabase PostgreSQL + Supabase Auth + Private Storage (when .env configured)
  2. Local Mode: SQLite + PBKDF2 Auth + Private Local Filesystem (zero-config out of the box)

Both modes expose the exact same Python interface so routes and AI modules stay identical.
"""
import json
import sqlite3
import uuid
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional

from config import Config
from services.security_service import hash_password, verify_password
from services.storage_service import StorageService
from services.otp_service import hash_otp, verify_otp_hash

try:
    from supabase import create_client
except ImportError:  # pragma: no cover
    create_client = None


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


_SEED_SERVICES = [
    {
        "code": "scholarship",
        "service_name": "Post-Matric Scholarship",
        "service_name_ta": "கல்வி உதவித்தொகை (Scholarship)",
        "description": "Verify identity, community, income, marks, bank passbook and photo for TN scholarship applications.",
        "description_ta": "தமிழ்நாடு மாணவர் கல்வி உதவித்தொகை விண்ணப்பத்திற்கான அனைத்து ஆவணங்களையும் சரிபார்க்கவும்.",
        "max_income_limit": 250000,
        "required_documents": [
            ("aadhaar_card", "Aadhaar Card", "ஆதார் அட்டை", 1, {"required_fields": ["name", "dob"]}),
            ("community_certificate", "Community Certificate", "சாதிச் சான்றிதழ்", 1, {"required_fields": ["name", "certificate_number", "community"]}),
            ("income_certificate", "Income Certificate", "வருமானச் சான்றிதழ்", 1, {"required_fields": ["name", "certificate_number", "annual_income", "issue_date"], "max_age_days": 365, "max_income": 250000}),
            ("mark_sheet", "Academic Mark Sheet", "மதிப்பெண் பட்டியல்", 1, {"required_fields": ["name", "percentage"]}),
            ("bank_passbook", "Bank Passbook", "வங்கி கணக்கு புத்தகம்", 1, {"required_fields": ["name", "account_number", "ifsc_code"]}),
            ("photograph", "Passport-Size Photograph", "பாஸ்போர்ட் அளவு புகைப்படம்", 1, {"required_fields": []}),
        ],
    },
    {
        "code": "income_certificate",
        "service_name": "Income Certificate",
        "service_name_ta": "வருமானச் சான்றிதழ்",
        "description": "Check Aadhaar, ration card, income proof and photograph for TN e-Sevai income certificate.",
        "description_ta": "வருமானச் சான்றிதழ் விண்ணப்பத்திற்கான அடையாளம், முகவரி மற்றும் வருமான ஆதாரங்களைச் சரிபார்க்கவும்.",
        "max_income_limit": None,
        "required_documents": [
            ("aadhaar_card", "Aadhaar Card", "ஆதார் அட்டை", 1, {"required_fields": ["name", "dob"]}),
            ("ration_card", "Smart Ration Card / Address Proof", "குடும்ப அட்டை / முகவரிச் சான்று", 1, {"required_fields": ["name", "district"]}),
            ("salary_slip", "Income / Salary Proof", "வருமான / சம்பளச் சான்று", 1, {"required_fields": ["name", "annual_income"]}),
            ("photograph", "Passport-Size Photograph", "பாஸ்போர்ட் அளவு புகைப்படம்", 1, {"required_fields": []}),
        ],
    },
    {
        "code": "community_certificate",
        "service_name": "Community Certificate",
        "service_name_ta": "சாதிச் சான்றிதழ்",
        "description": "Verify applicant identity, transfer certificate, parent community proof and address records.",
        "description_ta": "சாதிச் சான்றிதழ் விண்ணப்பத்திற்கான அடையாளம் மற்றும் பெற்றோர் சாதி ஆதாரங்களைச் சரிபார்க்கவும்.",
        "max_income_limit": None,
        "required_documents": [
            ("aadhaar_card", "Aadhaar Card", "ஆதார் அட்டை", 1, {"required_fields": ["name", "dob"]}),
            ("transfer_certificate", "Transfer Certificate (TC)", "மாற்றுச் சான்றிதழ்", 1, {"required_fields": ["name", "dob"]}),
            ("community_certificate", "Parent Community Certificate", "பெற்றோர் சாதிச் சான்றிதழ்", 1, {"required_fields": ["name", "community", "certificate_number"]}),
            ("ration_card", "Smart Ration Card / Address Proof", "குடும்ப அட்டை / முகவரிச் சான்று", 1, {"required_fields": ["name", "district"]}),
            ("photograph", "Passport-Size Photograph", "பாஸ்போர்ட் அளவு புகைப்படம்", 1, {"required_fields": []}),
        ],
    },
    {
        "code": "nativity_certificate",
        "service_name": "Nativity Certificate",
        "service_name_ta": "வசிப்பிடச் சான்றிதழ்",
        "description": "Check birth, school transfer certificate and long-term Tamil Nadu residence proof.",
        "description_ta": "வசிப்பிடச் சான்றிதழ் விண்ணப்பத்திற்கான பிறப்பு மற்றும் கல்வி ஆதாரங்களைச் சரிபார்க்கவும்.",
        "max_income_limit": None,
        "required_documents": [
            ("aadhaar_card", "Aadhaar Card", "ஆதார் அட்டை", 1, {"required_fields": ["name", "dob"]}),
            ("transfer_certificate", "School Transfer / Bonafide Certificate", "மாற்றுச் சான்றிதழ் / படிப்புச் சான்று", 1, {"required_fields": ["name"]}),
            ("ration_card", "Smart Ration Card / Residence Proof", "குடும்ப அட்டை / வசிப்பிடச் சான்று", 1, {"required_fields": ["name", "district"]}),
            ("photograph", "Passport-Size Photograph", "பாஸ்போர்ட் அளவு புகைப்படம்", 1, {"required_fields": []}),
        ],
    },
    {
        "code": "first_graduate",
        "service_name": "First Graduate Certificate",
        "service_name_ta": "முதல் பட்டதாரிச் சான்றிதழ்",
        "description": "Verify student identity, transfer certificate, mark sheet and family ration card.",
        "description_ta": "முதல் பட்டதாரிச் சான்றிதழ் விண்ணப்பத்திற்கான மாணவர் மற்றும் குடும்ப ஆவணங்களைச் சரிபார்க்கவும்.",
        "max_income_limit": None,
        "required_documents": [
            ("aadhaar_card", "Aadhaar Card", "ஆதார் அட்டை", 1, {"required_fields": ["name", "dob"]}),
            ("transfer_certificate", "Transfer Certificate (TC)", "மாற்றுச் சான்றிதழ்", 1, {"required_fields": ["name"]}),
            ("mark_sheet", "Academic Mark Sheet", "மதிப்பெண் பட்டியல்", 1, {"required_fields": ["name", "percentage"]}),
            ("ration_card", "Smart Ration Card", "குடும்ப அட்டை", 1, {"required_fields": ["name", "district"]}),
            ("photograph", "Passport-Size Photograph", "பாஸ்போர்ட் அளவு புகைப்படம்", 1, {"required_fields": []}),
        ],
    },
]


class GovDocRepository:
    def __init__(self):
        Config.ensure_dirs()
        self.mode = "local"
        self.supabase = None
        self.supabase_admin = None

        if Config.use_supabase() and create_client is not None:
            try:
                self.supabase = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
                if Config.SUPABASE_SERVICE_ROLE_KEY:
                    self.supabase_admin = create_client(
                        Config.SUPABASE_URL, Config.SUPABASE_SERVICE_ROLE_KEY
                    )
                # Probe that schema.sql has actually been applied in Supabase
                (self.supabase_admin or self.supabase).table("application_types").select("id").limit(1).execute()
                self.mode = "supabase"
                self.schema_missing = False
            except Exception as exc:
                self.mode = "local"
                self.supabase = None
                self.supabase_admin = None
                self.schema_missing = "PGRST205" in str(exc) or "application_types" in str(exc)
        else:
            self.schema_missing = False

        self.storage = StorageService(self.supabase_admin or self.supabase if self.mode == "supabase" else None)
        self.db_path = Config.LOCAL_DB_PATH
        if self.mode == "local":
            self._init_sqlite()

    # ------------------------------------------------------------------
    # SQLite schema & seeding (mirrors supabase/schema.sql 1:1)
    # ------------------------------------------------------------------
    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_sqlite(self) -> None:
        with self._conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS profiles (
                    id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    phone TEXT,
                    preferred_language TEXT NOT NULL DEFAULT 'ta',
                    role TEXT NOT NULL DEFAULT 'citizen',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS application_types (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT UNIQUE NOT NULL,
                    service_name TEXT NOT NULL,
                    service_name_ta TEXT NOT NULL,
                    description TEXT,
                    description_ta TEXT,
                    max_income_limit REAL,
                    active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS required_documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    application_type_id INTEGER NOT NULL REFERENCES application_types(id) ON DELETE CASCADE,
                    document_type TEXT NOT NULL,
                    display_name TEXT NOT NULL,
                    display_name_ta TEXT NOT NULL,
                    is_mandatory INTEGER NOT NULL DEFAULT 1,
                    validation_rules TEXT NOT NULL DEFAULT '{}',
                    UNIQUE(application_type_id, document_type)
                );
                CREATE TABLE IF NOT EXISTS applications (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                    application_type_id INTEGER NOT NULL REFERENCES application_types(id),
                    title TEXT,
                    status TEXT NOT NULL DEFAULT 'draft',
                    readiness_score REAL DEFAULT 0,
                    ai_summary_ta TEXT,
                    ai_summary_en TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY,
                    application_id TEXT NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
                    document_type TEXT NOT NULL,
                    original_filename TEXT NOT NULL,
                    mime_type TEXT NOT NULL,
                    file_size_bytes INTEGER NOT NULL,
                    storage_path TEXT NOT NULL,
                    file_hash TEXT NOT NULL,
                    ocr_engine TEXT,
                    ocr_status TEXT NOT NULL DEFAULT 'pending',
                    raw_text TEXT,
                    avg_confidence REAL DEFAULT 0,
                    uploaded_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS extracted_fields (
                    id TEXT PRIMARY KEY,
                    document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
                    field_name TEXT NOT NULL,
                    field_value TEXT,
                    confidence REAL DEFAULT 0,
                    manually_corrected INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    UNIQUE(document_id, field_name)
                );
                CREATE TABLE IF NOT EXISTS verification_results (
                    id TEXT PRIMARY KEY,
                    application_id TEXT NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
                    rule_id TEXT NOT NULL,
                    document_type TEXT,
                    field_name TEXT,
                    status TEXT NOT NULL,
                    issue_type TEXT,
                    severity TEXT NOT NULL DEFAULT 'info',
                    explanation_ta TEXT NOT NULL,
                    explanation_en TEXT NOT NULL,
                    details TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS checklist_items (
                    id TEXT PRIMARY KEY,
                    application_id TEXT NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
                    priority TEXT NOT NULL DEFAULT 'medium',
                    task_description_en TEXT NOT NULL,
                    task_description_ta TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    action TEXT NOT NULL,
                    resource_type TEXT NOT NULL,
                    resource_id TEXT,
                    metadata TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS otp_codes (
                    id TEXT PRIMARY KEY,
                    identifier TEXT NOT NULL,
                    channel TEXT NOT NULL,
                    purpose TEXT NOT NULL DEFAULT 'login',
                    code_hash TEXT NOT NULL,
                    full_name TEXT,
                    preferred_language TEXT NOT NULL DEFAULT 'ta',
                    attempts INTEGER NOT NULL DEFAULT 0,
                    verified INTEGER NOT NULL DEFAULT 0,
                    expires_at TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
            """)

            # Seed services
            for svc in _SEED_SERVICES:
                conn.execute(
                    """INSERT OR IGNORE INTO application_types
                       (code, service_name, service_name_ta, description, description_ta, max_income_limit, active, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, 1, ?)""",
                    (
                        svc["code"],
                        svc["service_name"],
                        svc["service_name_ta"],
                        svc["description"],
                        svc["description_ta"],
                        svc["max_income_limit"],
                        _now_iso(),
                    ),
                )
                row = conn.execute("SELECT id FROM application_types WHERE code = ?", (svc["code"],)).fetchone()
                app_type_id = row["id"]
                for dtype, en, ta, mand, rules in svc["required_documents"]:
                    conn.execute(
                        """INSERT OR IGNORE INTO required_documents
                           (application_type_id, document_type, display_name, display_name_ta, is_mandatory, validation_rules)
                           VALUES (?, ?, ?, ?, ?, ?)""",
                        (app_type_id, dtype, en, ta, mand, json.dumps(rules)),
                    )

            # Seed demo citizen & admin accounts
            if not conn.execute("SELECT 1 FROM profiles WHERE email = ?", ("student@govdoc.demo",)).fetchone():
                conn.execute(
                    """INSERT INTO profiles (id, full_name, email, password_hash, phone, preferred_language, role, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        str(uuid.uuid4()),
                        "Arun Kumar (Demo Student)",
                        "student@govdoc.demo",
                        hash_password("Demo@1234"),
                        "0000000000",
                        "ta",
                        "citizen",
                        _now_iso(),
                    ),
                )
            if not conn.execute("SELECT 1 FROM profiles WHERE email = ?", ("admin@govdoc.demo",)).fetchone():
                conn.execute(
                    """INSERT INTO profiles (id, full_name, email, password_hash, phone, preferred_language, role, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        str(uuid.uuid4()),
                        "GovDoc Admin",
                        "admin@govdoc.demo",
                        hash_password("Admin@1234"),
                        "0000000000",
                        "en",
                        "admin",
                        _now_iso(),
                    ),
                )

    def _sb(self):
        return self.supabase_admin or self.supabase

    # ------------------------------------------------------------------
    # Authentication & Profiles
    # ------------------------------------------------------------------
    def register_user(self, full_name: str, email: str, password: str, phone: str = "", lang: str = "ta") -> Dict[str, Any]:
        email = email.strip().lower()
        if self.mode == "supabase":
            auth_resp = self.supabase.auth.sign_up({"email": email, "password": password})
            if not auth_resp.user:
                raise ValueError("Unable to register user with Supabase Auth.")
            uid = auth_resp.user.id
            profile = {
                "id": uid,
                "full_name": full_name.strip(),
                "email": email,
                "phone": phone.strip(),
                "preferred_language": lang if lang in ("ta", "en") else "ta",
                "role": "citizen",
            }
            self._sb().table("profiles").insert(profile).execute()
            return profile

        with self._conn() as conn:
            if conn.execute("SELECT 1 FROM profiles WHERE email = ?", (email,)).fetchone():
                raise ValueError("An account with this email already exists.")
            uid = str(uuid.uuid4())
            conn.execute(
                """INSERT INTO profiles (id, full_name, email, password_hash, phone, preferred_language, role, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, 'citizen', ?)""",
                (uid, full_name.strip(), email, hash_password(password), phone.strip(), lang if lang in ("ta", "en") else "ta", _now_iso()),
            )
            return dict(conn.execute("SELECT id, full_name, email, phone, preferred_language, role FROM profiles WHERE id = ?", (uid,)).fetchone())

    def authenticate_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        email = email.strip().lower()
        if self.mode == "supabase":
            try:
                auth_resp = self.supabase.auth.sign_in_with_password({"email": email, "password": password})
                if not auth_resp.user:
                    return None
                res = self._sb().table("profiles").select("id,full_name,email,phone,preferred_language,role").eq("id", auth_resp.user.id).single().execute()
                return res.data
            except Exception:
                return None

        with self._conn() as conn:
            row = conn.execute("SELECT * FROM profiles WHERE email = ?", (email,)).fetchone()
            if not row or not verify_password(password, row["password_hash"]):
                return None
            return {
                "id": row["id"],
                "full_name": row["full_name"],
                "email": row["email"],
                "phone": row["phone"],
                "preferred_language": row["preferred_language"],
                "role": row["role"],
            }

    def update_user_language(self, user_id: str, lang: str) -> None:
        if lang not in ("ta", "en"):
            return
        if self.mode == "supabase":
            self._sb().table("profiles").update({"preferred_language": lang}).eq("id", user_id).execute()
            return
        with self._conn() as conn:
            conn.execute("UPDATE profiles SET preferred_language = ? WHERE id = ?", (lang, user_id))

    def get_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("profiles").select("id,full_name,email,phone,preferred_language,role,created_at").eq("id", user_id).execute()
            return res.data[0] if res.data else None
        with self._conn() as conn:
            row = conn.execute("SELECT id, full_name, email, phone, preferred_language, role, created_at FROM profiles WHERE id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    # ------------------------------------------------------------------
    # OTP Verification & Direct Gmail / Mobile Login
    # ------------------------------------------------------------------
    def create_otp_challenge(
        self,
        identifier: str,
        channel: str,
        code: str,
        *,
        purpose: str = "login",
        full_name: str = "",
        preferred_language: str = "ta",
        expiry_minutes: int = 5,
    ) -> str:
        challenge_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        expires = (now + timedelta(minutes=expiry_minutes)).isoformat()
        code_hash = hash_otp(code, identifier)

        if self.mode == "supabase":
            self._sb().table("otp_codes").insert({
                "id": challenge_id,
                "identifier": identifier,
                "channel": channel,
                "purpose": purpose,
                "code_hash": code_hash,
                "full_name": full_name.strip() or None,
                "preferred_language": preferred_language if preferred_language in ("ta", "en") else "ta",
                "attempts": 0,
                "verified": False,
                "expires_at": expires,
            }).execute()
            return challenge_id

        with self._conn() as conn:
            # Invalidate any older unverified OTPs for the same identifier
            conn.execute("DELETE FROM otp_codes WHERE identifier = ? AND verified = 0", (identifier,))
            conn.execute(
                """INSERT INTO otp_codes
                   (id, identifier, channel, purpose, code_hash, full_name, preferred_language, attempts, verified, expires_at, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?)""",
                (
                    challenge_id,
                    identifier,
                    channel,
                    purpose,
                    code_hash,
                    full_name.strip() or None,
                    preferred_language if preferred_language in ("ta", "en") else "ta",
                    expires,
                    now.isoformat(),
                ),
            )
        return challenge_id

    def verify_otp_challenge(
        self,
        identifier: str,
        code: str,
        max_attempts: int = 5,
    ) -> Dict[str, Any]:
        """Validate submitted 6-digit OTP against salted hash, expiry, and attempt limit."""
        now = datetime.now(timezone.utc)
        if self.mode == "supabase":
            rows = (
                self._sb().table("otp_codes")
                .select("*")
                .eq("identifier", identifier)
                .eq("verified", False)
                .order("created_at", desc=True)
                .limit(1)
                .execute()
                .data or []
            )
            if not rows:
                return {"ok": False, "error": "No active OTP found. Please request a new code."}
            row = rows[0]
            if row["attempts"] >= max_attempts:
                return {"ok": False, "error": "Too many wrong attempts. Please request a new OTP."}
            exp = datetime.fromisoformat(row["expires_at"].replace("Z", "+00:00"))
            if now > exp:
                return {"ok": False, "error": "OTP expired. Please request a new code."}
            if not verify_otp_hash(code, identifier, row["code_hash"]):
                self._sb().table("otp_codes").update({"attempts": row["attempts"] + 1}).eq("id", row["id"]).execute()
                return {"ok": False, "error": "Incorrect OTP code. Please try again."}
            self._sb().table("otp_codes").update({"verified": True}).eq("id", row["id"]).execute()
            return {"ok": True, "challenge": row}

        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM otp_codes WHERE identifier = ? AND verified = 0 ORDER BY created_at DESC LIMIT 1",
                (identifier,),
            ).fetchone()
            if not row:
                return {"ok": False, "error": "No active OTP found. Please request a new code."}
            row = dict(row)
            if row["attempts"] >= max_attempts:
                return {"ok": False, "error": "Too many wrong attempts. Please request a new OTP."}
            exp = datetime.fromisoformat(row["expires_at"])
            if exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            if now > exp:
                return {"ok": False, "error": "OTP expired. Please request a new code."}
            if not verify_otp_hash(code, identifier, row["code_hash"]):
                conn.execute("UPDATE otp_codes SET attempts = attempts + 1 WHERE id = ?", (row["id"],))
                return {"ok": False, "error": "Incorrect OTP code. Please try again."}
            conn.execute("UPDATE otp_codes SET verified = 1 WHERE id = ?", (row["id"],))
            return {"ok": True, "challenge": row}

    def get_or_create_otp_user(
        self,
        channel: str,
        identifier: str,
        full_name: str = "",
        preferred_language: str = "ta",
    ) -> Dict[str, Any]:
        """Find existing user by email/phone or create a new citizen account after OTP verification."""
        if channel == "email":
            email = identifier.lower()
            phone = ""
            display_name = full_name.strip() or email.split("@")[0].replace(".", " ").title()
        else:
            phone = identifier
            # Deterministic synthetic email placeholder for phone-only accounts (unique constraint safe)
            digits = "".join(ch for ch in phone if ch.isdigit())
            email = f"phone_{digits}@mobile.govdoc.local"
            display_name = full_name.strip() or f"Citizen {digits[-4:]}"

        if self.mode == "supabase":
            col = "email" if channel == "email" else "phone"
            val = email if channel == "email" else phone
            existing = self._sb().table("profiles").select("id,full_name,email,phone,preferred_language,role").eq(col, val).execute().data
            if existing:
                return existing[0]
            # Create via Supabase Auth admin or passwordless random secret
            rnd_pw = f"Otp!{uuid.uuid4().hex}"
            auth_resp = self.supabase.auth.sign_up({"email": email, "password": rnd_pw})
            uid = auth_resp.user.id if auth_resp.user else str(uuid.uuid4())
            profile = {
                "id": uid,
                "full_name": display_name,
                "email": email,
                "phone": phone,
                "preferred_language": preferred_language if preferred_language in ("ta", "en") else "ta",
                "role": "citizen",
            }
            self._sb().table("profiles").insert(profile).execute()
            return profile

        with self._conn() as conn:
            if channel == "email":
                row = conn.execute(
                    "SELECT id, full_name, email, phone, preferred_language, role FROM profiles WHERE lower(email) = ?",
                    (email,),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT id, full_name, email, phone, preferred_language, role FROM profiles WHERE phone = ? OR lower(email) = ?",
                    (phone, email),
                ).fetchone()
            if row:
                return dict(row)

            uid = str(uuid.uuid4())
            conn.execute(
                """INSERT INTO profiles (id, full_name, email, password_hash, phone, preferred_language, role, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, 'citizen', ?)""",
                (
                    uid,
                    display_name,
                    email,
                    hash_password(f"otp-{uuid.uuid4().hex}"),
                    phone,
                    preferred_language if preferred_language in ("ta", "en") else "ta",
                    _now_iso(),
                ),
            )
            return dict(
                conn.execute(
                    "SELECT id, full_name, email, phone, preferred_language, role FROM profiles WHERE id = ?",
                    (uid,),
                ).fetchone()
            )

    # ------------------------------------------------------------------
    # Government Services & Required Documents
    # ------------------------------------------------------------------
    def list_services(self, include_inactive: bool = False) -> List[Dict[str, Any]]:
        if self.mode == "supabase":
            q = self._sb().table("application_types").select("*")
            if not include_inactive:
                q = q.eq("active", True)
            services = q.order("id").execute().data or []
            for s in services:
                s["required_documents"] = self.get_required_documents(s["id"])
            return services

        with self._conn() as conn:
            sql = "SELECT * FROM application_types" + ("" if include_inactive else " WHERE active = 1") + " ORDER BY id"
            services = [dict(r) for r in conn.execute(sql).fetchall()]
            for s in services:
                s["required_documents"] = self.get_required_documents(s["id"])
            return services

    def get_service(self, service_id: int) -> Optional[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("application_types").select("*").eq("id", service_id).execute()
            if not res.data:
                return None
            svc = res.data[0]
            svc["required_documents"] = self.get_required_documents(service_id)
            return svc
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM application_types WHERE id = ?", (service_id,)).fetchone()
            if not row:
                return None
            svc = dict(row)
            svc["required_documents"] = self.get_required_documents(service_id)
            return svc

    def get_required_documents(self, service_id: int) -> List[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("required_documents").select("*").eq("application_type_id", service_id).order("id").execute()
            return res.data or []
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM required_documents WHERE application_type_id = ? ORDER BY id",
                (service_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                try:
                    d["validation_rules"] = json.loads(d.get("validation_rules") or "{}")
                except Exception:
                    d["validation_rules"] = {}
                d["is_mandatory"] = bool(d["is_mandatory"])
                out.append(d)
            return out

    # ------------------------------------------------------------------
    # Applications (strictly ownership-scoped)
    # ------------------------------------------------------------------
    def create_application(self, user_id: str, service_id: int, title: str = "") -> Dict[str, Any]:
        svc = self.get_service(service_id)
        if not svc:
            raise ValueError("Invalid government service selected.")
        title = title.strip() or f"{svc['service_name']} Application"
        now = _now_iso()
        if self.mode == "supabase":
            res = self._sb().table("applications").insert({
                "user_id": user_id,
                "application_type_id": service_id,
                "title": title,
                "status": "draft",
                "readiness_score": 0,
            }).execute()
            return res.data[0]

        app_id = str(uuid.uuid4())
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO applications (id, user_id, application_type_id, title, status, readiness_score, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 'draft', 0, ?, ?)""",
                (app_id, user_id, service_id, title, now, now),
            )
            return dict(conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone())

    def list_user_applications(self, user_id: str) -> List[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("applications").select("*, application_types(service_name, service_name_ta, code)").eq("user_id", user_id).order("created_at", desc=True).execute()
            out = []
            for row in res.data or []:
                at = row.pop("application_types", {}) or {}
                row["service_name"] = at.get("service_name", "")
                row["service_name_ta"] = at.get("service_name_ta", "")
                row["service_code"] = at.get("code", "")
                row["doc_count"] = len(self.list_documents(row["id"]))
                out.append(row)
            return out

        with self._conn() as conn:
            rows = conn.execute(
                """SELECT a.*, t.service_name, t.service_name_ta, t.code AS service_code,
                          (SELECT COUNT(*) FROM documents d WHERE d.application_id = a.id) AS doc_count,
                          (SELECT COUNT(*) FROM verification_results v WHERE v.application_id = a.id AND v.severity = 'error') AS error_count,
                          (SELECT COUNT(*) FROM checklist_items c WHERE c.application_id = a.id AND c.completed = 0) AS pending_tasks
                   FROM applications a
                   JOIN application_types t ON t.id = a.application_type_id
                   WHERE a.user_id = ?
                   ORDER BY a.created_at DESC""",
                (user_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_application_for_user(self, app_id: str, user_id: str, is_admin: bool = False) -> Optional[Dict[str, Any]]:
        if self.mode == "supabase":
            q = self._sb().table("applications").select("*").eq("id", app_id)
            if not is_admin:
                q = q.eq("user_id", user_id)
            res = q.execute()
            return res.data[0] if res.data else None

        with self._conn() as conn:
            if is_admin:
                row = conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
            else:
                row = conn.execute("SELECT * FROM applications WHERE id = ? AND user_id = ?", (app_id, user_id)).fetchone()
            return dict(row) if row else None

    def update_application_summary(self, app_id: str, status: str, readiness_score: float, summary_ta: str, summary_en: str) -> None:
        if self.mode == "supabase":
            self._sb().table("applications").update({
                "status": status,
                "readiness_score": readiness_score,
                "ai_summary_ta": summary_ta,
                "ai_summary_en": summary_en,
                "updated_at": _now_iso(),
            }).eq("id", app_id).execute()
            return
        with self._conn() as conn:
            conn.execute(
                """UPDATE applications
                   SET status = ?, readiness_score = ?, ai_summary_ta = ?, ai_summary_en = ?, updated_at = ?
                   WHERE id = ?""",
                (status, readiness_score, summary_ta, summary_en, _now_iso(), app_id),
            )

    def delete_application(self, app_id: str, user_id: str) -> bool:
        app = self.get_application_for_user(app_id, user_id)
        if not app:
            return False
        for d in self.list_documents(app_id):
            self.storage.delete_file(d["storage_path"])
        if self.mode == "supabase":
            self._sb().table("applications").delete().eq("id", app_id).eq("user_id", user_id).execute()
            return True
        with self._conn() as conn:
            conn.execute("DELETE FROM applications WHERE id = ? AND user_id = ?", (app_id, user_id))
            return True

    # ------------------------------------------------------------------
    # Documents & Extracted Fields
    # ------------------------------------------------------------------
    def add_document(self, record: Dict[str, Any]) -> Dict[str, Any]:
        if self.mode == "supabase":
            res = self._sb().table("documents").insert(record).execute()
            return res.data[0]
        doc_id = record.get("id") or str(uuid.uuid4())
        with self._conn() as conn:
            # Replace previous document in the same slot for this application
            conn.execute(
                "DELETE FROM documents WHERE application_id = ? AND document_type = ?",
                (record["application_id"], record["document_type"]),
            )
            conn.execute(
                """INSERT INTO documents
                   (id, application_id, document_type, original_filename, mime_type, file_size_bytes,
                    storage_path, file_hash, ocr_engine, ocr_status, raw_text, avg_confidence, uploaded_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    doc_id,
                    record["application_id"],
                    record["document_type"],
                    record["original_filename"],
                    record["mime_type"],
                    record["file_size_bytes"],
                    record["storage_path"],
                    record["file_hash"],
                    record.get("ocr_engine", ""),
                    record.get("ocr_status", "pending"),
                    record.get("raw_text", ""),
                    record.get("avg_confidence", 0.0),
                    _now_iso(),
                ),
            )
            return dict(conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone())

    def list_documents(self, app_id: str) -> List[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("documents").select("*").eq("application_id", app_id).order("uploaded_at").execute()
            return res.data or []
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM documents WHERE application_id = ? ORDER BY uploaded_at", (app_id,)).fetchall()
            return [dict(r) for r in rows]

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("documents").select("*").eq("id", doc_id).execute()
            return res.data[0] if res.data else None
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
            return dict(row) if row else None

    def replace_extracted_fields(self, doc_id: str, fields: Dict[str, Dict[str, Any]], manually_corrected: bool = False) -> None:
        if self.mode == "supabase":
            self._sb().table("extracted_fields").delete().eq("document_id", doc_id).execute()
            rows = [
                {
                    "document_id": doc_id,
                    "field_name": k,
                    "field_value": str(v.get("value", "")),
                    "confidence": float(v.get("confidence", 0)),
                    "manually_corrected": manually_corrected,
                }
                for k, v in fields.items()
            ]
            if rows:
                self._sb().table("extracted_fields").insert(rows).execute()
            return

        with self._conn() as conn:
            conn.execute("DELETE FROM extracted_fields WHERE document_id = ?", (doc_id,))
            for k, v in fields.items():
                conn.execute(
                    """INSERT INTO extracted_fields
                       (id, document_id, field_name, field_value, confidence, manually_corrected, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        str(uuid.uuid4()),
                        doc_id,
                        k,
                        str(v.get("value", "")),
                        float(v.get("confidence", 0)),
                        1 if manually_corrected else 0,
                        _now_iso(),
                    ),
                )

    def upsert_extracted_field(self, doc_id: str, field_name: str, field_value: str, confidence: float = 100.0, manually_corrected: bool = True) -> None:
        if self.mode == "supabase":
            self._sb().table("extracted_fields").upsert({
                "document_id": doc_id,
                "field_name": field_name,
                "field_value": field_value,
                "confidence": confidence,
                "manually_corrected": manually_corrected,
            }, on_conflict="document_id,field_name").execute()
            self._sb().table("documents").update({"ocr_status": "manual_edited"}).eq("id", doc_id).execute()
            return

        with self._conn() as conn:
            conn.execute(
                """INSERT INTO extracted_fields (id, document_id, field_name, field_value, confidence, manually_corrected, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(document_id, field_name) DO UPDATE SET
                     field_value = excluded.field_value,
                     confidence = excluded.confidence,
                     manually_corrected = excluded.manually_corrected""",
                (str(uuid.uuid4()), doc_id, field_name, field_value, confidence, 1 if manually_corrected else 0, _now_iso()),
            )
            conn.execute("UPDATE documents SET ocr_status = 'manual_edited' WHERE id = ?", (doc_id,))

    def get_fields_by_app(self, app_id: str) -> Dict[str, Dict[str, Dict[str, Any]]]:
        docs = self.list_documents(app_id)
        out: Dict[str, Dict[str, Dict[str, Any]]] = {}
        for d in docs:
            if self.mode == "supabase":
                rows = self._sb().table("extracted_fields").select("*").eq("document_id", d["id"]).execute().data or []
            else:
                with self._conn() as conn:
                    rows = [dict(r) for r in conn.execute("SELECT * FROM extracted_fields WHERE document_id = ?", (d["id"],)).fetchall()]
            out[d["id"]] = {
                r["field_name"]: {
                    "value": r["field_value"],
                    "confidence": float(r["confidence"] or 0),
                    "manually_corrected": bool(r["manually_corrected"]),
                }
                for r in rows
            }
        return out

    # ------------------------------------------------------------------
    # Verification Results & Checklist
    # ------------------------------------------------------------------
    def replace_verification_results(self, app_id: str, results: List[Dict[str, Any]]) -> None:
        if self.mode == "supabase":
            self._sb().table("verification_results").delete().eq("application_id", app_id).execute()
            if results:
                payload = [{**r, "application_id": app_id} for r in results]
                self._sb().table("verification_results").insert(payload).execute()
            return

        with self._conn() as conn:
            conn.execute("DELETE FROM verification_results WHERE application_id = ?", (app_id,))
            for r in results:
                conn.execute(
                    """INSERT INTO verification_results
                       (id, application_id, rule_id, document_type, field_name, status, issue_type,
                        severity, explanation_ta, explanation_en, details, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        str(uuid.uuid4()),
                        app_id,
                        r.get("rule_id", ""),
                        r.get("document_type"),
                        r.get("field_name"),
                        r.get("status", "REVIEW"),
                        r.get("issue_type"),
                        r.get("severity", "info"),
                        r.get("explanation_ta", ""),
                        r.get("explanation_en", ""),
                        json.dumps(r.get("details", {})),
                        _now_iso(),
                    ),
                )

    def get_verification_results(self, app_id: str) -> List[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("verification_results").select("*").eq("application_id", app_id).order("created_at").execute()
            return res.data or []
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM verification_results WHERE application_id = ? ORDER BY rule_id, id", (app_id,)).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                try:
                    d["details"] = json.loads(d.get("details") or "{}")
                except Exception:
                    d["details"] = {}
                out.append(d)
            return out

    def replace_checklist(self, app_id: str, items: List[Dict[str, Any]]) -> None:
        if self.mode == "supabase":
            self._sb().table("checklist_items").delete().eq("application_id", app_id).execute()
            if items:
                payload = [{**i, "application_id": app_id} for i in items]
                self._sb().table("checklist_items").insert(payload).execute()
            return
        with self._conn() as conn:
            conn.execute("DELETE FROM checklist_items WHERE application_id = ?", (app_id,))
            for item in items:
                conn.execute(
                    """INSERT INTO checklist_items
                       (id, application_id, priority, task_description_en, task_description_ta, completed, created_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        str(uuid.uuid4()),
                        app_id,
                        item.get("priority", "medium"),
                        item.get("task_description_en", ""),
                        item.get("task_description_ta", ""),
                        1 if item.get("completed") else 0,
                        _now_iso(),
                    ),
                )

    def get_checklist(self, app_id: str) -> List[Dict[str, Any]]:
        if self.mode == "supabase":
            res = self._sb().table("checklist_items").select("*").eq("application_id", app_id).order("created_at").execute()
            return res.data or []
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM checklist_items WHERE application_id = ? ORDER BY created_at", (app_id,)).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["completed"] = bool(d["completed"])
                out.append(d)
            return out

    def toggle_checklist_item(self, item_id: str, app_id: str, completed: bool) -> bool:
        if self.mode == "supabase":
            res = self._sb().table("checklist_items").update({"completed": completed}).eq("id", item_id).eq("application_id", app_id).execute()
            return bool(res.data)
        with self._conn() as conn:
            cur = conn.execute(
                "UPDATE checklist_items SET completed = ? WHERE id = ? AND application_id = ?",
                (1 if completed else 0, item_id, app_id),
            )
            return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Admin & Audit Logs
    # ------------------------------------------------------------------
    def log_audit(self, user_id: Optional[str], action: str, resource_type: str, resource_id: str = "", metadata: dict | None = None) -> None:
        meta = json.dumps(metadata or {})
        if self.mode == "supabase":
            try:
                self._sb().table("audit_logs").insert({
                    "user_id": user_id,
                    "action": action,
                    "resource_type": resource_type,
                    "resource_id": resource_id,
                    "metadata": metadata or {},
                }).execute()
            except Exception:
                pass
            return
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO audit_logs (user_id, action, resource_type, resource_id, metadata, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, action, resource_type, resource_id, meta, _now_iso()),
            )

    def get_admin_overview(self) -> Dict[str, Any]:
        if self.mode == "supabase":
            apps = self._sb().table("applications").select("id,status,readiness_score,created_at,title").order("created_at", desc=True).limit(20).execute().data or []
            users = self._sb().table("profiles").select("id").execute().data or []
            docs = self._sb().table("documents").select("id").execute().data or []
            logs = self._sb().table("audit_logs").select("*").order("created_at", desc=True).limit(25).execute().data or []
            return {
                "total_users": len(users),
                "total_applications": len(apps),
                "total_documents": len(docs),
                "recent_applications": apps,
                "recent_logs": logs,
                "services": self.list_services(include_inactive=True),
            }

        with self._conn() as conn:
            total_users = conn.execute("SELECT COUNT(*) FROM profiles").fetchone()[0]
            total_apps = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
            total_docs = conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            needs_corr = conn.execute("SELECT COUNT(*) FROM applications WHERE status = 'needs_correction'").fetchone()[0]
            verified = conn.execute("SELECT COUNT(*) FROM applications WHERE status = 'verified'").fetchone()[0]
            recent_apps = [dict(r) for r in conn.execute(
                """SELECT a.*, p.full_name AS applicant_name, t.service_name
                   FROM applications a
                   JOIN profiles p ON p.id = a.user_id
                   JOIN application_types t ON t.id = a.application_type_id
                   ORDER BY a.created_at DESC LIMIT 20"""
            ).fetchall()]
            recent_logs = [dict(r) for r in conn.execute(
                "SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 25"
            ).fetchall()]
            return {
                "total_users": total_users,
                "total_applications": total_apps,
                "total_documents": total_docs,
                "needs_correction": needs_corr,
                "verified": verified,
                "recent_applications": recent_apps,
                "recent_logs": recent_logs,
                "services": self.list_services(include_inactive=True),
            }

    def update_service_income_limit(self, service_id: int, max_income_limit: Optional[float]) -> None:
        if self.mode == "supabase":
            self._sb().table("application_types").update({"max_income_limit": max_income_limit}).eq("id", service_id).execute()
            return
        with self._conn() as conn:
            conn.execute("UPDATE application_types SET max_income_limit = ? WHERE id = ?", (max_income_limit, service_id))


repo = GovDocRepository()
