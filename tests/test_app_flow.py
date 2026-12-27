"""End-to-end Flask test client covering the full GovDoc AI workflow."""
from io import BytesIO
from app import create_app


def test_full_scholarship_workflow():
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    # 1. Health & landing page
    assert client.get("/").status_code == 200
    assert client.get("/api/health").get_json()["status"] == "ok"

    # 2. Unauthorized API request rejected
    assert client.get("/api/applications/nonexistent").status_code == 401

    # 3. Login with seeded demo student
    resp = client.post(
        "/api/login",
        json={"email": "student@govdoc.demo", "password": "Demo@1234"},
    )
    assert resp.status_code == 200

    # 4. Create scholarship application
    svcs = client.get("/api/services").get_json()["services"]
    scholarship_id = next(s["id"] for s in svcs if s["code"] == "scholarship")
    create_resp = client.post(
        "/api/applications",
        json={"service_id": scholarship_id, "title": "Pytest Scholarship Check"},
    )
    assert create_resp.status_code == 201
    app_id = create_resp.get_json()["application"]["id"]

    # 5. Load synthetic student demo docs
    load_resp = client.post(f"/applications/{app_id}/load-samples", follow_redirects=True)
    assert load_resp.status_code == 200

    # 6. Run AI Verification
    ver_resp = client.post(f"/api/verify/{app_id}")
    assert ver_resp.status_code == 200
    payload = ver_resp.get_json()
    assert payload["verification"]["mandatory_present"] == 5
    assert payload["verification"]["mandatory_total"] == 6
    assert payload["explanation"]["summary_ta"]

    # 7. Check results, checklist, assistant, and PDF report
    assert client.get(f"/applications/{app_id}/results").status_code == 200
    assert client.get(f"/applications/{app_id}/ocr").status_code == 200
    assert client.get(f"/applications/{app_id}/checklist").status_code == 200
    assert client.get(f"/applications/{app_id}/assistant").status_code == 200

    ask_resp = client.post(
        "/api/assistant/explain",
        json={"application_id": app_id, "question": "Name mismatch?", "language": "ta"},
    )
    assert ask_resp.status_code == 200
    assert ask_resp.get_json()["answer_ta"]

    pdf_resp = client.get(f"/applications/{app_id}/report.pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.data.startswith(b"%PDF-")

    # 8. Cleanup test application
    client.post(f"/applications/{app_id}/delete", follow_redirects=True)
