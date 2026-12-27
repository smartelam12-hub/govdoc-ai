"""NLP Structured Field Extraction for Tamil Nadu Government Documents."""
import re
from typing import Dict, Any, List
from ai_engine.tamil_nlp import normalize_tamil_unicode


def mask_sensitive_id(value: str, visible_last: int = 4) -> str:
    """Mask Aadhaar or bank account numbers so raw secrets are never shown."""
    if not value:
        return ""
    digits = re.sub(r"\D", "", value)
    if len(digits) <= visible_last:
        return digits
    masked = "X" * (len(digits) - visible_last) + digits[-visible_last:]
    if len(digits) == 12:
        return f"XXXX-XXXX-{digits[-4:]}"
    return masked


_PATTERNS: Dict[str, List[str]] = {
    "name": [
        r"(?:Applicant\s*Name|Full\s*Name|Student\s*Name|Account\s*Holder|Name|பெயர்)\s*[:\-]\s*([^\n\r]+)",
    ],
    "father_name": [
        r"(?:Father(?:'s)?\s*Name|Guardian\s*Name|S/O|D/O|தந்தை\s*பெயர்)\s*[:\-]\s*([^\n\r]+)",
    ],
    "dob": [
        r"(?:Date\s*of\s*Birth|DOB|பிறந்த\s*தேதி)\s*[:\-]\s*(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})",
        r"(?:Year\s*of\s*Birth)\s*[:\-]\s*(\d{4})",
    ],
    "aadhaar_number": [
        r"(?:Aadhaar\s*(?:No|Number)?|UID|ஆதார்\s*எண்)\s*[:\-]\s*([\dX\s\-]{12,16})",
        r"\b(\d{4}\s\d{4}\s\d{4})\b",
    ],
    "certificate_number": [
        r"(?:Certificate\s*(?:No|Number)|Cert\s*No|சான்றிதழ்\s*எண்)\s*[:\-]\s*([A-Z0-9\-\/]{5,24})",
        r"\b(TN-\d{4}-[A-Z0-9\-]+)\b",
    ],
    "annual_income": [
        r"(?:Annual\s*Income|Family\s*Income|Total\s*Income|ஆண்டு\s*வருமானம்)\s*[:\-]?\s*(?:Rs\.?|INR|₹)?\s*([\d,]+(?:\.\d{1,2})?)",
        r"(?:₹|Rs\.?)\s*([\d,]+)",
    ],
    "issue_date": [
        r"(?:Date\s*of\s*Issue|Issue\s*Date|Issued\s*On|வழங்கப்பட்ட\s*தேதி)\s*[:\-]\s*(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})",
    ],
    "district": [
        r"(?:District|மாவட்டம்)\s*[:\-]\s*([A-Za-z\u0B80-\u0BFF\s]+?)(?:\n|\r|,|Taluk|வட்டம்|$)",
    ],
    "taluk": [
        r"(?:Taluk|வட்டம்)\s*[:\-]\s*([A-Za-z\u0B80-\u0BFF\s]+?)(?:\n|\r|,|$)",
    ],
    "community": [
        r"(?:Community|Category|Caste|சாதி|பிரிவு)\s*[:\-]\s*([A-Za-z\u0B80-\u0BFF\s\(\)\-\/]+?)(?:\n|\r|$)",
    ],
    "percentage": [
        r"(?:Percentage|Total\s*Percentage|Aggregate|சதவீதம்)\s*[:\-]\s*(\d{1,3}(?:\.\d{1,2})?)\s*%?",
        r"(?:CGPA|GPA)\s*[:\-]\s*(\d{1,2}(?:\.\d{1,2})?)",
    ],
    "account_number": [
        r"(?:Account\s*(?:No|Number)|A/C\s*(?:No)?|கணக்கு\s*எண்)\s*[:\-]\s*([X\d\-]{8,20})",
    ],
    "ifsc_code": [
        r"(?:IFSC(?:\s*Code)?)\s*[:\-]\s*([A-Z]{4}0[A-Z0-9]{6})",
        r"\b([A-Z]{4}0[A-Z0-9]{6})\b",
    ],
    "bank_name": [
        r"(?:Bank\s*Name|Bank|வங்கி)\s*[:\-]\s*([A-Za-z\s]+?)(?:\n|\r|,|$)",
    ],
}


def extract_fields(
    raw_text: str,
    document_type: str = "",
    base_confidence: float = 92.0,
    ocr_field_confidences: Dict[str, float] | None = None,
) -> Dict[str, Dict[str, Any]]:
    """
    Extract structured fields from OCR text.
    Returns dict mapping field_name -> {"value": str, "confidence": float}.
    Masks Aadhaar and bank account numbers for privacy.
    """
    # Normalize Tamil Unicode per line so regex patterns stay line-scoped
    text = "\n".join(
        normalize_tamil_unicode(line)
        for line in str(raw_text or "").splitlines()
        if line.strip()
    )
    if not text:
        return {}

    ocr_field_confidences = ocr_field_confidences or {}
    extracted: Dict[str, Dict[str, Any]] = {}

    for field_name, regex_list in _PATTERNS.items():
        for pattern in regex_list:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if not match:
                continue
            val = match.group(1).strip().strip(".,;:")
            if not val:
                continue

            # Ignore generic label bleed-through on short captures
            if field_name == "name" and len(val) > 65:
                val = val[:65].strip()

            if field_name == "aadhaar_number":
                val = mask_sensitive_id(val, visible_last=4)
            elif field_name == "account_number":
                val = mask_sensitive_id(val, visible_last=4)
            elif field_name == "ifsc_code":
                val = val.upper()
            elif field_name == "annual_income":
                val = val.replace(",", "")

            # Confidence penalty if suspicious low-clarity tag exists in synthetic/noisy OCR
            conf = float(ocr_field_confidences.get(field_name, base_confidence))
            if "[LOW_CONF" in raw_text and field_name == "certificate_number":
                conf = min(conf, 68.0)

            extracted[field_name] = {
                "value": val,
                "confidence": round(max(10.0, min(99.5, conf)), 1),
            }
            break

    # Document-specific cleanup: don't store certificate_number as confidence for aadhaar
    if document_type == "aadhaar_card":
        extracted.pop("certificate_number", None)

    return extracted
