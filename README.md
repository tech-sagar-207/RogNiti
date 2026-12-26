# RogNiti — Symptom-Based Health Assessment & Specialist Recommendation System

> **Important Medical Disclaimer:** RogNiti is an educational and research decision-support prototype. It is **not** a medical device, does not provide a confirmed diagnosis or prescription, and must **not** replace a qualified healthcare professional. For severe or rapidly worsening symptoms, call **112 / 108** (India) or your local emergency service immediately.

---

## What RogNiti Does

RogNiti helps users organize their symptoms in simple, guided steps (in **English or Hindi**), checks **emergency warning signs first**, runs two real machine-learning classifiers (**Decision Tree** and **Random Forest**), explains how the result was generated, suggests a relevant specialist category, and exports a downloadable bilingual PDF summary.

---

## Questions Asked During the Assessment

The assessment is divided into **4 short, simple steps** so users are never overwhelmed. Below is every question asked during the check:

### Step 1 — Symptoms
- **Question:** *"Which symptoms are you experiencing?"* *(आप किन लक्षणों का अनुभव कर रहे हैं?)*
  - **Quick-pick common symptoms:** Fever, Cough, Headache, Fatigue, Sore throat, Nausea, Abdominal pain, Dizziness
  - **Full searchable catalogue:** 48 supported symptoms (grouped by body area, searchable in English, Hindi, or common transliterated terms like *bukhar*, *khansi*, *chakkar*)
  - **Limits & honesty:** Up to 15 symptoms per check. Unknown/unsupported terms are **flagged explicitly** and never silently swapped for another symptom.

### Step 2 — Basic Context *(3 short questions)*
| # | Question | Options | Why we ask |
|---|---|---|---|
| **Q1** | **How old is the person?** *(आयु वर्ग क्या है?)* | Under 18 · 18–39 · 40–59 · 60+ | Adds conservative caution notes for younger and older age groups. |
| **Q2** | **How long have these symptoms lasted?** *(ये लक्षण कब से हैं?)* | Today · 1–3 days · 4–7 days · 1–2 weeks · More than 2 weeks | Flags persistent symptoms for earlier doctor review. |
| **Q3** | **How severe do the symptoms feel?** *(कुल गंभीरता कैसी है?)* | Mild · Moderate · Severe | Severe ratings escalate caution and emergency checks. |

### Step 3 — Dynamic Follow-Up Questions *(asked only when relevant, max 4 shown)*
| # | Question (English / Hindi) | Triggered by | Answer Options | Safety Screening Note |
|---|---|---|---|---|
| **1** | **How high does the fever feel or measure?** *(बुखार कितना तेज है?)* | Fever, Chills | Mild (<100.4°F) · Moderate (100.4–102.9°F) · **High (103°F+)** · Not measured | High fever raises a caution alert. |
| **2** | **Is breathing difficult even while sitting quietly at rest?** *(क्या बैठे-बैठे भी सांस लेने में दिक्कत है?)* | Shortness of breath, Wheezing, Chest tightness, Chest pain | Only on exertion · Slightly uncomfortable at rest · **Struggling to finish sentences** | Struggling to speak/breathe triggers an **emergency override**. |
| **3** | **How did the headache begin?** *(सिरदर्द की शुरुआत कैसे हुई?)* | Headache | Gradual · Comes and goes · **Sudden, worst headache ever** | Sudden "thunderclap" headache triggers an **emergency override**. |
| **4** | **Are you able to keep fluids down?** *(क्या पानी या तरल पदार्थ रुक रहे हैं?)* | Vomiting, Diarrhea | Yes, keeping sips down · Difficulty keeping down · **Cannot keep fluids down 12+ hrs** | 12+ hours unable to keep fluids triggers an **emergency override**. |
| **5** | **Recent mosquito bites, travel, or similar illness nearby?** *(हाल में मच्छर संपर्क या आसपास ऐसी बीमारी?)* | Pain behind eyes, Joint pain, Body ache, Fever | Mosquito exposure · Close contact · None · Not sure | Included as helpful context in your summary. |
| **6** | **Is the rash spreading rapidly or blistering/peeling?** *(क्या चकत्ते तेजी से फैल रहे हैं या छाले हैं?)* | Skin rash, Itching, Dry/flaky skin, Ring-shaped rash | Localized & stable · Slowly spreading · **Spreading quickly with blisters/swelling** | Rapid blistering raises a caution alert. |
| **7** | **Pain on one side of your lower back with fever?** *(बुखार के साथ कमर के बगल दर्द है?)* | Burning urination, Frequent urination, Dark/cloudy urine | No · **Yes, flank pain with fever** | Flank pain + fever triggers an **urgent care warning**. |
| **8** | **Does discomfort worsen after meals or when lying flat?** *(क्या खाने या लेटने के बाद तकलीफ बढ़ती है?)* | Heartburn, Bloating, Abdominal pain | Worse after meals · Not linked to meals · **Abdomen feels hard, rigid, or severely tender** | Rigid/hard abdomen triggers an **emergency override**. |

