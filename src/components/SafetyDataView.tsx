import { AlertTriangle, Database, Lock, ShieldAlert } from 'lucide-react';
import type { Language } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface SafetyDataViewProps {
  lang: Language;
  onLangChange: (lang: Language) => void;
}

export function SafetyDataView({ lang, onLangChange }: SafetyDataViewProps) {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#142421]">
            {lang === 'hi' ? 'सुरक्षा, डेटासेट व गोपनीयता जानकारी' : 'Safety, Dataset & Privacy Disclosures'}
          </h1>
          <p className="text-sm text-[#4b615d]">
            {lang === 'hi'
              ? 'रोगनीति (RogNiti) की सीमाएं, आपातकालीन नियम और डेटा प्रबंधन पारदर्शिता।'
              : 'Transparent scope, emergency escalation rules, dataset limitations, and privacy safeguards.'}
          </p>
        </div>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-[#fef2f2] text-[#991b1b] flex items-center justify-center">
            <ShieldAlert className="w-5 h-5" />
          </div>
          <h2 className="text-base font-bold text-[#142421]">
            {lang === 'hi' ? 'चिकित्सीय अस्वीकरण' : 'Medical Disclaimer'}
          </h2>
          <p className="text-sm text-[#4b615d] leading-relaxed">
            {lang === 'hi'
              ? 'RogNiti एक शैक्षिक एवं अनुसंधान प्रोटोटाइप है। यह चिकित्सा उपकरण नहीं है, किसी बीमारी का पुष्ट निदान नहीं करता, दवाइयां नहीं सुझाता और किसी योग्य डॉक्टर का स्थान नहीं लेता।'
              : 'RogNiti is an educational and research decision-support prototype. It is not a medical device, does not confirm or rule out disease, does not prescribe medications or dosages, and must never replace qualified clinical care.'}
          </p>
        </section>

        <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-[#fffbeb] text-[#b45309] flex items-center justify-center">
            <AlertTriangle className="w-5 h-5" />
          </div>
          <h2 className="text-base font-bold text-[#142421]">
            {lang === 'hi' ? 'आपातकालीन चेतावनी नियम' : 'Emergency Escalation Precedence'}
          </h2>
          <p className="text-sm text-[#4b615d] leading-relaxed">
            {lang === 'hi'
              ? 'ML मॉडल चलाने से पहले ही स्वतंत्र सुरक्षा नियम हृदय संबंधी दर्द, सांस लेने में गंभीर कठिनाई, बेहोशी/स्ट्रोक संकेत, गर्दन अकड़न के साथ बुखार, खून आने और चेहरे की एलर्जी सूजन की जांच करते हैं।'
              : 'Before any ML inference runs, independent safety rules screen cardiac chest pain combinations, stroke/neurological signs, severe breathing distress, anaphylactic swelling, bleeding, meningitis patterns, and acute dehydration/abdominal flags.'}
          </p>
        </section>

        <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-[#e3f3ee] text-[#0f766e] flex items-center justify-center">
            <Database className="w-5 h-5" />
          </div>
          <h2 className="text-base font-bold text-[#142421]">
            {lang === 'hi' ? 'डेटासेट व मॉडल की सीमाएं' : 'Dataset Provenance & Limitations'}
          </h2>
          <p className="text-sm text-[#4b615d] leading-relaxed">
            {lang === 'hi'
              ? 'प्रशिक्षण के लिए उपयोग किया गया डेटासेट (rogniti-edu-v1.0) एक संरचित शैक्षिक/अनुसंधान डेटासेट है जिसमें 16 सामान्य श्रेणियों और 44 लक्षण विशेषताओं के बीच वास्तविक ओवरलैप शामिल है। यह अस्पताल का क्लिनिकल डेटा नहीं है।'
              : 'The training dataset (rogniti-edu-v1.0) is a reproducible educational dataset across 16 primary-care condition categories and 44 binary ML features with realistic symptom overlap and cleaning audits. It is NOT derived from clinical patient EHRs and does not generalize to rare diseases or complex comorbidities.'}
          </p>
        </section>

        <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-[#e3f3ee] text-[#0f766e] flex items-center justify-center">
            <Lock className="w-5 h-5" />
          </div>
          <h2 className="text-base font-bold text-[#142421]">
            {lang === 'hi' ? 'गोपनीयता व डेटा संरक्षण' : 'Privacy & Data Minimization'}
          </h2>
          <p className="text-sm text-[#4b615d] leading-relaxed">
            {lang === 'hi'
              ? 'कोई नाम, ईमेल, फोन नंबर या खाता जानकारी नहीं ली जाती। मूल्यांकन केवल आपकी स्पष्ट सहमति पर ही स्थानीय SQLite डेटाबेस में सहेजा जाता है और आप इसे कभी भी हटा सकते हैं। सर्वर लॉग में व्यक्तिगत लक्षण पाठ दर्ज नहीं किया जाता।'
              : 'No account, name, email, or phone number is required. Assessments are never saved unless you explicitly opt in with consent to local SQLite storage, and any record can be deleted immediately. Diagnostic logs exclude raw symptom entries.'}
          </p>
        </section>
      </div>

      <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-2">
        <h2 className="text-base font-semibold text-[#142421]">
          {lang === 'hi' ? 'तकनीकी स्टैक व संस्करण' : 'Core Technology Stack'}
        </h2>
        <p className="text-sm text-[#4b615d]">
          Python · Pandas · Scikit-learn · Decision Tree Classifier · Random Forest Classifier · Flask · Joblib · SQLite · fpdf2 (HarfBuzz Hindi/English PDF)
        </p>
        <p className="text-xs font-mono-num text-[#617874] pt-1">
          model: rogniti-ml-1.0.0 · dataset: rogniti-edu-v1.0 · rules: safety-1.0.0 · mapping: mapping-1.0.0 · catalogue: catalogue-1.0.0
        </p>
      </section>
    </div>
  );
}
