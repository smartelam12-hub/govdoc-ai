"""Tamil & English Unicode Normalization, Fuzzy Matching, and Bilingual Helpers."""
import re
import unicodedata
from difflib import SequenceMatcher
from typing import Dict, Any

try:
    from rapidfuzz import fuzz
except ImportError:  # pragma: no cover
    fuzz = None


# Zero-width characters frequently introduced by copy-paste or Indic OCR
_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\ufeff]")
_PUNCT_RE = re.compile(r"[^\w\s\u0B80-\u0BFF]")
_RELATION_PREFIX_RE = re.compile(r"\b(s/o|d/o|w/o|c/o|mr\.?|mrs\.?|ms\.?|thiru|smt|selvi)\b", re.IGNORECASE)
_SPACE_RE = re.compile(r"\s+")

# Common Tamil script → rough Latin phonetic mapping for cross-script tolerance
_TAMIL_COMMON_NAMES = {
    "அருண்": "arun",
    "குமார்": "kumar",
    "கார்த்திக்": "karthik",
    "பிரியா": "priya",
    "சுமித்ரா": "sumithra",
    "லட்சுமி": "lakshmi",
    "முருகன்": "murugan",
    "செல்வம்": "selvam",
    "ரமேஷ்": "ramesh",
    "கவிதா": "kavitha",
    "தர்மபுரி": "dharmapuri",
    "சேலம்": "salem",
    "சென்னை": "chennai",
    "மதுரை": "madurai",
    "கோயம்புத்தூர்": "coimbatore",
    "திருச்சி": "trichy",
    "ஈரோடு": "erode",
    "நாமக்கல்": "namakkal",
}

DOC_LABELS: Dict[str, Dict[str, str]] = {
    "aadhaar_card": {"en": "Aadhaar Card", "ta": "ஆதார் அட்டை"},
    "community_certificate": {"en": "Community Certificate", "ta": "சாதிச் சான்றிதழ்"},
    "income_certificate": {"en": "Income Certificate", "ta": "வருமானச் சான்றிதழ்"},
    "mark_sheet": {"en": "Academic Mark Sheet", "ta": "மதிப்பெண் பட்டியல்"},
    "bank_passbook": {"en": "Bank Passbook", "ta": "வங்கி கணக்கு புத்தகம்"},
    "photograph": {"en": "Passport-Size Photograph", "ta": "பாஸ்போர்ட் அளவு புகைப்படம்"},
    "ration_card": {"en": "Smart Ration Card / Address Proof", "ta": "குடும்ப அட்டை / முகவரிச் சான்று"},
    "transfer_certificate": {"en": "Transfer Certificate (TC)", "ta": "மாற்றுச் சான்றிதழ்"},
    "salary_slip": {"en": "Income / Salary Proof", "ta": "வருமான / சம்பளச் சான்று"},
    "nativity_certificate": {"en": "Nativity Certificate", "ta": "வசிப்பிடச் சான்றிதழ்"},
    "other": {"en": "Other Document", "ta": "பிற ஆவணம்"},
}

FIELD_LABELS: Dict[str, Dict[str, str]] = {
    "name": {"en": "Applicant Name", "ta": "விண்ணப்பதாரர் பெயர்"},
    "father_name": {"en": "Father / Guardian Name", "ta": "தந்தை / பாதுகாவலர் பெயர்"},
    "dob": {"en": "Date of Birth", "ta": "பிறந்த தேதி"},
    "aadhaar_number": {"en": "Aadhaar Number (Masked)", "ta": "ஆதார் எண் (மறைக்கப்பட்டது)"},
    "certificate_number": {"en": "Certificate Number", "ta": "சான்றிதழ் எண்"},
    "annual_income": {"en": "Annual Income (₹)", "ta": "ஆண்டு வருமானம் (₹)"},
    "issue_date": {"en": "Date of Issue", "ta": "வழங்கப்பட்ட தேதி"},
    "district": {"en": "District", "ta": "மாவட்டம்"},
    "taluk": {"en": "Taluk", "ta": "வட்டம்"},
    "community": {"en": "Community / Category", "ta": "சாதி / பிரிவு"},
    "percentage": {"en": "Marks / Percentage", "ta": "மதிப்பெண் / சதவீதம்"},
    "account_number": {"en": "Bank Account Number (Masked)", "ta": "வங்கி கணக்கு எண்"},
    "ifsc_code": {"en": "IFSC Code", "ta": "IFSC குறியீடு"},
    "bank_name": {"en": "Bank Name", "ta": "வங்கி பெயர்"},
}