### Step 4 — Review & Consent
- Lets the user double-check or edit Steps 1–3.
- Requires an **unchecked opt-in consent box** before running the summary. Nothing is stored unless the user signs in and explicitly saves it.

---

## Technology Stack

- **ML & Backend:** Python 3.11, Pandas, Scikit-learn, Decision Tree Classifier, Random Forest Classifier, Joblib, Flask, SQLite
- **PDF Reports:** `fpdf2` + `uharfbuzz` with bundled Noto Sans & Noto Sans Devanagari fonts (supports English & Hindi shaping with disclaimer footer on every page)
- **Web App & Gateway:** React 19, TypeScript, Tailwind CSS v4, Vite, Express (proxies `/api/*` and `/health` to Flask on `127.0.0.1:5001` and serves on port `3000`)

---

## Machine-Learning Summary (`rogniti-ml-1.0.0`)

Trained offline using a reproducible stratified **75% / 25% split** + **5-fold stratified cross-validation** on the documented educational dataset (`rogniti-edu-v1.0`: 2,399 raw rows → **1,800 cleaned rows**, 44 binary symptom features, 16 primary-care condition categories, 0 single-feature leakage flags):

| Model | Test Accuracy | Balanced Accuracy | Macro F1 | 5-Fold CV Macro F1 | Complexity |
|---|---|---|---|---|---|
| **Decision Tree** *(interpretable baseline)* | 71.56% | 70.95% | 71.52% | — | Depth 14 · 119 leaves |
| **Random Forest** *(ensemble primary)* | **88.22%** | **87.53%** | **87.49%** | **87.73%** | 200 trees |

- **Test-set agreement between models:** `76.67%` (345 / 450).
- Raw classifier scores are **not** calibrated clinical probabilities. Weak, conflicting, or unsupported inputs return **Inconclusive** instead of a forced guess.

---

## Project Structure

```text
RogNiti/
├── README.md
├── server.ts                        # Express gateway (security headers, rate limit, Flask proxy)
├── backend/
│   ├── app.py                       # Flask REST API (auth, safety rules, ML, PDF, history)
│   ├── symptom_catalogue.py         # 48 controlled EN/HI symptoms + 8 follow-up questions
│   ├── safety_rules.py              # Independent emergency warning rules (run BEFORE ML)
│   ├── specialist_mapping.py        # Decoupled specialist recommendations + home-care info
│   ├── preprocessing.py             # Data cleaning, quality audit & exact feature ordering
│   ├── train_model.py               # Offline Decision Tree & Random Forest training script
│   ├── prediction_service.py        # Dual-model inference, DT path & RF local reliance
│   ├── report_service.py            # Bilingual EN/HI PDF report generator (fpdf2 + HarfBuzz)
│   ├── history_db.py                # Hardened SQLite DB (scrypt auth, user isolation, DPDP)
│   ├── dataset/                     # Read-only raw CSV, processed CSV & DATASET_README.md
│   ├── models/                      # Versioned joblib artifacts & evaluation_report.json
│   ├── fonts/                       # Bundled Noto Sans & Noto Sans Devanagari fonts
│   └── tests/test_rogniti.py        # 14 automated pytest checks (ML, safety, auth, PDF, CORS)
└── src/
    ├── App.tsx                      # Main SPA shell & in-memory Bearer session state
    ├── i18n/translations.ts         # Complete English / Hindi copy dictionary
    └── components/
        ├── WelcomeView.tsx          # Calm intro, 3-step overview & safety notice
        ├── AssessmentWizard.tsx     # Simplified 4-step wizard with highlighted questions
        ├── ResultView.tsx           # Emergency override, possible output, specialist & PDF
        ├── AIReasoningView.tsx      # DT split path, RF signal reliance & model agreement
        ├── ModelComparisonView.tsx  # Live metrics, confusion matrices & per-class table
        ├── HistoryView.tsx          # Sign-in/register, private history, JSON export & erasure
        ├── LegalPagesView.tsx       # Privacy (DPDP Act), Terms, Cookies, Refund & Business
        ├── AdminOverviewView.tsx    # Protected aggregate admin panel (env or 1-time claim)
        └── SafetyDataView.tsx       # Disclaimers, dataset limitations & privacy overview
```

