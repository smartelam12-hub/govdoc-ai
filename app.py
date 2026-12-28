"""GovDoc AI — Main Flask Application Entry Point."""
from flask import Flask, render_template, session, jsonify, abort, request
from config import Config
from services.supabase_service import repo
from services.scholarship_catalog import (
    SCHOLARSHIPS,
    SCHOLARSHIPS_BY_SLUG,
    correction_guide_for,
    evaluate_eligibility,
)
from ai_engine.tamil_nlp import doc_label, field_label
from routes.auth import auth_bp
from routes.applications import applications_bp
from routes.documents import documents_bp
from routes.verification import verification_bp
from routes.assistant import assistant_bp


def create_app() -> Flask:
    Config.ensure_dirs()
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = Config.SECRET_KEY

    # Register modular blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(applications_bp)
    app.register_blueprint(documents_bp)
    app.register_blueprint(verification_bp)
    app.register_blueprint(assistant_bp)

    @app.context_processor
    def inject_globals():
        lang = session.get("lang", "ta")
        return {
            "current_lang": lang,
            "db_mode": repo.mode,
            "schema_missing": getattr(repo, "schema_missing", False),
            "doc_label": doc_label,
            "field_label": field_label,
            "correction_guide_for": correction_guide_for,
        }

    @app.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @app.route("/")
    def index():
        services = repo.list_services()
        return render_template("index.html", services=services, scholarships=SCHOLARSHIPS)

    @app.route("/scholarships")
    def scholarships_list():
        return render_template("scholarships.html", scholarships=SCHOLARSHIPS)

    @app.route("/scholarships/<slug>")
    def scholarship_detail(slug):
        sch = SCHOLARSHIPS_BY_SLUG.get(slug)
        if not sch:
            abort(404)
        return render_template("scholarship_detail.html", sch=sch)

    @app.route("/contact")
    def contact():
        return render_template("contact.html")

    @app.route("/eligibility-check", methods=["GET", "POST"])
    def eligibility_check():
        form_data = {
            "institution": "",
            "level": "",
            "religion": "",
            "community": "",
            "income": "",
            "gender": "",
        }
        results = None
        if request.method == "POST":
            form_data = {
                "institution": request.form.get("institution", "").strip(),
                "level": request.form.get("level", "").strip(),
                "religion": request.form.get("religion", "").strip(),
                "community": request.form.get("community", "").strip(),
                "income": request.form.get("income", "").strip(),
                "gender": request.form.get("gender", "").strip(),
            }
            income_val = None
            if form_data["income"]:
                try:
                    income_val = int(float(form_data["income"]))
                except ValueError:
                    income_val = None
            results = evaluate_eligibility(
                institution=form_data["institution"],
                level=form_data["level"],
                religion=form_data["religion"],
                community=form_data["community"],
                income=income_val,
                gender=form_data["gender"],
            )
        return render_template("eligibility_check.html", form_data=form_data, results=results)

    @app.route("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "db_mode": repo.mode,
            "ollama_enabled": Config.OLLAMA_ENABLED,
            "ocr_engine_setting": Config.OCR_ENGINE,
        })

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=Config.FLASK_ENV == "development")
