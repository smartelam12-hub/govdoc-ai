"""Stage 5: Bilingual Tamil & English LLM Explanation Assistant.

Design rule: The LLM NEVER decides document authenticity or alters extracted fields.
It only converts structured rule-engine findings into simple, empathetic Tamil + English
guidance. Uses local Ollama when enabled & reachable, otherwise falls back to a
deterministic, zero-hallucination bilingual template engine.
"""
import json
import urllib.request
import urllib.error
from typing import Dict, Any, List


def _build_grounded_fallback(
    service_name: str,
    service_name_ta: str,
    verification: Dict[str, Any],
    checklist: List[Dict[str, Any]],
) -> Dict[str, Any]:
    results = verification.get("results", [])
    actionable = [r for r in results if r.get("status") not in ("MATCH", "NOT_CHECKABLE")]
    errors = [r for r in actionable if r.get("severity") == "error"]
    warnings = [r for r in actionable if r.get("severity") == "warning"]

    if not actionable:
        summary_ta = (
            f"உங்கள் {service_name_ta} விண்ணப்பத்திற்காகப் பதிவேற்றிய ஆவணங்கள் அனைத்தும் அடிப்படைச் "
            "சரிபார்ப்பில் பொருந்தியுள்ளன. இறுதியாக நேரில் விவரங்களை ஒருமுறை சரிபார்த்து "
            "அதிகாரப்பூர்வ அரசு இணையதளத்தில் விண்ணப்பிக்கலாம்."
        )
        summary_en = (
            f"All uploaded documents for your {service_name} application passed the automated "
            "cross-document checks. Review your details once and proceed on the official portal. "
            "Note: this tool provides guidance only and is not official government approval."
        )
        manual_review = False
    else:
        summary_ta = (
            f"உங்கள் {service_name_ta} ஆவணங்களைச் சரிபார்த்ததில் "
            f"{len(errors)} முக்கியக் குறை(கள்) மற்றும் {len(warnings)} கவனிக்க வேண்டிய குறிப்பு(கள்) "
            "கண்டறியப்பட்டுள்ளன. கீழே உள்ள திருத்தப் பட்டியலைப் பின்பற்றி ஆவணங்களைச் சரிபார்க்கவும்."
        )
        summary_en = (
            f"Verification for your {service_name} application found {len(errors)} issue(s) "
            f"requiring correction and {len(warnings)} item(s) flagged for manual review. "
            "Follow the checklist below before submitting your official application."
        )
        manual_review = True

    return {
        "engine": "grounded_bilingual_engine",
        "summary_ta": summary_ta,
        "summary_en": summary_en,
        "issues": [
            {
                "rule_id": r.get("rule_id"),
                "status": r.get("status"),
                "severity": r.get("severity"),
                "explanation_ta": r.get("explanation_ta"),
                "explanation_en": r.get("explanation_en"),
            }
            for r in actionable
        ],
        "correction_checklist": [
            {
                "priority": c.get("priority"),
                "task_ta": c.get("task_description_ta"),
                "task_en": c.get("task_description_en"),
            }
            for c in checklist
        ],
        "manual_review_required": manual_review,
        "disclaimer_ta": "குறிப்பு: இது ஒரு AI உதவித் தளம் மட்டுமே; இது தமிழ்நாடு அரசின் அதிகாரப்பூர்வ ஒப்புதல் அல்ல.",
        "disclaimer_en": "Disclaimer: This platform provides pre-submission guidance only and does not represent official Tamil Nadu Government approval.",
    }


