"""Document Upload, OCR Extraction Preview & Manual Correction Routes."""
from io import BytesIO
from flask import (
    Blueprint, render_template, request, redirect, url_for,
    session, flash, jsonify, send_file, abort,
)

from config import Config
from services.supabase_service import repo
from services.security_service import (
    login_required, validate_uploaded_file, sanitize_filename, compute_sha256,
)
from ai_engine.ocr_engine import run_ocr
from ai_engine.document_classifier import classify_document
from ai_engine.field_extractor import extract_fields
from ai_engine.tamil_nlp import doc_label, FIELD_LABELS
from sample_data.generate_samples import generate_sample_bundle_bytes

documents_bp = Blueprint("documents", __name__)


def _process_and_store_document(app_id: str, user_id: str, document_type: str, filename: str, file_bytes: bytes):
    """Validate, store privately, execute OCR + classification + NLP extraction."""
    ok, err, ext, mime = validate_uploaded_file(
        filename,
        file_bytes,
        Config.ALLOWED_EXTENSIONS,
        Config.MAX_CONTENT_LENGTH,
    )
    if not ok:
        raise ValueError(err)

    file_hash = compute_sha256(file_bytes)
    safe_name = sanitize_filename(filename, ext)
    storage_path = f"{user_id}/{app_id}/{safe_name}"

    repo.storage.save_file(storage_path, file_bytes, mime)
    local_path = repo.storage.get_local_copy_path(storage_path)

    ocr_res = run_ocr(local_path, document_type_hint=document_type, preferred_engine=Config.OCR_ENGINE)
    raw_text = ocr_res.get("raw_text", "")
    avg_conf = float(ocr_res.get("avg_confidence", 0))
    classification = classify_document(raw_text, filename=filename, hinted_type=document_type)

    extracted = {}
    if document_type != "photograph" and raw_text:
        extracted = extract_fields(
            raw_text,
            document_type=document_type,
            base_confidence=avg_conf,
            ocr_field_confidences=ocr_res.get("field_confidences", {}),
        )

    doc_record = repo.add_document({
        "application_id": app_id,
        "document_type": document_type,
        "original_filename": filename,
        "mime_type": mime,
        "file_size_bytes": len(file_bytes),
        "storage_path": storage_path,
        "file_hash": file_hash,
        "ocr_engine": ocr_res.get("engine", "unknown"),
        "ocr_status": "processed",
        "raw_text": raw_text,
        "avg_confidence": avg_conf,
    })
    repo.replace_extracted_fields(doc_record["id"], extracted, manually_corrected=False)
    repo.log_audit(
        user_id,
        "UPLOAD_DOCUMENT",
        "document",
        doc_record["id"],
        {"document_type": document_type, "engine": ocr_res.get("engine"), "predicted": classification["document_type"]},
    )
    return doc_record, extracted, classification


