"""
RogNiti — Hardened SQLite Database Layer
- Strictly parameterized SQL queries across all operations.
- Per-user ownership isolation for consent-based assessment history.
- Salted scrypt password hashing (constant-time verification).
- SHA-256 hashed opaque Bearer session tokens with expiration.
- One-time atomic admin bootstrap claim state (when ADMIN_PASSWORD env is unset).
- India DPDP Act 2023 support: consent timestamp/version, data export, and full account erasure.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import secrets
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterator

logger = logging.getLogger("rogniti")

DB_PATH = Path(__file__).resolve().parent / "rogniti_history.db"
SESSION_TTL_HOURS = 12
CONSENT_VERSION = "dpdp-consent-v1.0"
SCRYPT_N = 16384
SCRYPT_R = 8
SCRYPT_P = 1


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=32,
    )
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, n_str, r_str, p_str, salt_hex, hash_hex = stored_hash.split("$")
        if scheme != "scrypt":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        dk = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=int(n_str),
            r=int(r_str),
            p=int(p_str),
            dklen=len(expected),
        )
        return hmac.compare_digest(dk, expected)
    except Exception:
        return False


def hash_session_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


class HistoryDB:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self._lock = threading.RLock()
        self._init_schema()
        self._harden_file_permissions()

    def _harden_file_permissions(self) -> None:
        for path in (
            self.db_path,
            Path(f"{self.db_path}-wal"),
            Path(f"{self.db_path}-shm"),
            Path(f"{self.db_path}-journal"),
        ):
            try:
                if path.exists():
                    os.chmod(path, 0o600)
            except OSError:
                pass

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, timeout=15.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA busy_timeout = 15000")
            yield conn
        finally:
            conn.close()

    def _is_corruption_error(self, err: sqlite3.DatabaseError) -> bool:
        msg = str(err).lower()
        return any(
            token in msg
            for token in (
                "file is not a database",
                "malformed",
                "corrupt",
                "integrity check failed",
                "not a database",
                "disk image",
            )
        )

    def _quarantine_corrupt_files(self) -> None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        for path in (
            self.db_path,
            Path(f"{self.db_path}-wal"),
            Path(f"{self.db_path}-shm"),
            Path(f"{self.db_path}-journal"),
        ):
            if not path.exists():
                continue
            backup = path.with_name(f"{path.name}.corrupt-{stamp}")
            try:
                os.replace(path, backup)
                os.chmod(backup, 0o600)
            except OSError:
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    pass

    def _create_tables(self, conn: sqlite3.Connection) -> None:
        # Use single-file DELETE journal mode so container restarts/snapshots cannot
        # leave mismatched -wal/-shm sidecar files that raise sqlite3.DatabaseError.
        mode_row = conn.execute("PRAGMA journal_mode").fetchone()
        current_mode = str(mode_row[0]).lower() if mode_row else ""
        if current_mode == "wal":
            try:
                conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                conn.execute("PRAGMA journal_mode = DELETE")
            except sqlite3.DatabaseError:
                logger.warning("Deferred WAL-to-DELETE migration while another reader holds the DB.")
        elif current_mode != "delete":
            try:
                conn.execute("PRAGMA journal_mode = DELETE")
            except sqlite3.DatabaseError:
                pass

        check_row = conn.execute("PRAGMA quick_check(1)").fetchone()
        if not check_row or str(check_row[0]).lower() != "ok":
            raise sqlite3.DatabaseError("SQLite integrity check failed")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user' CHECK(role IN ('user', 'admin')),
                consent_version TEXT NOT NULL,
                consent_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS app_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS assessments (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                created_at TEXT NOT NULL,
                consent_given INTEGER NOT NULL,
                consent_version TEXT NOT NULL DEFAULT 'dpdp-consent-v1.0',
                consent_at TEXT,
                language TEXT NOT NULL,
                symptom_ids_json TEXT NOT NULL,
                context_json TEXT NOT NULL,
                follow_ups_json TEXT NOT NULL,
                urgency_level TEXT NOT NULL,
                inconclusive INTEGER NOT NULL,
                possible_condition TEXT,
                agreement_status TEXT,
                specialist_en TEXT,
                specialist_hi TEXT,
                model_version TEXT NOT NULL,
                safety_rule_version TEXT NOT NULL,
                mapping_version TEXT NOT NULL,
                full_result_json TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        # Safe schema upgrade for pre-existing MVP databases
        existing_cols = {
            row["name"] for row in conn.execute("PRAGMA table_info(assessments)").fetchall()
        }
        if "user_id" not in existing_cols:
            conn.execute("ALTER TABLE assessments ADD COLUMN user_id TEXT")
        if "consent_version" not in existing_cols:
            conn.execute(
                "ALTER TABLE assessments ADD COLUMN consent_version TEXT NOT NULL DEFAULT 'dpdp-consent-v1.0'"
            )
        if "consent_at" not in existing_cols:
            conn.execute("ALTER TABLE assessments ADD COLUMN consent_at TEXT")
        conn.commit()

    def _init_schema(self) -> None:
        with self._lock:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                with self._connect() as conn:
                    self._create_tables(conn)
            except sqlite3.DatabaseError as err:
                if not self._is_corruption_error(err):
                    raise
                logger.warning("SQLite database corrupted; backing up and recreating clean schema.")
                self._quarantine_corrupt_files()
                with self._connect() as conn:
                    self._create_tables(conn)
            self._harden_file_permissions()

    # ---------- User & Auth Operations ----------

    def create_user(
        self,
        email: str,
        password: str,
        role: str = "user",
        consent_version: str = CONSENT_VERSION,
    ) -> dict[str, Any]:
        norm_email = email.strip().lower()
        safe_role = "admin" if role == "admin" else "user"
        user_id = str(uuid.uuid4())
        now_iso = datetime.now(timezone.utc).isoformat()
        pw_hash = hash_password(password)

        try:
            with self._lock, self._connect() as conn:
                conn.execute(
                    """
                    INSERT INTO users (id, email, password_hash, role, consent_version, consent_at, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (user_id, norm_email, pw_hash, safe_role, consent_version, now_iso, now_iso),
                )
                conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError("An account with this email already exists.") from exc
        return {"id": user_id, "email": norm_email, "role": safe_role, "created_at": now_iso}

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        norm_email = email.strip().lower()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, email, password_hash, role, consent_version, consent_at, created_at FROM users WHERE email = ?",
                (norm_email,),
            ).fetchone()
        return dict(row) if row else None

    def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, email, role, consent_version, consent_at, created_at FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
        return dict(row) if row else None

    def has_admin_user(self) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM users WHERE role = 'admin' LIMIT 1"
            ).fetchone()
            return row is not None

    def claim_admin_once(self, email: str, password: str) -> dict[str, Any]:
        """Atomically claim the single fallback admin account if no admin exists yet."""
        norm_email = email.strip().lower()
        now_iso = datetime.now(timezone.utc).isoformat()
        pw_hash = hash_password(password)
        user_id = str(uuid.uuid4())

        with self._lock, self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing_claim = conn.execute(
                "SELECT value FROM app_meta WHERE key = 'admin_claimed'"
            ).fetchone()
            existing_admin = conn.execute(
                "SELECT id FROM users WHERE role = 'admin' LIMIT 1"
            ).fetchone()
            if existing_claim or existing_admin:
                conn.rollback()
                raise PermissionError("Admin setup has already been claimed.")

            existing_email = conn.execute(
                "SELECT id FROM users WHERE email = ?", (norm_email,)
            ).fetchone()
            if existing_email:
                conn.rollback()
                raise ValueError("An account with that email already exists.")

            conn.execute(
                """
                INSERT INTO users (id, email, password_hash, role, consent_version, consent_at, created_at)
                VALUES (?, ?, ?, 'admin', ?, ?, ?)
                """,
                (user_id, norm_email, pw_hash, CONSENT_VERSION, now_iso, now_iso),
            )
            conn.execute(
                "INSERT INTO app_meta (key, value) VALUES ('admin_claimed', ?)",
                (now_iso,),
            )
            conn.commit()
        return {"id": user_id, "email": norm_email, "role": "admin", "created_at": now_iso}

    def ensure_env_admin(self, email: str, env_password: str) -> dict[str, Any]:
        """Ensure the env-configured admin record exists for session ownership."""
        norm_email = email.strip().lower()
        existing = self.get_user_by_email(norm_email)
        pw_hash = hash_password(env_password)
        if existing:
            with self._lock, self._connect() as conn:
                conn.execute(
                    "UPDATE users SET password_hash = ?, role = 'admin' WHERE id = ?",
                    (pw_hash, existing["id"]),
                )
                conn.commit()
            return {"id": existing["id"], "email": norm_email, "role": "admin"}
        return self.create_user(norm_email, env_password, role="admin")

    def create_session(self, user_id: str) -> tuple[str, str]:
        raw_token = secrets.token_urlsafe(32)
        token_hash = hash_session_token(raw_token)
        now = datetime.now(timezone.utc)
        expires = now + timedelta(hours=SESSION_TTL_HOURS)
        with self._lock, self._connect() as conn:
            # Prune expired sessions opportunistically
            conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (now.isoformat(),))
            conn.execute(
                "INSERT INTO sessions (token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
                (token_hash, user_id, now.isoformat(), expires.isoformat()),
            )
            conn.commit()
        return raw_token, expires.isoformat()

    def get_session_user(self, raw_token: str) -> dict[str, Any] | None:
        if not raw_token or len(raw_token) < 16 or len(raw_token) > 256:
            return None
        token_hash = hash_session_token(raw_token)
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT u.id, u.email, u.role, u.consent_version, u.consent_at, u.created_at, s.expires_at
                FROM sessions s
                INNER JOIN users u ON u.id = s.user_id
                WHERE s.token_hash = ? AND s.expires_at > ?
                """,
                (token_hash, now_iso),
            ).fetchone()
        return dict(row) if row else None

    def revoke_session(self, raw_token: str) -> None:
        if not raw_token:
            return
        token_hash = hash_session_token(raw_token)
        with self._lock, self._connect() as conn:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))
            conn.commit()

    def delete_user_account(self, user_id: str) -> bool:
        """DPDP Act Right to Erasure: permanently removes user, sessions, and saved history."""
        with self._lock, self._connect() as conn:
            conn.execute("DELETE FROM assessments WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
            cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return cur.rowcount > 0

    # ---------- User-Scoped Assessment History ----------

    def save_assessment(self, user_id: str, record: dict[str, Any], consent: bool) -> dict[str, Any]:
        if not consent:
            raise ValueError("Explicit user consent is required to save assessment history.")
        if not user_id:
            raise ValueError("Authenticated user is required.")

        entry_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        input_data = record.get("input", {})
        safety = record.get("safety", {})
        prediction = record.get("prediction") or {}
        specialist = record.get("specialist") or {}
        versions = record.get("versions", {})

        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO assessments (
                    id, user_id, created_at, consent_given, consent_version, consent_at,
                    language, symptom_ids_json, context_json, follow_ups_json,
                    urgency_level, inconclusive, possible_condition, agreement_status,
                    specialist_en, specialist_hi, model_version, safety_rule_version,
                    mapping_version, full_result_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry_id,
                    user_id,
                    created_at,
                    1,
                    CONSENT_VERSION,
                    created_at,
                    str(record.get("language", "en"))[:5],
                    json.dumps(input_data.get("symptom_ids", [])),
                    json.dumps(input_data.get("context", {})),
                    json.dumps(input_data.get("follow_ups", {})),
                    str(safety.get("urgency_level", "standard")),
                    1 if prediction.get("inconclusive") else 0,
                    prediction.get("primary_possible_condition"),
                    prediction.get("agreement_status"),
                    specialist.get("specialist_en"),
                    specialist.get("specialist_hi"),
                    str(versions.get("model_version", "unknown")),
                    str(versions.get("safety_rule_version", "unknown")),
                    str(versions.get("mapping_version", "unknown")),
                    json.dumps(record),
                ),
            )
            conn.commit()
        return {"id": entry_id, "created_at": created_at, "consent_version": CONSENT_VERSION}

    def list_assessments(self, user_id: str, limit: int = 50) -> list[dict[str, Any]]:
        safe_limit = max(1, min(int(limit), 100))
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, consent_version, consent_at, language, symptom_ids_json,
                       urgency_level, inconclusive, possible_condition, agreement_status,
                       specialist_en, specialist_hi, model_version, safety_rule_version,
                       mapping_version, full_result_json
                FROM assessments
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (user_id, safe_limit),
            ).fetchall()

        results = []
        for row in rows:
            results.append(
                {
                    "id": row["id"],
                    "created_at": row["created_at"],
                    "consent_version": row["consent_version"],
                    "language": row["language"],
                    "symptom_ids": json.loads(row["symptom_ids_json"]),
                    "urgency_level": row["urgency_level"],
                    "inconclusive": bool(row["inconclusive"]),
                    "possible_condition": row["possible_condition"],
                    "agreement_status": row["agreement_status"],
                    "specialist_en": row["specialist_en"],
                    "specialist_hi": row["specialist_hi"],
                    "versions": {
                        "model_version": row["model_version"],
                        "safety_rule_version": row["safety_rule_version"],
                        "mapping_version": row["mapping_version"],
                    },
                    "result": json.loads(row["full_result_json"]),
                }
            )
        return results

    def delete_one(self, entry_id: str, user_id: str) -> bool:
        with self._lock, self._connect() as conn:
            cur = conn.execute(
                "DELETE FROM assessments WHERE id = ? AND user_id = ?",
                (entry_id, user_id),
            )
            conn.commit()
            return cur.rowcount > 0

    def delete_all(self, user_id: str) -> int:
        with self._lock, self._connect() as conn:
            cur = conn.execute("DELETE FROM assessments WHERE user_id = ?", (user_id,))
            conn.commit()
            return int(cur.rowcount)

    def get_admin_stats(self) -> dict[str, Any]:
        """Return strictly non-identifying aggregate metrics for admins only."""
        with self._connect() as conn:
            total_users = int(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])
            total_assessments = int(conn.execute("SELECT COUNT(*) FROM assessments").fetchone()[0])
            active_sessions = int(
                conn.execute(
                    "SELECT COUNT(*) FROM sessions WHERE expires_at > ?",
                    (datetime.now(timezone.utc).isoformat(),),
                ).fetchone()[0]
            )
            urgency_rows = conn.execute(
                "SELECT urgency_level, COUNT(*) AS cnt FROM assessments GROUP BY urgency_level"
            ).fetchall()
            urgency_counts = {str(r["urgency_level"]): int(r["cnt"]) for r in urgency_rows}
        return {
            "total_users": total_users,
            "total_saved_assessments": total_assessments,
            "active_sessions": active_sessions,
            "urgency_breakdown": urgency_counts,
        }