def generate_explanation(
    service_name: str,
    service_name_ta: str,
    verification: Dict[str, Any],
    checklist: List[Dict[str, Any]],
    *,
    ollama_enabled: bool = False,
    ollama_url: str = "http://localhost:11434",
    ollama_model: str = "llama3.1:8b",
) -> Dict[str, Any]:
    """Generate structured bilingual explanation JSON via Ollama or grounded fallback."""
    fallback = _build_grounded_fallback(service_name, service_name_ta, verification, checklist)
    if not ollama_enabled:
        return fallback

    actionable = [r for r in verification.get("results", []) if r.get("status") not in ("MATCH", "NOT_CHECKABLE")]
    prompt = (
        "You are a Tamil Nadu government application assistance AI.\n"
        "Explain ONLY the verification issues listed below in simple Tamil and English.\n"
        "RULES: 1. Never invent government rules. 2. Never modify extracted values. "
        "3. Never claim official approval/rejection. 4. Return strictly valid JSON with keys: "
        'summary_ta, summary_en, manual_review_required.\n'
        f"SERVICE: {service_name}\n"
        f"FINDINGS: {json.dumps(actionable, ensure_ascii=False)}"
    )

    payload = json.dumps({
        "model": ollama_model,
        "prompt": prompt,
        "format": "json",
        "stream": False,
    }).encode("utf-8")

    try:
        req = urllib.request.Request(
            f"{ollama_url}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            parsed = json.loads(body.get("response", "{}"))
            if parsed.get("summary_ta") and parsed.get("summary_en"):
                fallback["engine"] = f"ollama:{ollama_model}"
                fallback["summary_ta"] = parsed["summary_ta"]
                fallback["summary_en"] = parsed["summary_en"]
                fallback["manual_review_required"] = bool(parsed.get("manual_review_required", True))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        # Gracefully keep grounded bilingual explanation
        pass

    return fallback


def answer_user_question(
    question: str,
    service_name: str,
    service_name_ta: str,
    verification_results: List[Dict[str, Any]],
    checklist: List[Dict[str, Any]],
    lang: str = "ta",
) -> Dict[str, Any]:
    """Answer citizen questions grounded strictly in their application's verification results."""
    q = (question or "").strip().lower()
    actionable = [r for r in verification_results if r.get("status") not in ("MATCH", "NOT_CHECKABLE")]

    if any(k in q for k in ("name", "பெயர்", "mismatch", "பொருந்த")):
        hits = [r for r in actionable if "NAME" in (r.get("issue_type") or "")]
        if hits:
            ans_ta = " ".join(r["explanation_ta"] for r in hits)
            ans_en = " ".join(r["explanation_en"] for r in hits)
        else:
            ans_ta = "பதிவேற்றிய ஆவணங்களுக்கு இடையே பெயர் வேறுபாடு எதுவும் கண்டறியப்படவில்லை."
            ans_en = "No name mismatches were detected across your uploaded documents."
    elif any(k in q for k in ("missing", "இல்லை", "upload", "பதிவேற்ற", "photo", "புகைப்படம்")):
        hits = [r for r in actionable if r.get("status") == "MISSING"]
        if hits:
            ans_ta = " ".join(r["explanation_ta"] for r in hits)
            ans_en = " ".join(r["explanation_en"] for r in hits)
        else:
            ans_ta = "அனைத்து கட்டாய ஆவணங்களும் பதிவேற்றப்பட்டுள்ளன."
            ans_en = "All mandatory documents have been uploaded."
    elif any(k in q for k in ("income", "வருமான", "expir", "காலாவதி", "date", "தேதி")):
        hits = [r for r in verification_results if r.get("rule_id") in ("R004", "R005", "R006")]
        if hits:
            ans_ta = " ".join(r["explanation_ta"] for r in hits)
            ans_en = " ".join(r["explanation_en"] for r in hits)
        else:
            ans_ta = "வருமானம் அல்லது தேதி தொடர்பான குறிப்புகள் எதுவும் இல்லை."
            ans_en = "No income or certificate date issues were recorded."
    elif any(k in q for k in ("checklist", "next", "சரிசெய்", "என்ன செய்ய", "step", "பட்டியல்")):
        if checklist:
            ans_ta = "சரிசெய்ய வேண்டியவை: " + " | ".join(c["task_description_ta"] for c in checklist if not c.get("completed"))
            ans_en = "Recommended next steps: " + " | ".join(c["task_description_en"] for c in checklist if not c.get("completed"))
        else:
            ans_ta = "தற்போது எந்த திருத்தப் பணியும் நிலுவையில் இல்லை."
            ans_en = "There are no pending correction tasks right now."
    else:
        if actionable:
            ans_ta = (
                f"உங்கள் {service_name_ta} விண்ணப்பத்தில் {len(actionable)} குறிப்புகள் உள்ளன: "
                + " ".join(r["explanation_ta"] for r in actionable[:3])
            )
            ans_en = (
                f"Your {service_name} application currently has {len(actionable)} item(s) to check: "
                + " ".join(r["explanation_en"] for r in actionable[:3])
            )
        else:
            ans_ta = f"உங்கள் {service_name_ta} ஆவணங்கள் அனைத்தும் அடிப்படைச் சரிபார்ப்பில் பொருந்தியுள்ளன."
            ans_en = f"All documents for your {service_name} application passed the automated checks."

    return {
        "answer_ta": ans_ta,
        "answer_en": ans_en,
        "primary_answer": ans_ta if lang == "ta" else ans_en,
        "grounded_on_items": len(actionable),
    }
