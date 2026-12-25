import type { Language } from '../types/rogniti';

export const AGE_BAND_LABELS: Record<string, Record<Language, string>> = {
  under_18: { en: 'Under 18', hi: '18 वर्ष से कम' },
  '18_39': { en: '18–39 years', hi: '18–39 वर्ष' },
  '40_59': { en: '40–59 years', hi: '40–59 वर्ष' },
  '60_plus': { en: '60+ years', hi: '60+ वर्ष' },
};

export const DURATION_LABELS: Record<string, Record<Language, string>> = {
  today: { en: 'Started today', hi: 'आज शुरू हुआ' },
  '1_3_days': { en: '1–3 days', hi: '1–3 दिन' },
  '4_7_days': { en: '4–7 days', hi: '4–7 दिन' },
  '1_2_weeks': { en: '1–2 weeks', hi: '1–2 सप्ताह' },
  more_than_2_weeks: { en: 'More than 2 weeks', hi: '2 सप्ताह से अधिक' },
};

export const SEVERITY_LABELS: Record<string, Record<Language, string>> = {
  mild: { en: 'Mild — noticeable, able to do normal tasks', hi: 'हल्का — सामान्य काम संभव है' },
  moderate: { en: 'Moderate — uncomfortable, slows routine', hi: 'मध्यम — असुविधाजनक, काम प्रभावित' },
  severe: { en: 'Severe — hard to function or worsening', hi: 'गंभीर — बहुत तकलीफ या लगातार बढ़ रहा है' },
};

export const SHORT_SEVERITY_LABELS: Record<string, Record<Language, string>> = {
  mild: { en: 'Mild', hi: 'हल्का' },
  moderate: { en: 'Moderate', hi: 'मध्यम' },
  severe: { en: 'Severe', hi: 'गंभीर' },
};

