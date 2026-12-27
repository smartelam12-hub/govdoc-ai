"""Downloadable Bilingual-Ready PDF Verification Report Generator (ReportLab)."""
from io import BytesIO
from datetime import datetime
from typing import Dict, Any, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from ai_engine.tamil_nlp import doc_label, field_label


_PRIMARY = colors.HexColor("#0F4C5C")
_ACCENT = colors.HexColor("#1F7A8C")
_LIGHT = colors.HexColor("#F4F7F8")
_BORDER = colors.HexColor("#CFD8DC")
_OK = colors.HexColor("#1B7F4B")
_WARN = colors.HexColor("#B76E00")
_ERR = colors.HexColor("#B3261E")


def generate_verification_pdf(
    application: Dict[str, Any],
    service: Dict[str, Any],
    documents: List[Dict[str, Any]],
    fields_by_doc: Dict[str, Dict[str, Dict[str, Any]]],
    verification_results: List[Dict[str, Any]],
    checklist: List[Dict[str, Any]],
    applicant_name: str = "",
) -> BytesIO:
    """Render a clean, structured A4 verification report PDF in memory."""
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title=f"GovDoc AI Verification Report — {service.get('service_name', '')}",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=_PRIMARY,
        spaceAfter=4,
    )
    sub_style = ParagraphStyle(
        "DocSub",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#4A5D66"),
        spaceAfter=12,
    )
    h2_style = ParagraphStyle(
        "SecTitle",
        parent=styles["Heading2"],
        fontSize=12.5,
        textColor=_PRIMARY,
        spaceBefore=14,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodySmall",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
    )
    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.HexColor("#546E7A"),
        leading=11,
    )

    story = []

    story.append(Paragraph("GovDoc AI — Pre-Submission Verification Report", title_style))
    story.append(
        Paragraph(
            f"Service: <b>{service.get('service_name', '')}</b> &nbsp;|&nbsp; "
            f"Applicant: <b>{applicant_name or 'Registered Citizen'}</b> &nbsp;|&nbsp; "
            f"Generated: {datetime.now().strftime('%d %b %Y, %H:%M')}",
            sub_style,
        )
    )

    status_label = str(application.get("status", "draft")).replace("_", " ").upper()
    score = float(application.get("readiness_score") or 0)
    errors = sum(1 for r in verification_results if r.get("severity") == "error")
    warnings = sum(1 for r in verification_results if r.get("severity") == "warning")

    summary_data = [
        ["Application ID", str(application.get("id", ""))[:18] + "...", "Status", status_label],
        ["Readiness Score", f"{score:.1f}%", "Documents Uploaded", str(len(documents))],
        ["Errors Found", str(errors), "Review Warnings", str(warnings)],
    ]
    summary_tbl = Table(summary_data, colWidths=[3.5 * cm, 5.2 * cm, 4.0 * cm, 4.5 * cm])
    summary_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), _LIGHT),
        ("BACKGROUND", (2, 0), (2, -1), _LIGHT),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, _BORDER),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(summary_tbl)

    if application.get("ai_summary_en"):
        story.append(Paragraph("AI Verification Summary", h2_style))
        story.append(Paragraph(application["ai_summary_en"], body_style))

    # Verification Rules Table
    story.append(Paragraph("Rule-by-Rule Verification Findings", h2_style))
    vr_rows = [["Rule", "Document", "Status", "Finding"]]
    for r in verification_results:
        vr_rows.append([
            r.get("rule_id", ""),
            doc_label(r["document_type"], "en") if r.get("document_type") else "Cross-Doc",
            r.get("status", ""),
            Paragraph(str(r.get("explanation_en", "")), body_style),
        ])
    if len(vr_rows) == 1:
        vr_rows.append(["-", "-", "-", "No verification results recorded yet."])

    vr_tbl = Table(vr_rows, colWidths=[1.7 * cm, 3.8 * cm, 2.6 * cm, 9.1 * cm], repeatRows=1)
    vr_style = [
        ("BACKGROUND", (0, 0), (-1, 0), _PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, _BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]
    for idx, r in enumerate(verification_results, start=1):
        st = r.get("status")
        if st == "MATCH":
            vr_style.append(("TEXTCOLOR", (2, idx), (2, idx), _OK))
        elif st in ("MISMATCH", "MISSING", "EXPIRED"):
            vr_style.append(("TEXTCOLOR", (2, idx), (2, idx), _ERR))
        else:
            vr_style.append(("TEXTCOLOR", (2, idx), (2, idx), _WARN))
    vr_tbl.setStyle(TableStyle(vr_style))
    story.append(vr_tbl)

    # Extracted Fields Snapshot
    if documents:
        story.append(Paragraph("Extracted Fields & OCR Confidence", h2_style))
        ef_rows = [["Document", "Field", "Extracted Value", "Conf."]]
        for d in documents:
            fmap = fields_by_doc.get(d["id"], {})
            for fname, fobj in fmap.items():
                ef_rows.append([
                    doc_label(d["document_type"], "en"),
                    field_label(fname, "en"),
                    str(fobj.get("value", "")),
                    f"{float(fobj.get('confidence', 0)):.0f}%"
                    + (" (edited)" if fobj.get("manually_corrected") else ""),
                ])
        if len(ef_rows) > 1:
            ef_tbl = Table(ef_rows, colWidths=[4.2 * cm, 4.0 * cm, 6.7 * cm, 2.3 * cm], repeatRows=1)
            ef_tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), _ACCENT),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.2),
                ("GRID", (0, 0), (-1, -1), 0.4, _BORDER),
                ("PADDING", (0, 0), (-1, -1), 4.5),
            ]))
            story.append(ef_tbl)

    # Correction Checklist
    story.append(Paragraph("Actionable Correction Checklist", h2_style))
    cl_rows = [["Priority", "Status", "Recommended Action"]]
    for item in checklist:
        cl_rows.append([
            str(item.get("priority", "medium")).upper(),
            "DONE" if item.get("completed") else "PENDING",
            Paragraph(str(item.get("task_description_en", "")), body_style),
        ])
    if len(cl_rows) == 1:
        cl_rows.append(["-", "-", "No corrections required. Ready to verify details on the official portal."])

    cl_tbl = Table(cl_rows, colWidths=[2.3 * cm, 2.3 * cm, 12.6 * cm], repeatRows=1)
    cl_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), _PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.4, _BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(cl_tbl)

    story.append(Spacer(1, 14))
    story.append(
        Paragraph(
            "<b>Disclaimer:</b> This report is generated by GovDoc AI for pre-submission guidance only. "
            "It is NOT an official Tamil Nadu Government certificate, verification, or approval. "
            "Sensitive identifiers such as Aadhaar and bank account numbers are masked for privacy.",
            disclaimer_style,
        )
    )

    doc.build(story)
    buf.seek(0)
    return buf
