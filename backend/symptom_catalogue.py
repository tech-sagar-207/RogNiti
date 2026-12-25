"""
RogNiti — Controlled Symptom Catalogue & Dynamic Follow-Up Questions
Version: catalogue-1.0.0

Internal symptom identifiers are stable English snake_case keys used directly
as the ML feature vector column order. Translations (English / Hindi) never
alter internal model feature identifiers.
"""

from __future__ import annotations

from typing import Any

CATALOGUE_VERSION = "catalogue-1.0.0"

# Fixed, canonical ordering of all 48 ML symptom features.
# Must match training and inference feature vectors identically.
SYMPTOMS: list[dict[str, Any]] = [
    # General / Constitutional
    {
        "id": "fever",
        "label_en": "Fever / high temperature",
        "label_hi": "बुखार / शरीर का तापमान बढ़ना",
        "group": "general",
        "synonyms": ["temperature", "pyrexia", "bukhar", "taap", "hot body", "feverish"],
    },
    {
        "id": "chills",
        "label_en": "Chills or shivering",
        "label_hi": "ठंड लगना या कंपकंपी",
        "group": "general",
        "synonyms": ["shivering", "rigors", "thand", "kampkampi", "cold sweats"],
    },
    {
        "id": "fatigue",
        "label_en": "Unusual tiredness or fatigue",
        "label_hi": "थकान या कमजोरी",
        "group": "general",
        "synonyms": ["weakness", "tiredness", "exhaustion", "thakan", "kamjori", "low energy"],
    },
    {
        "id": "body_ache",
        "label_en": "Body aches or muscle soreness",
        "label_hi": "बदन दर्द या मांसपेशियों में दर्द",
        "group": "general",
        "synonyms": ["myalgia", "muscle pain", "badan dard", "sore muscles", "aches"],
    },
    {
        "id": "sweating",
        "label_en": "Excessive sweating",
        "label_hi": "अधिक पसीना आना",
        "group": "general",
        "synonyms": ["diaphoresis", "night sweats", "pasina", "cold sweat"],
    },
    {
        "id": "loss_of_appetite",
        "label_en": "Loss of appetite",
        "label_hi": "भूख न लगना",
        "group": "general",
        "synonyms": ["no appetite", "anorexia", "bhookh na lagna", "not hungry"],
    },
    # Respiratory
    {
        "id": "cough",
        "label_en": "Cough (dry or wet)",
        "label_hi": "खांसी (सूखी या बलगम वाली)",
        "group": "respiratory",
        "synonyms": ["khansi", "dry cough", "wet cough", "productive cough", "coughing"],
    },
    {
        "id": "sore_throat",
        "label_en": "Sore or scratchy throat",
        "label_hi": "गले में खराश या दर्द",
        "group": "respiratory",
        "synonyms": ["throat pain", "gala dard", "gale me kharash", "scratchy throat"],
    },
    {
        "id": "runny_nose",
        "label_en": "Runny nose",
        "label_hi": "नाक बहना",
        "group": "respiratory",
        "synonyms": ["rhinorrhea", "naak bahna", "watery nose", "dripping nose"],
    },
    {
        "id": "nasal_congestion",
        "label_en": "Blocked or stuffy nose",
        "label_hi": "नाक बंद होना",
        "group": "respiratory",
        "synonyms": ["stuffy nose", "blocked nose", "naak band", "sinus blockage"],
    },
    {
        "id": "sneezing",
        "label_en": "Frequent sneezing",
        "label_hi": "बार-बार छींक आना",
        "group": "respiratory",
        "synonyms": ["chheenk", "sneeze", "sneezing fits"],
    },
    {
        "id": "shortness_of_breath",
        "label_en": "Shortness of breath",
        "label_hi": "सांस लेने में तकलीफ या फूलना",
        "group": "respiratory",
        "synonyms": ["breathlessness", "dyspnea", "saans foolna", "hard to breathe"],
    },
    {
        "id": "wheezing",
        "label_en": "Wheezing (whistling sound when breathing)",
        "label_hi": "सांस में सीटी जैसी आवाज (घरघराहट)",
        "group": "respiratory",
        "synonyms": ["whistling breath", "ghargharahat", "tight chest sound"],
    },
    {
        "id": "chest_tightness",
        "label_en": "Chest tightness or heaviness",
        "label_hi": "सीने में जकड़न या भारीपन",
        "group": "cardiac_resp",
        "synonyms": ["heavy chest", "pressure in chest", "seene me jakdan"],
    },
    # Cardiac & Urgent red-flag features
    {
        "id": "chest_pain",
        "label_en": "Chest pain or pressure",
        "label_hi": "सीने में दर्द या दबाव",
        "group": "cardiac_resp",
        "synonyms": ["seene me dard", "heart pain", "chest discomfort", "angina"],
    },
    {
        "id": "palpitations",
        "label_en": "Fast or irregular heartbeat",
        "label_hi": "दिल की धड़कन तेज या अनियमित होना",
        "group": "cardiac_resp",
        "synonyms": ["racing heart", "dhadkan tez", "heart fluttering", "pounding heart"],
    },
    # Neurological / Head
    {
        "id": "headache",
        "label_en": "Headache",
        "label_hi": "सिरदर्द",
        "group": "neuro",
        "synonyms": ["sar dard", "head pain", "throbbing head", "migraine pain"],
    },
    {
        "id": "dizziness",
        "label_en": "Dizziness or lightheadedness",
        "label_hi": "चक्कर आना या सिर हल्का लगना",
        "group": "neuro",
        "synonyms": ["vertigo", "chakkar", "spinning head", "faint feeling"],
    },
    {
        "id": "sensitivity_to_light",
        "label_en": "Sensitivity to bright light",
        "label_hi": "तेज रोशनी से परेशानी",
        "group": "neuro",
        "synonyms": ["photophobia", "roshni se chubhan", "light hurts eyes"],
    },
    {
        "id": "blurred_vision",
        "label_en": "Blurred vision",
        "label_hi": "धुंधला दिखाई देना",
        "group": "neuro",
        "synonyms": ["dhundhla dikhna", "fuzzy vision", "eye blur"],
    },
    {
        "id": "stiff_neck",
        "label_en": "Stiff neck",
        "label_hi": "गर्दन में अकड़न",
        "group": "neuro",
        "synonyms": ["gardan me akdan", "neck stiffness", "cannot bend neck"],
    },
    {
        "id": "facial_pressure",
        "label_en": "Pain or pressure around forehead/cheeks",
        "label_hi": "माथे या गालों के आसपास दबाव/दर्द",
        "group": "ent",
        "synonyms": ["sinus pressure", "forehead pressure", "cheek pain"],
    },
    {
        "id": "ear_pain",
        "label_en": "Ear pain or fullness",
        "label_hi": "कान में दर्द या भारीपन",
        "group": "ent",
        "synonyms": ["kaan dard", "earache", "blocked ear"],
    },
    {
        "id": "itchy_eyes",
        "label_en": "Itchy or watery eyes",
        "label_hi": "आंखों में खुजली या पानी आना",
        "group": "ent",
        "synonyms": ["watery eyes", "red itchy eyes", "aankh me khujli"],
    },
    # Digestive / Gastrointestinal
    {
        "id": "nausea",
        "label_en": "Nausea (feeling like vomiting)",
        "label_hi": "जी मिचलाना / मतली",
        "group": "gi",
        "synonyms": ["ji michlana", "matli", "queasy", "sick to stomach"],
    },
    {
        "id": "vomiting",
        "label_en": "Vomiting",
        "label_hi": "उल्टी आना",
        "group": "gi",
        "synonyms": ["ulti", "throwing up", "emesis"],
    },
    {
        "id": "diarrhea",
        "label_en": "Loose or watery stools (diarrhea)",
        "label_hi": "दस्त / पतले मल",
        "group": "gi",
        "synonyms": ["loose motion", "dast", "watery stool"],
    },
    {
        "id": "abdominal_pain",
        "label_en": "Abdominal or stomach pain",
        "label_hi": "पेट में दर्द या मरोड़",
        "group": "gi",
        "synonyms": ["stomach ache", "pet dard", "belly pain", "cramps"],
    },
    {
        "id": "heartburn",
        "label_en": "Heartburn or acid reflux sensation",
        "label_hi": "सीने/पेट में जलन या खट्टी डकार",
        "group": "gi",
        "synonyms": ["acidity", "acid reflux", "jalan", "sour burps", "gerd"],
    },
    {
        "id": "bloating",
        "label_en": "Bloating or excess gas",
        "label_hi": "पेट फूलना या गैस बनना",
        "group": "gi",
        "synonyms": ["gas", "pet phoolna", "fullness", "belching"],
    },
    # Skin / Dermatology
    {
        "id": "skin_rash",
        "label_en": "Skin rash or redness",
        "label_hi": "त्वचा पर चकत्ते या लालिमा",
        "group": "skin",
        "synonyms": ["rash", "chakatte", "red skin", "eruption", "hives"],
    },
    {
        "id": "itching",
        "label_en": "Skin itching",
        "label_hi": "त्वचा में खुजली",
        "group": "skin",
        "synonyms": ["khujli", "itchy skin", "pruritus"],
    },
    {
        "id": "dry_flaky_skin",
        "label_en": "Dry, scaly, or flaky skin patches",
        "label_hi": "सूखी, पपड़ीदार या फटी त्वचा",
        "group": "skin",
        "synonyms": ["flaky patches", "eczema", "dry patches", "papdi"],
    },
    {
        "id": "ring_shaped_rash",
        "label_en": "Circular or ring-shaped scaly rash",
        "label_hi": "गोल या छल्ले जैसे खुजलीदार चकत्ते",
        "group": "skin",
        "synonyms": ["ringworm", "daad", "round rash", "fungal patch"],
    },
    {
        "id": "swelling_face_lips",
        "label_en": "Swelling of face, lips, or tongue",
        "label_hi": "चेहरे, होंठ या जीभ में सूजन",
        "group": "skin",
        "synonyms": ["lip swelling", "angioedema", "sujan", "swollen face"],
    },
    # Urinary / Metabolic
    {
        "id": "burning_urination",
        "label_en": "Burning sensation while urinating",
        "label_hi": "पेशाब करते समय जलन",
        "group": "urinary",
        "synonyms": ["peshab me jalan", "painful urination", "dysuria"],
    },
    {
        "id": "frequent_urination",
        "label_en": "Frequent urge to urinate",
        "label_hi": "बार-बार पेशाब आना",
        "group": "urinary",
        "synonyms": ["bar bar peshab", "urgency", "polyuria", "peeing often"],
    },
    {
        "id": "dark_cloudy_urine",
        "label_en": "Dark, cloudy, or foul-smelling urine",
        "label_hi": "गहरा, धुंधला या तेज गंध वाला पेशाब",
        "group": "urinary",
        "synonyms": ["cloudy urine", "smelly urine", "dark urine"],
    },
    {
        "id": "excessive_thirst",
        "label_en": "Excessive thirst",
        "label_hi": "अत्यधिक प्यास लगना",
        "group": "metabolic",
        "synonyms": ["polydipsia", "bahut pyaas", "dry mouth thirst"],
    },
    {
        "id": "unexplained_weight_loss",
        "label_en": "Unexplained weight loss",
        "label_hi": "बिना कारण वजन कम होना",
        "group": "metabolic",
        "synonyms": ["weight drop", "vajan kam hona", "losing weight"],
    },
    # Musculoskeletal / Joints
    {
        "id": "joint_pain",
        "label_en": "Joint pain or aching",
        "label_hi": "जोड़ों में दर्द",
        "group": "msk",
        "synonyms": ["jodon me dard", "knee pain", "arthralgia", "stiff joints"],
    },
    {
        "id": "joint_swelling",
        "label_en": "Joint swelling or warmth",
        "label_hi": "जोड़ों में सूजन या गर्माहट",
        "group": "msk",
        "synonyms": ["swollen knee", "jodon me sujan", "puffy joint"],
    },
    {
        "id": "lower_back_pain",
        "label_en": "Lower back pain or stiffness",
        "label_hi": "कमर के निचले हिस्से में दर्द",
        "group": "msk",
        "synonyms": ["kamar dard", "backache", "lumbar pain"],
    },
    {
        "id": "pain_behind_eyes",
        "label_en": "Pain behind the eyes",
        "label_hi": "आंखों के पीछे दर्द",
        "group": "general",
        "synonyms": ["retro-orbital pain", "aankhon ke peeche dard", "eye socket ache"],
    },
    # Critical red-flag symptoms screened prior to ML inference
    {
        "id": "coughing_blood",
        "label_en": "Coughing or vomiting blood",
        "label_hi": "खांसी या उल्टी में खून आना",
        "group": "urgent_flag",
        "synonyms": ["hemoptysis", "hematemesis", "khoon ki ulti", "blood in sputum"],
    },
    {
        "id": "confusion_or_slurred_speech",
        "label_en": "Confusion, slurred speech, or sudden weakness",
        "label_hi": "भ्रम, बोलने में दिक्कत या अचानक कमजोरी",
        "group": "urgent_flag",
        "synonyms": ["slurred speech", "stroke signs", "one-sided weakness", "behoshi"],
    },
    {
        "id": "fainting",
        "label_en": "Fainting or loss of consciousness",
        "label_hi": "बेहोश होना या चेतना खोना",
        "group": "urgent_flag",
        "synonyms": ["passed out", "syncope", "behosh", "blackout"],
    },
    {
        "id": "pain_radiating_arm_jaw",
        "label_en": "Pain spreading to left arm, back, or jaw",
        "label_hi": "दर्द का हाथ, पीठ या जबड़े में फैलना",
        "group": "urgent_flag",
        "synonyms": ["arm pain", "jaw pain", "radiating chest pain"],
    },
]

