"""
RogNiti — Reproducible Educational Dataset Generator
Creates backend/dataset/rogniti_symptom_dataset_v1.csv (read-only source file).

Important Disclosure:
This is a structured educational/research dataset modeled on standard primary-care
symptom co-occurrence profiles with realistic symptom overlap, mild missingness,
random background noise, and slight class imbalance so that Decision Tree and
Random Forest evaluation metrics reflect genuine generalization challenges
(NOT fabricated 100% accuracy). It is NOT clinical patient data.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from symptom_catalogue import ML_FEATURE_IDS  # noqa: E402

DATASET_VERSION = "rogniti-edu-v1.0"
RANDOM_SEED = 42

# (condition_name, sample_count, {symptom: probability_present})
# Overlapping symptoms are intentionally modeled to avoid artificial 100% separation.
CONDITION_PROFILES: dict[str, tuple[int, dict[str, float]]] = {
    "Common Cold": (170, {
        "runny_nose": 0.85, "nasal_congestion": 0.80, "sneezing": 0.72,
        "sore_throat": 0.65, "cough": 0.58, "fatigue": 0.42,
        "headache": 0.34, "fever": 0.25, "body_ache": 0.22,
    }),
    "Seasonal Flu (Influenza)": (165, {
        "fever": 0.88, "chills": 0.72, "body_ache": 0.84, "fatigue": 0.80,
        "headache": 0.65, "cough": 0.62, "sore_throat": 0.45,
        "runny_nose": 0.38, "nasal_congestion": 0.35, "loss_of_appetite": 0.40,
    }),
    "Allergic Rhinitis": (155, {
        "sneezing": 0.86, "runny_nose": 0.82, "itchy_eyes": 0.78,
        "nasal_congestion": 0.70, "cough": 0.22, "sore_throat": 0.24,
        "headache": 0.28, "fatigue": 0.25,
    }),
    "Acute Sinusitis": (145, {
        "facial_pressure": 0.86, "nasal_congestion": 0.82, "headache": 0.78,
        "runny_nose": 0.55, "cough": 0.36, "fever": 0.30,
        "fatigue": 0.42, "sore_throat": 0.30, "ear_pain": 0.34,
    }),
    "Asthma / Bronchial Flare": (140, {
        "wheezing": 0.84, "shortness_of_breath": 0.82, "chest_tightness": 0.76,
        "cough": 0.72, "fatigue": 0.34, "palpitations": 0.18,
    }),
    "Viral Gastroenteritis": (160, {
        "nausea": 0.84, "vomiting": 0.74, "diarrhea": 0.82,
        "abdominal_pain": 0.72, "fever": 0.36, "loss_of_appetite": 0.62,
        "fatigue": 0.54, "chills": 0.24, "headache": 0.22,
    }),
    "Acid Reflux / Gastritis": (155, {
        "heartburn": 0.86, "bloating": 0.76, "abdominal_pain": 0.64,
        "nausea": 0.46, "loss_of_appetite": 0.30, "chest_tightness": 0.28,
        "chest_pain": 0.18, "cough": 0.18,
    }),
    "Tension Headache": (150, {
        "headache": 0.92, "fatigue": 0.58, "stiff_neck": 0.36,
        "dizziness": 0.24, "loss_of_appetite": 0.18, "blurred_vision": 0.14,
    }),
    "Migraine Pattern": (145, {
        "headache": 0.92, "sensitivity_to_light": 0.84, "nausea": 0.72,
        "blurred_vision": 0.48, "dizziness": 0.40, "vomiting": 0.32,
        "fatigue": 0.44,
    }),
    "Dengue-like Viral Illness": (140, {
        "fever": 0.90, "pain_behind_eyes": 0.76, "joint_pain": 0.72,
        "body_ache": 0.82, "headache": 0.70, "fatigue": 0.75,
        "skin_rash": 0.38, "nausea": 0.36, "loss_of_appetite": 0.48, "chills": 0.42,
    }),
    "Urinary Tract Infection (UTI)": (150, {
        "burning_urination": 0.88, "frequent_urination": 0.84,
        "dark_cloudy_urine": 0.70, "abdominal_pain": 0.36,
        "lower_back_pain": 0.32, "fever": 0.28, "fatigue": 0.28,
    }),
    "Fungal Skin Infection": (140, {
        "ring_shaped_rash": 0.84, "itching": 0.82, "skin_rash": 0.74,
        "dry_flaky_skin": 0.38,
    }),
    "Eczema / Contact Dermatitis": (145, {
        "dry_flaky_skin": 0.84, "itching": 0.86, "skin_rash": 0.78,
        "swelling_face_lips": 0.14, "ring_shaped_rash": 0.12,
    }),
    "Musculoskeletal Joint Strain": (150, {
        "joint_pain": 0.86, "joint_swelling": 0.66, "lower_back_pain": 0.64,
        "body_ache": 0.46, "fatigue": 0.26, "stiff_neck": 0.28,
    }),
    "Blood Sugar / Metabolic Imbalance": (135, {
        "excessive_thirst": 0.86, "frequent_urination": 0.80,
        "unexplained_weight_loss": 0.68, "fatigue": 0.72,
        "blurred_vision": 0.38, "dizziness": 0.28, "nausea": 0.18,
    }),
    "Hypertension / Cardiac Check": (130, {
        "palpitations": 0.72, "chest_tightness": 0.68, "dizziness": 0.62,
        "headache": 0.48, "shortness_of_breath": 0.46, "chest_pain": 0.40,
        "sweating": 0.34, "blurred_vision": 0.28, "fatigue": 0.36,
    }),
}


def build_dataset() -> Path:
    rng = np.random.default_rng(RANDOM_SEED)
    rows: list[dict[str, object]] = []

    for condition, (count, profile) in CONDITION_PROFILES.items():
        for _ in range(count):
            row: dict[str, object] = {}
            # Small ambient background noise (1.8%) across unrelated symptoms
            for feat in ML_FEATURE_IDS:
                p = profile.get(feat, 0.018)
                # Realistic instance-level severity/presentation jitter
                if feat in profile:
                    jitter = rng.uniform(-0.08, 0.08)
                    p = float(np.clip(p + jitter, 0.05, 0.96))
                row[feat] = int(rng.random() < p)

            # Ensure at least 1 symptom from the condition's profile is present
            if sum(int(row[f]) for f in ML_FEATURE_IDS) < 2:
                top_feats = sorted(profile.items(), key=lambda kv: kv[1], reverse=True)[:3]
                for f, _ in top_feats[:2]:
                    row[f] = 1

            row["condition"] = condition
            rows.append(row)

    # Inject a tiny number of duplicate records & missing cells to test preprocessing audit
    df = pd.DataFrame(rows)
    dup_sample = df.sample(n=24, random_state=RANDOM_SEED)
    df = pd.concat([df, dup_sample], ignore_index=True)

    # Inject a small fraction (0.2%) of NaNs for cleaning pipeline verification
    for col in ML_FEATURE_IDS[:6]:
        na_idx = rng.choice(df.index, size=3, replace=False)
        df.loc[na_idx, col] = np.nan

    # Shuffle reproducibly
    df = df.sample(frac=1.0, random_state=RANDOM_SEED).reset_index(drop=True)

    out_dir = BASE_DIR / "dataset"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "rogniti_symptom_dataset_v1.csv"
    df.to_csv(out_path, index=False)

    readme_path = out_dir / "DATASET_README.md"
    readme_path.write_text(
        f"""# RogNiti Dataset Documentation (`{DATASET_VERSION}`)

- **Source:** Reproducible educational/research dataset generated by `backend/dataset/build_dataset.py` (fixed seed `{RANDOM_SEED}`).
- **License / Usage:** Internal prototype, academic demonstration, and research evaluation only.
- **Shape:** {df.shape[0]} rows (prior to cleaning), {len(ML_FEATURE_IDS)} binary symptom features, {len(CONDITION_PROFILES)} target condition categories.
- **Quality checks handled in `preprocessing.py`:** Deduplication, missing-value imputation (0 for binary symptom absent), schema validation, and class-distribution auditing.
- **Known Limitations:** Not derived from clinical electronic health records. Symptom co-occurrence probabilities are simplified educational profiles and do not generalize to real-world populations, rare diseases, comorbidities, pediatric sub-groups, or pregnancy-specific presentations. Predictions must NEVER be treated as confirmed medical diagnoses.
""",
        encoding="utf-8",
    )
    print(f"Generated {out_path} with shape {df.shape} across {len(CONDITION_PROFILES)} conditions.")
    return out_path


if __name__ == "__main__":
    build_dataset()
