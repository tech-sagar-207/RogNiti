"""
RogNiti — Automated Verification Test Suite
Covers symptom normalization, validation, emergency rule precedence, model
artifact integrity, feature order alignment, inconclusive handling, specialist
mapping, PDF generation, SQLite history consent/CRUD, and Flask endpoints.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402
from preprocessing import encode_symptoms_to_vector  # noqa: E402
from safety_rules import evaluate_safety_rules  # noqa: E402
from specialist_mapping import recommend_specialist  # noqa: E402
from symptom_catalogue import ML_FEATURE_IDS, SYMPTOM_BY_ID, normalize_symptom_input  # noqa: E402


@pytest.fixture()
def client(tmp_path: Path):
    test_db = tmp_path / "test_history.db"
    application = create_app(db_path=test_db)
    application.config["TESTING"] = True
    return application.test_client()


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert data["model_loaded"] is True
    assert "model_version" in data["versions"]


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
    assert data["specialist"] is None


def test_empty_symptoms_rejected(client):
    res = client.post(
        "/api/assess",
        json={
            "symptoms": [],
            "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"},
        },
    )
    assert res.status_code == 400


def test_unsupported_symptom_not_silently_substituted(client):
    res = client.post(
        "/api/assess",
        json={
            "symptoms": ["completely_unknown_symptom"],
            "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"},
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "unsupported"
    assert data["prediction"] is None
    assert "completely_unknown_symptom" in data["input"]["unsupported_symptoms"]


def test_valid_assessment_returns_dual_model_and_explanations(client):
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
    assert data["safety"]["emergency_triggered"] is False
    pred = data["prediction"]
    assert pred is not None
    assert "random_forest" in pred["models"]
    assert "decision_tree" in pred["models"]
    assert len(pred["models"]["decision_tree"]["decision_path"]) >= 1
    assert len(pred["models"]["random_forest"]["local_signals"]) >= 1
    assert data["specialist"]["mapping_version"] == "mapping-1.0.0"
    assert "not a" in data["disclaimer_en"].lower()


def test_single_symptom_often_inconclusive(client):
    res = client.post(
        "/api/assess",
        json={
            "symptoms": ["fatigue"],
            "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"},
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data["prediction"]["inconclusive"] is True
    assert data["prediction"]["primary_possible_condition"] is None


def test_model_info_endpoint_metrics(client):
    res = client.get("/api/model-info")
    assert res.status_code == 200
    info = res.get_json()["model_info"]
    for key in ("decision_tree", "random_forest"):
        assert "accuracy" in info[key]
        assert "balanced_accuracy" in info[key]
        assert "macro_f1" in info[key]
        assert "confusion_matrix" in info[key]
        assert len(info[key]["per_class"]) == len(info["labels"])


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
        assert len(pdf_res.data) > 2000


def test_history_requires_explicit_consent_and_crud(client):
    assess_res = client.post(
        "/api/assess",
        json={
            "symptoms": ["headache", "sensitivity_to_light", "nausea"],
            "context": {"age_band": "18_39", "duration": "today", "severity": "moderate"},
        },
    )
    assessment = assess_res.get_json()

    # Rejected without consent
    no_consent = client.post("/api/history", json={"assessment": assessment, "consent": False})
    assert no_consent.status_code == 400

    # Allowed with consent
    saved = client.post("/api/history", json={"assessment": assessment, "consent": True})
    assert saved.status_code == 201
    entry_id = saved.get_json()["id"]

    listing = client.get("/api/history").get_json()["items"]
    assert len(listing) == 1
    assert listing[0]["id"] == entry_id

    deleted = client.delete(f"/api/history/{entry_id}")
    assert deleted.status_code == 200
    assert len(client.get("/api/history").get_json()["items"]) == 0


def test_missing_model_artifacts_fail_safely():
    with tempfile.TemporaryDirectory() as empty_dir:
        app_no_model = create_app(models_dir=Path(empty_dir), db_path=Path(empty_dir) / "h.db")
        c = app_no_model.test_client()
        assert c.get("/health").status_code == 503
        res = c.post(
            "/api/assess",
            json={
                "symptoms": ["fever", "cough"],
                "context": {"age_band": "18_39", "duration": "1_3_days", "severity": "mild"},
            },
        )
        assert res.status_code == 503
        assert res.get_json()["status"] == "model_unavailable"


def test_specialist_fallback_on_inconclusive():
    spec = recommend_specialist(None, ["cough", "wheezing"], SYMPTOM_BY_ID, inconclusive=True)
    assert "General Physician" in spec["specialist_en"]
    assert spec["source_basis"] == "symptom_group_fallback"


def test_safety_rule_direct_thunderclap():
    result = evaluate_safety_rules(
        ["headache"],
        {"age_band": "18_39", "duration": "today", "severity": "severe"},
        {"headache_onset": "thunderclap"},
    )
    assert result["emergency_triggered"] is True
    assert result["urgency_level"] == "emergency"
