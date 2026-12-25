"""
RogNiti — Data Cleaning, Quality Audit & Exact Feature Vector Preprocessing
Version: prep-1.0.0
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from symptom_catalogue import ML_FEATURE_IDS

PREPROCESSING_VERSION = "prep-1.0.0"
TARGET_COLUMN = "condition"


def inspect_and_clean_dataset(
    raw_csv_path: Path,
    processed_csv_path: Path,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load read-only raw dataset, run quality audit, clean, and persist processed copy."""
    if not raw_csv_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {raw_csv_path}")

    df = pd.read_csv(raw_csv_path)
    raw_rows = int(df.shape[0])
    raw_cols = int(df.shape[1])

    missing_cols = [c for c in ML_FEATURE_IDS + [TARGET_COLUMN] if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset is missing required columns: {missing_cols}")

    # Enforce strict schema order
    df = df[ML_FEATURE_IDS + [TARGET_COLUMN]].copy()

    # Audit missing values prior to cleaning
    missing_cells_before = int(df[ML_FEATURE_IDS].isna().sum().sum())
    missing_targets_before = int(df[TARGET_COLUMN].isna().sum())

    # Drop rows with missing target label
    df = df.dropna(subset=[TARGET_COLUMN])
    df[TARGET_COLUMN] = df[TARGET_COLUMN].astype(str).str.strip()
    df = df[df[TARGET_COLUMN] != ""]

    # Impute missing binary symptom cells as 0 (absent) and clamp to {0, 1}
    for col in ML_FEATURE_IDS:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).clip(0, 1).astype(int)

    # Audit and remove exact duplicate rows
    exact_duplicates_before = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)

    # Audit feature-vector conflicts (same symptoms mapped to multiple labels)
    feature_only_dups = int(df.duplicated(subset=ML_FEATURE_IDS, keep=False).sum())

    # Audit potential single-feature leakage (feature that predicts one class 100% alone)
    leakage_warnings: list[str] = []
    for col in ML_FEATURE_IDS:
        present = df[df[col] == 1]
        if len(present) >= 20 and present[TARGET_COLUMN].nunique() == 1:
            leakage_warnings.append(col)

    class_counts = df[TARGET_COLUMN].value_counts().sort_index().to_dict()
    rare_classes = [cls for cls, cnt in class_counts.items() if cnt < 30]

    processed_csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(processed_csv_path, index=False)

    audit = {
        "preprocessing_version": PREPROCESSING_VERSION,
        "raw_rows": raw_rows,
        "raw_columns": raw_cols,
        "clean_rows": int(df.shape[0]),
        "feature_count": len(ML_FEATURE_IDS),
        "class_count": len(class_counts),
        "missing_symptom_cells_imputed": missing_cells_before,
        "missing_targets_dropped": missing_targets_before,
        "exact_duplicates_removed": exact_duplicates_before,
        "overlapping_identical_symptom_rows": feature_only_dups,
        "single_feature_leakage_flags": leakage_warnings,
        "rare_classes_under_30": rare_classes,
        "class_distribution": {k: int(v) for k, v in class_counts.items()},
    }
    return df, audit


def encode_symptoms_to_vector(selected_symptom_ids: list[str]) -> pd.DataFrame:
    """
    Encode validated canonical symptom IDs into a single-row DataFrame matching
    the EXACT column order used during model training.
    """
    active = set(selected_symptom_ids)
    row = {feat: (1 if feat in active else 0) for feat in ML_FEATURE_IDS}
    return pd.DataFrame([row], columns=ML_FEATURE_IDS)
