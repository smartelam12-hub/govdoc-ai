# GovDoc AI — Intelligent Government Document Verification & Application Assistance

A bilingual (Tamil + English) AI-powered pre-submission document verification platform built with **Flask**, **OpenCV**, **PaddleOCR / Tesseract / PyMuPDF**, **NLP**, **local Ollama LLM support**, and **Supabase** (with zero-config local SQLite fallback).

> **Disclaimer:** GovDoc AI provides pre-submission guidance only. It is **not** affiliated with the Tamil Nadu Government and does **not** certify official document authenticity or approval.

## Quick Start (Runs Immediately Out of the Box)

```powershell
python -m pip install -r requirements.txt
python sample_data/generate_samples.py
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

### Local Demo Accounts (Local SQLite Mode)
| Role | Email | Password |
|---|---|---|
| Student / Citizen | `student@govdoc.demo` | `Demo@1234` |
| Admin | `admin@govdoc.demo` | `Admin@1234` |

Inside any application's **Upload** page, click **"Load Demo Student Docs"** to generate synthetic fictional Tamil Nadu documents (including an intentional minor name variation, low-confidence certificate number, and missing photograph) and test the entire OCR → Manual Review → 8-Rule Verification → Tamil AI Explanation → Checklist → PDF Report flow.

## Connecting Supabase Cloud (PostgreSQL + Auth + Private Storage)

1. Create a new Supabase project.
2. Open **SQL Editor → New Query** and run [`supabase/schema.sql`](supabase/schema.sql).
   - Creates all tables (`profiles`, `application_types`, `required_documents`, `applications`, `documents`, `extracted_fields`, `verification_results`, `checklist_items`, `audit_logs`).
   - Enables strict Row Level Security (`TO authenticated`, `(select auth.uid())`, parent-application ownership checks).
   - Creates the private `government-documents` Storage bucket with folder-scoped policies.
3. Copy `.env.example` to `.env` and set:
   ```env
   DB_MODE=supabase
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your_publishable_key
   SUPABASE_SERVICE_ROLE_KEY=your_server_only_service_role_key
   ```

## Enabling Full Local Neural OCR & Ollama LLM (Optional)

- **Tamil + English OCR**: install `requirements-ocr.txt` (`paddlepaddle`, `paddleocr`, or `pytesseract` with `tam+eng` traineddata).
- **Local LLM Explanations**: run Ollama locally and set in `.env`:
  ```env
  OLLAMA_ENABLED=true
  OLLAMA_URL=http://localhost:11434
  OLLAMA_MODEL=llama3.1:8b
  ```
  When Ollama is offline or disabled, GovDoc AI uses its grounded, zero-hallucination bilingual explanation engine.

## Verification Rules (R001–R008)

| Rule | Check |
|---|---|
| R001 | Mandatory documents uploaded? |
| R002 | Cross-document name match (Unicode NFC + Tamil/English fuzzy matching) |
| R003 | Mandatory extracted fields present? |
| R004 | Date format validity & cross-document DOB consistency |
| R005 | Annual income readability & service guideline check |
| R006 | Certificate issue date freshness / expiry window |
| R007 | Duplicate document detection via SHA-256 hash |
| R008 | OCR confidence threshold check (flags low-clarity fields for `REVIEW`) |

## Running Tests

```powershell
python -m pytest -v
```
