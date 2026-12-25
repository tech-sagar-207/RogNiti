"""
RogNiti — Optional Consent-Based Assessment History (SQLite)
Uses strictly parameterized queries. Stores minimal non-identifying assessment
records only when explicit consent=true is supplied.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "rogniti_history.db"


class HistoryDB:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self.db_path = db_path
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS assessments (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    consent_given INTEGER NOT NULL,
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
                    full_result_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def save_assessment(self, record: dict[str, Any], consent: bool) -> dict[str, Any]:
        if not consent:
            raise ValueError("Explicit user consent is required to save assessment history.")

        entry_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        input_data = record.get("input", {})
        safety = record.get("safety", {})
        prediction = record.get("prediction") or {}
        specialist = record.get("specialist") or {}
        versions = record.get("versions", {})

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO assessments (
                    id, created_at, consent_given, language, symptom_ids_json,
                    context_json, follow_ups_json, urgency_level, inconclusive,
                    possible_condition, agreement_status, specialist_en, specialist_hi,
                    model_version, safety_rule_version, mapping_version, full_result_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry_id,
                    created_at,
                    1,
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

        return {"id": entry_id, "created_at": created_at}

    def list_assessments(self, limit: int = 50) -> list[dict[str, Any]]:
        safe_limit = max(1, min(int(limit), 100))
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, language, symptom_ids_json, urgency_level,
                       inconclusive, possible_condition, agreement_status,
                       specialist_en, specialist_hi, model_version,
                       safety_rule_version, mapping_version, full_result_json
                FROM assessments
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()

        results = []
        for row in rows:
            results.append(
                {
                    "id": row["id"],
                    "created_at": row["created_at"],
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

    def delete_one(self, entry_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM assessments WHERE id = ?", (entry_id,))
            conn.commit()
            return cur.rowcount > 0

    def delete_all(self) -> int:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM assessments")
            conn.commit()
            return int(cur.rowcount)
