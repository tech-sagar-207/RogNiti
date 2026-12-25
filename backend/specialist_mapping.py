"""
RogNiti — Separate Specialist Recommendation Mapping Layer
Version: mapping-1.0.0

Decoupled from ML classification code. Provides transparent rationale,
primary-care-first guidance, and general low-risk educational home-care info
with NO medication recommendations or dosage instructions.
"""

from __future__ import annotations

from typing import Any

MAPPING_VERSION = "mapping-1.0.0"

CONDITION_METADATA: dict[str, dict[str, Any]] = {
    "Common Cold": {
        "label_hi": "सामान्य जुकाम",
        "specialist_en": "General Physician",
        "specialist_hi": "सामान्य चिकित्सक (General Physician)",
        "rationale_en": "Upper-respiratory viral symptoms are commonly assessed first by a general physician or primary-care clinician.",
        "rationale_hi": "ऊपरी श्वसन तंत्र के सामान्य लक्षणों का प्राथमिक मूल्यांकन सामान्य चिकित्सक द्वारा किया जाता है।",
        "summary_en": "These inputs share patterns commonly seen with mild upper-respiratory irritation, though only a clinician can confirm the cause.",
        "summary_hi": "ये लक्षण सामान्य ऊपरी श्वसन संक्रमण से मिलते-जुलते हो सकते हैं, परंतु सटीक कारण की पुष्टि केवल डॉक्टर ही कर सकते हैं।",
        "home_care_en": [
            "Rest and avoid strenuous activity while unwell.",
            "Drink warm water or clear fluids to stay hydrated.",
            "Use steam inhalation or warm saline gargles if soothing for throat discomfort.",
        ],
        "home_care_hi": [
            "आराम करें और अधिक थकावट वाले काम से बचें।",
            "शरीर में पानी की कमी न होने देने के लिए गुनगुना पानी व तरल पदार्थ लें।",
            "गले की खराश में भाप लेना या हल्के गुनगुने पानी से गरारे करना आरामदायक हो सकता है।",
        ],
    },
    "Seasonal Flu (Influenza)": {
        "label_hi": "मौसमी फ्लू (इन्फ्लूएंजा)",
        "specialist_en": "General Physician",
        "specialist_hi": "सामान्य चिकित्सक (General Physician)",
        "rationale_en": "Fever, fatigue, and body aches are typically evaluated by a general physician to guide appropriate follow-up.",
        "rationale_hi": "बुखार, थकान और बदन दर्द के लिए सामान्य चिकित्सक से परामर्श सबसे उपयुक्त प्राथमिक कदम है।",
        "summary_en": "The combination of fever, aches, and respiratory symptoms overlaps with seasonal viral illnesses such as influenza.",
        "summary_hi": "बुखार, बदन दर्द और खांसी-जुकाम का यह पैटर्न मौसमी वायरल फ्लू से मिलता-जुलता हो सकता है।",
        "home_care_en": [
            "Prioritize rest in a well-ventilated room.",
            "Maintain frequent fluid intake such as water or oral hydration fluids.",
            "Monitor temperature and seek review if symptoms worsen or persist.",
        ],
        "home_care_hi": [
            "हवादार कमरे में पर्याप्त आराम करें।",
            "पानी और हल्के तरल पदार्थ नियमित अंतराल पर लेते रहें।",
            "तापमान पर नजर रखें और लक्षण बढ़ने या बने रहने पर डॉक्टर को दिखाएं।",
        ],
    },
    "Allergic Rhinitis": {
        "label_hi": "एलर्जिक राइनाइटिस (नाक की एलर्जी)",
        "specialist_en": "Allergist or ENT Specialist",
        "specialist_hi": "एलर्जी विशेषज्ञ या ईएनटी (ENT) विशेषज्ञ",
        "rationale_en": "Recurring sneezing, itchy eyes, and nasal symptoms are commonly assessed by a primary-care doctor, allergist, or ENT specialist.",
        "rationale_hi": "बार-बार छींक आना, आंखों में खुजली और नाक बहने के लिए ईएनटी या एलर्जी विशेषज्ञ उपयोगी मार्गदर्शन दे सकते हैं।",
        "summary_en": "Your reported symptoms show features associated with nasal or environmental allergy patterns.",
        "summary_hi": "आपके बताए गए लक्षण नाक या पर्यावरणीय एलर्जी के पैटर्न से मिलते-जुलते हो सकते हैं।",
        "home_care_en": [
            "Track possible triggers such as dust, pollen, or smoke exposure.",
            "Keep windows closed during high-dust periods and rinse face/eyes with clean water.",
            "Change clothes after returning from dusty outdoor environments.",
        ],
        "home_care_hi": [
            "धूल, परागकण या धुएं जैसे संभावित कारणों पर ध्यान दें।",
            "धूल भरे समय में खिड़कियां बंद रखें और चेहरा व आंखें साफ पानी से धोएं।",
            "बाहर धूल से आने के बाद कपड़े बदलें।",
        ],
    },
    "Acute Sinusitis": {
        "label_hi": "साइनसाइटिस (साइनस सूजन)",
        "specialist_en": "ENT Specialist",
        "specialist_hi": "ईएनटी (नाक, कान, गला) विशेषज्ञ",
        "rationale_en": "Facial pressure, nasal congestion, and headache are commonly evaluated by an ENT specialist or general physician.",
        "rationale_hi": "माथे या गालों में दबाव, नाक बंद होना और सिरदर्द के लिए ईएनटी विशेषज्ञ से जांच कराई जाती है।",
        "summary_en": "Facial pressure combined with nasal blockage and headache often overlaps with sinus irritation patterns.",
        "summary_hi": "चेहरे पर दबाव, नाक बंद होना और सिरदर्द का संयोजन साइनस की परेशानी से मेल खा सकता है।",
        "home_care_en": [
            "Stay well hydrated to help thin nasal secretions.",
            "Apply a warm damp cloth over the forehead or cheeks for gentle comfort.",
            "Avoid dry air and cigarette smoke.",
        ],
        "home_care_hi": [
            "पर्याप्त मात्रा में पानी और तरल पदार्थ पीएं।",
            "राहत के लिए माथे या गालों पर हल्का गुनगुना नम कपड़ा रख सकते हैं।",
            "सूखी हवा और धुएं के संपर्क से बचें।",
        ],
    },
    "Asthma / Bronchial Flare": {
        "label_hi": "अस्थमा / श्वासनली संकुचन",
        "specialist_en": "Pulmonologist",
        "specialist_hi": "पल्मोनोलॉजिस्ट (फेफड़े व श्वसन रोग विशेषज्ञ)",
        "rationale_en": "Wheezing, chest tightness, and shortness of breath are best evaluated by a pulmonologist or physician.",
        "rationale_hi": "सांस में घरघराहट, सीने में जकड़न और सांस फूलने के लिए श्वसन रोग विशेषज्ञ (पल्मोनोलॉजिस्ट) से परामर्श उचित रहता है।",
        "summary_en": "These respiratory patterns share features with bronchial airway irritation or asthma flare patterns.",
        "summary_hi": "ये श्वसन संबंधी लक्षण श्वासनली में सूजन या अस्थमा के पैटर्न से मिलते-जुलते हो सकते हैं।",
        "home_care_en": [
            "Move away from smoke, strong fumes, dust, or cold dry air.",
            "Sit upright in a calm position to make breathing easier.",
            "Arrange a prompt clinician review; seek emergency help if breathing worsens.",
        ],
        "home_care_hi": [
            "धुएं, तेज गंध, धूल या बहुत ठंडी हवा से दूर रहें।",
            "सीधे शांत बैठने से सांस लेने में सुविधा हो सकती है।",
            "शीघ्र डॉक्टर से जांच कराएं और सांस बढ़ने पर आपातकालीन मदद लें।",
        ],
    },
    "Viral Gastroenteritis": {
        "label_hi": "वायरल गैस्ट्रोएंटराइटिस (पेट का संक्रमण)",
        "specialist_en": "Gastroenterologist or General Physician",
        "specialist_hi": "गैस्ट्रोएंटेरोलॉजिस्ट या सामान्य चिकित्सक",
        "rationale_en": "Sudden nausea, vomiting, and loose stools are typically assessed by a general physician or gastroenterologist.",
        "rationale_hi": "अचानक उल्टी, दस्त और मतली के लिए सामान्य चिकित्सक या पेट रोग विशेषज्ञ से परामर्श लिया जाता है।",
        "summary_en": "Your symptom pattern overlaps with common digestive tract irritation such as stomach viral illness.",
        "summary_hi": "ये लक्षण पाचन तंत्र के सामान्य संक्रमण या पेट के फ्लू जैसे पैटर्न से मेल खा सकते हैं।",
        "home_care_en": [
            "Take small, frequent sips of clean water or oral rehydration fluids.",
            "Rest and temporarily choose light, bland foods once appetite returns.",
            "Practice thorough handwashing to avoid spreading infection.",
        ],
        "home_care_hi": [
            "साफ पानी या ओआरएस (ORS) की थोड़ी-थोड़ी मात्रा बार-बार लें।",
            "आराम करें और भूख लगने पर हल्का व सादा भोजन ही लें।",
            "संक्रमण फैलने से रोकने के लिए हाथ अच्छे से धोएं।",
        ],
    },
    "Acid Reflux / Gastritis": {
        "label_hi": "एसिडिटी / गैस्ट्राइटिस",
        "specialist_en": "Gastroenterologist",
        "specialist_hi": "गैस्ट्रोएंटेरोलॉजिस्ट (पेट एवं पाचन रोग विशेषज्ञ)",
        "rationale_en": "Persistent heartburn, bloating, and upper-abdominal discomfort are commonly evaluated by a gastroenterologist or general physician.",
        "rationale_hi": "लगातार सीने में जलन, गैस और पेट की तकलीफ के लिए गैस्ट्रोएंटेरोलॉजिस्ट या सामान्य चिकित्सक से मिलना उचित रहता है।",
        "summary_en": "Heartburn and stomach discomfort after meals often correspond with acid-reflux or gastritis-like symptom patterns.",
        "summary_hi": "भोजन के बाद जलन, खट्टी डकार या पेट दर्द एसिड रिफ्लक्स या गैस्ट्राइटिस के पैटर्न से मिलते-जुलते हो सकते हैं।",
        "home_care_en": [
            "Prefer smaller, lighter meals and avoid very spicy or oily foods.",
            "Stay upright for 2–3 hours after eating before lying down.",
            "Note any food triggers to share during your consultation.",
        ],
        "home_care_hi": [
            "एक साथ भारी भोजन के बजाय छोटा व हल्का भोजन लें और तले-मसालेदार खाने से बचें।",
            "खाने के 2–3 घंटे बाद ही लेटें।",
            "जिन चीजों से जलन बढ़ती है, उन्हें डॉक्टर को बताने के लिए नोट करें।",
        ],
    },
    "Tension Headache": {
        "label_hi": "तनावजनित सिरदर्द (Tension Headache)",
        "specialist_en": "General Physician",
        "specialist_hi": "सामान्य चिकित्सक (General Physician)",
        "rationale_en": "Mild-to-moderate everyday headaches are commonly reviewed first by a primary-care physician.",
        "rationale_hi": "सामान्य या तनाव से जुड़े सिरदर्द का प्रारंभिक मूल्यांकन सामान्य चिकित्सक द्वारा किया जा सकता है।",
        "summary_en": "These answers overlap with common tension-style headache patterns, though new or persistent headaches merit medical review.",
        "summary_hi": "आपके लक्षण सामान्य तनावजनित सिरदर्द से मिलते-जुलते हो सकते हैं, लेकिन लगातार सिरदर्द होने पर डॉक्टर से परामर्श करें।",
        "home_care_en": [
            "Rest in a quiet, comfortably lit room and take screen breaks.",
            "Stay hydrated and maintain regular meal and sleep times.",
            "A cool or warm compress on the forehead or neck may feel soothing.",
        ],
        "home_care_hi": [
            "शांत और कम रोशनी वाले कमरे में आराम करें तथा स्क्रीन से ब्रेक लें।",
            "पर्याप्त पानी पीएं और नियमित नींद व भोजन का समय रखें।",
            "माथे या गर्दन पर हल्की ठंडी या गुनगुनी सिकाई आराम दे सकती है।",
        ],
    },
    "Migraine Pattern": {
        "label_hi": "माइग्रेन जैसा पैटर्न",
        "specialist_en": "Neurologist",
        "specialist_hi": "न्यूरोलॉजिस्ट (मस्तिष्क व तंत्रिका रोग विशेषज्ञ)",
        "rationale_en": "Recurring headaches paired with nausea, light sensitivity, or visual changes are commonly evaluated by a neurologist.",
        "rationale_hi": "मतली, रोशनी से परेशानी या धुंधली दृष्टि के साथ होने वाले सिरदर्द के लिए न्यूरोलॉजिस्ट से परामर्श लिया जाता है।",
        "summary_en": "The combination of headache with light sensitivity and nausea shares features with migraine-like symptom patterns.",
        "summary_hi": "सिरदर्द के साथ तेज रोशनी से दिक्कत और मतली माइग्रेन जैसे पैटर्न से मेल खा सकती है।",
        "home_care_en": [
            "Rest in a dark, quiet space during episodes.",
            "Keep a brief headache diary (timing, duration, triggers) for your doctor.",
            "Maintain steady hydration and sleep routines.",
        ],
        "home_care_hi": [
            "सिरदर्द के दौरान अंधेरे और शांत कमरे में आराम करें।",
            "डॉक्टर को दिखाने के लिए समय, अवधि और संभावित कारणों की डायरी रखें।",
            "नियमित नींद और पर्याप्त पानी पीने की आदत बनाए रखें।",
        ],
    },
    "Dengue-like Viral Illness": {
        "label_hi": "डेंगू जैसा वायरल बुखार पैटर्न",
        "specialist_en": "General Physician (Internal Medicine)",
        "specialist_hi": "सामान्य चिकित्सक (इंटरनल मेडिसिन)",
        "rationale_en": "Fever with severe body aches, joint pain, or pain behind the eyes needs prompt in-person evaluation and clinician-directed testing.",
        "rationale_hi": "बुखार के साथ जोड़ों में दर्द और आंखों के पीछे दर्द होने पर तुरंत डॉक्टर से प्रत्यक्ष जांच करानी चाहिए।",
        "summary_en": "These symptoms overlap with mosquito-borne or systemic viral fevers that require timely medical assessment.",
        "summary_hi": "ये लक्षण मच्छरजनित या वायरल बुखार के पैटर्न से मिलते-जुलते हैं जिनके लिए समय पर चिकित्सकीय जांच जरूरी है।",
        "home_care_en": [
            "Prioritize hydration with water and clear electrolyte drinks.",
            "Avoid self-medicating pain relievers until reviewed by a doctor.",
            "Arrange prompt in-person testing and seek urgent care for bleeding or severe weakness.",
        ],
        "home_care_hi": [
            "पर्याप्त पानी और इलेक्ट्रोलाइट तरल पदार्थ लेते रहें।",
            "डॉक्टर से पूछे बिना अपने आप दर्द निवारक दवाइयां न लें।",
            "समय पर जांच कराएं; खून आने या बहुत कमजोरी पर तुरंत आपातकालीन मदद लें।",
        ],
    },
    "Urinary Tract Infection (UTI)": {
        "label_hi": "मूत्र मार्ग संक्रमण (UTI)",
        "specialist_en": "Urologist or General Physician",
        "specialist_hi": "यूरोलॉजिस्ट या सामान्य चिकित्सक",
        "rationale_en": "Burning or frequent urination and cloudy urine are commonly assessed by a primary-care physician or urologist.",
        "rationale_hi": "पेशाब में जलन, बार-बार पेशाब आना या धुंधला पेशाब होने पर सामान्य चिकित्सक या यूरोलॉजिस्ट से जांच करानी चाहिए।",
        "summary_en": "Urinary discomfort and frequency strongly align with patterns commonly seen in urinary tract irritation or infection.",
        "summary_hi": "पेशाब में जलन और बार-बार पेशाब आना मूत्र मार्ग में जलन या संक्रमण के पैटर्न से मेल खा सकता है।",
        "home_care_en": [
            "Drink plenty of clean water unless advised otherwise by a clinician.",
            "Do not delay urination when you feel the urge.",
            "Seek medical evaluation promptly, especially if fever or flank pain develops.",
        ],
        "home_care_hi": [
            "पर्याप्त मात्रा में साफ पानी पीएं (जब तक डॉक्टर ने मना न किया हो)।",
            "पेशाब को लंबे समय तक न रोकें।",
            "समय पर जांच कराएं, विशेष रूप से बुखार या कमर में दर्द होने पर।",
        ],
    },
    "Fungal Skin Infection": {
        "label_hi": "फंगल त्वचा संक्रमण",
        "specialist_en": "Dermatologist",
        "specialist_hi": "डर्मेटोलॉजिस्ट (त्वचा रोग विशेषज्ञ)",
        "rationale_en": "Circular or ring-shaped itchy skin patches are best reviewed by a dermatologist or primary-care clinician.",
        "rationale_hi": "गोल या छल्ले जैसे खुजलीदार चकत्तों के लिए त्वचा रोग विशेषज्ञ से जांच कराना उचित होता है।",
        "summary_en": "Ring-shaped itchy rashes overlap with superficial fungal skin patterns.",
        "summary_hi": "छल्ले जैसे खुजलीदार चकत्ते त्वचा के सामान्य फंगल पैटर्न से मिलते-जुलते हो सकते हैं।",
        "home_care_en": [
            "Keep the affected area clean and thoroughly dry.",
            "Wear loose, breathable cotton clothing and avoid sharing towels.",
            "Avoid scratching to help prevent secondary irritation.",
        ],
        "home_care_hi": [
            "प्रभावित हिस्से को साफ और पूरी तरह सूखा रखें।",
            "ढीले, सूती कपड़े पहनें और तौलिया या कपड़े साझा न करें।",
            "संक्रमण बढ़ने से रोकने के लिए खुजलाने से बचें।",
        ],
    },
    "Eczema / Contact Dermatitis": {
        "label_hi": "एक्जिमा / संपर्क त्वचा एलर्जी",
        "specialist_en": "Dermatologist",
        "specialist_hi": "डर्मेटोलॉजिस्ट (त्वचा रोग विशेषज्ञ)",
        "rationale_en": "Dry, flaky, itchy patches are commonly evaluated by a dermatologist to confirm triggers and care options.",
        "rationale_hi": "सूखी, पपड़ीदार और खुजली वाली त्वचा की पहचान के लिए त्वचा रोग विशेषज्ञ से परामर्श लाभकारी रहता है।",
        "summary_en": "Dry, flaky patches with itching share features with eczema or contact irritation patterns.",
        "summary_hi": "सूखी, पपड़ीदार त्वचा और खुजली एक्जिमा या किसी पदार्थ से त्वचा की एलर्जी के पैटर्न से मिल सकती है।",
        "home_care_en": [
            "Use mild, fragrance-free cleansing and lukewarm (not hot) water.",
            "Note any new soaps, detergents, fabrics, or chemicals recently used.",
            "Wear soft breathable fabrics against irritated skin.",
        ],
        "home_care_hi": [
            "तेज गर्म पानी की जगह गुनगुने पानी और हल्के, सुगंध-रहित साबुन का उपयोग करें।",
            "हाल में इस्तेमाल किए गए नए साबुन, डिटर्जेंट या रसायन को नोट करें।",
            "त्वचा पर नरम और सूती कपड़े पहनें।",
        ],
    },
    "Musculoskeletal Joint Strain": {
        "label_hi": "जोड़ों या कमर का खिंचाव/दर्द",
        "specialist_en": "Orthopedist",
        "specialist_hi": "ऑर्थोपेडिस्ट (हड्डी व जोड़ रोग विशेषज्ञ)",
        "rationale_en": "Localized joint pain, swelling, or lower back stiffness are commonly evaluated by an orthopedist or physiotherapist.",
        "rationale_hi": "जोड़ों में दर्द, सूजन या कमर की अकड़न के लिए हड्डी व जोड़ रोग विशेषज्ञ से जांच कराई जाती है।",
        "summary_en": "These symptoms align with common musculoskeletal or joint-strain patterns.",
        "summary_hi": "ये लक्षण मांसपेशियों या जोड़ों के सामान्य खिंचाव/दर्द से मिलते-जुलते हो सकते हैं।",
        "home_care_en": [
            "Rest the affected joint or back and avoid heavy lifting temporarily.",
            "Gentle warm or cool packs wrapped in cloth may offer comfort.",
            "Consult a clinician if swelling worsens or mobility is reduced.",
        ],
        "home_care_hi": [
            "प्रभावित जोड़ या कमर को आराम दें और भारी सामान उठाने से बचें।",
            "कपड़े में लिपटी हल्की ठंडी या गर्म सिकाई राहत दे सकती है।",
            "सूजन बढ़ने या चलने-फिरने में दिक्कत होने पर डॉक्टर से परामर्श करें।",
        ],
    },
    "Blood Sugar / Metabolic Imbalance": {
        "label_hi": "रक्त शर्करा / चयापचय असंतुलन पैटर्न",
        "specialist_en": "Endocrinologist or General Physician",
        "specialist_hi": "एंडोक्राइनोलॉजिस्ट या सामान्य चिकित्सक",
        "rationale_en": "Excessive thirst, frequent urination, unexplained weight loss, and fatigue warrant lab screening through a physician or endocrinologist.",
        "rationale_hi": "अधिक प्यास, बार-बार पेशाब, बिना कारण वजन घटना और थकान होने पर सामान्य चिकित्सक या एंडोक्राइनोलॉजिस्ट द्वारा जांच जरूरी है।",
        "summary_en": "These symptoms overlap with metabolic patterns such as elevated blood glucose and merit timely clinical testing.",
        "summary_hi": "ये लक्षण रक्त शर्करा (शुगर) बढ़ने जैसे चयापचय असंतुलन के पैटर्न से मेल खा सकते हैं और चिकित्सकीय जांच की सलाह दी जाती है।",
        "home_care_en": [
            "Schedule a formal health check with a physician for laboratory evaluation.",
            "Stay hydrated with plain water rather than sweetened beverages.",
            "Record how long thirst, fatigue, or weight changes have occurred.",
        ],
        "home_care_hi": [
            "उचित रक्त जांच के लिए सामान्य चिकित्सक से अपॉइंटमेंट लें।",
            "मीठे पेय के बजाय साफ पानी पीते रहें।",
            "प्यास, थकान या वजन बदलने की अवधि नोट करके डॉक्टर को बताएं।",
        ],
    },
    "Hypertension / Cardiac Check": {
        "label_hi": "रक्तचाप / हृदय मूल्यांकन पैटर्न",
        "specialist_en": "Cardiologist or General Physician",
        "specialist_hi": "कार्डियोलॉजिस्ट (हृदय रोग विशेषज्ञ) या सामान्य चिकित्सक",
        "rationale_en": "Chest discomfort, palpitations, dizziness, or blurred vision warrant timely evaluation by a physician or cardiologist.",
        "rationale_hi": "सीने में असुविधा, तेज धड़कन, चक्कर या धुंधली दृष्टि होने पर सामान्य चिकित्सक या हृदय रोग विशेषज्ञ से समय पर जांच कराएं।",
        "summary_en": "Your inputs include cardiovascular-related signals that should be reviewed promptly by a qualified healthcare professional.",
        "summary_hi": "आपके लक्षणों में हृदय/रक्तचाप से जुड़े संकेत शामिल हैं, जिनकी योग्य डॉक्टर से समय पर जांच आवश्यक है।",
        "home_care_en": [
            "Rest quietly and avoid strenuous exertion until evaluated.",
            "Have your blood pressure and heart rate checked by a professional.",
            "Seek emergency help immediately if pain worsens, spreads, or breathing becomes difficult.",
        ],
        "home_care_hi": [
            "जांच होने तक शांत आराम करें और भारी शारीरिक कार्य से बचें।",
            "प्रशिक्षित स्वास्थ्य कर्मी से रक्तचाप (BP) और नब्ज की जांच कराएं।",
            "यदि दर्द बढ़े, फैले या सांस फूलने लगे तो तुरंत आपातकालीन मदद लें।",
        ],
    },
}

