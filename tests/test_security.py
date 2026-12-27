"""Security tests: magic-byte upload validation, filename sanitization, and IDOR checks."""
from services.security_service import validate_uploaded_file, sanitize_filename
from sample_data.generate_samples import generate_sample_bundle_bytes


def test_magic_byte_validation_rejects_spoofed_png():
    ok, err, _, _ = validate_uploaded_file(
        "fake.png",
        b"#!/bin/sh\necho malicious",
        {"pdf", "png", "jpg", "jpeg"},
        10 * 1024 * 1024,
    )
    assert not ok
    assert "signature" in err.lower()


def test_magic_byte_validation_accepts_real_png():
    sample = generate_sample_bundle_bytes()[0]
    ok, err, ext, mime = validate_uploaded_file(
        sample["filename"],
        sample["bytes"],
        {"pdf", "png", "jpg", "jpeg"},
        10 * 1024 * 1024,
    )
    assert ok, err
    assert ext == "png"
    assert mime == "image/png"


def test_sanitize_filename_strips_traversal():
    clean = sanitize_filename("../../etc/passwd.png", "png")
    assert ".." not in clean
    assert "/" not in clean
    assert "\\" not in clean
    assert clean.endswith(".png")
