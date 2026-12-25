"""
RogNiti — Flask Backend API Server
Implements PRD §10.3 endpoints with strict input validation, independent
emergency warning screening prior to ML inference, fail-safe artifact handling,
consent-based SQLite history, and bilingual PDF report generation.
"""

from __future__ import annotations

import logging
import os
import sys
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_file

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from history_db import HistoryDB  # noqa: E402
from prediction_service import ModelUnavailableError, PredictionService  # noqa: E402
from preprocessing import PREPROCESSING_VERSION  # noqa: E402
from report_service import generate_assessment_pdf  # noqa: E402
from safety_rules import SAFETY_RULE_VERSION, evaluate_safety_rules  # noqa: E402
from specialist_mapping import (  # noqa: E402
    CONDITION_METADATA,
    MAPPING_VERSION,
    recommend_specialist,
)
from symptom_catalogue import (  # noqa: E402
    ALLOWED_AGE_BANDS,
    ALLOWED_DURATIONS,
    ALLOWED_SEVERITIES,
    CATALOGUE_VERSION,
    FOLLOW_UP_QUESTIONS,
    SYMPTOM_BY_ID,
    export_catalogue_payload,
    get_applicable_follow_ups,
    normalize_symptom_input,
)

# Configure non-sensitive diagnostic logging (never log raw symptom texts or health records)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] rogniti: %(message)s",
)
logger = logging.getLogger("rogniti")

MAX_SYMPTOMS_PER_REQUEST = 15
ALLOWED_LANGUAGES = {"en", "hi"}

DISCLAIMER_EN = (
    "RogNiti is an informational decision-support prototype — not a medical device, "
    "diagnosis, prescription, or substitute for professional medical care."
)
DISCLAIMER_HI = (
    "रोगनीति (RogNiti) एक सूचनात्मक निर्णय-सहायता प्रोटोटाइप है — यह चिकित्सा उपकरण, "
    "निदान, दवा का पर्चा या योग्य डॉक्टर का विकल्प नहीं है।"
)

FOLLOW_UP_OPTION_MAP: dict[str, set[str]] = {
    q["id"]: {opt["value"] for opt in q["options"]} for q in FOLLOW_UP_QUESTIONS
}