# Symptom-group fallback mapping used when ML result is inconclusive or conflicting.
GROUP_FALLBACK_SPECIALISTS: dict[str, dict[str, str]] = {
    "respiratory": {
        "specialist_en": "General Physician or Pulmonologist",
        "specialist_hi": "सामान्य चिकित्सक या पल्मोनोलॉजिस्ट",
    },
    "cardiac_resp": {
        "specialist_en": "Cardiologist or General Physician",
        "specialist_hi": "कार्डियोलॉजिस्ट या सामान्य चिकित्सक",
    },
    "neuro": {
        "specialist_en": "General Physician or Neurologist",
        "specialist_hi": "सामान्य चिकित्सक या न्यूरोलॉजिस्ट",
    },
    "ent": {
        "specialist_en": "ENT Specialist or General Physician",
        "specialist_hi": "ईएनटी विशेषज्ञ या सामान्य चिकित्सक",
    },
    "gi": {
        "specialist_en": "Gastroenterologist or General Physician",
        "specialist_hi": "गैस्ट्रोएंटेरोलॉजिस्ट या सामान्य चिकित्सक",
    },
    "skin": {
        "specialist_en": "Dermatologist or General Physician",
        "specialist_hi": "डर्मेटोलॉजिस्ट या सामान्य चिकित्सक",
    },
    "urinary": {
        "specialist_en": "Urologist or General Physician",
        "specialist_hi": "यूरोलॉजिस्ट या सामान्य चिकित्सक",
    },
    "metabolic": {
        "specialist_en": "Endocrinologist or General Physician",
        "specialist_hi": "एंडोक्राइनोलॉजिस्ट या सामान्य चिकित्सक",
    },
    "msk": {
        "specialist_en": "Orthopedist or General Physician",
        "specialist_hi": "ऑर्थोपेडिस्ट या सामान्य चिकित्सक",
    },
}


