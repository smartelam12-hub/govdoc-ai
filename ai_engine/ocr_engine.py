"""Stage 2: Multi-tier Tamil + English OCR Engine.

Priority in 'auto' mode:
  1. PaddleOCR (PP-OCRv5 Tamil/English) if installed
  2. Tesseract OCR (tam+eng) if binary & pytesseract available
  3. PyMuPDF (fitz) native text extraction for digital PDFs
  4. Embedded PNG metadata text (for synthetic demo documents) / quality-only photo check
"""
from pathlib import Path
from typing import Dict, Any, List
import json

from ai_engine.preprocessing import preprocess_image

try:
    import pymupdf as fitz  # PyMuPDF
except ImportError:  # pragma: no cover
    fitz = None

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

# Lazy singletons so Flask startup remains instant
_PADDLE_OCR_INSTANCE = None
_PADDLE_CHECKED = False


def _try_paddleocr(image_path: str) -> Dict[str, Any] | None:
    global _PADDLE_OCR_INSTANCE, _PADDLE_CHECKED
    if not _PADDLE_CHECKED:
        _PADDLE_CHECKED = True
        try:
            from paddleocr import PaddleOCR  # type: ignore
            _PADDLE_OCR_INSTANCE = PaddleOCR(lang="ta", use_textline_orientation=True)
        except Exception:
            _PADDLE_OCR_INSTANCE = None

    if _PADDLE_OCR_INSTANCE is None:
        return None

    try:
        result = _PADDLE_OCR_INSTANCE.predict(image_path)
        lines: List[str] = []
        scores: List[float] = []
        for page in result:
            data = page.json() if callable(getattr(page, "json", None)) else getattr(page, "json", {})
            res = data.get("res", {}) if isinstance(data, dict) else {}
            texts = res.get("rec_texts", []) or []
            confs = res.get("rec_scores", []) or []
            lines.extend([str(t) for t in texts])
            scores.extend([float(c) * 100.0 for c in confs])
        if not lines:
            return None
        avg_conf = round(sum(scores) / len(scores), 1) if scores else 85.0
        return {
            "engine": "paddleocr_ta",
            "raw_text": "\n".join(lines),
            "avg_confidence": avg_conf,
            "field_confidences": {},
        }
    except Exception:
        return None


def _try_tesseract(image_path: str) -> Dict[str, Any] | None:
    try:
        import pytesseract  # type: ignore
        if Image is None:
            return None
        img = Image.open(image_path)
        data = pytesseract.image_to_data(img, lang="tam+eng", output_type=pytesseract.Output.DICT)
        words = []
        confs = []
        for text, conf in zip(data.get("text", []), data.get("conf", [])):
            if str(text).strip():
                words.append(str(text).strip())
                try:
                    c = float(conf)
                    if c >= 0:
                        confs.append(c)
                except ValueError:
                    pass
        if not words:
            return None
        avg_conf = round(sum(confs) / len(confs), 1) if confs else 80.0
        return {
            "engine": "tesseract_tam_eng",
            "raw_text": " ".join(words),
            "avg_confidence": avg_conf,
            "field_confidences": {},
        }
    except Exception:
        return None


def _try_pymupdf_pdf(pdf_path: str) -> Dict[str, Any] | None:
    if fitz is None:
        return None
    try:
        doc = fitz.open(pdf_path)
        pages_text = [page.get_text("text") for page in doc]
        doc.close()
        text = "\n".join(t.strip() for t in pages_text if t.strip())
        if not text:
            return None
        return {
            "engine": "pymupdf_pdf_text",
            "raw_text": text,
            "avg_confidence": 96.0,
            "field_confidences": {},
        }
    except Exception:
        return None


def _try_png_embedded_text(image_path: str) -> Dict[str, Any] | None:
    """Read embedded synthetic OCR text layer stored in PNG tEXt chunk if present."""
    if Image is None:
        return None
    try:
        with Image.open(image_path) as img:
            raw = img.info.get("govdoc_ocr_text")
            if not raw:
                return None
            conf_raw = img.info.get("govdoc_ocr_conf")
            avg_conf = float(conf_raw) if conf_raw else 94.0
            field_confs_raw = img.info.get("govdoc_field_confs")
            field_confs = json.loads(field_confs_raw) if field_confs_raw else {}
            return {
                "engine": "synthetic_ocr_text_layer",
                "raw_text": str(raw),
                "avg_confidence": round(avg_conf, 1),
                "field_confidences": field_confs,
            }
    except Exception:
        return None


def run_ocr(file_path: str, document_type_hint: str = "", preferred_engine: str = "auto") -> Dict[str, Any]:
    """
    Execute preprocessing + OCR on an image or PDF document.
    Always returns a structured dict with engine, raw_text, avg_confidence, preprocessing metrics.
    """
    path = Path(file_path)
    ext = path.suffix.lower().lstrip(".")

    if document_type_hint == "photograph":
        prep = preprocess_image(str(path))
        return {
            "engine": "image_quality_check",
            "raw_text": "",
            "avg_confidence": round(float(prep.get("quality_score", 92.0)), 1),
            "field_confidences": {},
            "preprocessing": prep,
            "status": "processed",
        }

    if ext == "pdf":
        pdf_res = _try_pymupdf_pdf(str(path))
        if pdf_res:
            pdf_res["preprocessing"] = {"success": True, "note": "Digital PDF text extracted directly."}
            pdf_res["status"] = "processed"
            return pdf_res
        return {
            "engine": "pdf_needs_ocr",
            "raw_text": "",
            "avg_confidence": 0.0,
            "field_confidences": {},
            "preprocessing": {"success": True, "note": "Scanned PDF without text layer. Install PaddleOCR/Tesseract for raster OCR."},
            "status": "processed",
        }

    # Image file: preprocess first
    prep = preprocess_image(str(path))

    # For synthetic sample PNGs with embedded text, read directly unless PaddleOCR explicitly forced
    if preferred_engine in ("auto", "synthetic"):
        embedded = _try_png_embedded_text(str(path))
        if embedded:
            embedded["preprocessing"] = prep
            embedded["status"] = "processed"
            return embedded

    if preferred_engine in ("auto", "paddleocr"):
        p_res = _try_paddleocr(str(path))
        if p_res:
            p_res["preprocessing"] = prep
            p_res["status"] = "processed"
            return p_res

    if preferred_engine in ("auto", "tesseract"):
        t_res = _try_tesseract(str(path))
        if t_res:
            t_res["preprocessing"] = prep
            t_res["status"] = "processed"
            return t_res

    return {
        "engine": "manual_entry_fallback",
        "raw_text": "",
        "avg_confidence": round(min(60.0, float(prep.get("quality_score", 50.0))), 1),
        "field_confidences": {},
        "preprocessing": prep,
        "status": "processed",
        "note": "No neural OCR engine (PaddleOCR/Tesseract) installed. Enter or edit extracted fields manually.",
    }