# Stable ordered feature list for the ML pipeline (excludes urgent-only flag IDs
# only if desired — here we keep all 44 non-urgent clinical features in ML and
# evaluate the 4 urgent-only flags + combinations in safety_rules.py prior to ML).
URGENT_ONLY_IDS = {
    "coughing_blood",
    "confusion_or_slurred_speech",
    "fainting",
    "pain_radiating_arm_jaw",
}

ML_FEATURE_IDS: list[str] = [s["id"] for s in SYMPTOMS if s["id"] not in URGENT_ONLY_IDS]

SYMPTOM_BY_ID: dict[str, dict[str, Any]] = {s["id"]: s for s in SYMPTOMS}

BODY_GROUPS: list[dict[str, str]] = [
    {"id": "all", "label_en": "All symptoms", "label_hi": "सभी लक्षण"},
    {"id": "general", "label_en": "General & fever", "label_hi": "सामान्य व बुखार"},
    {"id": "respiratory", "label_en": "Breathing & throat", "label_hi": "सांस व गला"},
    {"id": "cardiac_resp", "label_en": "Chest & heart", "label_hi": "सीना व हृदय"},
    {"id": "neuro", "label_en": "Head & nerves", "label_hi": "सिर व तंत्रिका"},
    {"id": "ent", "label_en": "Sinus, ear & eyes", "label_hi": "साइनस, कान व आंख"},
    {"id": "gi", "label_en": "Stomach & digestion", "label_hi": "पेट व पाचन"},
    {"id": "skin", "label_en": "Skin & allergy", "label_hi": "त्वचा व एलर्जी"},
    {"id": "urinary", "label_en": "Urinary", "label_hi": "मूत्र संबंधी"},
    {"id": "metabolic", "label_en": "Thirst & weight", "label_hi": "प्यास व वजन"},
    {"id": "msk", "label_en": "Joints & back", "label_hi": "जोड़ व कमर"},
]

