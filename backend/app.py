"""
RogNiti — Hardened Flask Backend API Server
Security controls:
- Salted scrypt auth + opaque SHA-256-hashed Bearer sessions (no localStorage tokens required)
- Per-user ownership enforcement on all assessment history routes
- Protected admin overview route (role == 'admin') with env override or one-time bootstrap claim
- Sliding-window per-IP rate limiting (429 Too Many Requests)
- Strict input sanitization & validation (strips control chars, bounds payload/field lengths)
- Explicit Origin validation / no wildcard CORS
- Security headers (CSP, X-Content-Type-Options, Referrer-Policy, Permissions-Policy, Cache-Control)
- Debug mode strictly disabled; no stack traces or internal paths returned
"""

from __future__ import annotations

import hmac
import logging
import os
import re
import sqlite3
import sys
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from functools import wraps
from io import BytesIO
from pathlib import Path
from typing import Any, Callable

from flask import Flask, g, jsonify, request, send_file

BASE_DIR = Path(__file__).resolve().parent
PYDEPS_DIR = BASE_DIR / ".pydeps"
if PYDEPS_DIR.exists() and str(PYDEPS_DIR) not in sys.path:
    sys.path.insert(0, str(PYDEPS_DIR))
sys.path.insert(0, str(BASE_DIR))

from history_db import CONSENT_VERSION, HistoryDB, verify_password  # noqa: E402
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

# Non-sensitive diagnostic logging (never logs raw symptom texts, passwords, or tokens)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] rogniti: %(message)s",
)
logger = logging.getLogger("rogniti")

MAX_SYMPTOMS_PER_REQUEST = 15
ALLOWED_LANGUAGES = {"en", "hi"}
ENV_ADMIN_EMAIL = "admin@rogniti.local"
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,190}\.[A-Za-z]{2,24}$")
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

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


def sanitize_text(value: Any, max_len: int = 80) -> str:
    """Strip ASCII control characters and trim to safe length."""
    if not isinstance(value, str):
        return ""
    cleaned = CONTROL_CHARS_RE.sub("", value).strip()
    return cleaned[:max_len]


def validate_email_password(email: str, password: str) -> str | None:
    if not email or not EMAIL_RE.match(email):
        return "Please enter a valid email address."
    if not isinstance(password, str) or len(password) < 8:
        return "Password must be at least 8 characters long."
    if len(password) > 128:
        return "Password must be 128 characters or fewer."
    return None


class SlidingWindowRateLimiter:
    """Thread-safe in-memory per-IP rate limiter for API protection."""

    def __init__(self) -> None:
        self._buckets: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            dq = self._buckets[key]
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= max_requests:
                retry_after = max(1, int(window_seconds - (now - dq[0])))
                return False, retry_after
            dq.append(now)
            return True, 0