def create_app(models_dir: Path | None = None, db_path: Path | None = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 256 * 1024  # 256 KB strict payload limit
    app.config["JSON_SORT_KEYS"] = False

    pred_service = PredictionService(models_dir=models_dir) if models_dir else PredictionService()
    history_db = HistoryDB(db_path=db_path) if db_path else HistoryDB()

    @app.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.errorhandler(413)
    def handle_too_large(_err):
        return jsonify({"error": "Request payload is too large."}), 413

    @app.errorhandler(404)
    def handle_not_found(_err):
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_err):
        return jsonify({"error": "HTTP method not allowed."}), 405

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        # Log event category only; never leak stack traces or internal file paths
        logger.error("Unhandled request error: %s", type(err).__name__)
        return jsonify({"error": "An unexpected server error occurred. Please try again."}), 500

    def _versions() -> dict[str, str]:
        dataset_ver = "rogniti-edu-v1.0"
        if pred_service.evaluation_report:
            dataset_ver = str(pred_service.evaluation_report.get("dataset_version", dataset_ver))
        return {
            "model_version": pred_service.model_version,
            "dataset_version": dataset_ver,
            "preprocessing_version": PREPROCESSING_VERSION,
            "catalogue_version": CATALOGUE_VERSION,
            "safety_rule_version": SAFETY_RULE_VERSION,
            "mapping_version": MAPPING_VERSION,
        }

    @app.get("/health")
    def health():
        return jsonify(
            {
                "status": "ok" if pred_service.is_ready else "degraded",
                "model_loaded": pred_service.is_ready,
                "versions": _versions(),
            }
        ), (200 if pred_service.is_ready else 503)

    @app.get("/api/symptoms")
    def get_symptoms():
        return jsonify(export_catalogue_payload())

    @app.post("/api/follow-ups")
    def get_follow_ups():
        data = request.get_json(silent=True) or {}
        raw_symptoms = data.get("symptoms")
        if not isinstance(raw_symptoms, list):
            return jsonify({"error": "symptoms must be a list."}), 400
        resolved: list[str] = []
        seen: set[str] = set()
        for item in raw_symptoms[:MAX_SYMPTOMS_PER_REQUEST]:
            if isinstance(item, str):
                canon, _ = normalize_symptom_input(item)
                if canon and canon not in seen:
                    seen.add(canon)
                    resolved.append(canon)
        return jsonify({"questions": get_applicable_follow_ups(resolved)})

    @app.get("/api/model-info")
    def model_info():
        try:
            info = pred_service.get_model_info()
            return jsonify(
                {
                    "status": "ok",
                    "disclaimer_en": DISCLAIMER_EN,
                    "disclaimer_hi": DISCLAIMER_HI,
                    "versions": _versions(),
                    "model_info": info,
                }
            )
        except ModelUnavailableError:
            return jsonify(
                {
                    "error": "Model evaluation artifacts are currently unavailable.",
                    "status": "model_unavailable",
                }
            ), 503

    @app.post("/api/assess")
    def assess():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON request body."}), 400

        language = str(data.get("language", "en")).strip().lower()
        if language not in ALLOWED_LANGUAGES:
            language = "en"

        raw_symptoms = data.get("symptoms")
        if not isinstance(raw_symptoms, list):
            return jsonify({"error": "Please select symptoms as a list."}), 400
        if len(raw_symptoms) == 0:
            return jsonify({"error": "Please select at least one symptom before submitting."}), 400
        if len(raw_symptoms) > MAX_SYMPTOMS_PER_REQUEST:
            return jsonify({"error": f"You can select at most {MAX_SYMPTOMS_PER_REQUEST} symptoms per assessment."}), 400

        # Resolve symptoms against controlled catalogue; NEVER silently substitute unsupported entries
        validated_ids: list[str] = []
        unsupported_inputs: list[str] = []
        seen: set[str] = set()
        duplicates_ignored = 0

        for item in raw_symptoms:
            if not isinstance(item, str) or not item.strip():
                continue
            canon, raw_clean = normalize_symptom_input(item)
            if canon is None:
                if raw_clean and raw_clean not in unsupported_inputs:
                    unsupported_inputs.append(raw_clean[:80])
                continue
            if canon in seen:
                duplicates_ignored += 1
                continue
            seen.add(canon)
            validated_ids.append(canon)

        # Validate context fields strictly
        raw_ctx = data.get("context") or {}
        if not isinstance(raw_ctx, dict):
            return jsonify({"error": "context must be an object."}), 400

        age_band = str(raw_ctx.get("age_band", "")).strip()
        duration = str(raw_ctx.get("duration", "")).strip()
        severity = str(raw_ctx.get("severity", "")).strip()

        field_errors: dict[str, str] = {}
        if age_band not in ALLOWED_AGE_BANDS:
            field_errors["age_band"] = "Please select a valid age band."
        if duration not in ALLOWED_DURATIONS:
            field_errors["duration"] = "Please select how long symptoms have lasted."
        if severity not in ALLOWED_SEVERITIES:
            field_errors["severity"] = "Please select a symptom severity level."
        if field_errors:
            return jsonify({"error": "Missing or invalid context fields.", "field_errors": field_errors}), 400

        clean_context = {"age_band": age_band, "duration": duration, "severity": severity}

        # Validate optional dynamic follow-up answers
        raw_fu = data.get("follow_ups") or {}
        if not isinstance(raw_fu, dict):
            return jsonify({"error": "follow_ups must be an object."}), 400
        clean_fu: dict[str, str] = {}
        for q_id, ans in raw_fu.items():
            if q_id in FOLLOW_UP_OPTION_MAP and isinstance(ans, str):
                if ans in FOLLOW_UP_OPTION_MAP[q_id]:
                    clean_fu[q_id] = ans
                else:
                    return jsonify({"error": f"Invalid answer option for follow-up question '{q_id}'."}), 400

        if not validated_ids and unsupported_inputs:
            # Return explicit unsupported response without fabricating predictions
            return jsonify(
                {
                    "status": "unsupported",
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "language": language,
                    "disclaimer_en": DISCLAIMER_EN,
                    "disclaimer_hi": DISCLAIMER_HI,
                    "versions": _versions(),
                    "input": {
                        "symptom_ids": [],
                        "unsupported_symptoms": unsupported_inputs,
                        "duplicates_ignored": duplicates_ignored,
                        "context": clean_context,
                        "follow_ups": clean_fu,
                    },
                    "safety": {
                        "rule_version": SAFETY_RULE_VERSION,
                        "urgency_level": "standard",
                        "emergency_triggered": False,
                        "triggered_rules": [],
                        "caution_notes": [],
                    },
                    "prediction": None,
                    "specialist": recommend_specialist(None, [], SYMPTOM_BY_ID, inconclusive=True),
                    "message_en": "None of the entered symptoms are currently in our supported catalogue. Please consult a healthcare professional or select from the listed symptoms.",
                    "message_hi": "दर्ज किए गए कोई भी लक्षण वर्तमान समर्थित सूची में नहीं हैं। कृपया योग्य डॉक्टर से मिलें या दी गई सूची से लक्षण चुनें।",
                }
            ), 200

        # STEP 1: Independent Emergency Warning-Sign Screening (ALWAYS BEFORE ML)
        safety_result = evaluate_safety_rules(validated_ids, clean_context, clean_fu)
        logger.info(
            "Assessment screened | urgency=%s | rule_ver=%s | count=%d",
            safety_result["urgency_level"],
            SAFETY_RULE_VERSION,
            len(validated_ids),
        )

        timestamp = datetime.now(timezone.utc).isoformat()
        versions = _versions()

        if safety_result["emergency_triggered"]:
            return jsonify(
                {
                    "status": "emergency",
                    "timestamp": timestamp,
                    "language": language,
                    "disclaimer_en": DISCLAIMER_EN,
                    "disclaimer_hi": DISCLAIMER_HI,
                    "versions": versions,
                    "input": {
                        "symptom_ids": validated_ids,
                        "unsupported_symptoms": unsupported_inputs,
                        "duplicates_ignored": duplicates_ignored,
                        "context": clean_context,
                        "follow_ups": clean_fu,
                    },
                    "safety": safety_result,
                    "prediction": None,
                    "specialist": None,
                    "condition_label_hi": None,
                    "summary_en": None,
                    "summary_hi": None,
                    "next_steps_en": [
                        "Seek immediate emergency medical care or call local emergency services (112 / 108 in India).",
                        "Do not wait for routine app results or try to drive yourself.",
                        "Keep this summary only to share reported symptoms with emergency responders.",
                    ],
                    "next_steps_hi": [
                        "तुरंत आपातकालीन चिकित्सा सहायता लें या स्थानीय आपातकालीन नंबर (भारत में 112 / 108) पर कॉल करें।",
                        "सामान्य ऐप परिणाम की प्रतीक्षा न करें और स्वयं वाहन न चलाएं।",
                        "आपातकालीन दल को अपने लक्षण बताने के लिए यह सारांश दिखा सकते हैं।",
                    ],
                }
            ), 200

        # STEP 2: ML Inference (Decision Tree + Random Forest) — fail safely if unavailable
        try:
            prediction = pred_service.predict(
                validated_symptom_ids=validated_ids,
                has_unsupported_inputs=bool(unsupported_inputs),
            )
        except ModelUnavailableError:
            logger.error("Model unavailable during inference | model_ver=%s", pred_service.model_version)
            return jsonify(
                {
                    "error": "Assessment service is temporarily unavailable because trained model artifacts are missing.",
                    "status": "model_unavailable",
                }
            ), 503

        # STEP 3: Decoupled Specialist Recommendation Layer
        primary_cond = prediction["primary_possible_condition"]
        specialist = recommend_specialist(
            predicted_condition=primary_cond,
            symptom_ids=validated_ids,
            symptom_by_id=SYMPTOM_BY_ID,
            inconclusive=prediction["inconclusive"],
        )

        cond_meta = CONDITION_METADATA.get(primary_cond, {}) if primary_cond else {}
        next_steps_en = (
            [
                "Consider scheduling a review with a General Physician or the suggested specialist category.",
                "Bring a summary of your symptoms, start date, and any changes to your appointment.",
                "Seek urgent care immediately if symptoms worsen rapidly or new warning signs appear.",
            ]
            if not prediction["inconclusive"]
            else [
                "Review or refine your selected symptoms if anything was missed.",
                "Because the result is inconclusive, consult a General Physician for an accurate in-person assessment.",
                "Seek emergency help if you develop severe or rapidly worsening symptoms.",
            ]
        )
        next_steps_hi = (
            [
                "सामान्य चिकित्सक या सुझाई गई विशेषज्ञ श्रेणी से परामर्श लेने पर विचार करें।",
                "अपनी जांच के समय लक्षणों, शुरुआत की तिथि और किसी भी बदलाव का सारांश साथ ले जाएं।",
                "यदि लक्षण तेजी से बढ़ें या नए चेतावनी संकेत दिखें तो तुरंत आपातकालीन सहायता लें।",
            ]
            if not prediction["inconclusive"]
            else [
                "यदि कोई लक्षण छूट गया हो तो अपनी सूची की दोबारा समीक्षा करें।",
                "परिणाम अनिर्णायक होने के कारण सही जांच के लिए सामान्य चिकित्सक से मिलें।",
                "गंभीर या तेजी से बढ़ने वाले लक्षण होने पर तुरंत आपातकालीन सहायता लें।",
            ]
        )

        return jsonify(
            {
                "status": "inconclusive" if prediction["inconclusive"] else "assessed",
                "timestamp": timestamp,
                "language": language,
                "disclaimer_en": DISCLAIMER_EN,
                "disclaimer_hi": DISCLAIMER_HI,
                "versions": versions,
                "input": {
                    "symptom_ids": validated_ids,
                    "unsupported_symptoms": unsupported_inputs,
                    "duplicates_ignored": duplicates_ignored,
                    "context": clean_context,
                    "follow_ups": clean_fu,
                },
                "safety": safety_result,
                "prediction": prediction,
                "specialist": specialist,
                "condition_label_hi": cond_meta.get("label_hi"),
                "summary_en": cond_meta.get("summary_en"),
                "summary_hi": cond_meta.get("summary_hi"),
                "next_steps_en": next_steps_en,
                "next_steps_hi": next_steps_hi,
            }
        ), 200

    @app.post("/api/report")
    def generate_report():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON payload."}), 400
        assessment = data.get("assessment")
        if not isinstance(assessment, dict) or "safety" not in assessment or "input" not in assessment:
            return jsonify({"error": "A completed assessment object is required to generate a report."}), 400

        language = str(data.get("language", assessment.get("language", "en"))).strip().lower()
        if language not in ALLOWED_LANGUAGES:
            language = "en"

        try:
            pdf_bytes = generate_assessment_pdf(assessment, language=language)
        except Exception as err:
            logger.error("PDF generation failure: %s", type(err).__name__)
            return jsonify({"error": "Unable to generate PDF report right now. Please try printing or retrying."}), 500

        suffix = "hi" if language == "hi" else "en"
        filename = f"RogNiti-Assessment-Summary-{suffix}.pdf"
        return send_file(
            BytesIO(pdf_bytes),
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename,
        )

    @app.get("/api/history")
    def list_history():
        records = history_db.list_assessments(limit=50)
        return jsonify(
            {
                "items": records,
                "privacy_notice_en": "History is stored locally in this application database only after your explicit consent. No name, phone, email, or account identifiers are stored. You may delete any entry or clear all history at any time.",
                "privacy_notice_hi": "इतिहास केवल आपकी स्पष्ट सहमति के बाद इस एप्लिकेशन के स्थानीय डेटाबेस में सहेजा जाता है। कोई नाम, फोन, ईमेल या व्यक्तिगत पहचान सहेजी नहीं जाती। आप किसी भी समय प्रविष्टि हटा सकते हैं।",
            }
        )

    @app.post("/api/history")
    def save_history():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON payload."}), 400
        consent = data.get("consent") is True
        assessment = data.get("assessment")
        if not consent:
            return jsonify({"error": "Explicit consent is required before saving an assessment to history."}), 400
        if not isinstance(assessment, dict) or "input" not in assessment or "safety" not in assessment:
            return jsonify({"error": "A completed assessment is required."}), 400

        saved = history_db.save_assessment(assessment, consent=True)
        logger.info("Assessment saved with consent | id=%s", saved["id"][:8])
        return jsonify({"saved": True, **saved}), 201

    @app.delete("/api/history/<entry_id>")
    def delete_history_one(entry_id: str):
        if len(entry_id) > 64:
            return jsonify({"error": "Invalid entry identifier."}), 400
        deleted = history_db.delete_one(entry_id)
        if not deleted:
            return jsonify({"error": "Assessment entry not found."}), 404
        return jsonify({"deleted": True, "id": entry_id})

    @app.delete("/api/history")
    def delete_history_all():
        removed = history_db.delete_all()
        return jsonify({"deleted_count": removed})

    return app


app = create_app()

if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5001"))
    logger.info("Starting RogNiti Flask API on %s:%d", host, port)
    app.run(host=host, port=port, debug=False)