# Dynamic follow-up questions triggered by selected symptom combinations.
# Each question is reviewed-format, plain-language, and has validated options.
FOLLOW_UP_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": "fever_grade",
        "trigger_any": ["fever", "chills"],
        "question_en": "How high does the fever feel or measure?",
        "question_hi": "बुखार कितना तेज महसूस हो रहा है या मापा गया है?",
        "helper_en": "Helps flag persistent high fever for safety screening.",
        "helper_hi": "सुरक्षा जांच के लिए तेज बुखार की पहचान करने में मदद करता है।",
        "options": [
            {"value": "mild", "label_en": "Mild (under 100.4°F / 38°C)", "label_hi": "हल्का (100.4°F / 38°C से कम)"},
            {"value": "moderate", "label_en": "Moderate (100.4–102.9°F / 38–39.4°C)", "label_hi": "मध्यम (100.4–102.9°F)"},
            {"value": "high", "label_en": "High (103°F / 39.5°C or higher)", "label_hi": "तेज (103°F / 39.5°C या अधिक)"},
            {"value": "unsure", "label_en": "Not measured", "label_hi": "मापा नहीं है"},
        ],
    },
    {
        "id": "breathing_at_rest",
        "trigger_any": ["shortness_of_breath", "wheezing", "chest_tightness", "chest_pain"],
        "question_en": "Is breathing difficult even while sitting quietly at rest?",
        "question_hi": "क्या शांत बैठे रहने पर भी सांस लेने में कठिनाई हो रही है?",
        "helper_en": "Breathing trouble at rest is checked under emergency safety rules.",
        "helper_hi": "आराम के समय सांस फूलने की जांच आपातकालीन सुरक्षा नियमों में होती है।",
        "options": [
            {"value": "no_rest_difficulty", "label_en": "No, only on exertion", "label_hi": "नहीं, केवल चलने या काम करने पर"},
            {"value": "mild_rest", "label_en": "Slightly uncomfortable at rest", "label_hi": "आराम पर हल्की असुविधा"},
            {"value": "severe_rest", "label_en": "Yes, struggling to finish sentences", "label_hi": "हाँ, पूरा वाक्य बोलने में दिक्कत"},
        ],
    },
    {
        "id": "headache_onset",
        "trigger_any": ["headache"],
        "question_en": "How did the headache begin?",
        "question_hi": "सिरदर्द की शुरुआत कैसे हुई?",
        "helper_en": "Sudden, severe headaches need prompt medical evaluation.",
        "helper_hi": "अचानक और बहुत तेज सिरदर्द के लिए तुरंत चिकित्सकीय जांच आवश्यक होती है।",
        "options": [
            {"value": "gradual", "label_en": "Built up gradually", "label_hi": "धीरे-धीरे बढ़ा"},
            {"value": "episodic", "label_en": "Comes and goes (similar to past episodes)", "label_hi": "पहले की तरह आता-जाता है"},
            {"value": "thunderclap", "label_en": "Sudden, worst headache ever within seconds", "label_hi": "अचानक, कुछ सेकंड में असहनीय दर्द"},
        ],
    },
    {
        "id": "hydration_status",
        "trigger_any": ["vomiting", "diarrhea"],
        "question_en": "Are you able to keep fluids down?",
        "question_hi": "क्या आप पानी या तरल पदार्थ पी पा रहे हैं?",
        "helper_en": "Inability to keep fluids down can lead to dehydration.",
        "helper_hi": "तरल पदार्थ न रुक पाने से शरीर में पानी की कमी हो सकती है।",
        "options": [
            {"value": "yes_fluids", "label_en": "Yes, keeping sips down", "label_hi": "हाँ, थोड़ा-थोड़ा पानी रुक रहा है"},
            {"value": "limited_fluids", "label_en": "Difficulty keeping fluids down", "label_hi": "तरल पदार्थ रुकने में परेशानी"},
            {"value": "cannot_keep_fluids", "label_en": "Cannot keep any fluids down for 12+ hours", "label_hi": "12+ घंटे से कुछ भी नहीं रुक रहा"},
        ],
    },
    {
        "id": "mosquito_or_exposure",
        "trigger_any": ["pain_behind_eyes", "joint_pain", "body_ache", "fever"],
        "question_en": "Have there been recent mosquito bites, travel, or similar illness nearby?",
        "question_hi": "क्या हाल में मच्छर काटने, यात्रा या आसपास ऐसे ही लक्षणों वाले लोग रहे हैं?",
        "helper_en": "Shared as helpful context in your summary; not used to confirm a diagnosis.",
        "helper_hi": "यह जानकारी आपके सारांश में उपयोगी संदर्भ के रूप में शामिल होती है।",
        "options": [
            {"value": "mosquito_exposure", "label_en": "Recent mosquito exposure / rainy season area", "label_hi": "मच्छरों का संपर्क / बरसाती क्षेत्र"},
            {"value": "sick_contact", "label_en": "Close contact with someone unwell", "label_hi": "बीमार व्यक्ति के संपर्क में रहे"},
            {"value": "none", "label_en": "No known exposure", "label_hi": "कोई ज्ञात संपर्क नहीं"},
            {"value": "unsure", "label_en": "Not sure", "label_hi": "निश्चित नहीं"},
        ],
    },
    {
        "id": "rash_spread",
        "trigger_any": ["skin_rash", "itching", "dry_flaky_skin", "ring_shaped_rash"],
        "question_en": "Is the rash spreading rapidly or accompanied by blistering/peeling?",
        "question_hi": "क्या चकत्ते तेजी से फैल रहे हैं या छाले/पपड़ी निकल रही है?",
        "helper_en": "Helps identify whether urgent skin evaluation may be needed.",
        "helper_hi": "यह तय करने में मदद करता है कि तुरंत त्वचा विशेषज्ञ की जरूरत है या नहीं।",
        "options": [
            {"value": "stable", "label_en": "Localized and stable", "label_hi": "एक जगह सीमित और स्थिर"},
            {"value": "slow_spread", "label_en": "Spreading slowly over days", "label_hi": "कुछ दिनों में धीरे-धीरे फैल रहा है"},
            {"value": "rapid_blistering", "label_en": "Spreading quickly with blisters or swelling", "label_hi": "तेजी से फैल रहा है और छाले या सूजन है"},
        ],
    },
    {
        "id": "urinary_back_fever",
        "trigger_any": ["burning_urination", "frequent_urination", "dark_cloudy_urine"],
        "question_en": "Do you also feel pain on one side of your lower back or flank with fever?",
        "question_hi": "क्या बुखार के साथ कमर के एक हिस्से (बगल) में भी दर्द है?",
        "helper_en": "Flank pain with fever warrants prompt clinician assessment.",
        "helper_hi": "बुखार के साथ कमर के किनारे दर्द होने पर शीघ्र डॉक्टर से मिलना चाहिए।",
        "options": [
            {"value": "no", "label_en": "No flank pain with fever", "label_hi": "नहीं"},
            {"value": "yes", "label_en": "Yes, flank pain with fever", "label_hi": "हाँ, दर्द और बुखार दोनों हैं"},
        ],
    },
    {
        "id": "recent_meal_trigger",
        "trigger_any": ["heartburn", "bloating", "abdominal_pain"],
        "question_en": "Does discomfort worsen after meals or when lying flat?",
        "question_hi": "क्या खाना खाने के बाद या लेटने पर तकलीफ बढ़ती है?",
        "helper_en": "Helpful context to share with a physician.",
        "helper_hi": "डॉक्टर को बताने के लिए उपयोगी संदर्भ।",
        "options": [
            {"value": "after_meals", "label_en": "Yes, worse after meals or lying down", "label_hi": "हाँ, खाने या लेटने के बाद बढ़ती है"},
            {"value": "unrelated", "label_en": "Not clearly linked to meals", "label_hi": "खाने से सीधा संबंध नहीं"},
            {"value": "severe_rigid", "label_en": "Abdomen feels hard, rigid, or severely tender", "label_hi": "पेट बहुत सख्त या असहनीय रूप से दर्दनाक है"},
        ],
    },
]

