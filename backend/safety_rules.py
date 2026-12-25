"""
RogNiti — Independent Emergency Warning-Sign Screening Rules
Version: safety-1.0.0

Evaluated strictly BEFORE ML model inference.
A triggered rule ALWAYS takes precedence over any reassuring model output.
Never invent clinical thresholds or claim this replaces emergency triage.
"""

from __future__ import annotations

from typing import Any

SAFETY_RULE_VERSION = "safety-1.0.0"

EMERGENCY_RESOURCES = {
    "india_emergency": "112 / 108",
    "ambulance": "108",
    "general_en": "Call your local emergency number (e.g., 112 or 108 in India) or go to the nearest emergency department immediately.",
    "general_hi": "अपने स्थानीय आपातकालीन नंबर (भारत में 112 या 108) पर तुरंत कॉल करें या नजदीकी आपातकालीन अस्पताल जाएं।",
}

SAFETY_RULES: list[dict[str, Any]] = [
    {
        "id": "RED_CARDIAC_CHEST",
        "title_en": "Possible heart-related warning signs",
        "title_hi": "संभावित हृदय संबंधी चेतावनी संकेत",
        "reason_en": "Chest pain or pressure combined with spreading arm/jaw pain, shortness of breath, sweating, or severe severity requires immediate emergency assessment.",
        "reason_hi": "सीने में दर्द या दबाव के साथ हाथ/जबड़े में दर्द, सांस फूलना या पसीना आने पर तुरंत आपातकालीन जांच आवश्यक है।",
        "action_en": "Do not drive yourself. Seek emergency medical care immediately and rest quietly while waiting for help.",
        "action_hi": "स्वयं वाहन न चलाएं। तुरंत आपातकालीन चिकित्सा सहायता लें और मदद आने तक शांत बैठकर आराम करें।",
        "check": lambda syms, ctx, fu: (
            ("chest_pain" in syms and (
                "pain_radiating_arm_jaw" in syms
                or "shortness_of_breath" in syms
                or "sweating" in syms
                or "dizziness" in syms
                or ctx.get("severity") == "severe"
            ))
            or ("pain_radiating_arm_jaw" in syms and "chest_tightness" in syms)
        ),
    },
    {
        "id": "RED_NEURO_STROKE",
        "title_en": "Urgent neurological warning signs",
        "title_hi": "गंभीर तंत्रिका संबंधी चेतावनी संकेत",
        "reason_en": "Confusion, slurred speech, sudden weakness, fainting, or a sudden 'worst ever' headache requires immediate emergency evaluation.",
        "reason_hi": "भ्रम, बोलने में दिक्कत, अचानक कमजोरी, बेहोशी या अचानक असहनीय सिरदर्द के लिए तुरंत आपातकालीन जांच आवश्यक है।",
        "action_en": "Call emergency services immediately. Note the exact time symptoms started if safe to do so.",
        "action_hi": "तुरंत आपातकालीन सेवा को कॉल करें। यदि संभव हो तो लक्षण शुरू होने का समय नोट करें।",
        "check": lambda syms, ctx, fu: (
            "confusion_or_slurred_speech" in syms
            or "fainting" in syms
            or fu.get("headache_onset") == "thunderclap"
        ),
    },
    {
        "id": "RED_BREATHING_DISTRESS",
        "title_en": "Severe breathing difficulty warning",
        "title_hi": "गंभीर सांस संबंधी चेतावनी",
        "reason_en": "Struggling to breathe or finish sentences at rest, or severe shortness of breath with wheezing or face/lip swelling, is a medical emergency.",
        "reason_hi": "आराम के समय सांस लेने या वाक्य पूरा करने में कठिनाई, या होंठ/चेहरे की सूजन के साथ सांस फूलना आपातकालीन स्थिति है।",
        "action_en": "Seek immediate emergency medical care. Sit upright to make breathing easier while getting help.",
        "action_hi": "तुरंत आपातकालीन चिकित्सा सहायता लें। मदद मिलने तक सीधे बैठने से सांस लेने में थोड़ी सुविधा हो सकती है।",
        "check": lambda syms, ctx, fu: (
            fu.get("breathing_at_rest") == "severe_rest"
            or ("shortness_of_breath" in syms and "swelling_face_lips" in syms)
            or ("shortness_of_breath" in syms and "wheezing" in syms and ctx.get("severity") == "severe")
        ),
    },
    {
        "id": "RED_ALLERGY_AIRWAY",
        "title_en": "Possible severe allergic reaction warning",
        "title_hi": "संभावित गंभीर एलर्जी प्रतिक्रिया चेतावनी",
        "reason_en": "Swelling of the face, lips, or tongue alongside rash, dizziness, or breathing discomfort can indicate a severe allergic reaction.",
        "reason_hi": "चेहरे, होंठ या जीभ की सूजन के साथ चकत्ते, चक्कर या सांस में परेशानी गंभीर एलर्जी प्रतिक्रिया का संकेत हो सकती है।",
        "action_en": "Seek emergency medical care immediately. Do not wait for symptoms to subside on their own.",
        "action_hi": "तुरंत आपातकालीन चिकित्सा सहायता लें। लक्षणों के अपने आप ठीक होने की प्रतीक्षा न करें।",
        "check": lambda syms, ctx, fu: (
            "swelling_face_lips" in syms and (
                "skin_rash" in syms or "wheezing" in syms or "dizziness" in syms or "chest_tightness" in syms
            )
        ),
    },
    {
        "id": "RED_BLEEDING",
        "title_en": "Bleeding warning sign reported",
        "title_hi": "खून आने का गंभीर चेतावनी संकेत",
        "reason_en": "Coughing up or vomiting blood requires prompt in-person urgent medical evaluation.",
        "reason_hi": "खांसी या उल्टी में खून आने पर तुरंत चिकित्सकीय आपातकालीन जांच आवश्यक है।",
        "action_en": "Go to an emergency department or contact emergency services right away.",
        "action_hi": "तुरंत नजदीकी आपातकालीन अस्पताल जाएं या आपातकालीन सेवा से संपर्क करें।",
        "check": lambda syms, ctx, fu: "coughing_blood" in syms,
    },
    {
        "id": "RED_MENINGITIS_SEPSIS",
        "title_en": "High fever with neck stiffness warning",
        "title_hi": "तेज बुखार और गर्दन में अकड़न चेतावनी",
        "reason_en": "Fever combined with a stiff neck and headache or light sensitivity requires urgent hospital evaluation.",
        "reason_hi": "बुखार के साथ गर्दन में अकड़न, तेज सिरदर्द या रोशनी से परेशानी होने पर तुरंत अस्पताल में जांच करानी चाहिए।",
        "action_en": "Seek urgent medical evaluation today at a hospital or emergency department.",
        "action_hi": "आज ही तुरंत अस्पताल या आपातकालीन विभाग में जांच कराएं।",
        "check": lambda syms, ctx, fu: (
            "fever" in syms and "stiff_neck" in syms
            and ("headache" in syms or "sensitivity_to_light" in syms or fu.get("fever_grade") == "high")
        ),
    },
    {
        "id": "RED_ACUTE_ABDOMEN_OR_DEHYDRATION",
        "title_en": "Severe abdominal or dehydration warning",
        "title_hi": "गंभीर पेट दर्द या निर्जलीकरण चेतावनी",
        "reason_en": "A hard/rigid abdomen, inability to keep fluids down for 12+ hours, or urinary symptoms with fever and flank pain require prompt urgent care.",
        "reason_hi": "पेट बहुत सख्त होना, 12+ घंटे से तरल न रुकना, या बुखार व पेशाब में जलन के साथ कमर के बगल दर्द के लिए शीघ्र आपातकालीन देखभाल आवश्यक है।",
        "action_en": "Arrange urgent in-person medical care without delay.",
        "action_hi": "बिना देर किए तुरंत चिकित्सक या आपातकालीन केंद्र पर जाएं।",
        "check": lambda syms, ctx, fu: (
            fu.get("recent_meal_trigger") == "severe_rigid"
            or fu.get("hydration_status") == "cannot_keep_fluids"
            or (fu.get("urinary_back_fever") == "yes" and "fever" in syms)
        ),
    },
]