@documents_bp.route("/applications/<app_id>/upload", methods=["GET", "POST"])
@login_required
def upload_page(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        abort(404)
    service = repo.get_service(app["application_type_id"])
    required_docs = service.get("required_documents", [])

    if request.method == "POST":
        doc_type = request.form.get("document_type", "").strip()
        uploaded = request.files.get("file")
        if not doc_type or not uploaded or not uploaded.filename:
            flash("Please select a document type and choose a PDF, JPG, or PNG file.", "error")
            return redirect(url_for("documents.upload_page", app_id=app_id))
        try:
            file_bytes = uploaded.read()
            _process_and_store_document(app_id, session["user_id"], doc_type, uploaded.filename, file_bytes)
            flash(f"{doc_label(doc_type, 'en')} uploaded and processed with OCR.", "success")
        except ValueError as exc:
            flash(str(exc), "error")
        except Exception as exc:
            flash(f"Upload failed: {exc}", "error")
        return redirect(url_for("documents.upload_page", app_id=app_id))

    uploaded_docs = repo.list_documents(app_id)
    uploaded_by_type = {d["document_type"]: d for d in uploaded_docs}
    fields_by_doc = repo.get_fields_by_app(app_id)
    return render_template(
        "upload.html",
        application=app,
        service=service,
        required_docs=required_docs,
        uploaded_by_type=uploaded_by_type,
        fields_by_doc=fields_by_doc,
        max_mb=Config.MAX_UPLOAD_SIZE_MB,
    )


@documents_bp.route("/applications/<app_id>/load-samples", methods=["POST"])
@login_required
def load_sample_documents(app_id: str):
    """Generate and upload realistic synthetic Tamil Nadu student documents for demo/viva."""
    app = repo.get_application_for_user(app_id, session["user_id"])
    if not app:
        abort(404)
    service = repo.get_service(app["application_type_id"])
    allowed_types = {r["document_type"] for r in service.get("required_documents", [])}
    bundle = generate_sample_bundle_bytes(include_photograph=False)

    loaded = 0
    for item in bundle:
        # Skip photograph intentionally to demonstrate missing document detection (R001)
        if item["document_type"] not in allowed_types:
            continue
        _process_and_store_document(
            app_id,
            session["user_id"],
            item["document_type"],
            item["filename"],
            item["bytes"],
        )
        loaded += 1

    flash(
        f"Loaded {loaded} synthetic demo documents (with an intentional name mismatch, low-confidence cert number, and missing photo so you can test the AI verification).",
        "success",
    )
    return redirect(url_for("documents.upload_page", app_id=app_id))


@documents_bp.route("/applications/<app_id>/ocr", methods=["GET", "POST"])
@login_required
def ocr_review_page(app_id: str):
    app = repo.get_application_for_user(app_id, session["user_id"], session.get("role") == "admin")
    if not app:
        abort(404)
    service = repo.get_service(app["application_type_id"])

    if request.method == "POST":
        doc_id = request.form.get("document_id", "").strip()
        doc = repo.get_document(doc_id)
        if not doc or doc["application_id"] != app_id:
            abort(403)
        updated_count = 0
        for key, val in request.form.items():
            if not key.startswith("field__"):
                continue
            fname = key.replace("field__", "", 1)
            repo.upsert_extracted_field(doc_id, fname, val.strip(), confidence=100.0, manually_corrected=True)
            updated_count += 1
        repo.log_audit(session["user_id"], "MANUAL_OCR_EDIT", "document", doc_id, {"fields_updated": updated_count})
        flash("OCR fields updated. Click 'Run Verification' to re-check your application.", "success")
        return redirect(url_for("documents.ocr_review_page", app_id=app_id))

    docs = repo.list_documents(app_id)
    fields_by_doc = repo.get_fields_by_app(app_id)
    return render_template(
        "ocr_review.html",
        application=app,
        service=service,
        documents=docs,
        fields_by_doc=fields_by_doc,
        field_labels=FIELD_LABELS,
    )


@documents_bp.route("/documents/<doc_id>/preview")
@login_required
def preview_document(doc_id: str):
    """Authorized private file preview (replaces public Storage URLs)."""
    doc = repo.get_document(doc_id)
    if not doc:
        abort(404)
    app = repo.get_application_for_user(doc["application_id"], session["user_id"], session.get("role") == "admin")
    if not app:
        abort(403)
    data = repo.storage.read_file_bytes(doc["storage_path"])
    if data is None:
        abort(404)
    return send_file(BytesIO(data), mimetype=doc["mime_type"], download_name=doc["original_filename"])


# ---- REST API Endpoints ----
@documents_bp.route("/api/documents/upload", methods=["POST"])
@login_required
def api_upload_document():
    app_id = request.form.get("application_id", "")
    doc_type = request.form.get("document_type", "")
    uploaded = request.files.get("file")
    app = repo.get_application_for_user(app_id, session["user_id"])
    if not app:
        return jsonify({"error": "Application not found or access denied."}), 404
    if not doc_type or not uploaded or not uploaded.filename:
        return jsonify({"error": "application_id, document_type, and file are required."}), 400
    try:
        doc_rec, extracted, cls = _process_and_store_document(
            app_id, session["user_id"], doc_type, uploaded.filename, uploaded.read()
        )
        return jsonify({"document": doc_rec, "extracted_fields": extracted, "classification": cls}), 201
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400


@documents_bp.route("/api/documents/process", methods=["POST"])
@login_required
def api_reprocess_document():
    data = request.get_json(silent=True) or {}
    doc_id = data.get("document_id", "")
    doc = repo.get_document(doc_id)
    if not doc:
        return jsonify({"error": "Document not found."}), 404
    app = repo.get_application_for_user(doc["application_id"], session["user_id"])
    if not app:
        return jsonify({"error": "Access denied."}), 403
    local_path = repo.storage.get_local_copy_path(doc["storage_path"])
    ocr_res = run_ocr(local_path, document_type_hint=doc["document_type"], preferred_engine=Config.OCR_ENGINE)
    extracted = extract_fields(
        ocr_res.get("raw_text", ""),
        document_type=doc["document_type"],
        base_confidence=float(ocr_res.get("avg_confidence", 0)),
        ocr_field_confidences=ocr_res.get("field_confidences", {}),
    )
    repo.replace_extracted_fields(doc_id, extracted, manually_corrected=False)
    return jsonify({"ocr": ocr_res, "extracted_fields": extracted})