ALLOWED_AGE_BANDS = ["under_18", "18_39", "40_59", "60_plus"]
ALLOWED_DURATIONS = ["today", "1_3_days", "4_7_days", "1_2_weeks", "more_than_2_weeks"]
ALLOWED_SEVERITIES = ["mild", "moderate", "severe"]


def normalize_symptom_input(raw_item: str) -> tuple[str | None, str]:
    """Resolve an input identifier or synonym to a canonical ID without guessing."""
    cleaned = raw_item.strip().lower().replace("-", "_").replace("  ", " ")
    if not cleaned:
        return None, ""
    if cleaned in SYMPTOM_BY_ID:
        return cleaned, cleaned
    underscored = cleaned.replace(" ", "_")
    if underscored in SYMPTOM_BY_ID:
        return underscored, cleaned
    for s in SYMPTOMS:
        if cleaned == s["label_en"].lower() or cleaned == s["label_hi"].lower():
            return s["id"], cleaned
        for syn in s["synonyms"]:
            if cleaned == syn.lower():
                return s["id"], cleaned
    return None, raw_item.strip()


def get_applicable_follow_ups(selected_ids: list[str]) -> list[dict[str, Any]]:
    """Return up to 4 most relevant dynamic follow-up questions for selected symptoms."""
    id_set = set(selected_ids)
    matched = []
    for q in FOLLOW_UP_QUESTIONS:
        overlap = id_set.intersection(q["trigger_any"])
        if overlap:
            matched.append((len(overlap), q))
    matched.sort(key=lambda item: item[0], reverse=True)
    return [q for _, q in matched[:4]]


def export_catalogue_payload() -> dict[str, Any]:
    return {
        "version": CATALOGUE_VERSION,
        "symptoms": SYMPTOMS,
        "groups": BODY_GROUPS,
        "follow_up_questions": FOLLOW_UP_QUESTIONS,
        "age_bands": ALLOWED_AGE_BANDS,
        "durations": ALLOWED_DURATIONS,
        "severities": ALLOWED_SEVERITIES,
    }