# Caution flags that do not trigger emergency bypass but elevate urgency to "caution"
CAUTION_RULES: list[dict[str, Any]] = [
    {
        "id": "CAUTION_HIGH_FEVER",
        "label_en": "High fever (103°F / 39.5°C or above) or fever lasting more than 4 days",
        "label_hi": "तेज बुखार (103°F या अधिक) या 4 दिनों से अधिक समय से बुखार",
        "check": lambda syms, ctx, fu: (
            "fever" in syms and (
                fu.get("fever_grade") == "high"
                or ctx.get("duration") in ("4_7_days", "1_2_weeks", "more_than_2_weeks")
            )
        ),
    },
    {
        "id": "CAUTION_SEVERE_RATING",
        "label_en": "Symptoms rated as severe by you",
        "label_hi": "आपके द्वारा लक्षणों की गंभीरता 'अधिक/गंभीर' बताई गई है",
        "check": lambda syms, ctx, fu: ctx.get("severity") == "severe",
    },
    {
        "id": "CAUTION_BLISTERING_RASH",
        "label_en": "Rapidly spreading rash or blistering reported",
        "label_hi": "तेजी से फैलते चकत्ते या छाले बताए गए हैं",
        "check": lambda syms, ctx, fu: fu.get("rash_spread") == "rapid_blistering",
    },
    {
        "id": "CAUTION_LIMITED_FLUIDS",
        "label_en": "Difficulty keeping fluids down",
        "label_hi": "तरल पदार्थ रोकने में कठिनाई",
        "check": lambda syms, ctx, fu: fu.get("hydration_status") == "limited_fluids",
    },
    {
        "id": "CAUTION_OLDER_OR_YOUNG",
        "label_en": "Age group (under 18 or 60+) benefits from earlier clinician review",
        "label_hi": "आयु वर्ग (18 से कम या 60+) में शीघ्र चिकित्सकीय परामर्श बेहतर होता है",
        "check": lambda syms, ctx, fu: ctx.get("age_band") in ("under_18", "60_plus") and ctx.get("severity") in ("moderate", "severe"),
    },
    {
        "id": "CAUTION_PROLONGED",
        "label_en": "Symptoms have lasted longer than 1 week",
        "label_hi": "लक्षण 1 सप्ताह से अधिक समय से बने हुए हैं",
        "check": lambda syms, ctx, fu: ctx.get("duration") in ("1_2_weeks", "more_than_2_weeks"),
    },
]


