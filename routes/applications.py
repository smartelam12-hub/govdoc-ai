"""Application Management, Dashboard & Admin Routes."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from services.supabase_service import repo
from services.security_service import login_required, admin_required

applications_bp = Blueprint("applications", __name__)


@applications_bp.route("/dashboard")
@login_required
def dashboard():
    uid = session["user_id"]
    apps = repo.list_user_applications(uid)
    services = repo.list_services()
    stats = {
        "total_apps": len(apps),
        "total_docs": sum(int(a.get("doc_count") or 0) for a in apps),
        "total_errors": sum(int(a.get("error_count") or 0) for a in apps),
        "verified_apps": sum(1 for a in apps if a.get("status") == "verified"),
    }
    return render_template("dashboard.html", applications=apps, services=services, stats=stats)


@applications_bp.route("/applications/new", methods=["GET", "POST"])
@login_required
def new_application():
    services = repo.list_services()
    if request.method == "POST":
        service_id_raw = request.form.get("service_id", "")
        title = request.form.get("title", "").strip()
        try:
            service_id = int(service_id_raw)
            app = repo.create_application(session["user_id"], service_id, title)
            repo.log_audit(session["user_id"], "CREATE_APPLICATION", "application", app["id"], {"service_id": service_id})
            return redirect(url_for("documents.upload_page", app_id=app["id"]))
        except Exception as exc:
            flash(f"Could not create application: {exc}", "error")
    return render_template("select_service.html", services=services)


@applications_bp.route("/applications/<app_id>/delete", methods=["POST"])
@login_required
def delete_application(app_id: str):
    ok = repo.delete_application(app_id, session["user_id"])
    if ok:
        repo.log_audit(session["user_id"], "DELETE_APPLICATION", "application", app_id)
        flash("Application and its uploaded documents have been deleted.", "info")
    else:
        flash("Application not found or access denied.", "error")
    return redirect(url_for("applications.dashboard"))


@applications_bp.route("/admin", methods=["GET", "POST"])
@admin_required
def admin_dashboard():
    if request.method == "POST":
        service_id = request.form.get("service_id")
        income_raw = request.form.get("max_income_limit", "").strip()
        try:
            val = float(income_raw) if income_raw else None
            repo.update_service_income_limit(int(service_id), val)
            repo.log_audit(session["user_id"], "UPDATE_RULE", "application_type", str(service_id), {"max_income_limit": val})
            flash("Service income guideline updated.", "success")
        except Exception as exc:
            flash(f"Failed to update rule: {exc}", "error")
        return redirect(url_for("applications.admin_dashboard"))

    overview = repo.get_admin_overview()
    return render_template("admin.html", overview=overview, db_mode=repo.mode)


# ---- REST API Endpoints ----
@applications_bp.route("/api/services", methods=["GET"])
def api_services():
    return jsonify({"services": repo.list_services()})


@applications_bp.route("/api/applications", methods=["POST"])
@login_required
def api_create_application():
    data = request.get_json(silent=True) or {}
    try:
        app = repo.create_application(
            session["user_id"],
            int(data["service_id"]),
            data.get("title", ""),
        )
        return jsonify({"application": app}), 201
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@applications_bp.route("/api/applications/<app_id>", methods=["GET"])
@login_required
def api_get_application(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        return jsonify({"error": "Application not found."}), 404
    return jsonify({
        "application": app,
        "documents": repo.list_documents(app_id),
        "fields": repo.get_fields_by_app(app_id),
        "results": repo.get_verification_results(app_id),
        "checklist": repo.get_checklist(app_id),
    })
