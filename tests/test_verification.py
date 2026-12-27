"""Unit tests for Tamil NLP normalization, field extraction, and 8-rule verification engine."""
from ai_engine.tamil_nlp import compare_names, parse_indian_number
from ai_engine.document_classifier import classify_document
from ai_engine.field_extractor import extract_fields, mask_sensitive_id
from ai_engine.verification_engine import verify_application


def test_compare_names_fuzzy_and_tamil():
    exact = compare_names("Arun Kumar", "  arun   kumar ")
    assert exact["status"] == "MATCH"
    assert exact["similarity"] == 100.0

    minor = compare_names("Arun Kumar", "Arun Kumer")
    assert minor["status"] == "REVIEW"
    assert 80.0 <= minor["similarity"] < 95.0

    mismatch = compare_names("Arun Kumar", "Karthik Selvam")
    assert mismatch["status"] == "MISMATCH"

    cross_script = compare_names("அருண் குமார்", "Arun Kumar")
    assert cross_script["status"] == "MATCH"


def test_masking_and_field_extraction():
    assert mask_sensitive_id("1234 5678 9012") == "XXXX-XXXX-9012"
    text = (
        "INCOME CERTIFICATE\n"
        "Name: ARUN KUMAR\n"
        "Certificate Number: TN-2026-00125\n"
        "Annual Income: Rs. 85,000\n"
        "Date of Issue: 15-06-2026\n"
        "District: Dharmapuri\n"
    )
    cls = classify_document(text)
    assert cls["document_type"] == "income_certificate"

    fields = extract_fields(text, "income_certificate", base_confidence=94.0)
    assert fields["name"]["value"] == "ARUN KUMAR"
    assert fields["annual_income"]["value"] == "85000"
    assert parse_indian_number("₹85,000") == 85000.0


def test_verification_engine_rules():
    service = {"service_name": "Post-Matric Scholarship", "max_income_limit": 250000}
    required_docs = [
        {"document_type": "aadhaar_card", "is_mandatory": True, "validation_rules": {"required_fields": ["name", "dob"]}},
        {"document_type": "income_certificate", "is_mandatory": True, "validation_rules": {"required_fields": ["name", "annual_income"]}},
        {"document_type": "photograph", "is_mandatory": True, "validation_rules": {"required_fields": []}},
    ]
    documents = [
        {"id": "d1", "document_type": "aadhaar_card", "file_hash": "hash_a"},
        {"id": "d2", "document_type": "income_certificate", "file_hash": "hash_a"},  # duplicate hash!
    ]
    fields_by_doc = {
        "d1": {"name": {"value": "ARUN KUMAR", "confidence": 98.0}, "dob": {"value": "10-05-2004", "confidence": 97.0}},
        "d2": {
            "name": {"value": "ARUN KUMER", "confidence": 91.0},
            "annual_income": {"value": "85000", "confidence": 72.0},  # low conf!
        },
    }

    out = verify_application(service, required_docs, documents, fields_by_doc)
    issue_types = {r["issue_type"] for r in out["results"]}
    assert "MISSING_DOCUMENT" in issue_types
    assert "DUPLICATE_DOCUMENT" in issue_types
    assert "NAME_MINOR_VARIATION" in issue_types
    assert "LOW_OCR_CONFIDENCE" in issue_types
    assert out["status"] == "needs_correction"
