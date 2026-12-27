"""Correction Checklist Generator — turns verification findings into prioritized bilingual tasks."""
from typing import Dict, Any, List
from ai_engine.tamil_nlp import doc_label, field_label


def generate_checklist(verification_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Build actionable, de-duplicated bilingual checklist items from verification findings."""
    items: List[Dict[str, Any]] = []
    seen_keys = set()

    for r in verification_results:
        status = r.get("status")
        if status in ("MATCH", "NOT_CHECKABLE"):
            continue

        issue = r.get("issue_type", "")
        dtype = r.get("document_type") or "application"
        fname = r.get("field_name") or ""
        key = (issue, dtype, fname)
        if key in seen_keys:
            continue
        seen_keys.add(key)

        d_en = doc_label(dtype, "en") if dtype != "application" else "Application"
        d_ta = doc_label(dtype, "ta") if dtype != "application" else "விண்ணப்பம்"
        f_en = field_label(fname, "en") if fname else ""
        f_ta = field_label(fname, "ta") if fname else ""

        if issue == "MISSING_DOCUMENT":
            priority = "high"
            en = f"Upload a clear PDF, JPG, or PNG copy of your {d_en}."
            ta = f"உங்கள் {d_ta} ஆவணத்தின் தெளிவான PDF, JPG அல்லது PNG நகலைப் பதிவேற்றவும்."
        elif issue == "NAME_MISMATCH":
            priority = "high"
            en = f"Verify and correct the applicant name discrepancy between your {d_en} and Aadhaar Card."
            ta = f"{d_ta} மற்றும் ஆதார் அட்டையில் உள்ள பெயர் வேறுபாட்டைச் சரிபார்த்து திருத்தவும்."
        elif issue == "NAME_MINOR_VARIATION":
            priority = "medium"
            en = f"Confirm the minor spelling variation in your name on {d_en} before final submission."
            ta = f"இறுதிச் சமர்ப்பிப்பிற்கு முன் {d_ta} ஆவணத்தில் உள்ள பெயரின் எழுத்துப்பிழையைச் சரிபார்க்கவும்."
        elif issue == "DOB_MISMATCH":
            priority = "high"
            en = "Verify your Date of Birth across all uploaded documents so they match."
            ta = "பதிவேற்றிய அனைத்து ஆவணங்களிலும் பிறந்த தேதி ஒரே மாதிரியாக உள்ளதா எனச் சரிபார்க்கவும்."
        elif issue == "CERTIFICATE_EXPIRED":
            priority = "high"
            en = f"Apply for a renewed {d_en} as the uploaded copy exceeds the validity window."
            ta = f"காலாவதியான {d_ta} ஆவணத்திற்கு பதிலாக புதிய சான்றிதழைப் பெறவும்."
        elif issue == "MISSING_FIELD":
            priority = "medium"
            en = f"Check {f_en} on {d_en} or enter it manually in the OCR Review screen."
            ta = f"{d_ta} ஆவணத்தில் {f_ta} விவரத்தைச் சரிபார்க்கவும் அல்லது OCR திருத்தத் திரையில் உள்ளிடவும்."
        elif issue == "LOW_OCR_CONFIDENCE":
            priority = "medium"
            en = f"Manually confirm {f_en} extracted from {d_en} (low scan clarity detected)."
            ta = f"{d_ta} ஆவணத்தில் {f_ta} மதிப்பை நேரில் சரிபார்க்கவும் (தெளிவுத்தன்மை குறைவாக உள்ளது)."
        elif issue == "DUPLICATE_DOCUMENT":
            priority = "high"
            en = f"Replace the duplicate file uploaded under {d_en} with the correct document."
            ta = f"{d_ta} இடத்தில் தவறாக மீண்டும் பதிவேற்றப்பட்ட கோப்பிற்கு பதிலாக சரியான ஆவணத்தைப் பதிவேற்றவும்."
        else:
            priority = "low" if r.get("severity") == "info" else "medium"
            en = r.get("explanation_en", f"Review {d_en}.")
            ta = r.get("explanation_ta", f"{d_ta} ஆவணத்தைச் சரிபார்க்கவும்.")

        items.append({
            "priority": priority,
            "task_description_en": en,
            "task_description_ta": ta,
            "completed": False,
        })

    # Always append a final pre-submission reminder if issues exist
    order = {"high": 0, "medium": 1, "low": 2}
    items.sort(key=lambda x: order.get(x["priority"], 2))
    return items
