"""Stage 4: Confidence-Aware Cross-Document Verification Rule Engine (R001-R008).

Never labels a document as 'officially genuine' — evaluates completeness,
cross-document consistency, format validity, freshness, duplicates, and OCR confidence.
"""
from datetime import datetime, date
import re
from typing import Dict, Any, List

from ai_engine.tamil_nlp import compare_names, doc_label, field_label, parse_indian_number


DATE_FORMATS = ("%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y", "%Y-%m-%d")


def _parse_date(value: str) -> date | None:
    if not value:
        return None
    s = str(value).strip()
    if re.fullmatch(r"\d{4}", s):
        return None  # Year-only DOB handled separately
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def verify_application(
    service: Dict[str, Any],
    required_docs: List[Dict[str, Any]],
    documents: List[Dict[str, Any]],
    fields_by_doc: Dict[str, Dict[str, Dict[str, Any]]],
    *,
    ocr_conf_threshold: float = 80.0,
    name_match_threshold: float = 95.0,
    name_review_threshold: float = 80.0,
    default_income_max_days: int = 365,
) -> Dict[str, Any]:
    """
    Run all 8 verification rules (R001-R008) on an application.
    Returns structured summary, readiness_score, status, and rule results list.
    """
    results: List[Dict[str, Any]] = []
    docs_by_type: Dict[str, Dict[str, Any]] = {}
    for d in documents:
        docs_by_type[d["document_type"]] = d

    # ------------------------------------------------------------------
    # R001: Required documents uploaded?
    # ------------------------------------------------------------------
    mandatory_total = 0
    mandatory_present = 0
    for req in required_docs:
        dtype = req["document_type"]
        is_mandatory = bool(req.get("is_mandatory", True))
        if is_mandatory:
            mandatory_total += 1
        d_en = doc_label(dtype, "en")
        d_ta = doc_label(dtype, "ta")

        if dtype in docs_by_type:
            if is_mandatory:
                mandatory_present += 1
            results.append({
                "rule_id": "R001",
                "document_type": dtype,
                "field_name": None,
                "status": "MATCH",
                "issue_type": "DOCUMENT_PRESENT",
                "severity": "info",
                "explanation_en": f"{d_en} is uploaded.",
                "explanation_ta": f"{d_ta} வெற்றிகரமாகப் பதிவேற்றப்பட்டுள்ளது.",
                "details": {"document_id": docs_by_type[dtype]["id"]},
            })
        elif is_mandatory:
            results.append({
                "rule_id": "R001",
                "document_type": dtype,
                "field_name": None,
                "status": "MISSING",
                "issue_type": "MISSING_DOCUMENT",
                "severity": "error",
                "explanation_en": f"Mandatory document missing: {d_en}. Please upload a clear PDF, JPG, or PNG copy.",
                "explanation_ta": f"கட்டாய ஆவணம் இல்லை: {d_ta}. தெளிவான PDF, JPG அல்லது PNG நகலைப் பதிவேற்றவும்.",
                "details": {"mandatory": True},
            })

    # ------------------------------------------------------------------
    # R007: Duplicate document detection using SHA-256 file hash
    # ------------------------------------------------------------------
    seen_hashes: Dict[str, str] = {}
    for d in documents:
        fhash = d.get("file_hash")
        dtype = d["document_type"]
        if not fhash:
            continue
        if fhash in seen_hashes:
            other_type = seen_hashes[fhash]
            results.append({
                "rule_id": "R007",
                "document_type": dtype,
                "field_name": "file_hash",
                "status": "REVIEW",
                "issue_type": "DUPLICATE_DOCUMENT",
                "severity": "warning",
                "explanation_en": (
                    f"Duplicate file detected: {doc_label(dtype, 'en')} matches the exact file uploaded as "
                    f"{doc_label(other_type, 'en')}. Confirm both slots contain the correct document."
                ),
                "explanation_ta": (
                    f"ஒரே கோப்பு இரண்டு முறை பதிவேற்றப்பட்டுள்ளது: {doc_label(dtype, 'ta')} மற்றும் "
                    f"{doc_label(other_type, 'ta')} ஒரே கோப்பாக உள்ளன. சரியான ஆவணங்களைப் பதிவேற்றியதைச் சரிபார்க்கவும்."
                ),
                "details": {"duplicate_of": other_type},
            })
        else:
            seen_hashes[fhash] = dtype

    # ------------------------------------------------------------------
    # R003: Mandatory fields present per document
    # ------------------------------------------------------------------
    for req in required_docs:
        dtype = req["document_type"]
        if dtype not in docs_by_type:
            continue
        doc = docs_by_type[dtype]
        fmap = fields_by_doc.get(doc["id"], {})
        rules = req.get("validation_rules") or {}
        if isinstance(rules, str):
            import json
            try:
                rules = json.loads(rules)
            except Exception:
                rules = {}

        for fname in rules.get("required_fields", []):
            entry = fmap.get(fname)
            if not entry or not str(entry.get("value", "")).strip():
                results.append({
                    "rule_id": "R003",
                    "document_type": dtype,
                    "field_name": fname,
                    "status": "MISSING",
                    "issue_type": "MISSING_FIELD",
                    "severity": "warning",
                    "explanation_en": (
                        f"{field_label(fname, 'en')} could not be found in {doc_label(dtype, 'en')}. "
                        "Please verify the scan or enter it manually in the OCR Review screen."
                    ),
                    "explanation_ta": (
                        f"{doc_label(dtype, 'ta')} ஆவணத்தில் {field_label(fname, 'ta')} கண்டறியப்படவில்லை. "
                        "ஸ்கேனைச் சரிபார்க்கவும் அல்லது OCR திருத்தத் திரையில் கைமுறையாக உள்ளிடவும்."
                    ),
                    "details": {},
                })

    # ------------------------------------------------------------------
    # R008: OCR Confidence check on every extracted field
    # ------------------------------------------------------------------
    for d in documents:
        dtype = d["document_type"]
        if dtype == "photograph":
            continue
        fmap = fields_by_doc.get(d["id"], {})
        for fname, entry in fmap.items():
            conf = float(entry.get("confidence", 0))
            manually_fixed = bool(entry.get("manually_corrected", False))
            if not manually_fixed and conf < ocr_conf_threshold and str(entry.get("value", "")).strip():
                results.append({
                    "rule_id": "R008",
                    "document_type": dtype,
                    "field_name": fname,
                    "status": "REVIEW",
                    "issue_type": "LOW_OCR_CONFIDENCE",
                    "severity": "warning",
                    "explanation_en": (
                        f"Low OCR confidence ({conf:.1f}%) for {field_label(fname, 'en')} in {doc_label(dtype, 'en')} "
                        f"(read as '{entry.get('value')}'). Please verify manually before applying."
                    ),
                    "explanation_ta": (
                        f"{doc_label(dtype, 'ta')} ஆவணத்தின் {field_label(fname, 'ta')} தெளிவுத்தன்மை குறைவாக உள்ளது ({conf:.1f}%). "
                        f"('{entry.get('value')}' எனப் படிக்கப்பட்டது). விண்ணப்பிக்கும் முன் நேரில் சரிபார்க்கவும்."
                    ),
                    "details": {"confidence": conf, "value": entry.get("value")},
                })

    # ------------------------------------------------------------------
    # R002: Cross-document Name matching (anchor: Aadhaar, else first doc with name)
    # ------------------------------------------------------------------
    anchor_doc = docs_by_type.get("aadhaar_card")
    anchor_name = ""
    anchor_type = ""
    if anchor_doc:
        n_entry = fields_by_doc.get(anchor_doc["id"], {}).get("name")
        if n_entry and n_entry.get("value"):
            anchor_name = str(n_entry["value"]).strip()
            anchor_type = "aadhaar_card"

    if not anchor_name:
        for d in documents:
            n_entry = fields_by_doc.get(d["id"], {}).get("name")
            if n_entry and n_entry.get("value"):
                anchor_name = str(n_entry["value"]).strip()
                anchor_type = d["document_type"]
                break

    if anchor_name:
        for d in documents:
            dtype = d["document_type"]
            if dtype in (anchor_type, "photograph"):
                continue
            other_entry = fields_by_doc.get(d["id"], {}).get("name")
            if not other_entry or not str(other_entry.get("value", "")).strip():
                results.append({
                    "rule_id": "R002",
                    "document_type": dtype,
                    "field_name": "name",
                    "status": "NOT_CHECKABLE",
                    "issue_type": "NAME_NOT_CHECKABLE",
                    "severity": "info",
                    "explanation_en": f"Name in {doc_label(dtype, 'en')} could not be cross-checked against {doc_label(anchor_type, 'en')}.",
                    "explanation_ta": f"{doc_label(dtype, 'ta')} ஆவணத்தில் பெயரை {doc_label(anchor_type, 'ta')} உடன் ஒப்பிட முடியவில்லை.",
                    "details": {"anchor_type": anchor_type},
                })
                continue

            other_name = str(other_entry["value"]).strip()
            cmp = compare_names(
                anchor_name,
                other_name,
                match_threshold=name_match_threshold,
                review_threshold=name_review_threshold,
            )
            sim = cmp["similarity"]
            if cmp["status"] == "MATCH":
                results.append({
                    "rule_id": "R002",
                    "document_type": dtype,
                    "field_name": "name",
                    "status": "MATCH",
                    "issue_type": "NAME_MATCH",
                    "severity": "info",
                    "explanation_en": f"Name in {doc_label(dtype, 'en')} matches {doc_label(anchor_type, 'en')} ({sim}% similarity).",
                    "explanation_ta": f"{doc_label(dtype, 'ta')} ஆவணத்தில் உள்ள பெயர் {doc_label(anchor_type, 'ta')} உடன் பொருந்துகிறது ({sim}% ஒற்றுமை).",
                    "details": {"anchor_name": anchor_name, "other_name": other_name, "similarity": sim},
                })
            elif cmp["status"] == "REVIEW":
                results.append({
                    "rule_id": "R002",
                    "document_type": dtype,
                    "field_name": "name",
                    "status": "REVIEW",
                    "issue_type": "NAME_MINOR_VARIATION",
                    "severity": "warning",
                    "explanation_en": (
                        f"Minor spelling variation in name ({sim}% match): {doc_label(anchor_type, 'en')} shows "
                        f"'{anchor_name}', while {doc_label(dtype, 'en')} shows '{other_name}'. Manual check recommended."
                    ),
                    "explanation_ta": (
                        f"பெயரில் சிறிய எழுத்து வேறுபாடு உள்ளது ({sim}% ஒற்றுமை): {doc_label(anchor_type, 'ta')} ஆவணத்தில் "
                        f"'{anchor_name}', {doc_label(dtype, 'ta')} ஆவணத்தில் '{other_name}' என உள்ளது. இரண்டு ஆவணங்களிலும் சரிபார்க்கவும்."
                    ),
                    "details": {"anchor_name": anchor_name, "other_name": other_name, "similarity": sim},
                })
            else:
                results.append({
                    "rule_id": "R002",
                    "document_type": dtype,
                    "field_name": "name",
                    "status": "MISMATCH",
                    "issue_type": "NAME_MISMATCH",
                    "severity": "error",
                    "explanation_en": (
                        f"Name mismatch ({sim}% match): {doc_label(anchor_type, 'en')} shows '{anchor_name}', "
                        f"but {doc_label(dtype, 'en')} shows '{other_name}'. Please verify or correct the document."
                    ),
                    "explanation_ta": (
                        f"உங்கள் {doc_label(dtype, 'ta')} ஆவணத்தில் உள்ள பெயர் ('{other_name}'), "
                        f"{doc_label(anchor_type, 'ta')} ஆவணத்தில் உள்ள பெயருடன் ('{anchor_name}') பொருந்தவில்லை. "
                        "இரண்டு ஆவணங்களிலும் பெயரைச் சரிபார்த்து தேவையான திருத்தத்தைச் செய்யவும்."
                    ),
                    "details": {"anchor_name": anchor_name, "other_name": other_name, "similarity": sim},
                })

    # ------------------------------------------------------------------
    # R004: Date format validity (DOB & issue_date)
    # ------------------------------------------------------------------
    dob_values: Dict[str, str] = {}
    today = date.today()
    for d in documents:
        dtype = d["document_type"]
        fmap = fields_by_doc.get(d["id"], {})
        for date_field in ("dob", "issue_date"):
            entry = fmap.get(date_field)
            if not entry or not str(entry.get("value", "")).strip():
                continue
            raw_val = str(entry["value"]).strip()
            if date_field == "dob":
                dob_values[dtype] = raw_val
                if re.fullmatch(r"\d{4}", raw_val):
                    continue
            parsed = _parse_date(raw_val)
            if parsed is None:
                results.append({
                    "rule_id": "R004",
                    "document_type": dtype,
                    "field_name": date_field,
                    "status": "REVIEW",
                    "issue_type": "INVALID_DATE_FORMAT",
                    "severity": "warning",
                    "explanation_en": f"{field_label(date_field, 'en')} '{raw_val}' in {doc_label(dtype, 'en')} has an unrecognized format (expected DD-MM-YYYY).",
                    "explanation_ta": f"{doc_label(dtype, 'ta')} ஆவணத்தின் {field_label(date_field, 'ta')} ('{raw_val}') வடிவமைப்பு தெளிவாக இல்லை (எ.கா: DD-MM-YYYY).",
                    "details": {"value": raw_val},
                })
            elif parsed > today:
                results.append({
                    "rule_id": "R004",
                    "document_type": dtype,
                    "field_name": date_field,
                    "status": "REVIEW",
                    "issue_type": "FUTURE_DATE",
                    "severity": "warning",
                    "explanation_en": f"{field_label(date_field, 'en')} '{raw_val}' in {doc_label(dtype, 'en')} is in the future. Please check the extracted date.",
                    "explanation_ta": f"{doc_label(dtype, 'ta')} ஆவணத்தின் {field_label(date_field, 'ta')} ('{raw_val}') எதிர்காலத் தேதியாக உள்ளது. சரிபார்க்கவும்.",
                    "details": {"value": raw_val},
                })

    # Cross-check DOB consistency when present on multiple documents
    unique_dobs = set(dob_values.values())
    if len(unique_dobs) > 1:
        dob_summary = ", ".join(f"{doc_label(k, 'en')}: {v}" for k, v in dob_values.items())
        results.append({
            "rule_id": "R004",
            "document_type": None,
            "field_name": "dob",
            "status": "MISMATCH",
            "issue_type": "DOB_MISMATCH",
            "severity": "error",
            "explanation_en": f"Date of Birth differs across documents ({dob_summary}).",
            "explanation_ta": f"ஆவணங்களுக்கு இடையே பிறந்த தேதி வேறுபடுகிறது ({dob_summary}).",
            "details": dob_values,
        })

    # ------------------------------------------------------------------
    # R005: Income value readability & service threshold check
    # ------------------------------------------------------------------
    max_income = service.get("max_income_limit")
    income_doc = docs_by_type.get("income_certificate") or docs_by_type.get("salary_slip")
    if income_doc:
        inc_entry = fields_by_doc.get(income_doc["id"], {}).get("annual_income")
        if inc_entry and str(inc_entry.get("value", "")).strip():
            amount = parse_indian_number(inc_entry["value"])
            if amount is None or amount <= 0:
                results.append({
                    "rule_id": "R005",
                    "document_type": income_doc["document_type"],
                    "field_name": "annual_income",
                    "status": "REVIEW",
                    "issue_type": "INVALID_INCOME_VALUE",
                    "severity": "warning",
                    "explanation_en": f"Annual income value '{inc_entry['value']}' could not be parsed cleanly. Please verify.",
                    "explanation_ta": f"ஆண்டு வருமானத் தொகை ('{inc_entry['value']}') தெளிவாகப் படிக்கப்படவில்லை. சரிபார்க்கவும்.",
                    "details": {"raw_value": inc_entry["value"]},
                })
            elif max_income is not None and amount > float(max_income):
                results.append({
                    "rule_id": "R005",
                    "document_type": income_doc["document_type"],
                    "field_name": "annual_income",
                    "status": "REVIEW",
                    "issue_type": "INCOME_EXCEEDS_GUIDELINE",
                    "severity": "warning",
                    "explanation_en": (
                        f"Annual income ₹{amount:,.0f} exceeds the reference guideline of ₹{float(max_income):,.0f} "
                        "for this service. Confirm eligibility criteria on the official portal."
                    ),
                    "explanation_ta": (
                        f"ஆண்டு வருமானம் ₹{amount:,.0f} இச்சேவைக்கான வழிகாட்டுதல் வரம்பான ₹{float(max_income):,.0f}-ஐ விட அதிகமாக உள்ளது. "
                        "அதிகாரப்பூர்வ இணையதளத்தில் தகுதியைச் சரிபார்க்கவும்."
                    ),
                    "details": {"annual_income": amount, "limit": float(max_income)},
                })
            else:
                results.append({
                    "rule_id": "R005",
                    "document_type": income_doc["document_type"],
                    "field_name": "annual_income",
                    "status": "MATCH",
                    "issue_type": "INCOME_VALID",
                    "severity": "info",
                    "explanation_en": f"Annual income ₹{amount:,.0f} is readable and within the configured guideline.",
                    "explanation_ta": f"ஆண்டு வருமானம் ₹{amount:,.0f} தெளிவாக உள்ளது மற்றும் நிர்ணயிக்கப்பட்ட வரம்பிற்குள் உள்ளது.",
                    "details": {"annual_income": amount},
                })

    # ------------------------------------------------------------------
    # R006: Certificate issue date freshness / expiry check
    # ------------------------------------------------------------------
    if income_doc:
        issue_entry = fields_by_doc.get(income_doc["id"], {}).get("issue_date")
        if issue_entry and issue_entry.get("value"):
            issued = _parse_date(issue_entry["value"])
            if issued:
                age_days = (today - issued).days
                if age_days > default_income_max_days:
                    results.append({
                        "rule_id": "R006",
                        "document_type": income_doc["document_type"],
                        "field_name": "issue_date",
                        "status": "EXPIRED",
                        "issue_type": "CERTIFICATE_EXPIRED",
                        "severity": "error",
                        "explanation_en": (
                            f"{doc_label(income_doc['document_type'], 'en')} was issued {age_days} days ago "
                            f"({issue_entry['value']}), exceeding the {default_income_max_days}-day validity window."
                        ),
                        "explanation_ta": (
                            f"{doc_label(income_doc['document_type'], 'ta')} {age_days} நாட்களுக்கு முன்பு ({issue_entry['value']}) "
                            f"வழங்கப்பட்டுள்ளது. இது {default_income_max_days} நாள் செல்லுபடியாகும் காலத்தைத் தாண்டிவிட்டது."
                        ),
                        "details": {"age_days": age_days, "max_days": default_income_max_days},
                    })
                elif age_days >= 0:
                    results.append({
                        "rule_id": "R006",
                        "document_type": income_doc["document_type"],
                        "field_name": "issue_date",
                        "status": "MATCH",
                        "issue_type": "CERTIFICATE_VALID",
                        "severity": "info",
                        "explanation_en": f"{doc_label(income_doc['document_type'], 'en')} issue date ({issue_entry['value']}) is current ({age_days} days old).",
                        "explanation_ta": f"{doc_label(income_doc['document_type'], 'ta')} வழங்கப்பட்ட தேதி ({issue_entry['value']}) செல்லுபடியாகும் காலத்திற்குள் உள்ளது.",
                        "details": {"age_days": age_days, "max_days": default_income_max_days},
                    })

    # ------------------------------------------------------------------
    # Aggregate readiness score & status
    # ------------------------------------------------------------------
    errors = sum(1 for r in results if r["severity"] == "error")
    warnings = sum(1 for r in results if r["severity"] == "warning")
    matches = sum(1 for r in results if r["status"] == "MATCH")

    doc_ratio = (mandatory_present / mandatory_total) if mandatory_total else 1.0
    penalty = (errors * 16.0) + (warnings * 6.0)
    readiness_score = round(max(0.0, min(100.0, doc_ratio * 100.0 - penalty * 0.5)), 1)

    if errors > 0:
        app_status = "needs_correction"
    elif warnings > 0:
        app_status = "review_required"
    else:
        app_status = "verified"

    return {
        "status": app_status,
        "readiness_score": readiness_score,
        "mandatory_total": mandatory_total,
        "mandatory_present": mandatory_present,
        "counts": {
            "matches": matches,
            "errors": errors,
            "warnings": warnings,
            "total_checks": len(results),
        },
        "results": results,
    }
