"""Synthetic Fictional Tamil Nadu Document Generator (for Testing & Viva Demo).

Generates clean PNG images stamped 'SAMPLE DOCUMENT - FICTIONAL DATA' with embedded
OCR text metadata (tEXt chunk) so the full OCR -> NLP -> Cross-Document Verification
pipeline works reliably without exposing real personal documents.
"""
from io import BytesIO
import json
from pathlib import Path
from typing import List, Dict, Any
from PIL import Image, ImageDraw, PngImagePlugin


def _render_card_png(
    title: str,
    subtitle: str,
    lines: List[str],
    ocr_text: str,
    avg_conf: float = 95.0,
    field_confs: Dict[str, float] | None = None,
) -> bytes:
    w, h = 920, 560
    img = Image.new("RGB", (w, h), color=(248, 251, 252))
    draw = ImageDraw.Draw(img)

    # Subtle civic border & top header band
    draw.rectangle([16, 16, w - 16, h - 16], outline=(15, 76, 92), width=3)
    draw.rectangle([16, 16, w - 16, 108], fill=(15, 76, 92))
    draw.text((40, 34), title, fill=(255, 255, 255))
    draw.text((40, 68), subtitle, fill=(208, 232, 237))

    # Fictional data watermark strip
    draw.rectangle([16, 108, w - 16, 142], fill=(255, 243, 224))
    draw.text((40, 119), "SAMPLE DOCUMENT - FICTIONAL DATA FOR ACADEMIC DEMONSTRATION ONLY", fill=(140, 82, 0))

    # Body fields
    y = 185
    for line in lines:
        draw.text((48, y), line, fill=(28, 43, 51))
        y += 42

    # Footer stamp
    draw.line([40, h - 70, w - 40, h - 70], fill=(190, 205, 210), width=1)
    draw.text((48, h - 52), "GovDoc AI Synthetic Test Fixture  |  Not an Official Government Document", fill=(95, 115, 125))

    meta = PngImagePlugin.PngInfo()
    meta.add_text("govdoc_ocr_text", ocr_text)
    meta.add_text("govdoc_ocr_conf", str(avg_conf))
    if field_confs:
        meta.add_text("govdoc_field_confs", json.dumps(field_confs))

    buf = BytesIO()
    img.save(buf, format="PNG", pnginfo=meta)
    return buf.getvalue()


def generate_sample_bundle_bytes(include_photograph: bool = False) -> List[Dict[str, Any]]:
    """
    Generate a cohesive set of fictional student documents with realistic test scenarios:
      - Aadhaar Card: Arun Kumar, DOB 10-05-2004, Dharmapuri (high confidence)
      - Community Certificate: Arun Kumar, BC, TN-2024-CC-00419 (high confidence)
      - Income Certificate: Arun Kumer (intentional minor mismatch!), low-conf cert number, Rs. 85,000
      - Mark Sheet: Arun Kumar, 88.5%
      - Bank Passbook: Arun Kumar, SBIN0001234
      - Photograph: omitted by default so R001 flags missing mandatory document
    """
    specs = [
        {
            "document_type": "aadhaar_card",
            "filename": "sample_aadhaar_arun.png",
            "title": "UNIQUE IDENTIFICATION AUTHORITY (SAMPLE)",
            "subtitle": "Aadhaar Card — Fictional Test Record",
            "lines": [
                "Name: ARUN KUMAR",
                "Father Name: S. MURUGAN",
                "Date of Birth: 10-05-2004",
                "District: Dharmapuri",
                "Aadhaar No: 1234 5678 9012",
            ],
            "avg_conf": 97.4,
            "field_confs": {"name": 98.2, "dob": 97.0, "district": 96.5},
        },
        {
            "document_type": "community_certificate",
            "filename": "sample_community_cert.png",
            "title": "REVENUE DEPARTMENT — SAMPLE",
            "subtitle": "Community Certificate (Tamil Nadu Format)",
            "lines": [
                "Name: ARUN KUMAR",
                "Father Name: S. MURUGAN",
                "Certificate Number: TN-2024-CC-00419",
                "Community: Backward Class (BC)",
                "District: Dharmapuri",
                "Date of Issue: 12-03-2024",
            ],
            "avg_conf": 94.6,
            "field_confs": {"name": 96.1, "certificate_number": 93.4, "community": 95.0},
        },
        {
            "document_type": "income_certificate",
            "filename": "sample_income_cert.png",
            "title": "REVENUE DEPARTMENT — SAMPLE",
            "subtitle": "Income Certificate (Intentional Name Variation & Low Conf Demo)",
            "lines": [
                "Name: ARUN KUMER",
                "Certificate Number: TN-2026-00125",
                "Annual Income: Rs. 85,000",
                "District: Dharmapuri",
                "Date of Issue: 15-06-2026",
            ],
            "avg_conf": 86.2,
            "field_confs": {"name": 91.5, "annual_income": 94.0, "certificate_number": 68.0, "issue_date": 90.2},
        },
        {
            "document_type": "mark_sheet",
            "filename": "sample_mark_sheet.png",
            "title": "DIRECTORATE OF EXAMINATIONS — SAMPLE",
            "subtitle": "Higher Secondary Statement of Marks",
            "lines": [
                "Student Name: ARUN KUMAR",
                "Date of Birth: 10-05-2004",
                "Percentage: 88.5%",
                "District: Dharmapuri",
            ],
            "avg_conf": 95.0,
            "field_confs": {"name": 96.0, "percentage": 94.5},
        },
        {
            "document_type": "bank_passbook",
            "filename": "sample_bank_passbook.png",
            "title": "STATE BANK — SAMPLE PASSBOOK",
            "subtitle": "Student Savings Account Front Page",
            "lines": [
                "Bank Name: State Bank of India",
                "Account Holder: ARUN KUMAR",
                "Account Number: 1234567890123",
                "IFSC Code: SBIN0001234",
                "District: Dharmapuri",
            ],
            "avg_conf": 93.8,
            "field_confs": {"name": 95.2, "ifsc_code": 92.8, "account_number": 90.5},
        },
    ]

    bundle = []
    for sp in specs:
        ocr_text = sp["title"] + "\n" + sp["subtitle"] + "\n" + "\n".join(sp["lines"])
        png_bytes = _render_card_png(
            sp["title"], sp["subtitle"], sp["lines"], ocr_text, sp["avg_conf"], sp["field_confs"]
        )
        bundle.append({
            "document_type": sp["document_type"],
            "filename": sp["filename"],
            "bytes": png_bytes,
        })

    if include_photograph:
        img = Image.new("RGB", (300, 360), color=(226, 236, 240))
        d = ImageDraw.Draw(img)
        d.ellipse([90, 50, 210, 175], fill=(150, 175, 185))
        d.rounded_rectangle([55, 185, 245, 340], radius=40, fill=(15, 76, 92))
        d.text((62, 340), "SAMPLE PHOTO", fill=(40, 60, 70))
        buf = BytesIO()
        img.save(buf, format="PNG")
        bundle.append({
            "document_type": "photograph",
            "filename": "sample_photo.png",
            "bytes": buf.getvalue(),
        })

    return bundle


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "synthetic_documents"
    out_dir.mkdir(parents=True, exist_ok=True)
    for item in generate_sample_bundle_bytes(include_photograph=True):
        (out_dir / item["filename"]).write_bytes(item["bytes"])
    print(f"Generated sample documents in {out_dir}")
