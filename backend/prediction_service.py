"""
RogNiti — Model Loading, Inference, Explainable AI & Uncertainty Handling
Loads versioned, trusted joblib artifacts once at startup. Fails safely if
artifacts are missing or mismatched — never generates fabricated predictions.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from preprocessing import encode_symptoms_to_vector
from symptom_catalogue import ML_FEATURE_IDS, SYMPTOM_BY_ID

MODELS_DIR = Path(__file__).resolve().parent / "models"


class ModelUnavailableError(RuntimeError):
    """Raised when trained model artifacts are missing or invalid."""


class PredictionService:
    def __init__(self, models_dir: Path = MODELS_DIR) -> None:
        self.models_dir = models_dir
        self.dt_bundle: dict[str, Any] | None = None
        self.rf_bundle: dict[str, Any] | None = None
        self.evaluation_report: dict[str, Any] | None = None
        self._load_artifacts()

    def _load_artifacts(self) -> None:
        dt_path = self.models_dir / "decision_tree_v1.joblib"
        rf_path = self.models_dir / "random_forest_v1.joblib"
        report_path = self.models_dir / "evaluation_report.json"

        if not (dt_path.exists() and rf_path.exists() and report_path.exists()):
            self.dt_bundle = None
            self.rf_bundle = None
            self.evaluation_report = None
            return

        dt_bundle = joblib.load(dt_path)
        rf_bundle = joblib.load(rf_path)
        if dt_bundle.get("feature_ids") != ML_FEATURE_IDS or rf_bundle.get("feature_ids") != ML_FEATURE_IDS:
            raise ModelUnavailableError("Model feature schema does not match current symptom catalogue.")

        self.dt_bundle = dt_bundle
        self.rf_bundle = rf_bundle
        self.evaluation_report = json.loads(report_path.read_text(encoding="utf-8"))

    @property
    def is_ready(self) -> bool:
        return self.dt_bundle is not None and self.rf_bundle is not None and self.evaluation_report is not None

    @property
    def model_version(self) -> str:
        if not self.evaluation_report:
            return "unavailable"
        return str(self.evaluation_report.get("model_version", "unknown"))

    def get_model_info(self) -> dict[str, Any]:
        if not self.is_ready or self.evaluation_report is None:
            raise ModelUnavailableError("Trained model artifacts are not available.")
        # Attach bilingual symptom labels to top feature importances
        enriched_importances = []
        for row in self.evaluation_report.get("rf_feature_importances", []):
            meta = SYMPTOM_BY_ID.get(row["symptom_id"], {})
            enriched_importances.append(
                {
                    **row,
                    "label_en": meta.get("label_en", row["symptom_id"]),
                    "label_hi": meta.get("label_hi", row["symptom_id"]),
                }
            )
        payload = dict(self.evaluation_report)
        payload["rf_feature_importances"] = enriched_importances
        return payload

    def _extract_dt_decision_path(
        self,
        vector_df: pd.DataFrame,
        max_steps: int = 8,
    ) -> list[dict[str, Any]]:
        """Extract readable root-to-leaf Decision Tree splits for this input."""
        assert self.dt_bundle is not None
        tree_clf = self.dt_bundle["model"]
        tree_ = tree_clf.tree_
        feature_ids = self.dt_bundle["feature_ids"]
        classes = self.dt_bundle["classes"]
        x_row = vector_df.iloc[0].to_numpy()

        node_indicator = tree_clf.decision_path(vector_df)
        node_index = node_indicator.indices[node_indicator.indptr[0]:node_indicator.indptr[1]]

        steps: list[dict[str, Any]] = []
        for node_id in node_index:
            feat_idx = int(tree_.feature[node_id])
            if feat_idx == -2:
                # Leaf node summary
                counts = tree_.value[node_id][0]
                top_idx = int(np.argmax(counts))
                steps.append(
                    {
                        "type": "leaf",
                        "step": len(steps) + 1,
                        "predicted_condition": str(classes[top_idx]),
                        "samples": int(tree_.n_node_samples[node_id]),
                        "summary_en": f"Leaf reached ({int(tree_.n_node_samples[node_id])} training samples); majority label is {classes[top_idx]}.",
                        "summary_hi": f"निर्णय बिंदु समाप्त ({int(tree_.n_node_samples[node_id])} प्रशिक्षण नमूने); प्रमुख वर्ग {classes[top_idx]} है।",
                    }
                )
                break

            feat_id = feature_ids[feat_idx]
            meta = SYMPTOM_BY_ID.get(feat_id, {})
            val = int(x_row[feat_idx])
            is_present = val == 1
            steps.append(
                {
                    "type": "split",
                    "step": len(steps) + 1,
                    "symptom_id": feat_id,
                    "label_en": meta.get("label_en", feat_id),
                    "label_hi": meta.get("label_hi", feat_id),
                    "present": is_present,
                    "samples": int(tree_.n_node_samples[node_id]),
                    "summary_en": f"{meta.get('label_en', feat_id)}: {'Reported (Yes)' if is_present else 'Not reported (No)'}",
                    "summary_hi": f"{meta.get('label_hi', feat_id)}: {'बताया गया (हाँ)' if is_present else 'नहीं बताया गया (नहीं)'}",
                }
            )
            if len(steps) >= max_steps:
                # Indicate truncated deep path honestly
                steps.append(
                    {
                        "type": "truncated",
                        "step": len(steps) + 1,
                        "summary_en": f"Additional splits follow to reach the final leaf (total depth: {len(node_index) - 1}).",
                        "summary_hi": f"अंतिम परिणाम तक पहुँचने के लिए कुल गहराई {len(node_index) - 1} है।",
                    }
                )
                break
        return steps

    def _compute_rf_local_signals(
        self,
        vector_df: pd.DataFrame,
        target_class_idx: int,
        active_ml_symptoms: list[str],
    ) -> list[dict[str, Any]]:
        """
        Compute transparent local model reliance for each reported symptom via
        leave-one-symptom-out perturbation on the Random Forest classifier.
        Clearly described as model reliance — NOT medical causation.
        """
        assert self.rf_bundle is not None
        rf_clf = self.rf_bundle["model"]
        base_score = float(rf_clf.predict_proba(vector_df)[0][target_class_idx])
        importances = dict(zip(self.rf_bundle["feature_ids"], rf_clf.feature_importances_))

        signals: list[dict[str, Any]] = []
        for sid in active_ml_symptoms:
            perturbed = vector_df.copy()
            perturbed.loc[perturbed.index[0], sid] = 0
            score_without = float(rf_clf.predict_proba(perturbed)[0][target_class_idx])
            delta = base_score - score_without
            meta = SYMPTOM_BY_ID.get(sid, {})
            signals.append(
                {
                    "symptom_id": sid,
                    "label_en": meta.get("label_en", sid),
                    "label_hi": meta.get("label_hi", sid),
                    "model_reliance_delta": round(delta, 4),
                    "global_importance": round(float(importances.get(sid, 0.0)), 4),
                    "direction": "supports" if delta > 0.01 else ("opposes" if delta < -0.01 else "neutral"),
                }
            )

        signals.sort(key=lambda s: abs(s["model_reliance_delta"]), reverse=True)
        return signals

    def predict(
        self,
        validated_symptom_ids: list[str],
        has_unsupported_inputs: bool = False,
    ) -> dict[str, Any]:
        if not self.is_ready or self.dt_bundle is None or self.rf_bundle is None:
            raise ModelUnavailableError("Trained model artifacts are not available.")

        active_ml_symptoms = [s for s in validated_symptom_ids if s in ML_FEATURE_IDS]
        vector_df = encode_symptoms_to_vector(active_ml_symptoms)

        dt_clf = self.dt_bundle["model"]
        rf_clf = self.rf_bundle["model"]
        classes = list(rf_clf.classes_)

        dt_probs = dt_clf.predict_proba(vector_df)[0]
        rf_probs = rf_clf.predict_proba(vector_df)[0]

        dt_top_idx = int(np.argmax(dt_probs))
        rf_top_idx = int(np.argmax(rf_probs))

        dt_top_label = str(classes[dt_top_idx])
        rf_top_label = str(classes[rf_top_idx])

        # Ranked top-3 from Random Forest (used cautiously — NOT differential diagnosis)
        rf_order = np.argsort(rf_probs)[::-1]
        rf_top3 = [
            {
                "condition": str(classes[idx]),
                "raw_score": round(float(rf_probs[idx]), 4),
            }
            for idx in rf_order[:3]
        ]
        dt_order = np.argsort(dt_probs)[::-1]
        dt_top3 = [
            {
                "condition": str(classes[idx]),
                "raw_score": round(float(dt_probs[idx]), 4),
            }
            for idx in dt_order[:3]
        ]

        rf_top_score = float(rf_probs[rf_top_idx])
        dt_top_score = float(dt_probs[dt_top_idx])
        rf_runner_up = float(rf_probs[rf_order[1]]) if len(rf_order) > 1 else 0.0

        # Agreement status between the two distinct model families
        if dt_top_label == rf_top_label:
            agreement_status = "agree"
        elif dt_top_label in [x["condition"] for x in rf_top3]:
            agreement_status = "partial_agree"
        else:
            agreement_status = "disagree"

        # Conservative abstention / inconclusive logic (PRD FR-09 & UI/UX §4.3)
        inconclusive_reasons_en: list[str] = []
        inconclusive_reasons_hi: list[str] = []

        if len(active_ml_symptoms) == 0:
            inconclusive_reasons_en.append("No ML-supported symptom features were selected.")
            inconclusive_reasons_hi.append("मॉडल द्वारा समर्थित कोई लक्षण नहीं चुना गया।")
        if len(active_ml_symptoms) == 1:
            inconclusive_reasons_en.append("Only one symptom was reported; single-symptom patterns overlap across many conditions.")
            inconclusive_reasons_hi.append("केवल एक लक्षण बताया गया है; एक अकेला लक्षण कई स्थितियों में हो सकता है।")
        if has_unsupported_inputs:
            inconclusive_reasons_en.append("One or more entered symptoms are not in the supported dataset catalogue.")
            inconclusive_reasons_hi.append("दर्ज किए गए एक या अधिक लक्षण वर्तमान डेटासेट सूची में समर्थित नहीं हैं।")
        if agreement_status == "disagree":
            inconclusive_reasons_en.append("Decision Tree and Random Forest produced different top outputs.")
            inconclusive_reasons_hi.append("डिसीजन ट्री और रैंडम फॉरेस्ट ने अलग-अलग प्रमुख परिणाम दिए हैं।")
        if rf_top_score < 0.36:
            inconclusive_reasons_en.append("The ensemble model output is weak and spread across multiple categories.")
            inconclusive_reasons_hi.append("एन्सेम्बल मॉडल का स्कोर कम है और कई श्रेणियों में बंटा हुआ है।")
        if (rf_top_score - rf_runner_up) < 0.08 and len(active_ml_symptoms) <= 2:
            inconclusive_reasons_en.append("Top candidate categories have very close model scores.")
            inconclusive_reasons_hi.append("शीर्ष संभावित श्रेणियों के मॉडल स्कोर बहुत पास-पास हैं।")

        is_inconclusive = len(inconclusive_reasons_en) > 0 and (
            len(active_ml_symptoms) == 0
            or rf_top_score < 0.36
            or agreement_status == "disagree"
            or (len(active_ml_symptoms) == 1 and rf_top_score < 0.65)
        )

        # Build honest, readable model explanations
        dt_path = self._extract_dt_decision_path(vector_df)
        rf_signals = self._compute_rf_local_signals(vector_df, rf_top_idx, active_ml_symptoms)

        return {
            "model_version": self.model_version,
            "dataset_version": self.evaluation_report.get("dataset_version") if self.evaluation_report else "unknown",
            "inconclusive": is_inconclusive,
            "inconclusive_reasons_en": inconclusive_reasons_en,
            "inconclusive_reasons_hi": inconclusive_reasons_hi,
            "primary_possible_condition": None if is_inconclusive else rf_top_label,
            "agreement_status": agreement_status,
            "models": {
                "random_forest": {
                    "name": "Random Forest Classifier",
                    "top_label": rf_top_label,
                    "top_raw_score": round(rf_top_score, 4),
                    "top_candidates": rf_top3,
                    "local_signals": rf_signals,
                },
                "decision_tree": {
                    "name": "Decision Tree Classifier",
                    "top_label": dt_top_label,
                    "top_raw_score": round(dt_top_score, 4),
                    "top_candidates": dt_top3,
                    "decision_path": dt_path,
                },
            },
            "uncertainty_note_en": (
                "Raw classifier scores reflect similarity to patterns in the educational training dataset. "
                "They are NOT calibrated clinical probabilities or a confirmed diagnosis."
            ),
            "uncertainty_note_hi": (
                "मॉडल स्कोर केवल शैक्षिक प्रशिक्षण डेटासेट के पैटर्न से समानता दर्शाते हैं। "
                "ये वास्तविक चिकित्सा संभावना या पुष्ट निदान नहीं हैं।"
            ),
            "causation_note_en": "Feature reliance indicates which inputs the model weighted most — it does NOT prove medical causation.",
            "causation_note_hi": "फ़ीचर महत्व केवल यह दर्शाता है कि मॉडल ने किन संकेतों पर अधिक निर्भर किया — यह चिकित्सीय कारण का प्रमाण नहीं है।",
        }
