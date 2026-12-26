import { useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  Check,
  Loader2,
  Plus,
  Search,
  X,
} from 'lucide-react';
import {
  AGE_BAND_LABELS,
  COPY,
  DURATION_LABELS,
  SEVERITY_LABELS,
} from '../i18n/translations';
import type {
  AssessmentContext,
  CatalogueResponse,
  FollowUpQuestion,
  Language,
} from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface AssessmentWizardProps {
  catalogue: CatalogueResponse | null;
  catalogueError: string | null;
  onRetryCatalogue: () => void;
  lang: Language;
  onLangChange: (lang: Language) => void;
  selectedSymptoms: string[];
  unsupportedTerms: string[];
  context: AssessmentContext;
  followUpAnswers: Record<string, string>;
  isSubmitting: boolean;
  submitError: string | null;
  onSelectedSymptomsChange: (ids: string[]) => void;
  onUnsupportedTermsChange: (terms: string[]) => void;
  onContextChange: (ctx: AssessmentContext) => void;
  onFollowUpAnswersChange: (answers: Record<string, string>) => void;
  onSubmit: () => void;
}

const MAX_SYMPTOMS = 15;

export function AssessmentWizard({
  catalogue,
  catalogueError,
  onRetryCatalogue,
  lang,
  onLangChange,
  selectedSymptoms,
  unsupportedTerms,
  context,
  followUpAnswers,
  isSubmitting,
  submitError,
  onSelectedSymptomsChange,
  onUnsupportedTermsChange,
  onContextChange,
  onFollowUpAnswersChange,
  onSubmit,
}: AssessmentWizardProps) {
  const [step, setStep] = useState<1 | 2 | 3 | 4>(1);
  const [query, setQuery] = useState('');
  const [activeGroup, setActiveGroup] = useState('all');
  const [validationError, setValidationError] = useState<string | null>(null);
  const [followUps, setFollowUps] = useState<FollowUpQuestion[]>([]);
  const [loadingFollowUps, setLoadingFollowUps] = useState(false);
  const [formConsent, setFormConsent] = useState(false);

  const COMMON_IDS = ['fever', 'cough', 'headache', 'fatigue', 'sore_throat', 'nausea', 'abdominal_pain', 'dizziness'];

  const symptomMap = useMemo(() => {
    const map = new Map<string, CatalogueResponse['symptoms'][number]>();
    for (const s of catalogue?.symptoms || []) {
      map.set(s.id, s);
    }
    return map;
  }, [catalogue]);

  const filteredSymptoms = useMemo(() => {
    if (!catalogue) return [];
    const q = query.trim().toLowerCase();
    return catalogue.symptoms.filter((sym) => {
      if (activeGroup !== 'all' && sym.group !== activeGroup) return false;
      if (!q) return true;
      return (
        sym.id.includes(q) ||
        sym.label_en.toLowerCase().includes(q) ||
        sym.label_hi.toLowerCase().includes(q) ||
        sym.synonyms.some((syn) => syn.toLowerCase().includes(q))
      );
    });
  }, [catalogue, query, activeGroup]);

  // Fetch dynamic follow-up questions from Flask when entering step 3
  useEffect(() => {
    if (step !== 3 || selectedSymptoms.length === 0) return;
    let cancelled = false;
    setLoadingFollowUps(true);
    fetch('/api/follow-ups', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ symptoms: selectedSymptoms }),
    })
      .then((res) => res.json())
      .then((data) => {
        if (!cancelled && Array.isArray(data.questions)) {
          setFollowUps(data.questions);
        }
      })
      .catch(() => {
        if (!cancelled) setFollowUps([]);
      })
      .finally(() => {
        if (!cancelled) setLoadingFollowUps(false);
      });
    return () => {
      cancelled = true;
    };
  }, [step, selectedSymptoms]);

  const toggleSymptom = (id: string) => {
    setValidationError(null);
    if (selectedSymptoms.includes(id)) {
      onSelectedSymptomsChange(selectedSymptoms.filter((s) => s !== id));
      return;
    }
    if (selectedSymptoms.length >= MAX_SYMPTOMS) {
      setValidationError(
        lang === 'hi'
          ? `आप अधिकतम ${MAX_SYMPTOMS} लक्षण चुन सकते हैं।`
          : `You can select up to ${MAX_SYMPTOMS} symptoms per assessment.`
      );
      return;
    }
    onSelectedSymptomsChange([...selectedSymptoms, id]);
  };

  const handleCheckCustomTerm = () => {
    const trimmed = query.trim();
    if (!trimmed || !catalogue) return;
    const lowered = trimmed.toLowerCase();
    const matched = catalogue.symptoms.find(
      (s) =>
        s.id === lowered ||
        s.label_en.toLowerCase() === lowered ||
        s.label_hi.toLowerCase() === lowered ||
        s.synonyms.some((syn) => syn.toLowerCase() === lowered)
    );
    if (matched) {
      if (!selectedSymptoms.includes(matched.id)) {
        toggleSymptom(matched.id);
      }
      setQuery('');
      return;
    }
    if (!unsupportedTerms.includes(trimmed)) {
      onUnsupportedTermsChange([...unsupportedTerms, trimmed]);
    }
    setQuery('');
  };

  const goNext = () => {
    setValidationError(null);
    if (step === 1) {
      if (selectedSymptoms.length === 0 && unsupportedTerms.length === 0) {
        setValidationError(COPY.wizard.emptySelected[lang]);
        return;
      }
      setStep(2);
    } else if (step === 2) {
      if (!context.age_band || !context.duration || !context.severity) {
        setValidationError(
          lang === 'hi'
            ? 'कृपया आयु वर्ग, अवधि और गंभीरता तीनों चुनें।'
            : 'Please choose an age band, duration, and severity level to continue.'
        );
        return;
      }
      setStep(3);
    } else if (step === 3) {
      setStep(4);
    }
  };

  if (catalogueError) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-4">
        <div className="inline-flex items-center justify-center w-12 h-12 rounded-2xl bg-[#fef2f2] text-[#991b1b]">
          <AlertCircle className="w-6 h-6" />
        </div>
        <h2 className="text-xl font-semibold text-[#142421]">
          {lang === 'hi' ? 'लक्षण सूची लोड नहीं हो सकी' : 'Unable to load symptom catalogue'}
        </h2>
        <p className="text-sm text-[#4b615d]">{catalogueError}</p>
        <button
          type="button"
          onClick={onRetryCatalogue}
          className="px-5 py-2.5 rounded-xl bg-[#0f766e] text-white text-sm font-semibold hover:bg-[#0d655e]"
        >
          {lang === 'hi' ? 'पुनः प्रयास करें' : 'Retry'}
        </button>
      </div>
    );
  }

  if (!catalogue) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-20 flex flex-col items-center gap-3 text-[#4b615d]">
        <Loader2 className="w-6 h-6 animate-spin text-[#0f766e]" />
        <p className="text-sm">{lang === 'hi' ? 'लक्षण सूची तैयार हो रही है...' : 'Loading supported symptom catalogue...'}</p>
      </div>
    );
  }

  if (isSubmitting) {
    return (
      <div className="max-w-xl mx-auto px-4 py-24 text-center space-y-5">
        <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-[#e0f2ec] text-[#0f766e]">
          <Loader2 className="w-7 h-7 animate-spin" />
        </div>
        <h2 className="text-2xl font-bold text-[#142421]">{COPY.wizard.processingTitle[lang]}</h2>
        <p className="text-sm sm:text-base text-[#4b615d] leading-relaxed">
          {COPY.wizard.processingSub[lang]}
        </p>
      </div>
    );
  }

  const progressPct = (step / 4) * 100;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-6">
      {/* Top step bar + Language toggle */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <span className="text-xs font-semibold font-mono-num text-[#0f766e]">
            {lang === 'hi' ? `चरण ${step} / 4` : `Step ${step} of 4`}
          </span>
          <span className="text-[#a4bbb3]" aria-hidden="true">·</span>
          <span className="text-sm font-medium text-[#142421]">
            {COPY.wizard.stepTitles[step - 1][lang]}
          </span>
        </div>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {/* Subtle progress track */}
      <div className="h-1.5 w-full rounded-full bg-[#dcebe5] overflow-hidden" role="progressbar" aria-valuenow={progressPct} aria-valuemin={0} aria-valuemax={100}>
        <div
          className="h-full bg-[#0f766e] rounded-full transition-all duration-300"
          style={{ width: `${progressPct}%` }}
        />
      </div>

      {/* Main single-surface card */}
      <section className="bg-white rounded-3xl border border-[#d8e6e0] p-5 sm:p-8 space-y-6">
        {/* STEP 1 — Symptom Search & Selection */}
        {step === 1 && (
          <div className="space-y-5">
            {/* Highlighted Question */}
            <div className="rounded-2xl bg-[#eef7f3] border border-[#c7dfd6] p-4 sm:p-5 space-y-1">
              <p className="text-xs font-semibold font-mono-num text-[#0f766e]">
                {lang === 'hi' ? 'प्रश्न 1' : 'Question 1'}
              </p>
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-[#142421]">
                {COPY.wizard.step1Heading[lang]}
              </h1>
              <p className="text-xs sm:text-sm text-[#3c524e]">
                {lang === 'hi'
                  ? 'नीचे से लक्षण चुनें या नाम लिखकर खोजें।'
                  : 'Tap any symptom that matches how you feel, or search by name.'}
              </p>
            </div>

            {/* Beginner-friendly common symptom quick picks */}
            <div className="space-y-2">
              <p className="text-xs font-medium text-[#3c524e]">
                {lang === 'hi' ? 'सामान्य लक्षण (चुनने के लिए टैप करें)' : 'Common symptoms (tap to add)'}
              </p>
              <div className="flex flex-wrap gap-2">
                {COMMON_IDS.filter((cid) => symptomMap.has(cid)).map((cid) => {
                  const sym = symptomMap.get(cid)!;
                  const active = selectedSymptoms.includes(cid);
                  return (
                    <button
                      key={cid}
                      type="button"
                      aria-pressed={active}
                      onClick={() => toggleSymptom(cid)}
                      className={`min-h-[38px] px-3.5 rounded-xl text-xs font-medium border transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                        active
                          ? 'bg-[#0f766e] border-[#0f766e] text-white'
                          : 'bg-[#f4faf7] border-[#cde0d9] text-[#142421] hover:bg-[#e3f3ee]'
                      }`}
                    >
                      {lang === 'hi' ? sym.label_hi : sym.label_en}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Selected removable chips */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs font-medium text-[#4b615d]">
                <span>{COPY.wizard.selectedLabel[lang]}</span>
                <span className="font-mono-num">
                  {selectedSymptoms.length} / {MAX_SYMPTOMS}
                </span>
              </div>
              {selectedSymptoms.length === 0 ? (
                <p className="text-sm text-[#5f7672] py-2">{COPY.wizard.emptySelected[lang]}</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {selectedSymptoms.map((id) => {
                    const sym = symptomMap.get(id);
                    return (
                      <button
                        key={id}
                        type="button"
                        onClick={() => toggleSymptom(id)}
                        className="min-h-[38px] pl-3.5 pr-2.5 py-1.5 rounded-full bg-[#e3f3ee] hover:bg-[#d1ece3] border border-[#b7ddd0] text-[#0d4d47] text-xs sm:text-sm font-medium inline-flex items-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e]"
                        aria-label={`Remove ${sym?.label_en || id}`}
                      >
                        <span>{lang === 'hi' ? sym?.label_hi || id : sym?.label_en || id}</span>
                        <X className="w-3.5 h-3.5 shrink-0" />
                      </button>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Unsupported custom symptom warning */}
            {unsupportedTerms.length > 0 && (
              <div className="rounded-2xl bg-[#fffbeb] border border-[#f5d07a] p-4 space-y-2 text-sm text-[#7c3b06]">
                <div className="flex items-start gap-2 font-medium">
                  <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
                  <span>{COPY.wizard.unsupportedWarn[lang]}</span>
                </div>
                <div className="flex flex-wrap gap-2 pl-6">
                  {unsupportedTerms.map((term) => (
                    <button
                      key={term}
                      type="button"
                      onClick={() =>
                        onUnsupportedTermsChange(unsupportedTerms.filter((t) => t !== term))
                      }
                      className="px-3 py-1 rounded-full bg-white border border-[#f3c563] text-xs font-medium inline-flex items-center gap-1.5"
                    >
                      <span>{term}</span>
                      <X className="w-3 h-3" />
                    </button>
                  ))}
                </div>
              </div>
            )}

            {/* Search input */}
            <div className="flex flex-col sm:flex-row gap-2.5">
              <div className="relative flex-1">
                <Search className="w-4 h-4 text-[#5f7672] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && query.trim() && filteredSymptoms.length === 0) {
                      e.preventDefault();
                      handleCheckCustomTerm();
                    }
                  }}
                  placeholder={COPY.wizard.searchPlaceholder[lang]}
                  className="w-full min-h-[46px] pl-10 pr-10 rounded-2xl bg-[#f7fbf9] border border-[#c9ddd5] text-sm text-[#142421] placeholder:text-[#6b827d] focus:outline-none focus:ring-2 focus:ring-[#0f766e] focus:border-[#0f766e]"
                  aria-label="Search symptoms"
                />
                {query && (
                  <button
                    type="button"
                    onClick={() => setQuery('')}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 p-1.5 text-[#5f7672] hover:text-[#142421]"
                    aria-label="Clear search"
                  >
                    <X className="w-4 h-4" />
                  </button>
                )}
              </div>
              {query.trim() && filteredSymptoms.length === 0 && (
                <button
                  type="button"
                  onClick={handleCheckCustomTerm}
                  className="min-h-[46px] px-4 rounded-2xl bg-[#fef3c7] border border-[#f5d07a] text-[#7c3b06] text-xs font-semibold whitespace-nowrap shrink-0 hover:bg-[#fde89c]"
                >
                  {COPY.wizard.unsupportedBtn[lang]}
                </button>
              )}
            </div>

            {/* Interactive body-group filter buttons */}
            <div className="flex items-center gap-1.5 overflow-x-auto pb-1">
              {catalogue.groups.map((grp) => {
                const active = activeGroup === grp.id;
                return (
                  <button
                    key={grp.id}
                    type="button"
                    onClick={() => setActiveGroup(grp.id)}
                    className={`min-h-[36px] px-3.5 rounded-xl text-xs font-medium whitespace-nowrap shrink-0 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                      active
                        ? 'bg-[#142421] text-white'
                        : 'bg-[#eef6f2] text-[#3f5551] hover:bg-[#dfeee8]'
                    }`}
                  >
                    {lang === 'hi' ? grp.label_hi : grp.label_en}
                  </button>
                );
              })}
            </div>

            {/* Symptom catalogue grid */}
            {filteredSymptoms.length === 0 ? (
              <div className="py-8 text-center text-sm text-[#4b615d] space-y-2">
                <p>
                  {lang === 'hi'
                    ? `"${query}" से मेल खाने वाला कोई समर्थित लक्षण नहीं मिला।`
                    : `No supported symptom matches "${query}".`}
                </p>
                <p className="text-xs text-[#617874]">
                  {lang === 'hi'
                    ? 'असमर्थित लक्षणों को हम स्वतः किसी अन्य लक्षण में नहीं बदलते।'
                    : 'Unsupported terms are never silently substituted with another symptom.'}
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-[340px] overflow-y-auto pr-1">
                {filteredSymptoms.map((sym) => {
                  const selected = selectedSymptoms.includes(sym.id);
                  return (
                    <button
                      key={sym.id}
                      type="button"
                      onClick={() => toggleSymptom(sym.id)}
                      className={`min-h-[50px] px-4 py-2.5 rounded-2xl border text-left flex items-center justify-between gap-3 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                        selected
                          ? 'bg-[#e3f3ee] border-[#0f766e] text-[#0d4d47]'
                          : 'bg-[#f9fcfa] border-[#dbe8e3] text-[#142421] hover:border-[#9dc7ba] hover:bg-[#f0f8f5]'
                      }`}
                    >
                      <span className="text-sm font-medium leading-snug">
                        {lang === 'hi' ? sym.label_hi : sym.label_en}
                      </span>
                      {selected ? (
                        <Check className="w-4 h-4 text-[#0f766e] shrink-0" />
                      ) : (
                        <Plus className="w-4 h-4 text-[#6d857f] shrink-0" />
                      )}
                    </button>
                  );
                })}
              </div>
            )}
          </div>
        )}

        {/* STEP 2 — Context Fields (highlighted simple questions) */}
        {step === 2 && (
          <div className="space-y-5">
            <div className="space-y-1">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-[#142421]">
                {lang === 'hi' ? '3 संक्षिप्त प्रश्न' : '3 quick context questions'}
              </h1>
              <p className="text-xs sm:text-sm text-[#3c524e]">
                {lang === 'hi'
                  ? 'केवल सुरक्षा जांच और बेहतर सारांश के लिए।'
                  : 'Used only for safety checks and clearer guidance.'}
              </p>
            </div>

            {/* Q1 Age band */}
            <fieldset className="rounded-2xl bg-[#f3faf7] border border-[#cde0d9] p-4 sm:p-5 space-y-3">
              <div className="space-y-0.5">
                <p className="text-xs font-semibold font-mono-num text-[#0f766e]">
                  {lang === 'hi' ? 'प्रश्न 1 / 3' : 'Question 1 of 3'}
                </p>
                <legend className="text-base sm:text-lg font-bold text-[#142421]">
                  {lang === 'hi' ? 'आयु वर्ग क्या है?' : 'How old is the person?'}
                </legend>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {catalogue.age_bands.map((band) => {
                  const active = context.age_band === band;
                  return (
                    <button
                      key={band}
                      type="button"
                      aria-pressed={active}
                      onClick={() => onContextChange({ ...context, age_band: band })}
                      className={`min-h-[46px] px-3 py-2 rounded-xl border text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                        active
                          ? 'bg-[#0f766e] border-[#0f766e] text-white'
                          : 'bg-white border-[#c8dcd4] text-[#142421] hover:bg-[#e8f4ef]'
                      }`}
                    >
                      {AGE_BAND_LABELS[band]?.[lang] || band}
                    </button>
                  );
                })}
              </div>
            </fieldset>

            {/* Q2 Duration */}
            <fieldset className="rounded-2xl bg-[#f3faf7] border border-[#cde0d9] p-4 sm:p-5 space-y-3">
              <div className="space-y-0.5">
                <p className="text-xs font-semibold font-mono-num text-[#0f766e]">
                  {lang === 'hi' ? 'प्रश्न 2 / 3' : 'Question 2 of 3'}
                </p>
                <legend className="text-base sm:text-lg font-bold text-[#142421]">
                  {COPY.wizard.durationLabel[lang]}
                </legend>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                {catalogue.durations.map((dur) => {
                  const active = context.duration === dur;
                  return (
                    <button
                      key={dur}
                      type="button"
                      aria-pressed={active}
                      onClick={() => onContextChange({ ...context, duration: dur })}
                      className={`min-h-[46px] px-3 py-2 rounded-xl border text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                        active
                          ? 'bg-[#0f766e] border-[#0f766e] text-white'
                          : 'bg-white border-[#c8dcd4] text-[#142421] hover:bg-[#e8f4ef]'
                      }`}
                    >
                      {DURATION_LABELS[dur]?.[lang] || dur}
                    </button>
                  );
                })}
              </div>
            </fieldset>

            {/* Q3 Severity */}
            <fieldset className="rounded-2xl bg-[#f3faf7] border border-[#cde0d9] p-4 sm:p-5 space-y-3">
              <div className="space-y-0.5">
                <p className="text-xs font-semibold font-mono-num text-[#0f766e]">
                  {lang === 'hi' ? 'प्रश्न 3 / 3' : 'Question 3 of 3'}
                </p>
                <legend className="text-base sm:text-lg font-bold text-[#142421]">
                  {COPY.wizard.severityLabel[lang]}
                </legend>
              </div>
              <div className="space-y-2">
                {catalogue.severities.map((sev) => {
                  const active = context.severity === sev;
                  return (
                    <button
                      key={sev}
                      type="button"
                      aria-pressed={active}
                      onClick={() => onContextChange({ ...context, severity: sev })}
                      className={`w-full min-h-[48px] px-4 py-2.5 rounded-xl border text-left text-sm font-medium flex items-center justify-between transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                        active
                          ? sev === 'severe'
                            ? 'bg-[#b91c1c] border-[#b91c1c] text-white'
                            : 'bg-[#0f766e] border-[#0f766e] text-white'
                          : 'bg-white border-[#c8dcd4] text-[#142421] hover:bg-[#e8f4ef]'
                      }`}
                    >
                      <span>{SEVERITY_LABELS[sev]?.[lang] || sev}</span>
                      {active && <Check className="w-4 h-4 shrink-0" />}
                    </button>
                  );
                })}
              </div>
            </fieldset>
          </div>
        )}

        {/* STEP 3 — Dynamic Follow-up Questions (highlighted cards) */}
        {step === 3 && (
          <div className="space-y-5">
            <div className="space-y-1">
              <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-[#142421]">
                {COPY.wizard.step3Heading[lang]}
              </h1>
              <p className="text-xs sm:text-sm text-[#3c524e]">
                {lang === 'hi'
                  ? 'आपके चुने लक्षणों के आधार पर चेतावनी संकेतों की जांच।'
                  : 'Quick safety checks tailored to the symptoms you picked.'}
              </p>
            </div>

            {loadingFollowUps ? (
              <div className="py-10 flex items-center justify-center gap-2 text-sm text-[#3c524e]">
                <Loader2 className="w-4 h-4 animate-spin text-[#0f766e]" />
                <span>{lang === 'hi' ? 'प्रश्न लोड हो रहे हैं...' : 'Loading questions...'}</span>
              </div>
            ) : followUps.length === 0 ? (
              <div className="py-8 rounded-2xl bg-[#f3faf7] border border-[#cde0d9] text-center text-sm text-[#3c524e]">
                {COPY.wizard.noFollowUps[lang]}
              </div>
            ) : (
              <div className="space-y-4">
                {followUps.map((q, qIdx) => (
                  <fieldset
                    key={q.id}
                    className="rounded-2xl bg-[#f3faf7] border border-[#cde0d9] p-4 sm:p-5 space-y-3"
                  >
                    <div className="space-y-1">
                      <p className="text-xs font-semibold font-mono-num text-[#0f766e]">
                        {lang === 'hi'
                          ? `प्रश्न ${qIdx + 1} / ${followUps.length}`
                          : `Question ${qIdx + 1} of ${followUps.length}`}
                      </p>
                      <legend className="text-base sm:text-lg font-bold text-[#142421] leading-snug">
                        {lang === 'hi' ? q.question_hi : q.question_en}
                      </legend>
                      <p className="text-xs text-[#3c524e]">
                        {lang === 'hi' ? q.helper_hi : q.helper_en}
                      </p>
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      {q.options.map((opt) => {
                        const chosen = followUpAnswers[q.id] === opt.value;
                        return (
                          <button
                            key={opt.value}
                            type="button"
                            aria-pressed={chosen}
                            onClick={() =>
                              onFollowUpAnswersChange({
                                ...followUpAnswers,
                                [q.id]: opt.value,
                              })
                            }
                            className={`min-h-[46px] px-4 py-2.5 rounded-xl border text-left text-sm font-medium flex items-center justify-between gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                              chosen
                                ? 'bg-[#0f766e] border-[#0f766e] text-white'
                                : 'bg-white border-[#c8dcd4] text-[#142421] hover:bg-[#e8f4ef]'
                            }`}
                          >
                            <span>{lang === 'hi' ? opt.label_hi : opt.label_en}</span>
                            {chosen && <Check className="w-4 h-4 shrink-0" />}
                          </button>
                        );
                      })}
                    </div>
                  </fieldset>
                ))}
              </div>
            )}
          </div>
        )}

        {/* STEP 4 — Review & Submit */}
        {step === 4 && (
          <div className="space-y-6">
            <div className="space-y-1.5">
              <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#142421]">
                {COPY.wizard.step4Heading[lang]}
              </h1>
              <p className="text-sm text-[#4b615d]">{COPY.wizard.step4Sub[lang]}</p>
            </div>

            <div className="divide-y divide-[#e1ece8] text-sm">
              <div className="py-4 flex items-start justify-between gap-4">
                <div className="space-y-1.5">
                  <p className="text-xs font-medium text-[#5b716d]">
                    {COPY.wizard.selectedLabel[lang]} ({selectedSymptoms.length})
                  </p>
                  <p className="text-[#142421] font-medium leading-relaxed">
                    {selectedSymptoms.length > 0
                      ? selectedSymptoms
                          .map((id) =>
                            lang === 'hi'
                              ? symptomMap.get(id)?.label_hi || id
                              : symptomMap.get(id)?.label_en || id
                          )
                          .join(' · ')
                      : lang === 'hi'
                        ? 'कोई समर्थित लक्षण नहीं चुना गया'
                        : 'No supported symptoms selected'}
                  </p>
                  {unsupportedTerms.length > 0 && (
                    <p className="text-xs text-[#92400e]">
                      {lang === 'hi' ? 'असमर्थित शब्द: ' : 'Unsupported terms: '}
                      {unsupportedTerms.join(', ')}
                    </p>
                  )}
                </div>
                <button
                  type="button"
                  onClick={() => setStep(1)}
                  className="text-xs font-semibold text-[#0f766e] hover:underline whitespace-nowrap shrink-0"
                >
                  {COPY.wizard.edit[lang]}
                </button>
              </div>

              <div className="py-4 flex items-start justify-between gap-4">
                <div className="space-y-1">
                  <p className="text-xs font-medium text-[#5b716d]">
                    {lang === 'hi' ? 'संदर्भ विवरण' : 'Context'}
                  </p>
                  <p className="text-[#142421] font-medium">
                    {AGE_BAND_LABELS[context.age_band]?.[lang] || context.age_band} ·{' '}
                    {DURATION_LABELS[context.duration]?.[lang] || context.duration} ·{' '}
                    {SEVERITY_LABELS[context.severity]?.[lang] || context.severity}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  className="text-xs font-semibold text-[#0f766e] hover:underline whitespace-nowrap shrink-0"
                >
                  {COPY.wizard.edit[lang]}
                </button>
              </div>

              {Object.keys(followUpAnswers).length > 0 && (
                <div className="py-4 flex items-start justify-between gap-4">
                  <div className="space-y-1.5">
                    <p className="text-xs font-medium text-[#5b716d]">
                      {lang === 'hi' ? 'अनुवर्ती उत्तर' : 'Follow-up responses'}
                    </p>
                    <ul className="space-y-1 text-[#142421]">
                      {Object.entries(followUpAnswers).map(([qid, val]) => {
                        const q = catalogue.follow_up_questions.find((item) => item.id === qid);
                        const opt = q?.options.find((o) => o.value === val);
                        return (
                          <li key={qid} className="text-xs sm:text-sm">
                            <span className="text-[#4b615d]">
                              {lang === 'hi' ? q?.question_hi : q?.question_en}:
                            </span>{' '}
                            <span className="font-medium">
                              {lang === 'hi' ? opt?.label_hi || val : opt?.label_en || val}
                            </span>
                          </li>
                        );
                      })}
                    </ul>
                  </div>
                  <button
                    type="button"
                    onClick={() => setStep(3)}
                    className="text-xs font-semibold text-[#0f766e] hover:underline whitespace-nowrap shrink-0"
                  >
                    {COPY.wizard.edit[lang]}
                  </button>
                </div>
              )}
            </div>

            <label className="flex items-start gap-3 p-4 rounded-2xl bg-[#f4faf7] border border-[#cde0d9] text-xs sm:text-sm text-[#283e3a] cursor-pointer leading-relaxed">
              <input
                type="checkbox"
                checked={formConsent}
                onChange={(e) => {
                  setFormConsent(e.target.checked);
                  if (e.target.checked) setValidationError(null);
                }}
                className="mt-1 w-4 h-4 accent-[#0f766e] rounded shrink-0"
              />
              <span>
                {lang === 'hi'
                  ? 'मैं समझता/समझती हूँ कि यह सूचनात्मक मूल्यांकन है (चिकित्सीय निदान नहीं) और मेरे उत्तर बिना मेरी अलग सहमति के सहेजे नहीं जाएंगे।'
                  : 'I understand this is an informational check (not a medical diagnosis) and consent to processing these inputs for my summary. Nothing is stored unless I sign in and opt in.'}
              </span>
            </label>
          </div>
        )}

        {/* Inline validation / API error */}
        {(validationError || submitError) && (
          <div
            role="alert"
            aria-live="assertive"
            className="rounded-2xl bg-[#fef2f2] border border-[#f5bcbc] px-4 py-3 text-sm text-[#991b1b] flex items-start gap-2.5"
          >
            <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
            <span>{validationError || submitError}</span>
          </div>
        )}

        {/* Navigation controls */}
        <div className="pt-4 border-t border-[#e1ece8] flex items-center justify-between gap-3">
          {step > 1 ? (
            <button
              type="button"
              onClick={() => {
                setValidationError(null);
                setStep((prev) => (prev - 1) as 1 | 2 | 3 | 4);
              }}
              className="min-h-[46px] px-5 rounded-2xl border border-[#cde0d9] text-[#142421] hover:bg-[#f0f7f4] text-sm font-medium inline-flex items-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e]"
            >
              <ArrowLeft className="w-4 h-4" />
              <span>{COPY.wizard.back[lang]}</span>
            </button>
          ) : (
            <div />
          )}

          {step < 4 ? (
            <button
              type="button"
              onClick={goNext}
              className="min-h-[46px] px-6 rounded-2xl bg-[#0f766e] hover:bg-[#0d655e] text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#0f766e]"
            >
              <span>{COPY.wizard.next[lang]}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              type="button"
              onClick={() => {
                if (!formConsent) {
                  setValidationError(
                    lang === 'hi'
                      ? 'कृपया आगे बढ़ने से पहले सहमति बॉक्स चुनें।'
                      : 'Please tick the consent box above before seeing your summary.'
                  );
                  return;
                }
                onSubmit();
              }}
              className="min-h-[48px] px-7 rounded-2xl bg-[#0f766e] hover:bg-[#0d655e] text-white text-sm sm:text-base font-semibold inline-flex items-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#0f766e]"
            >
              <span>{lang === 'hi' ? 'मेरा सारांश देखें' : 'See my summary'}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          )}
        </div>
      </section>
    </div>
  );
}