def evaluate_safety_rules(
    symptom_ids: list[str],
    context: dict[str, Any],
    follow_ups: dict[str, str],
) -> dict[str, Any]:
    """Screen inputs against independent warning-sign rules prior to ML inference."""
    sym_set = set(symptom_ids)
    triggered_emergencies: list[dict[str, str]] = []
    for rule in SAFETY_RULES:
        if rule["check"](sym_set, context, follow_ups):
            triggered_emergencies.append(
                {
                    "id": rule["id"],
                    "title_en": rule["title_en"],
                    "title_hi": rule["title_hi"],
                    "reason_en": rule["reason_en"],
                    "reason_hi": rule["reason_hi"],
                    "action_en": rule["action_en"],
                    "action_hi": rule["action_hi"],
                }
            )

    if triggered_emergencies:
        return {
            "rule_version": SAFETY_RULE_VERSION,
            "urgency_level": "emergency",
            "emergency_triggered": True,
            "triggered_rules": triggered_emergencies,
            "caution_notes": [],
            "emergency_guidance": EMERGENCY_RESOURCES,
        }

    cautions: list[dict[str, str]] = []
    for rule in CAUTION_RULES:
        if rule["check"](sym_set, context, follow_ups):
            cautions.append(
                {
                    "id": rule["id"],
                    "label_en": rule["label_en"],
                    "label_hi": rule["label_hi"],
                }
            )

    return {
        "rule_version": SAFETY_RULE_VERSION,
        "urgency_level": "caution" if cautions else "standard",
        "emergency_triggered": False,
        "triggered_rules": [],
        "caution_notes": cautions,
        "emergency_guidance": EMERGENCY_RESOURCES,
    }
