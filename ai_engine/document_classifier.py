"""Document Type Classifier using Tamil + English keyword & pattern scoring."""
from typing import Dict, Any, Tuple
from ai_engine.tamil_nlp import normalize_tamil_unicode


_SIGNATURES: Dict[str, Tuple[str, ...]] = {
    "aadhaar_card": (
        "aadhaar", "unique identification authority", "uidai", "government of india",
        "ஆதார்", "இந்திய தனித்துவ அடையாள", "year of birth", "male", "female", "dob:",
    ),
    "income_certificate": (
        "income certificate", "annual income", "revenue department", "tahsildar",
        "வருமானச் சான்றிதழ்", "வருமான சான்றிதழ்", "ஆண்டு வருமானம்", "tn-", "income",
    ),
    "community_certificate": (
        "community certificate", "caste", "backward class", "most backward", "scheduled caste",
        "mbc", "dnc", "bc", "sc", "st", "சாதிச் சான்றிதழ்", "சாதி சான்றிதழ்", "வகுப்பு",
    ),
    "mark_sheet": (
        "mark sheet", "marksheet", "statement of marks", "percentage", "cgpa", "gpa",
        "grade", "higher secondary", "sslc", "hsc", "semester", "மதிப்பெண் பட்டியல்",
        "மொத்த மதிப்பெண்", "register number",
    ),
    "bank_passbook": (
        "passbook", "ifsc", "account number", "a/c no", "branch", "bank", "micr",
        "state bank", "indian bank", "canara", "வங்கி", "கணக்கு எண்",
    ),
    "ration_card": (
        "ration card", "smart card", "family card", "civil supplies", "குடும்ப அட்டை",
        "நியாய விலைக் கடை", "card number", "head of family",
    ),
    "transfer_certificate": (
        "transfer certificate", "leaving certificate", "date of admission", "date of leaving",
        "மாற்றுச் சான்றிதழ்", "conduct", "tc no",
    ),
    "salary_slip": (
        "salary slip", "pay slip", "gross salary", "net pay", "employer", "சம்பளச் சீட்டு",
        "monthly income",
    ),
    "nativity_certificate": (
        "nativity certificate", "native of", "residing", "பிறப்பிட", "வசிப்பிடச் சான்றிதழ்",
    ),
}


def classify_document(raw_text: str, filename: str = "", hinted_type: str = "") -> Dict[str, Any]:
    """
    Classify a document from OCR text and filename clues.
    Returns predicted document_type, confidence (0-100), and matched keywords.
    """
    text_norm = normalize_tamil_unicode(raw_text).lower()
    fname_norm = (filename or "").lower().replace("_", " ").replace("-", " ")

    if not text_norm and hinted_type:
        return {
            "document_type": hinted_type,
            "confidence": 90.0 if hinted_type == "photograph" else 70.0,
            "matched_keywords": [],
            "matches_hint": True,
        }

    scores: Dict[str, Tuple[int, list]] = {}
    for doc_type, keywords in _SIGNATURES.items():
        hits = []
        pts = 0
        for kw in keywords:
            if kw in text_norm:
                pts += 2
                hits.append(kw)
            elif kw in fname_norm:
                pts += 1
                hits.append(f"file:{kw}")
        scores[doc_type] = (pts, hits)

    best_type = max(scores, key=lambda k: scores[k][0])
    best_pts, best_hits = scores[best_type]

    if best_pts == 0:
        predicted = hinted_type or "other"
        confidence = 55.0 if hinted_type else 30.0
    else:
        predicted = best_type
        confidence = round(min(98.5, 55.0 + best_pts * 8.5), 1)

    return {
        "document_type": predicted,
        "confidence": confidence,
        "matched_keywords": best_hits[:6],
        "matches_hint": (not hinted_type) or (predicted == hinted_type),
    }