def doc_label(doc_type: str, lang: str = "en") -> str:
    return DOC_LABELS.get(doc_type, {"en": doc_type.replace("_", " ").title(), "ta": doc_type}).get(lang, doc_type)


def field_label(field_name: str, lang: str = "en") -> str:
    return FIELD_LABELS.get(field_name, {"en": field_name.replace("_", " ").title(), "ta": field_name}).get(lang, field_name)


def normalize_tamil_unicode(text: str) -> str:
    """Apply NFC normalization and strip zero-width characters."""
    if not text:
        return ""
    text = unicodedata.normalize("NFC", str(text))
    text = _ZERO_WIDTH_RE.sub("", text)
    return _SPACE_RE.sub(" ", text).strip()


def contains_tamil(text: str) -> bool:
    return any("\u0B80" <= ch <= "\u0BFF" for ch in (text or ""))


def normalize_name(name: str) -> str:
    """Normalize Tamil/English person names for fair cross-document comparison."""
    text = normalize_tamil_unicode(name).lower()
    # Replace known Tamil name tokens if comparing across scripts
    for ta, en in _TAMIL_COMMON_NAMES.items():
        if ta in text:
            text = text.replace(ta, en)
    text = _RELATION_PREFIX_RE.sub(" ", text)
    text = _PUNCT_RE.sub(" ", text)
    text = _SPACE_RE.sub(" ", text).strip()
    return text


def compare_names(
    name1: str,
    name2: str,
    match_threshold: float = 95.0,
    review_threshold: float = 80.0,
) -> Dict[str, Any]:
    """
    Compare two names with Unicode normalization and fuzzy matching.
    Returns status in {'MATCH', 'REVIEW', 'MISMATCH', 'NOT_CHECKABLE'} and similarity (0-100).
    """
    if not name1 or not name2:
        return {"status": "NOT_CHECKABLE", "similarity": 0.0, "normalized_a": "", "normalized_b": ""}

    a = normalize_name(name1)
    b = normalize_name(name2)
    if not a or not b:
        return {"status": "NOT_CHECKABLE", "similarity": 0.0, "normalized_a": a, "normalized_b": b}

    if a == b:
        score = 100.0
    else:
        # Compute both token-sort similarity (handles initials order) and sequence similarity
        seq_score = SequenceMatcher(None, a, b).ratio() * 100.0
        if fuzz is not None:
            rf_ratio = float(fuzz.ratio(a, b))
            rf_token = float(fuzz.token_sort_ratio(a, b))
            # Use max conservatively so reordered initials aren't falsely flagged as fraud
            score = max(seq_score, rf_ratio, min(rf_token, rf_ratio + 12.0))
        else:
            sorted_a = " ".join(sorted(a.split()))
            sorted_b = " ".join(sorted(b.split()))
            token_score = SequenceMatcher(None, sorted_a, sorted_b).ratio() * 100.0
            score = max(seq_score, min(token_score, seq_score + 12.0))

    score = round(score, 2)
    if score >= match_threshold:
        status = "MATCH"
    elif score >= review_threshold:
        status = "REVIEW"
    else:
        status = "MISMATCH"

    return {
        "status": status,
        "similarity": score,
        "normalized_a": a,
        "normalized_b": b,
    }


def parse_indian_number(value: str):
    """Parse rupee/income values like '₹85,000' or '85000.00' into float."""
    if value is None:
        return None
    cleaned = re.sub(r"[^\d.]", "", str(value))
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None