def recommend_specialist(
    predicted_condition: str | None,
    symptom_ids: list[str],
    symptom_by_id: dict[str, dict[str, Any]],
    inconclusive: bool = False,
) -> dict[str, Any]:
    """Return specialist recommendation decoupled from raw ML output."""
    if inconclusive or not predicted_condition or predicted_condition not in CONDITION_METADATA:
        # Derive conservative primary-care-first recommendation from dominant symptom group
        group_counts: dict[str, int] = {}
        for sid in symptom_ids:
            grp = symptom_by_id.get(sid, {}).get("group", "general")
            if grp not in ("general", "urgent_flag"):
                group_counts[grp] = group_counts.get(grp, 0) + 1
        top_group = max(group_counts, key=group_counts.get) if group_counts else None
        if top_group and top_group in GROUP_FALLBACK_SPECIALISTS:
            fb = GROUP_FALLBACK_SPECIALISTS[top_group]
            spec_en, spec_hi = fb["specialist_en"], fb["specialist_hi"]
        else:
            spec_en, spec_hi = "General Physician", "सामान्य चिकित्सक (General Physician)"
        return {
            "mapping_version": MAPPING_VERSION,
            "specialist_en": spec_en,
            "specialist_hi": spec_hi,
            "rationale_en": (
                "Because the reported symptom pattern is inconclusive or models disagreed, "
                "starting with a General Physician ensures a safe in-person review and appropriate referral if needed."
            ),
            "rationale_hi": (
                "क्योंकि लक्षणों का पैटर्न अनिर्णायक है या मॉडलों के निष्कर्ष अलग हैं, इसलिए सुरक्षित जांच और सही रेफरल के लिए "
                "सामान्य चिकित्सक से शुरुआत करना उचित रहेगा।"
            ),
            "primary_care_note_en": "A General Physician (primary care clinician) is always a sensible first contact and can coordinate specialist referrals.",
            "primary_care_note_hi": "सामान्य चिकित्सक हमेशा पहला उचित संपर्क होते हैं और आवश्यकता होने पर विशेषज्ञ के पास रेफर कर सकते हैं।",
            "home_care_en": [
                "Keep a short note of your symptoms, start date, and any changes to share with your doctor.",
                "Stay hydrated and rest as needed while arranging an evaluation.",
            ],
            "home_care_hi": [
                "डॉक्टर को बताने के लिए अपने लक्षणों, शुरुआत के दिन और बदलावों को संक्षेप में लिखकर रखें।",
                "जांच की व्यवस्था होने तक आराम करें और पर्याप्त पानी पीएं।",
            ],
            "source_basis": "symptom_group_fallback",
        }

    meta = CONDITION_METADATA[predicted_condition]
    return {
        "mapping_version": MAPPING_VERSION,
        "specialist_en": meta["specialist_en"],
        "specialist_hi": meta["specialist_hi"],
        "rationale_en": meta["rationale_en"],
        "rationale_hi": meta["rationale_hi"],
        "primary_care_note_en": "A General Physician (primary care clinician) is always a sensible first contact and can coordinate specialist referrals.",
        "primary_care_note_hi": "सामान्य चिकित्सक हमेशा पहला उचित संपर्क होते हैं और आवश्यकता होने पर विशेषज्ञ के पास रेफर कर सकते हैं।",
        "home_care_en": meta["home_care_en"],
        "home_care_hi": meta["home_care_hi"],
        "source_basis": "condition_and_symptom_mapping",
    }
