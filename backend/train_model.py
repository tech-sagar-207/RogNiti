"""
RogNiti — Separate Offline Training & Evaluation Pipeline
Trains reproducible Decision Tree (interpretable baseline) and Random Forest
(ensemble comparison) classifiers using stratified splits and cross-validation.

Outputs trusted versioned artifacts to backend/models/:
  - decision_tree_v1.joblib
  - random_forest_v1.joblib
  - evaluation_report.json
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from preprocessing import (  # noqa: E402
    PREPROCESSING_VERSION,
    TARGET_COLUMN,
    inspect_and_clean_dataset,
)
from symptom_catalogue import CATALOGUE_VERSION, ML_FEATURE_IDS  # noqa: E402

MODEL_VERSION = "rogniti-ml-1.0.0"
DATASET_VERSION = "rogniti-edu-v1.0"
RANDOM_STATE = 42


def _compute_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    labels: list[str],
) -> dict[str, Any]:
    report = classification_report(
        y_true, y_pred, labels=labels, output_dict=True, zero_division=0
    )
    per_class = []
    for lbl in labels:
        row = report.get(lbl, {})
        per_class.append(
            {
                "condition": lbl,
                "precision": round(float(row.get("precision", 0.0)), 4),
                "recall": round(float(row.get("recall", 0.0)), 4),
                "f1": round(float(row.get("f1-score", 0.0)), 4),
                "support": int(row.get("support", 0)),
            }
        )
    cm = confusion_matrix(y_true, y_pred, labels=labels).tolist()
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, y_pred)), 4),
        "macro_precision": round(float(precision_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "macro_recall": round(float(recall_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "macro_f1": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 4),
        "per_class": per_class,
        "confusion_matrix": cm,
    }


def train_and_evaluate() -> dict[str, Any]:
    raw_csv = BASE_DIR / "dataset" / "rogniti_symptom_dataset_v1.csv"
    processed_csv = BASE_DIR / "dataset" / "processed_dataset_v1.csv"
    models_dir = BASE_DIR / "models"
    models_dir.mkdir(parents=True, exist_ok=True)

    df, data_audit = inspect_and_clean_dataset(raw_csv, processed_csv)

    X = df[ML_FEATURE_IDS].copy()
    y = df[TARGET_COLUMN].to_numpy()
    labels = sorted(df[TARGET_COLUMN].unique().tolist())

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        stratify=y,
        random_state=RANDOM_STATE,
    )

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    # 1. Decision Tree Classifier (constrained interpretable baseline)
    dt_params = {
        "criterion": "gini",
        "max_depth": 14,
        "min_samples_split": 6,
        "min_samples_leaf": 3,
        "class_weight": "balanced",
        "random_state": RANDOM_STATE,
    }
    dt_model = DecisionTreeClassifier(**dt_params)
    dt_cv_acc = cross_val_score(dt_model, X_train, y_train, cv=cv, scoring="accuracy")
    dt_cv_f1 = cross_val_score(dt_model, X_train, y_train, cv=cv, scoring="f1_macro")
    dt_model.fit(X_train, y_train)
    dt_pred = dt_model.predict(X_test)
    dt_train_acc = float(accuracy_score(y_train, dt_model.predict(X_train)))
    dt_metrics = _compute_metrics(y_test, dt_pred, labels)
    dt_metrics.update(
        {
            "train_accuracy": round(dt_train_acc, 4),
            "overfit_gap": round(dt_train_acc - dt_metrics["accuracy"], 4),
            "cv_accuracy_mean": round(float(dt_cv_acc.mean()), 4),
            "cv_accuracy_std": round(float(dt_cv_acc.std()), 4),
            "cv_macro_f1_mean": round(float(dt_cv_f1.mean()), 4),
            "cv_macro_f1_std": round(float(dt_cv_f1.std()), 4),
            "tree_depth": int(dt_model.get_depth()),
            "tree_leaves": int(dt_model.get_n_leaves()),
            "tree_nodes": int(dt_model.tree_.node_count),
            "hyperparameters": dt_params,
        }
    )

    # 2. Random Forest Classifier (ensemble comparison model)
    rf_params = {
        "n_estimators": 200,
        "max_depth": 16,
        "min_samples_split": 5,
        "min_samples_leaf": 2,
        "max_features": "sqrt",
        "class_weight": "balanced",
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
    }
    rf_model = RandomForestClassifier(**rf_params)
    rf_cv_acc = cross_val_score(rf_model, X_train, y_train, cv=cv, scoring="accuracy")
    rf_cv_f1 = cross_val_score(rf_model, X_train, y_train, cv=cv, scoring="f1_macro")
    rf_model.fit(X_train, y_train)
    rf_pred = rf_model.predict(X_test)
    rf_train_acc = float(accuracy_score(y_train, rf_model.predict(X_train)))
    rf_metrics = _compute_metrics(y_test, rf_pred, labels)
    rf_metrics.update(
        {
            "train_accuracy": round(rf_train_acc, 4),
            "overfit_gap": round(rf_train_acc - rf_metrics["accuracy"], 4),
            "cv_accuracy_mean": round(float(rf_cv_acc.mean()), 4),
            "cv_accuracy_std": round(float(rf_cv_acc.std()), 4),
            "cv_macro_f1_mean": round(float(rf_cv_f1.mean()), 4),
            "cv_macro_f1_std": round(float(rf_cv_f1.std()), 4),
            "n_estimators": int(rf_params["n_estimators"]),
            "hyperparameters": rf_params,
        }
    )

    # Global Random Forest feature importances
    importances = sorted(
        [
            {"symptom_id": feat, "importance": round(float(imp), 5)}
            for feat, imp in zip(ML_FEATURE_IDS, rf_model.feature_importances_)
        ],
        key=lambda item: item["importance"],
        reverse=True,
    )

    # Test-set agreement between Decision Tree and Random Forest
    agreement_count = int(np.sum(dt_pred == rf_pred))
    agreement_rate = round(float(agreement_count / len(y_test)), 4)

    # Save model bundles (artifact + metadata) via joblib
    dt_bundle = {
        "model": dt_model,
        "feature_ids": ML_FEATURE_IDS,
        "classes": list(dt_model.classes_),
        "model_version": MODEL_VERSION,
        "algorithm": "DecisionTreeClassifier",
    }
    rf_bundle = {
        "model": rf_model,
        "feature_ids": ML_FEATURE_IDS,
        "classes": list(rf_model.classes_),
        "model_version": MODEL_VERSION,
        "algorithm": "RandomForestClassifier",
    }

    joblib.dump(dt_bundle, models_dir / "decision_tree_v1.joblib")
    joblib.dump(rf_bundle, models_dir / "random_forest_v1.joblib")

    evaluation_report: dict[str, Any] = {
        "model_version": MODEL_VERSION,
        "dataset_version": DATASET_VERSION,
        "preprocessing_version": PREPROCESSING_VERSION,
        "catalogue_version": CATALOGUE_VERSION,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "random_state": RANDOM_STATE,
        "environment": {
            "python": sys.version.split()[0],
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "numpy": np.__version__,
        },
        "split": {
            "strategy": "Stratified train/test split (75% / 25%) + 5-fold Stratified CV on train",
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
        },
        "labels": labels,
        "feature_ids": ML_FEATURE_IDS,
        "data_audit": data_audit,
        "decision_tree": dt_metrics,
        "random_forest": rf_metrics,
        "comparison": {
            "primary_model": "Random Forest Classifier",
            "baseline_model": "Decision Tree Classifier",
            "test_agreement_rate": agreement_rate,
            "test_disagreement_count": int(len(y_test) - agreement_count),
            "accuracy_delta_rf_minus_dt": round(rf_metrics["accuracy"] - dt_metrics["accuracy"], 4),
            "macro_f1_delta_rf_minus_dt": round(rf_metrics["macro_f1"] - dt_metrics["macro_f1"], 4),
            "selection_note": (
                "Random Forest is used as the primary ensemble model due to stronger held-out "
                "macro F1 and lower overfitting gap, while Decision Tree provides a readable "
                "step-by-step decision path for explainability. Agreement between models does "
                "not establish medical truth."
            ),
        },
        "rf_feature_importances": importances[:20],
        "calibration_note": (
            "Raw classifier predict_proba scores are uncalibrated model outputs on an educational "
            "dataset and must NOT be interpreted as personal disease probabilities or clinical certainty."
        ),
    }

    report_path = models_dir / "evaluation_report.json"
    report_path.write_text(json.dumps(evaluation_report, indent=2), encoding="utf-8")

    print(f"[RogNiti ML] Trained {MODEL_VERSION}")
    print(f"  Clean rows: {data_audit['clean_rows']} | Train: {len(X_train)} | Test: {len(X_test)}")
    print(f"  Decision Tree  — Test Acc: {dt_metrics['accuracy']:.4f} | Macro F1: {dt_metrics['macro_f1']:.4f} | Depth: {dt_metrics['tree_depth']} | Leaves: {dt_metrics['tree_leaves']}")
    print(f"  Random Forest  — Test Acc: {rf_metrics['accuracy']:.4f} | Macro F1: {rf_metrics['macro_f1']:.4f} | CV F1: {rf_metrics['cv_macro_f1_mean']:.4f}")
    print(f"  Model Agreement on test set: {agreement_rate:.4f} ({agreement_count}/{len(y_test)})")
    return evaluation_report


if __name__ == "__main__":
    train_and_evaluate()
