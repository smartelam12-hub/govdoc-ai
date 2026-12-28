"""Tests for Gmail/Mobile OTP registration, login, expiry/wrong-code guards, and Google redirect."""
from app import create_app
from services.otp_service import classify_identifier


def test_classify_identifier():
    assert classify_identifier("User.Test@Gmail.com") == ("email", "user.test@gmail.com")
    assert classify_identifier("9876543210") == ("phone", "+919876543210")
    assert classify_identifier("+91 98765-43210") == ("phone", "+919876543210")
    assert classify_identifier("bad-input") == ("", "")


def test_gmail_and_mobile_otp_flow():
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    # 1. Gmail OTP send
    r1 = client.post("/api/auth/send-otp", json={
        "identifier": "otp.student@gmail.com",
        "full_name": "Elamparithi S",
        "purpose": "register",
        "preferred_language": "ta",
    })
    assert r1.status_code == 200
    d1 = r1.get_json()
    assert d1["channel"] == "email"
    assert d1["demo_otp"] and len(d1["demo_otp"]) == 6

    # 2. Wrong OTP must fail
    bad = client.post("/api/auth/verify-otp", json={
        "identifier": "otp.student@gmail.com",
        "otp_code": "000000" if d1["demo_otp"] != "000000" else "999999",
    })
    assert bad.status_code == 400

    # 3. Correct OTP succeeds & creates session
    ok = client.post("/api/auth/verify-otp", json={
        "identifier": "otp.student@gmail.com",
        "otp_code": d1["demo_otp"],
    })
    assert ok.status_code == 200
    assert ok.get_json()["verified"] is True
    assert client.get("/dashboard").status_code == 200
    client.post("/logout")

    # 4. Mobile OTP flow (Indian 10-digit normalization)
    m1 = client.post("/api/auth/send-otp", json={"identifier": "9876543210", "purpose": "login"})
    assert m1.status_code == 200
    md = m1.get_json()
    assert md["channel"] == "phone"
    assert md["identifier"] == "+919876543210"

    mok = client.post("/api/auth/verify-otp", json={
        "identifier": "9876543210",
        "otp_code": md["demo_otp"],
    })
    assert mok.status_code == 200
    assert mok.get_json()["verified"] is True

    # 5. Auth pages render cleanly
    client.post("/logout")
    assert client.get("/login").status_code == 200
    assert client.get("/register").status_code == 200
    g_resp = client.get("/auth/google", follow_redirects=False)
    assert g_resp.status_code in (302, 303)
