"""Verification Engine, Checklist & PDF Report Routes."""
from flask import (
    Blueprint, render_template, redirect, url_for, session,
    flash, jsonify, send_file, abort, request,
)

from config import Config
from services.supabase_service import repo
from services.security_service import login_required
from services.report_service import generate_verification_pdf
from ai_engine.verification_engine import verify_application
from ai_engine.checklist_generator import generate_checklist
from ai_engine.llm_assistant import generate_explanation
from ai_engine.tamil_nlp import doc_label

verification_bp = Blueprint("verification", __name__)


def _execute_verification(app_id: str, user_id: str):
    app = repo.get_application_for_user(app_id, user_id, session.get("role") == "admin")
    if not app:
        return None
    service = repo.get_service(app["application_type_id"])
    required_docs = service.get("required_documents", [])
    documents = repo.list_documents(app_id)
    fields_by_doc = repo.get_fields_by_app(app_id)

    ver = verify_application(
        service,
        required_docs,
        documents,
        fields_by_doc,
        ocr_conf_threshold=Config.OCR_CONFIDENCE_THRESHOLD,
        name_match_threshold=Config.NAME_MATCH_THRESHOLD,
        name_review_threshold=Config.NAME_REVIEW_THRESHOLD,
        default_income_max_days=Config.INCOME_CERT_VALIDITY_DAYS,
    )
    checklist = generate_checklist(ver["results"])
    explanation = generate_explanation(
        service["service_name"],
        service["service_name_ta"],
        ver,
        checklist,
        ollama_enabled=Config.OLLAMA_ENABLED,
        ollama_url=Config.OLLAMA_URL,
        ollama_model=Config.OLLAMA_MODEL,
    )

    repo.replace_verification_results(app_id, ver["results"])
    repo.replace_checklist(app_id, checklist)
    repo.update_application_summary(
        app_id,
        ver["status"],
        ver["readiness_score"],
        explanation["summary_ta"],
        explanation["summary_en"],
    )
    repo.log_audit(
        user_id,
        "RUN_VERIFICATION",
        "application",
        app_id,
        {"status": ver["status"], "readiness_score": ver["readiness_score"], "llm_engine": explanation["engine"]},
    )
    return {"verification": ver, "checklist": checklist, "explanation": explanation}


@verification_bp.route("/applications/<app_id>/verify", methods=["POST"])
@login_required
def run_verification(app_id: str):
    out = _execute_verification(app_id, session["user_id"])
    if out is None:
        abort(404)
    flash("AI document verification completed.", "success")
    return redirect(url_for("verification.results_page", app_id=app_id))


@verification_bp.route("/applications/<app_id>/results", methods=["GET"])
@login_required
def results_page(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        abort(404)
    service = repo.get_service(app["application_type_id"])
    documents = repo.list_documents(app_id)
    fields_by_doc = repo.get_fields_by_app(app_id)
    results = repo.get_verification_results(app_id)
    checklist = repo.get_checklist(app_id)

    # Cross-document comparison matrix for Name, DOB, District, Community
    matrix = []
    for d in documents:
        if d["document_type"] == "photograph":
            continue
        fmap = fields_by_doc.get(d["id"], {})
        matrix.append({
            "document_type": d["document_type"],
            "label_en": doc_label(d["document_type"], "en"),
            "label_ta": doc_label(d["document_type"], "ta"),
            "name": fmap.get("name", {}).get("value", "—"),
            "dob": fmap.get("dob", {}).get("value", "—"),
            "district": fmap.get("district", {}).get("value", "—"),
            "avg_confidence": float(d.get("avg_confidence") or 0),
        })

    counts = {
        "matches": sum(1 for r in results if r.get("status") == "MATCH"),
        "errors": sum(1 for r in results if r.get("severity") == "error"),
        "warnings": sum(1 for r in results if r.get("severity") == "warning"),
        "total": len(results),
    }

    return render_template(
        "verification.html",
        application=app,
        service=service,
        documents=documents,
        results=results,
        checklist=checklist,
        matrix=matrix,
        counts=counts,
    )


@verification_bp.route("/applications/<app_id>/checklist", methods=["GET"])
@login_required
def checklist_page(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        abort(404)
    service = repo.get_service(app["application_type_id"])
    items = repo.get_checklist(app_id)
    done = sum(1 for i in items if i.get("completed"))
    pct = round((done / len(items)) * 100) if items else 100
    return render_template(
        "checklist.html",
        application=app,
        service=service,
        items=items,
        done_count=done,
        progress_pct=pct,
    )


@verification_bp.route("/applications/<app_id>/checklist/<item_id>/toggle", methods=["POST"])
@login_required
def toggle_checklist(app_id: str, item_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        return jsonify({"error": "Not found"}), 404
    data = request.get_json(silent=True) or {}
    completed = bool(data.get("completed", request.form.get("completed") == "true"))
    ok = repo.toggle_checklist_item(item_id, app_id, completed)
    if request.is_json:
        return jsonify({"ok": ok, "completed": completed})
    return redirect(url_for("verification.checklist_page", app_id=app_id))


@verification_bp.route("/applications/<app_id>/report.pdf", methods=["GET"])
@login_required
def download_report(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        abort(404)
    service = repo.get_service(app["application_type_id"])
    documents = repo.list_documents(app_id)
    fields_by_doc = repo.get_fields_by_app(app_id)
    results = repo.get_verification_results(app_id)
    checklist = repo.get_checklist(app_id)

    pdf_buf = generate_verification_pdf(
        app,
        service,
        documents,
        fields_by_doc,
        results,
        checklist,
        applicant_name=session.get("full_name", ""),
    )
    repo.log_audit(session["user_id"], "DOWNLOAD_REPORT", "application", app_id)
    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"GovDocAI_Report_{service['code']}_{app_id[:8]}.pdf",
    )


# ---- REST API Endpoints ----
@verification_bp.route("/api/verify/<app_id>", methods=["POST"])
@login_required
def api_verify(app_id: str):
    out = _execute_verification(app_id, session["user_id"])
    if out is None:
        return jsonify({"error": "Application not found."}), 404
    return jsonify(out)


@verification_bp.route("/api/results/<app_id>", methods=["GET"])
@login_required
def api_results(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        return jsonify({"error": "Application not found."}), 404
    return jsonify({"results": repo.get_verification_results(app_id)})


@verification_bp.route("/api/checklist/<app_id>", methods=["GET"])
@login_required
def api_checklist(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        return jsonify({"error": "Application not found."}), 404
    return jsonify({"checklist": repo.get_checklist(app_id)})


@verification_bp.route("/api/reports/<app_id>", methods=["GET"])
@login_required
def api_report(app_id: str):
    return download_report(app_id)