---

## Setup & Commands

```bash
# 1. Install frontend dependencies
npm install

# 2. Install Python backend dependencies
pip install --target backend/.pydeps -r backend/requirements.txt

# 3. (Optional) Rebuild dataset & retrain models
PYTHONPATH=backend/.pydeps python3 backend/dataset/build_dataset.py
PYTHONPATH=backend/.pydeps python3 backend/train_model.py

# 4. Run automated backend tests (14 checks)
PYTHONPATH=backend/.pydeps python3 -m pytest backend/tests/test_rogniti.py -v

# 5. Start full-stack app (Express + Flask on http://localhost:3000)
npm run dev
```

### Optional Environment Variables (`.env.example`)
| Variable | Purpose |
|---|---|
| `ADMIN_PASSWORD` | Optional password for `admin@rogniti.local`. If unset, the **Admin** page provides a one-time setup form that locks after claiming. |
| `ALLOWED_ORIGINS` | Comma-separated allowlist for extra origins on mutating requests. |
| `FLASK_PORT` | Internal loopback port for Flask (default `5001`). |

---

## Main API Endpoints

| Method | Path | Access | Purpose |
|---|---|---|---|
| `GET` | `/health` | Public | Service readiness & version identifiers |
| `GET` | `/api/symptoms` | Public | Supported bilingual symptom catalogue & follow-ups |
| `POST` | `/api/follow-ups` | Public | Returns relevant follow-up questions for selected symptoms |
| `POST` | `/api/assess` | Public | Runs safety rules first, then dual-model ML & specialist mapping |
| `GET` | `/api/model-info` | Public | Held-out metrics, confusion matrices & data audit summary |
| `POST` | `/api/report` | Public | Generates downloadable English or Hindi PDF report |
| `POST` | `/api/auth/register` / `login` | Public | Account auth with salted `scrypt` & in-memory Bearer token |
| `GET` | `/api/auth/export-my-data` | Signed-in | DPDP Act portable JSON export |
| `DELETE` | `/api/auth/delete-account` | Signed-in | DPDP Act permanent account & history erasure |
| `GET/POST/DELETE` | `/api/history` | Signed-in | Private, user-isolated consent-based assessment history |
| `GET` | `/api/admin/overview` | Admin only | Aggregate non-identifying counts only |

---

## Security & Privacy Highlights

- **No hardcoded secrets** and **no third-party analytics, tracking cookies, or external font CDNs** (no cookie banner required unless optional cookies are added later).
- **Salted `scrypt` password hashing**, SHA-256-hashed Bearer session tokens kept in React memory only (never `localStorage`), and **per-user SQLite ownership checks** (`WHERE user_id = ?`).
- **Rate limiting** (`429`), **same-origin mutation checks** (`403`), **security headers** (CSP, `nosniff`, `Referrer-Policy`, `Permissions-Policy`), **`debug=False`**, and explicit `404` blocking of `/backend/*`, `*.db`, `*.py`, and dotfiles.
- **India DPDP Act, 2023 alignment:** Unchecked opt-in consent, minimal collection, right to export, right to delete, and editable Grievance Officer placeholders under **Business & DPDP**.