export const COPY = {
  nav: {
    assess: { en: 'Assessment', hi: 'मूल्यांकन' },
    models: { en: 'Models', hi: 'मॉडल तुलना' },
    history: { en: 'History', hi: 'इतिहास' },
    safety: { en: 'Safety & Data', hi: 'सुरक्षा व डेटा' },
    startCheck: { en: 'Start check', hi: 'जांच शुरू करें' },
  },
  welcome: {
    eyebrow: {
      en: 'Informational symptom assessment · Not a medical diagnosis',
      hi: 'सूचनात्मक लक्षण मूल्यांकन · चिकित्सीय निदान नहीं',
    },
    title: {
      en: 'Understand your symptoms and find the right specialist category.',
      hi: 'अपने लक्षणों को समझें और उपयुक्त विशेषज्ञ श्रेणी जानें।',
    },
    subtitle: {
      en: 'RogNiti organizes your reported symptoms, checks emergency warning signs first, runs transparent Decision Tree and Random Forest models, and summarizes practical next steps you can share with a doctor.',
      hi: 'रोगनीति (RogNiti) आपके बताए लक्षणों की जांच करता है, पहले आपातकालीन चेतावनी संकेतों की पुष्टि करता है, फिर डिसीजन ट्री व रैंडम फॉरेस्ट मॉडल के जरिए संभावित पैटर्न और विशेषज्ञ मार्गदर्शन प्रदान करता है।',
    },
    startCta: { en: 'Start symptom assessment', hi: 'लक्षण मूल्यांकन शुरू करें' },
    secondaryCta: { en: 'Explore ML models', hi: 'ML मॉडल तुलना देखें' },
    noticeTitle: { en: 'Before you begin', hi: 'शुरू करने से पहले महत्वपूर्ण सूचना' },
    noticePoints: {
      en: [
        'This tool provides informational decision support only. It does not diagnose disease, prescribe medicine, or replace a qualified clinician.',
        'For chest pain with shortness of breath, sudden weakness, slurred speech, severe breathing trouble, or coughing blood, call 112 / 108 or seek emergency care immediately.',
        'Basic assessments are not stored unless you explicitly give consent to save them to local history.',
      ],
      hi: [
        'यह उपकरण केवल सूचनात्मक निर्णय-सहायता के लिए है। यह बीमारी का निदान नहीं करता, दवा नहीं लिखता और डॉक्टर का विकल्प नहीं है।',
        'सीने में दर्द व सांस फूलना, अचानक कमजोरी, बोलने में दिक्कत, गंभीर सांस की परेशानी या खून आने पर तुरंत 112 / 108 पर कॉल करें।',
        'जब तक आप स्पष्ट सहमति न दें, आपके मूल्यांकन को इतिहास में सहेजा नहीं जाता।',
      ],
    },
    emergencyQuick: {
      en: 'Emergency guidance: Call 112 / 108 (India) or local emergency services for severe or rapidly worsening symptoms.',
      hi: 'आपातकालीन सहायता: गंभीर या तेजी से बिगड़ते लक्षणों के लिए भारत में 112 / 108 पर तुरंत कॉल करें।',
    },
    pillars: [
      {
        title_en: 'Safety-first screening',
        title_hi: 'सुरक्षा-प्रथम जांच',
        desc_en: 'Emergency warning rules run before any model prediction and always take precedence.',
        desc_hi: 'आपातकालीन चेतावनी नियम किसी भी मॉडल परिणाम से पहले चलते हैं और सर्वोच्च प्राथमिकता रखते हैं।',
      },
      {
        title_en: 'Dual-model transparency',
        title_hi: 'दोहरे मॉडल की पारदर्शिता',
        desc_en: 'Inspect how Decision Tree and Random Forest agree, differ, and weight each reported symptom.',
        desc_hi: 'देखें कि डिसीजन ट्री और रैंडम फॉरेस्ट कैसे सहमत/असहमत होते हैं और किस लक्षण को महत्व देते हैं।',
      },
      {
        title_en: 'Bilingual PDF summaries',
        title_hi: 'द्विभाषी PDF रिपोर्ट',
        desc_en: 'Download a structured English or Hindi summary with disclaimers to share at your clinic visit.',
        desc_hi: 'डॉक्टर से परामर्श के दौरान दिखाने हेतु अंग्रेजी या हिंदी में स्पष्ट PDF सारांश डाउनलोड करें।',
      },
    ],
  },
  wizard: {
    stepTitles: [
      { en: 'Symptoms', hi: 'लक्षण' },
      { en: 'Context', hi: 'संदर्भ' },
      { en: 'Follow-up', hi: 'अनुवर्ती प्रश्न' },
      { en: 'Review', hi: 'समीक्षा' },
    ],
    step1Heading: { en: 'Which symptoms are you experiencing?', hi: 'आप किन लक्षणों का अनुभव कर रहे हैं?' },
    step1Sub: {
      en: 'Search by symptom name or common Hindi/English terms (for example, bukhar, cough, chakkar). Select up to 15 symptoms.',
      hi: 'लक्षण के नाम या सामान्य शब्द (जैसे बुखार, खांसी, चक्कर) खोजें। अधिकतम 15 लक्षण चुनें।',
    },
    searchPlaceholder: {
      en: 'Search symptoms (e.g., fever, sore throat, bukhar)...',
      hi: 'लक्षण खोजें (जैसे बुखार, सिरदर्द, खांसी)...',
    },
    selectedLabel: { en: 'Selected symptoms', hi: 'चुने गए लक्षण' },
    emptySelected: {
      en: 'Select at least one symptom from the catalogue below to continue.',
      hi: 'आगे बढ़ने के लिए नीचे दी गई सूची से कम से कम एक लक्षण चुनें।',
    },
    unsupportedBtn: { en: 'Check custom term', hi: 'कस्टम शब्द जांचें' },
    unsupportedWarn: {
      en: 'Not in supported catalogue — will not be silently replaced with another symptom:',
      hi: 'यह वर्तमान समर्थित सूची में नहीं है — इसे किसी अन्य लक्षण से स्वतः नहीं बदला जाएगा:',
    },
    step2Heading: { en: 'A few context details', hi: 'कुछ अतिरिक्त संदर्भ विवरण' },
    step2Sub: {
      en: 'Collected strictly for safety-rule screening and summary clarity — not used to store personal identity.',
      hi: 'यह जानकारी केवल सुरक्षा जांच और सारांश की स्पष्टता के लिए ली जाती है।',
    },
    ageLabel: { en: 'Age band', hi: 'आयु वर्ग' },
    ageWhy: { en: 'Helps apply conservative caution notes for younger and older groups.', hi: 'कम या अधिक आयु के लिए उपयुक्त सावधानी संकेत देने में मदद करता है।' },
    durationLabel: { en: 'How long have these symptoms lasted?', hi: 'ये लक्षण कब से हैं?' },
    durationWhy: { en: 'Persistent symptoms may benefit from earlier clinical evaluation.', hi: 'लंबे समय से बने लक्षणों के लिए शीघ्र जांच बेहतर होती है।' },
    severityLabel: { en: 'How would you rate the overall severity?', hi: 'कुल गंभीरता आप कैसे आंकेंगे?' },
    severityWhy: { en: 'Severe ratings trigger urgent safety screening and caution guidance.', hi: 'गंभीर स्थिति होने पर सुरक्षा नियम प्राथमिकता लेते हैं।' },
    step3Heading: { en: 'Quick follow-up questions', hi: 'संक्षिप्त अनुवर्ती प्रश्न' },
    step3Sub: {
      en: 'These questions were selected based on the symptoms you chose to screen for warning signs.',
      hi: 'ये प्रश्न आपके चुने गए लक्षणों के आधार पर चेतावनी संकेतों की जांच के लिए पूछे गए हैं।',
    },
    noFollowUps: {
      en: 'No additional follow-up questions are needed for your selected symptoms.',
      hi: 'आपके चुने गए लक्षणों के लिए अतिरिक्त प्रश्न आवश्यक नहीं हैं।',
    },
    step4Heading: { en: 'Review before submitting', hi: 'जमा करने से पहले समीक्षा करें' },
    step4Sub: {
      en: 'Check your entries carefully. Submitting runs emergency safety screening first, followed by Decision Tree and Random Forest analysis.',
      hi: 'अपनी जानकारी जांच लें। सबमिट करने पर पहले आपातकालीन सुरक्षा जांच और फिर मॉडल विश्लेषण होगा।',
    },
    back: { en: 'Back', hi: 'पीछे' },
    next: { en: 'Continue', hi: 'आगे बढ़ें' },
    submit: { en: 'Submit assessment', hi: 'मूल्यांकन जमा करें' },
    edit: { en: 'Edit', hi: 'बदलें' },
    processingTitle: { en: 'Reviewing the information you provided', hi: 'आपकी दी गई जानकारी की समीक्षा हो रही है' },
    processingSub: {
      en: 'Screening warning-sign rules and running the Decision Tree and Random Forest models. No human clinician is reviewing this automated check.',
      hi: 'चेतावनी नियमों और डिसीजन ट्री व रैंडम फॉरेस्ट मॉडल का मूल्यांकन चल रहा है। यह स्वचालित जांच है।',
    },
  },
  result: {
    emergencyBanner: { en: 'Emergency warning — seek immediate care', hi: 'आपातकालीन चेतावनी — तुरंत चिकित्सा सहायता लें' },
    urgencyStandard: { en: 'No urgent warning signs reported', hi: 'कोई आपातकालीन चेतावनी संकेत नहीं बताया गया' },
    urgencyCaution: { en: 'Caution — prompt clinician review advised', hi: 'सावधानी — शीघ्र चिकित्सकीय जांच की सलाह' },
    urgencyInconclusive: { en: 'Inconclusive result', hi: 'अनिर्णायक परिणाम' },
    consistentPrefix: { en: 'Your answers may be consistent with', hi: 'आपके उत्तर इस पैटर्न से मिलते-जुलते हो सकते हैं' },
    inconclusiveTitle: { en: "We couldn't determine a reliable result", hi: 'हम विश्वसनीय परिणाम निर्धारित नहीं कर सके' },
    limitationLine: {
      en: 'Model-predicted category for educational decision support only — not a confirmed diagnosis.',
      hi: 'यह केवल सूचनात्मक निर्णय-सहायता श्रेणी है — पुष्ट निदान नहीं।',
    },
    nextStepsTitle: { en: 'Recommended next steps', hi: 'सुझाए गए अगले कदम' },
    homeCareTitle: { en: 'General home-care information', hi: 'सामान्य देखभाल जानकारी' },
    homeCareSub: { en: 'Low-risk educational steps only. No medication or dosage instructions.', hi: 'केवल सामान्य देखभाल सुझाव। कोई दवा या खुराक निर्देश नहीं।' },
    specialistTitle: { en: 'Suggested specialist category', hi: 'सुझाए गए विशेषज्ञ की श्रेणी' },
    reasoningCardTitle: { en: 'How this result was generated', hi: 'यह परिणाम कैसे तैयार हुआ (AI Reasoning)' },
    reasoningCardSub: { en: 'Inspect Decision Tree path, Random Forest reliance, and model agreement', hi: 'डिसीजन ट्री पथ, रैंडम फॉरेस्ट संकेत और मॉडल सहमति देखें' },
    pdfBtn: { en: 'Download PDF report', hi: 'PDF रिपोर्ट डाउनलोड करें' },
    pdfGenerating: { en: 'Generating PDF...', hi: 'PDF तैयार हो रही है...' },
    printBtn: { en: 'Print summary', hi: 'प्रिंट करें' },
    saveHistoryTitle: { en: 'Save to local assessment history (optional)', hi: 'स्थानीय इतिहास में सहेजें (वैकल्पिक)' },
    saveHistoryConsent: {
      en: 'I understand this stores my symptom summary (no name, email, or phone) in this app’s local SQLite database and I can delete it anytime.',
      hi: 'मैं समझता/समझती हूँ कि यह बिना नाम, ईमेल या फोन के केवल लक्षण सारांश को स्थानीय डेटाबेस में सहेजता है और मैं इसे कभी भी हटा सकता/सकती हूँ।',
    },
    saveBtn: { en: 'Save with consent', hi: 'सहमति के साथ सहेजें' },
    savedDone: { en: 'Saved to history', hi: 'इतिहास में सहेजा गया' },
    newCheck: { en: 'Start new assessment', hi: 'नया मूल्यांकन शुरू करें' },
    editInputs: { en: 'Review or edit inputs', hi: 'लक्षण बदलें / संपादित करें' },
  },
  reasoning: {
    backToResult: { en: 'Back to result summary', hi: 'परिणाम सारांश पर वापस जाएं' },
    title: { en: 'AI reasoning & model transparency', hi: 'AI तर्क और मॉडल पारदर्शिता' },
    subtitle: {
      en: 'How the trained Decision Tree and Random Forest models processed your symptom vector.',
      hi: 'प्रशिक्षित डिसीजन ट्री और रैंडम फॉरेस्ट मॉडलों ने आपके लक्षणों को कैसे संसाधित किया।',
    },
    agreementTitle: { en: 'Dual-model comparison on your inputs', hi: 'आपके उत्तरों पर दोनों मॉडलों की तुलना' },
    agree: { en: 'Models agree', hi: 'दोनों मॉडल सहमत हैं' },
    partial_agree: { en: 'Models partially agree', hi: 'मॉडलों में आंशिक सहमति है' },
    disagree: { en: 'Models disagree', hi: 'दोनों मॉडल असहमत हैं' },
    agreeCaveat: {
      en: 'Agreement between two models trained on the same dataset does not establish medical truth.',
      hi: 'एक ही डेटासेट पर प्रशिक्षित दो मॉडलों की सहमति चिकित्सीय सत्य का प्रमाण नहीं है।',
    },
    signalsTitle: { en: 'Random Forest signal reliance', hi: 'रैंडम फॉरेस्ट संकेत निर्भरता' },
    signalsSub: {
      en: 'Measured by leave-one-symptom-out change in model score for the top Random Forest category. Reliance indicates model sensitivity — NOT medical causation.',
      hi: 'यह दर्शाता है कि किसी लक्षण को हटाने पर मॉडल स्कोर कितना बदलता है। यह मॉडल निर्भरता है, चिकित्सीय कारण नहीं।',
    },
    dtPathTitle: { en: 'Decision Tree split path', hi: 'डिसीजन ट्री निर्णय पथ' },
    dtPathSub: {
      en: 'Simplified root-to-leaf sequence of symptom checks performed by the interpretable baseline classifier.',
      hi: 'इंटरप्रेटेबल बेसलाइन मॉडल द्वारा जांचे गए लक्षणों का क्रम।',
    },
    scoreCaveatTitle: { en: 'About classifier scores', hi: 'मॉडल स्कोर के बारे में महत्वपूर्ण बात' },
  },
} as const;
