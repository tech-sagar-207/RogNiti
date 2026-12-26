"""
RogNiti — Comprehensive Functional, ML, Safety & Security Test Suite
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
PYDEPS_DIR = BACKEND_DIR / ".pydeps"
if PYDEPS_DIR.exists() and str(PYDEPS_DIR) not in sys.path:
    sys.path.insert(0, str(PYDEPS_DIR))
sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402
from history_db import hash_password, verify_password  # noqa: E402
from preprocessing import encode_symptoms_to_vector  # noqa: E402
from safety_rules import evaluate_safety_rules  # noqa: E402
from specialist_mapping import recommend_specialist  # noqa: E402
from symptom_catalogue import ML_FEATURE_IDS, SYMPTOM_BY_ID, normalize_symptom_input  # noqa: E402


@pytest.fixture()
def client(tmp_path: Path):
    test_db = tmp_path / "test_history.db"
    application = create_app(db_path=test_db, enable_rate_limit=False)
    application.config["TESTING"] = True
    return application.test_client()


def _register_and_headers(client, email: str, password: str = "StrongPass#2026", role: str | None = None):
    payload = {"email": email, "password": password, "consent": True}
    if role:
        payload["role"] = role  # attempted privilege escalation must be ignored
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 201
    token = res.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}, res.get_json()["user"]


def test_health_and_security_headers(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in res.headers["Content-Security-Policy"]
    assert res.headers["Cache-Control"] == "no-store"
    assert res.headers["Permissions-Policy"]


def test_password_hashing_scrypt():
    pw_hash = hash_password("MySecurePass123!")
    assert pw_hash.startswith("scrypt$")
    assert "MySecurePass123!" not in pw_hash
    assert verify_password("MySecurePass123!", pw_hash) is True
    assert verify_password("WrongPassword!", pw_hash) is False


def test_symptom_normalization():
    canon, _ = normalize_symptom_input("bukhar")
    assert canon == "fever"
    canon_missing, raw = normalize_symptom_input("alien_symptom_xyz")
    assert canon_missing is None
    assert raw == "alien_symptom_xyz"


def test_feature_vector_exact_order():
    vec = encode_symptoms_to_vector(["cough", "fever"])
    assert list(vec.columns) == ML_FEATURE_IDS
    assert int(vec["cough"].iloc[0]) == 1
    assert int(vec["fever"].iloc[0]) == 1
    assert int(vec["headache"].iloc[0]) == 0


def test_emergency_rule_precedence_over_ml(client):
    res = client.post(
        "/api/assess",
        json={
            "symptoms": ["chest_pain", "pain_radiating_arm_jaw", "shortness_of_breath"],
            "context": {"age_band": "40_59", "duration": "today", "severity": "severe"},
            "follow_ups": {"breathing_at_rest": "severe_rest"},
            "language": "en",
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "emergency"
    assert data["safety"]["emergency_triggered"] is True
    assert data["prediction"] is None


def test_empty_and_unsupported_symptom_sanitization(client):
    empty = client.post(
        "/api/assess",
        json={"symptoms": [], "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"}},
    )
    assert empty.status_code == 400

    xss_like = client.post(
        "/api/assess",
        json={
            "symptoms": ["<img src=x onerror=alert(1)>\x00"],
            "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"},
        },
    )
    assert xss_like.status_code == 200
    data = xss_like.get_json()
    assert data["status"] == "unsupported"
    assert "\x00" not in data["input"]["unsupported_symptoms"][0]


def test_valid_assessment_dual_model_and_explanations(client):
    res = client.post(
        "/api/assess",
        json={
            "symptoms": ["sneezing", "runny_nose", "itchy_eyes", "nasal_congestion"],
            "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"},
            "language": "en",
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] in ("assessed", "inconclusive")
    pred = data["prediction"]
    assert pred is not None
    assert len(pred["models"]["decision_tree"]["decision_path"]) >= 1
    assert len(pred["models"]["random_forest"]["local_signals"]) >= 1


def test_history_requires_auth_and_enforces_user_isolation(client):
    # Unauthenticated blocked
    assert client.get("/api/history").status_code == 401
    assert client.post("/api/history", json={"consent": True, "assessment": {}}).status_code == 401

    headers_a, user_a = _register_and_headers(client, "alice@example.com", role="admin")
    headers_b, _ = _register_and_headers(client, "bob@example.com")

    # Self-registration ignores spoofed admin role
    assert user_a["role"] == "user"

    assess = client.post(
        "/api/assess",
        json={
            "symptoms": ["headache", "sensitivity_to_light", "nausea"],
            "context": {"age_band": "18_39", "duration": "today", "severity": "moderate"},
        },
    ).get_json()

    # Consent required
    assert client.post("/api/history", json={"assessment": assess, "consent": False}, headers=headers_a).status_code == 400

    # Alice saves
    saved = client.post("/api/history", json={"assessment": assess, "consent": True}, headers=headers_a)
    assert saved.status_code == 201
    entry_id = saved.get_json()["id"]

    # Bob cannot see or delete Alice's assessment
    assert len(client.get("/api/history", headers=headers_b).get_json()["items"]) == 0
    assert client.delete(f"/api/history/{entry_id}", headers=headers_b).status_code == 404

    # Alice can see, export, and delete her own account & data (DPDP Act)
    assert len(client.get("/api/history", headers=headers_a).get_json()["items"]) == 1
    exported = client.get("/api/auth/export-my-data", headers=headers_a)
    assert exported.status_code == 200
    assert len(exported.get_json()["assessments"]) == 1

    erased = client.delete("/api/auth/delete-account", headers=headers_a)
    assert erased.status_code == 200
    assert client.get("/api/history", headers=headers_a).status_code == 401


def test_admin_route_protected_and_one_time_claim(client, monkeypatch):
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    # Unauthenticated blocked
    assert client.get("/api/admin/overview").status_code == 401

    # Regular user blocked (403)
    user_headers, _ = _register_and_headers(client, "member@example.com")
    assert client.get("/api/admin/overview", headers=user_headers).status_code == 403

    # First-run admin claim works once
    claim = client.post("/api/auth/admin-claim", json={"email": "admin@rogniti.local", "password": "AdminStrong#2026"})
    assert claim.status_code == 201
    admin_headers = {"Authorization": f"Bearer {claim.get_json()['token']}"}

    # Second claim is permanently rejected
    second_claim = client.post("/api/auth/admin-claim", json={"email": "other@rogniti.local", "password": "OtherStrong#2026"})
    assert second_claim.status_code == 403

    # Admin can view strictly non-identifying overview stats
    overview = client.get("/api/admin/overview", headers=admin_headers)
    assert overview.status_code == 200
    stats = overview.get_json()["stats"]
    assert "total_users" in stats
    assert "total_saved_assessments" in stats


def test_cross_origin_mutation_blocked(client):
    res = client.post(
        "/api/assess",
        json={"symptoms": ["fever"], "context": {"age_band": "18_39", "duration": "today", "severity": "mild"}},
        headers={"Origin": "https://evil-attacker.example"},
    )
    assert res.status_code == 403


def test_rate_limiting_triggers_429(tmp_path: Path):
    app_rl = create_app(db_path=tmp_path / "rl.db", enable_rate_limit=True)
    app_rl.config["TESTING"] = True
    c = app_rl.test_client()
    statuses = []
    for _ in range(14):
        r = c.post("/api/auth/login", json={"email": "nobody@example.com", "password": "wrongpassword"})
        statuses.append(r.status_code)
    assert 429 in statuses


def test_pdf_report_english_and_hindi(client):
    assess_res = client.post(
        "/api/assess",
        json={
            "symptoms": ["burning_urination", "frequent_urination", "dark_cloudy_urine"],
            "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "moderate"},
            "language": "hi",
        },
    )
    assessment = assess_res.get_json()
    for lang in ("en", "hi"):
        pdf_res = client.post("/api/report", json={"assessment": assessment, "language": lang})
        assert pdf_res.status_code == 200
        assert pdf_res.content_type == "application/pdf"
        assert pdf_res.data[:4] == b"%PDF"


def test_missing_model_artifacts_fail_safely():
    with tempfile.TemporaryDirectory() as empty_dir:
        app_no_model = create_app(models_dir=Path(empty_dir), db_path=Path(empty_dir) / "h.db", enable_rate_limit=False)
        c = app_no_model.test_client()
        assert c.get("/health").status_code == 503
        res = c.post(
            "/api/assess",
            json={"symptoms": ["fever", "cough"], "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"}},
        )
        assert res.status_code == 503


def test_specialist_fallback_and_safety_thunderclap():
    spec = recommend_specialist(None, ["cough", "wheezing"], SYMPTOM_BY_ID, inconclusive=True)
    assert "General Physician" in spec["specialist_en"]
    result = evaluate_safety_rules(
        ["headache"],
        {"age_band": "18_39", "duration": "today", "severity": "severe"},
        {"headache_onset": "thunderclap"},
    )
    assert result["emergency_triggered"] is True


def test_corrupt_db_recovery_and_delete_journal_mode(tmp_path: Path):
    import sqlite3
    import threading
    from history_db import HistoryDB

    corrupt_db = tmp_path / "corrupt_history.db"
    corrupt_db.write_bytes(b"corrupted-non-sqlite-header-bytes")

    db = HistoryDB(db_path=corrupt_db)
    # Corrupt backup preserved and fresh valid DB created in DELETE journal mode
    backups = list(tmp_path.glob("corrupt_history.db.corrupt-*"))
    assert len(backups) == 1
    with sqlite3.connect(corrupt_db) as conn:
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0].lower()
    assert mode == "delete"
    assert not (tmp_path / "corrupt_history.db-wal").exists()
    assert not (tmp_path / "corrupt_history.db-shm").exists()

    # Concurrent read/write stress test should raise zero errors
    errors: list[tuple[int, str, str]] = []

    def worker(i: int):
        try:
            u = db.create_user(f"user{i}@example.com", "StrongPass#2026")
            tok, _ = db.create_session(u["id"])
            assert db.get_session_user(tok) is not None
            db.has_admin_user()
            db.save_assessment(
                u["id"],
                {
                    "language": "en",
                    "input": {"symptom_ids": ["fever"], "context": {}, "follow_ups": {}},
                    "safety": {"urgency_level": "standard"},
                    "prediction": {"inconclusive": False},
                    "specialist": {},
                    "versions": {},
                },
                True,
            )
            assert len(db.list_assessments(u["id"])) == 1
            db.get_admin_stats()
            assert db.delete_user_account(u["id"]) is True
        except Exception as exc:
            errors.append((i, type(exc).__name__, str(exc)))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == []

