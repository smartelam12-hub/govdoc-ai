"""Bilingual Tamil & English AI Assistant Routes."""
from flask import Blueprint, render_template, request, jsonify, session, abort
from services.supabase_service import repo
from services.security_service import login_required
from ai_engine.llm_assistant import answer_user_question

assistant_bp = Blueprint("assistant", __name__)


@assistant_bp.route("/applications/<app_id>/assistant", methods=["GET"])
@login_required
def assistant_page(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        abort(404)
    service = repo.get_service(app["application_type_id"])
    results = repo.get_verification_results(app_id)
    checklist = repo.get_checklist(app_id)
    return render_template(
        "assistant.html",
        application=app,
        service=service,
        results=results,
        checklist=checklist,
    )


@assistant_bp.route("/api/assistant/explain", methods=["POST"])
@login_required
def api_assistant_explain():
    data = request.get_json(silent=True) or {}
    app_id = data.get("application_id", "")
    question = data.get("question", "")
    lang = data.get("language", session.get("lang", "ta"))

    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        return jsonify({"error": "Application not found."}), 404
    service = repo.get_service(app["application_type_id"])
    results = repo.get_verification_results(app_id)
    checklist = repo.get_checklist(app_id)

    reply = answer_user_question(
        question,
        service["service_name"],
        service["service_name_ta"],
        results,
        checklist,
        lang=lang,
    )
    return jsonify(reply)
