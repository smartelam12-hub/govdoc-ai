"""GovDoc AI — Main Flask Application Entry Point."""
from flask import Flask, render_template, session, jsonify
from config import Config
from services.supabase_service import repo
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
        return render_template("index.html", services=services)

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