def create_app(
    models_dir: Path | None = None,
    db_path: Path | None = None,
    enable_rate_limit: bool = True,
) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 256 * 1024  # 256 KB strict payload limit
    app.config["JSON_SORT_KEYS"] = False
    app.config["DEBUG"] = False
    app.config["PROPAGATE_EXCEPTIONS"] = False

    pred_service = PredictionService(models_dir=models_dir) if models_dir else PredictionService()
    history_db = HistoryDB(db_path=db_path) if db_path else HistoryDB()
    limiter = SlidingWindowRateLimiter()

    def _client_ip() -> str:
        # Express proxy passes local loopback or X-Forwarded-For single hop
        fwd = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        return fwd or (request.remote_addr or "unknown")

    def _check_rate(bucket: str, max_req: int, window_s: int):
        if not enable_rate_limit:
            return None
        allowed, retry_after = limiter.check(f"{bucket}:{_client_ip()}", max_req, window_s)
        if not allowed:
            resp = jsonify({"error": "Too many requests. Please wait a moment and try again."})
            resp.status_code = 429
            resp.headers["Retry-After"] = str(retry_after)
            return resp
        return None

    def _extract_bearer_token() -> str | None:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return None
        token = auth_header[7:].strip()
        return token or None

    def _env_admin_password() -> str:
        return os.environ.get("ADMIN_PASSWORD", "").strip()

    def require_auth(fn: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any):
            token = _extract_bearer_token()
            user = history_db.get_session_user(token or "")
            if not user:
                return jsonify({"error": "Please sign in to access this resource."}), 401
            g.current_user = user
            g.session_token = token
            return fn(*args, **kwargs)
        return wrapper

    def require_admin(fn: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(fn)
        @require_auth
        def wrapper(*args: Any, **kwargs: Any):
            if g.current_user.get("role") != "admin":
                return jsonify({"error": "Administrator access is required."}), 403
            return fn(*args, **kwargs)
        return wrapper

    @app.before_request
    def enforce_same_origin_for_mutations():
        # Block cross-origin browser mutations unless explicitly allowlisted
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            origin = request.headers.get("Origin", "").strip()
            if not origin:
                return None  # server-to-server / curl / test client
            host = (request.headers.get("X-Forwarded-Host") or request.host or "").split(",")[0].strip()
            extra = {
                item.strip()
                for item in os.environ.get("ALLOWED_ORIGINS", "").split(",")
                if item.strip()
            }
            app_url = os.environ.get("APP_URL", "").strip().rstrip("/")
            if app_url:
                extra.add(app_url)
            origin_host = origin.replace("https://", "").replace("http://", "").split("/")[0]
            if origin_host in ("127.0.0.1:3000", "localhost:3000", "127.0.0.1:5001", host) or origin in extra:
                return None
            logger.warning("Blocked cross-origin mutating request")
            return jsonify({"error": "Cross-origin request rejected."}), 403
        return None

    @app.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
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

    @app.errorhandler(sqlite3.Error)
    def handle_database_error(err):
        err_name = getattr(err, "sqlite_errorname", None) or type(err).__name__
        err_code = getattr(err, "sqlite_errorcode", None)
        logger.error("Database request error: %s (code=%s)", err_name, err_code)
        is_busy = isinstance(err, sqlite3.OperationalError) and any(
            token in str(err).lower() for token in ("locked", "busy")
        )
        if is_busy:
            return jsonify({"error": "The database is temporarily busy. Please try again in a moment."}), 503
        return jsonify({"error": "A database error occurred while processing your request. Please try again."}), 500

    @app.errorhandler(Exception)
    def handle_unexpected(err):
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

    # ---------- Authentication & DPDP Account Routes ----------

    @app.get("/api/auth/status")
    def auth_status():
        env_configured = bool(_env_admin_password())
        admin_claimed = history_db.has_admin_user()
        token = _extract_bearer_token()
        user = history_db.get_session_user(token or "")
        return jsonify(
            {
                "authenticated": user is not None,
                "user": (
                    {"id": user["id"], "email": user["email"], "role": user["role"]}
                    if user
                    else None
                ),
                "admin_env_configured": env_configured,
                "admin_claimed": admin_claimed,
                "needs_admin_setup": (not env_configured) and (not admin_claimed),
                "consent_version": CONSENT_VERSION,
            }
        )

    @app.post("/api/auth/register")
    def register():
        limited = _check_rate("auth_register", 10, 60)
        if limited:
            return limited
        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON body."}), 400

        email = sanitize_text(data.get("email"), 254).lower()
        password = data.get("password") if isinstance(data.get("password"), str) else ""
        consent = data.get("consent") is True

        if not consent:
            return jsonify({"error": "Please accept the privacy notice and consent terms to create an account."}), 400
        err = validate_email_password(email, password)
        if err:
            return jsonify({"error": err}), 400
        if email == ENV_ADMIN_EMAIL:
            return jsonify({"error": "This email is reserved. Please use another email address."}), 400
        if history_db.get_user_by_email(email):
            return jsonify({"error": "An account with this email already exists."}), 409

        # Always assign least-privilege role 'user' — never trust client-supplied role
        try:
            user = history_db.create_user(email=email, password=password, role="user")
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 409
        token, expires_at = history_db.create_session(user["id"])
        logger.info("User account created | role=user")
        return jsonify(
            {
                "token": token,
                "expires_at": expires_at,
                "user": {"id": user["id"], "email": user["email"], "role": user["role"]},
            }
        ), 201

    @app.post("/api/auth/login")
    def login():
        limited = _check_rate("auth_login", 12, 60)
        if limited:
            return limited
        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON body."}), 400

        email = sanitize_text(data.get("email"), 254).lower()
        password = data.get("password") if isinstance(data.get("password"), str) else ""
        if not email or not password:
            return jsonify({"error": "Email and password are required."}), 400

        # Environment ADMIN_PASSWORD always overrides any fallback admin hash
        env_pw = _env_admin_password()
        if env_pw and email == ENV_ADMIN_EMAIL:
            if hmac.compare_digest(password, env_pw):
                admin_user = history_db.ensure_env_admin(ENV_ADMIN_EMAIL, env_pw)
                token, expires_at = history_db.create_session(admin_user["id"])
                return jsonify(
                    {
                        "token": token,
                        "expires_at": expires_at,
                        "user": {"id": admin_user["id"], "email": admin_user["email"], "role": "admin"},
                    }
                )
            return jsonify({"error": "Invalid email or password."}), 401

        user = history_db.get_user_by_email(email)
        if not user or not verify_password(password, user["password_hash"]):
            return jsonify({"error": "Invalid email or password."}), 401

        token, expires_at = history_db.create_session(user["id"])
        return jsonify(
            {
                "token": token,
                "expires_at": expires_at,
                "user": {"id": user["id"], "email": user["email"], "role": user["role"]},
            }
        )

    @app.post("/api/auth/admin-claim")
    def admin_claim():
        """One-time admin bootstrap when ADMIN_PASSWORD env var is not configured."""
        limited = _check_rate("admin_claim", 5, 60)
        if limited:
            return limited
        if _env_admin_password():
            return jsonify({"error": "Admin password is already managed via server environment configuration."}), 403

        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON body."}), 400

        email = sanitize_text(data.get("email"), 254).lower() or ENV_ADMIN_EMAIL
        password = data.get("password") if isinstance(data.get("password"), str) else ""
        err = validate_email_password(email, password)
        if err:
            return jsonify({"error": err}), 400

        try:
            admin_user = history_db.claim_admin_once(email, password)
        except PermissionError:
            return jsonify({"error": "Admin account has already been claimed."}), 403
        except ValueError as ve:
            return jsonify({"error": str(ve)}), 409

        token, expires_at = history_db.create_session(admin_user["id"])
        logger.info("One-time admin account claimed")
        return jsonify(
            {
                "token": token,
                "expires_at": expires_at,
                "user": {"id": admin_user["id"], "email": admin_user["email"], "role": "admin"},
            }
        ), 201

    @app.post("/api/auth/logout")
    @require_auth
    def logout():
        history_db.revoke_session(g.session_token)
        return jsonify({"logged_out": True})

    @app.get("/api/auth/me")
    @require_auth
    def me():
        u = g.current_user
        return jsonify(
            {
                "id": u["id"],
                "email": u["email"],
                "role": u["role"],
                "consent_version": u["consent_version"],
                "consent_at": u["consent_at"],
                "created_at": u["created_at"],
            }
        )

    @app.get("/api/auth/export-my-data")
    @require_auth
    def export_my_data():
        """DPDP Act Right to Access: download a portable copy of the user's own data."""
        u = g.current_user
        records = history_db.list_assessments(user_id=u["id"], limit=100)
        return jsonify(
            {
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "account": {
                    "email": u["email"],
                    "role": u["role"],
                    "consent_version": u["consent_version"],
                    "consent_at": u["consent_at"],
                    "created_at": u["created_at"],
                },
                "assessments": records,
            }
        )

    @app.delete("/api/auth/delete-account")
    @require_auth
    def delete_account():
        """DPDP Act Right to Erasure: permanently deletes account, sessions, and history."""
        uid = g.current_user["id"]
        deleted = history_db.delete_user_account(uid)
        if not deleted:
            return jsonify({"error": "Account not found."}), 404
        logger.info("User account erased via DPDP request")
        return jsonify({"deleted": True})

    # ---------- Protected Admin Route ----------

    @app.get("/api/admin/overview")
    @require_admin
    def admin_overview():
        stats = history_db.get_admin_stats()
        return jsonify(
            {
                "status": "ok",
                "versions": _versions(),
                "model_loaded": pred_service.is_ready,
                "stats": stats,
                "note": "Aggregate non-identifying metrics only. Raw user symptoms are never exposed in the admin overview.",
            }
        )

    # ---------- Symptom & ML Routes ----------

    @app.get("/api/symptoms")
    def get_symptoms():
        limited = _check_rate("symptoms", 60, 60)
        if limited:
            return limited
        return jsonify(export_catalogue_payload())

    @app.post("/api/follow-ups")
    def get_follow_ups():
        limited = _check_rate("follow_ups", 40, 60)
        if limited:
            return limited
        data = request.get_json(silent=True) or {}
        raw_symptoms = data.get("symptoms")
        if not isinstance(raw_symptoms, list):
            return jsonify({"error": "symptoms must be a list."}), 400
        resolved: list[str] = []
        seen: set[str] = set()
        for item in raw_symptoms[:MAX_SYMPTOMS_PER_REQUEST]:
            if isinstance(item, str):
                canon, _ = normalize_symptom_input(sanitize_text(item, 80))
                if canon and canon not in seen:
                    seen.add(canon)
                    resolved.append(canon)
        return jsonify({"questions": get_applicable_follow_ups(resolved)})

    @app.get("/api/model-info")
    def model_info():
        limited = _check_rate("model_info", 40, 60)
        if limited:
            return limited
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
        limited = _check_rate("assess", 40, 60)
        if limited:
            return limited

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON request body."}), 400

        language = sanitize_text(data.get("language", "en"), 5).lower()
        if language not in ALLOWED_LANGUAGES:
            language = "en"

        raw_symptoms = data.get("symptoms")
        if not isinstance(raw_symptoms, list):
            return jsonify({"error": "Please select symptoms as a list."}), 400
        if len(raw_symptoms) == 0:
            return jsonify({"error": "Please select at least one symptom before submitting."}), 400
        if len(raw_symptoms) > MAX_SYMPTOMS_PER_REQUEST:
            return jsonify({"error": f"You can select at most {MAX_SYMPTOMS_PER_REQUEST} symptoms per assessment."}), 400

        validated_ids: list[str] = []
        unsupported_inputs: list[str] = []
        seen: set[str] = set()
        duplicates_ignored = 0

        for item in raw_symptoms:
            if not isinstance(item, str):
                continue
            cleaned_item = sanitize_text(item, 80)
            if not cleaned_item:
                continue
            canon, raw_clean = normalize_symptom_input(cleaned_item)
            if canon is None:
                if raw_clean and raw_clean not in unsupported_inputs:
                    unsupported_inputs.append(raw_clean[:80])
                continue
            if canon in seen:
                duplicates_ignored += 1
                continue
            seen.add(canon)
            validated_ids.append(canon)

        raw_ctx = data.get("context") or {}
        if not isinstance(raw_ctx, dict):
            return jsonify({"error": "context must be an object."}), 400

        age_band = sanitize_text(raw_ctx.get("age_band", ""), 30)
        duration = sanitize_text(raw_ctx.get("duration", ""), 30)
        severity = sanitize_text(raw_ctx.get("severity", ""), 30)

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

        raw_fu = data.get("follow_ups") or {}
        if not isinstance(raw_fu, dict):
            return jsonify({"error": "follow_ups must be an object."}), 400
        clean_fu: dict[str, str] = {}
        for q_id, ans in raw_fu.items():
            if q_id in FOLLOW_UP_OPTION_MAP and isinstance(ans, str):
                clean_ans = sanitize_text(ans, 40)
                if clean_ans in FOLLOW_UP_OPTION_MAP[q_id]:
                    clean_fu[q_id] = clean_ans
                else:
                    return jsonify({"error": f"Invalid answer option for follow-up question '{q_id}'."}), 400

        if not validated_ids and unsupported_inputs:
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
        limited = _check_rate("report", 15, 60)
        if limited:
            return limited

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON payload."}), 400
        assessment = data.get("assessment")
        if not isinstance(assessment, dict) or "safety" not in assessment or "input" not in assessment:
            return jsonify({"error": "A completed assessment object is required to generate a report."}), 400

        language = sanitize_text(data.get("language", assessment.get("language", "en")), 5).lower()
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

    # ---------- Authenticated & User-Isolated History Routes ----------

    @app.get("/api/history")
    @require_auth
    def list_history():
        records = history_db.list_assessments(user_id=g.current_user["id"], limit=50)
        return jsonify(
            {
                "items": records,
                "consent_version": CONSENT_VERSION,
                "privacy_notice_en": "Your history is private to your signed-in account and stored locally in SQLite only after your explicit consent. You can export or permanently delete your records or account at any time.",
                "privacy_notice_hi": "आपका इतिहास केवल आपके खाते के लिए निजी है और स्पष्ट सहमति के बाद स्थानीय SQLite डेटाबेस में सहेजा जाता है। आप किसी भी समय डेटा डाउनलोड या हटा सकते हैं।",
            }
        )

    @app.post("/api/history")
    @require_auth
    def save_history():
        limited = _check_rate("history_save", 25, 60)
        if limited:
            return limited

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON payload."}), 400
        consent = data.get("consent") is True
        assessment = data.get("assessment")
        if not consent:
            return jsonify({"error": "Explicit consent is required before saving an assessment to history."}), 400
        if not isinstance(assessment, dict) or "input" not in assessment or "safety" not in assessment:
            return jsonify({"error": "A completed assessment is required."}), 400

        saved = history_db.save_assessment(user_id=g.current_user["id"], record=assessment, consent=True)
        logger.info("Assessment saved with consent | id=%s", saved["id"][:8])
        return jsonify({"saved": True, **saved}), 201

    @app.delete("/api/history/<entry_id>")
    @require_auth
    def delete_history_one(entry_id: str):
        clean_id = sanitize_text(entry_id, 64)
        if not clean_id:
            return jsonify({"error": "Invalid entry identifier."}), 400
        deleted = history_db.delete_one(clean_id, user_id=g.current_user["id"])
        if not deleted:
            return jsonify({"error": "Assessment entry not found."}), 404
        return jsonify({"deleted": True, "id": clean_id})

    @app.delete("/api/history")
    @require_auth
    def delete_history_all():
        removed = history_db.delete_all(user_id=g.current_user["id"])
        return jsonify({"deleted_count": removed})

    return app


app = create_app()

if __name__ == "__main__":
    host = os.environ.get("FLASK_HOST", "127.0.0.1")
    port = int(os.environ.get("FLASK_PORT", "5001"))
    logger.info("Starting RogNiti Flask API on %s:%d (debug=False)", host, port)
    app.run(host=host, port=port, debug=False)
