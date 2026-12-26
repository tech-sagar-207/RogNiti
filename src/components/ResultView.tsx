import { useState } from 'react';
import {
  AlertTriangle,
  BookmarkCheck,
  Brain,
  Check,
  ChevronRight,
  Download,
  Home,
  HelpCircle,
  Loader2,
  PhoneCall,
  Printer,
  RotateCcw,
  ShieldAlert,
  ShieldCheck,
  Stethoscope,
} from 'lucide-react';
import {
  AGE_BAND_LABELS,
  COPY,
  DURATION_LABELS,
  SHORT_SEVERITY_LABELS,
} from '../i18n/translations';
import type { AssessmentResponse, Language } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface ResultViewProps {
  result: AssessmentResponse;
  lang: Language;
  authToken: string | null;
  onLangChange: (lang: Language) => void;
  onOpenReasoning: () => void;
  onEditInputs: () => void;
  onStartNew: () => void;
  onSavedToHistory: () => void;
  onOpenHistory: () => void;
}

export function ResultView({
  result,
  lang,
  authToken,
  onLangChange,
  onOpenReasoning,
  onEditInputs,
  onStartNew,
  onSavedToHistory,
  onOpenHistory,
}: ResultViewProps) {
  const [pdfBusy, setPdfBusy] = useState(false);
  const [pdfError, setPdfError] = useState<string | null>(null);
  const [consentChecked, setConsentChecked] = useState(false);
  const [savingHistory, setSavingHistory] = useState(false);
  const [savedHistory, setSavedHistory] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);

  const isEmergency = result.safety.emergency_triggered;
  const isInconclusive = result.status === 'inconclusive' || result.status === 'unsupported' || Boolean(result.prediction?.inconclusive);
  const isCaution = !isEmergency && result.safety.urgency_level === 'caution';

  const handleDownloadPdf = async () => {
    setPdfBusy(true);
    setPdfError(null);
    try {
      const res = await fetch('/api/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ assessment: result, language: lang }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.error || 'Could not generate PDF report.');
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `RogNiti-Assessment-Summary-${lang}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setPdfError(
        err instanceof Error
          ? err.message
          : lang === 'hi'
            ? 'PDF डाउनलोड करने में समस्या आई।'
            : 'Unable to generate PDF report right now. You can use Print summary below.'
      );
    } finally {
      setPdfBusy(false);
    }
  };

  const handleSaveHistory = async () => {
    if (!authToken) {
      onOpenHistory();
      return;
    }
    if (!consentChecked || savedHistory) return;
    setSavingHistory(true);
    setSaveError(null);
    try {
      const res = await fetch('/api/history', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${authToken}`,
        },
        body: JSON.stringify({ assessment: result, consent: true }),
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.error || 'Unable to save assessment.');
      }
      setSavedHistory(true);
      onSavedToHistory();
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : 'Unable to save assessment.');
    } finally {
      setSavingHistory(false);
    }
  };

  const conditionDisplay =
    lang === 'hi'
      ? result.condition_label_hi || result.prediction?.primary_possible_condition
      : result.prediction?.primary_possible_condition;

  const summaryText = lang === 'hi' ? result.summary_hi : result.summary_en;
  const nextSteps = (lang === 'hi' ? result.next_steps_hi : result.next_steps_en) || [];

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-6">
      {/* Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3 no-print">
        <button
          type="button"
          onClick={onEditInputs}
          className="text-xs sm:text-sm font-medium text-[#4b615d] hover:text-[#142421] inline-flex items-center gap-1.5"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>{COPY.result.editInputs[lang]}</span>
        </button>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {/* EMERGENCY OVERRIDE FLOW — strictly replaces routine reassurance & home care */}
      {isEmergency ? (
        <section
          role="alert"
          className="rounded-3xl bg-[#fef2f2] border border-[#dc2626]/40 p-6 sm:p-8 space-y-6"
        >
          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-2xl bg-[#dc2626] text-white flex items-center justify-center shrink-0">
              <ShieldAlert className="w-6 h-6" />
            </div>
            <div className="space-y-1.5">
              <p className="text-xs font-semibold text-[#991b1b]">
                {COPY.result.emergencyBanner[lang]}
              </p>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#7f1d1d] leading-snug">
                {lang === 'hi'
                  ? 'कृपया तुरंत आपातकालीन चिकित्सा सहायता लें।'
                  : 'Please seek emergency medical care immediately.'}
              </h1>
              <p className="text-sm text-[#7f1d1d]/90 leading-relaxed">
                {lang === 'hi'
                  ? result.safety.emergency_guidance?.general_hi
                  : result.safety.emergency_guidance?.general_en}
              </p>
            </div>
          </div>

          <div className="space-y-3 pt-2 border-t border-[#dc2626]/20">
            {result.safety.triggered_rules.map((rule) => (
              <div key={rule.id} className="bg-white rounded-2xl border border-[#f5c2c2] p-4 space-y-1.5">
                <h2 className="text-base font-semibold text-[#991b1b]">
                  {lang === 'hi' ? rule.title_hi : rule.title_en}
                </h2>
                <p className="text-sm text-[#3d2525] leading-relaxed">
                  {lang === 'hi' ? rule.reason_hi : rule.reason_en}
                </p>
                <p className="text-sm font-medium text-[#7f1d1d]">
                  {lang === 'hi' ? rule.action_hi : rule.action_en}
                </p>
              </div>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <a
              href="tel:112"
              className="min-h-[48px] px-6 rounded-2xl bg-[#b91c1c] hover:bg-[#991b1b] text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors"
            >
              <PhoneCall className="w-4 h-4" />
              <span>{lang === 'hi' ? '112 पर कॉल करें (भारत)' : 'Call 112 (Emergency)'}</span>
            </a>
            <button
              type="button"
              onClick={handleDownloadPdf}
              disabled={pdfBusy}
              className="min-h-[48px] px-5 rounded-2xl bg-white border border-[#e6b3b3] text-[#7f1d1d] text-sm font-medium inline-flex items-center gap-2 hover:bg-[#fff5f5]"
            >
              {pdfBusy ? <Loader2 className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
              <span>{COPY.result.pdfBtn[lang]}</span>
            </button>
          </div>
          {pdfError && <p className="text-xs text-[#991b1b]">{pdfError}</p>}
          <p className="text-xs text-[#7f1d1d]/80 pt-2 border-t border-[#dc2626]/20">
            {lang === 'hi'
              ? 'सुरक्षा नियमों के कारण मॉडल के सामान्य अनुमान और घरेलू देखभाल सुझाव इस स्क्रीन पर छिपाए गए हैं।'
              : 'Routine model predictions and low-urgency home-care suggestions are intentionally hidden when an emergency warning sign is triggered.'}
          </p>
        </section>
      ) : (
        <>
          {/* REFERENCE-INSPIRED PRIMARY RESULT HERO */}
          <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 sm:p-9 text-center space-y-5">
            {/* Abstract calm emblem — never claims confirmed medical clearance */}
            <div className="flex justify-center">
              <div
                className={`w-20 h-20 rounded-full flex items-center justify-center ${
                  isInconclusive
                    ? 'bg-[#eef2f5] text-[#475569]'
                    : isCaution
                      ? 'bg-[#fef3c7] text-[#b45309]'
                      : 'bg-[#dcf2ea] text-[#0f766e]'
                }`}
              >
                {isInconclusive ? (
                  <HelpCircle className="w-9 h-9" />
                ) : isCaution ? (
                  <AlertTriangle className="w-9 h-9" />
                ) : (
                  <ShieldCheck className="w-9 h-9" />
                )}
              </div>
            </div>

            {/* Explicit status label (icon + text, never color alone) */}
            <div className="flex justify-center">
              <span
                className={`inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1 rounded-full ${
                  isInconclusive
                    ? 'bg-[#f1f5f9] text-[#334155]'
                    : isCaution
                      ? 'bg-[#fef3c7] text-[#92400e]'
                      : 'bg-[#e3f3ee] text-[#0d5952]'
                }`}
              >
                {isInconclusive ? (
                  <HelpCircle className="w-3.5 h-3.5" />
                ) : isCaution ? (
                  <AlertTriangle className="w-3.5 h-3.5" />
                ) : (
                  <Check className="w-3.5 h-3.5" />
                )}
                <span>
                  {isInconclusive
                    ? COPY.result.urgencyInconclusive[lang]
                    : isCaution
                      ? COPY.result.urgencyCaution[lang]
                      : COPY.result.urgencyStandard[lang]}
                </span>
              </span>
            </div>

            {/* Careful headline */}
            <div className="space-y-2 max-w-xl mx-auto">
              {isInconclusive ? (
                <>
                  <h1 className="text-2xl sm:text-3xl font-bold text-[#142421] leading-snug text-balance">
                    {COPY.result.inconclusiveTitle[lang]}
                  </h1>
                  <p className="text-sm sm:text-base text-[#4b615d] leading-relaxed">
                    {result.status === 'unsupported'
                      ? lang === 'hi'
                        ? result.message_hi
                        : result.message_en
                      : (lang === 'hi'
                          ? result.prediction?.inconclusive_reasons_hi?.[0]
                          : result.prediction?.inconclusive_reasons_en?.[0]) ||
                        COPY.result.limitationLine[lang]}
                  </p>
                </>
              ) : (
                <>
                  <p className="text-xs sm:text-sm text-[#4b615d]">
                    {COPY.result.consistentPrefix[lang]}
                  </p>
                  <h1 className="text-2xl sm:text-3xl font-bold text-[#142421] leading-snug text-balance">
                    {conditionDisplay}
                  </h1>
                  {summaryText && (
                    <p className="text-sm sm:text-base text-[#4b615d] leading-relaxed pt-1">
                      {summaryText}
                    </p>
                  )}
                </>
              )}
            </div>

            {/* Subtle unboxed metadata line */}
            <p className="text-xs text-[#617874]">
              {AGE_BAND_LABELS[result.input.context.age_band]?.[lang]} ·{' '}
              {DURATION_LABELS[result.input.context.duration]?.[lang]} ·{' '}
              {SHORT_SEVERITY_LABELS[result.input.context.severity]?.[lang]} ·{' '}
              {result.input.symptom_ids.length}{' '}
              {lang === 'hi' ? 'लक्षण' : 'symptoms'}
            </p>

            <p className="text-xs text-[#516864] pt-3 border-t border-[#e3eeea]">
              {COPY.result.limitationLine[lang]}
            </p>
          </section>

          {/* Caution notes if present */}
          {isCaution && result.safety.caution_notes.length > 0 && (
            <section className="rounded-2xl bg-[#fffbeb] border border-[#f5d07a] p-5 space-y-2">
              <h2 className="text-sm font-semibold text-[#92400e] flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0" />
                <span>{lang === 'hi' ? 'ध्यान देने योग्य सावधानियां' : 'Why caution is advised'}</span>
              </h2>
              <ul className="space-y-1.5 text-sm text-[#7c3b06] pl-6 list-disc">
                {result.safety.caution_notes.map((c) => (
                  <li key={c.id}>{lang === 'hi' ? c.label_hi : c.label_en}</li>
                ))}
              </ul>
            </section>
          )}

          {/* Action Cards — Clean reference-inspired stacked list */}
          <div className="space-y-3">
            {/* Specialist Recommendation Card */}
            {result.specialist && (
              <section className="rounded-2xl bg-white border border-[#d8e6e0] p-5 sm:p-6 space-y-3">
                <div className="flex items-start gap-3.5">
                  <div className="w-10 h-10 rounded-xl bg-[#e3f3ee] text-[#0f766e] flex items-center justify-center shrink-0">
                    <Stethoscope className="w-5 h-5" />
                  </div>
                  <div className="space-y-1 flex-1">
                    <p className="text-xs font-medium text-[#5b716d]">
                      {COPY.result.specialistTitle[lang]}
                    </p>
                    <h2 className="text-lg font-bold text-[#142421]">
                      {lang === 'hi' ? result.specialist.specialist_hi : result.specialist.specialist_en}
                    </h2>
                    <p className="text-sm text-[#4b615d] leading-relaxed">
                      {lang === 'hi' ? result.specialist.rationale_hi : result.specialist.rationale_en}
                    </p>
                    <p className="text-xs text-[#5b716d] pt-1">
                      {lang === 'hi' ? result.specialist.primary_care_note_hi : result.specialist.primary_care_note_en}
                    </p>
                  </div>
                </div>
              </section>
            )}

            {/* Home-Care Guidance */}
            {result.specialist && (lang === 'hi' ? result.specialist.home_care_hi : result.specialist.home_care_en).length > 0 && (
              <section className="rounded-2xl bg-white border border-[#d8e6e0] p-5 sm:p-6 space-y-3">
                <div className="flex items-start gap-3.5">
                  <div className="w-10 h-10 rounded-xl bg-[#eff6f3] text-[#0f766e] flex items-center justify-center shrink-0">
                    <Home className="w-5 h-5" />
                  </div>
                  <div className="space-y-2 flex-1">
                    <div>
                      <h2 className="text-base font-semibold text-[#142421]">
                        {COPY.result.homeCareTitle[lang]}
                      </h2>
                      <p className="text-xs text-[#5b716d]">{COPY.result.homeCareSub[lang]}</p>
                    </div>
                    <ul className="space-y-1.5 text-sm text-[#354c48] leading-relaxed list-disc pl-5">
                      {(lang === 'hi' ? result.specialist.home_care_hi : result.specialist.home_care_en).map((tip, i) => (
                        <li key={i}>{tip}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </section>
            )}

            {/* Link to Separate AI Reasoning Screen */}
            {result.prediction && (
              <button
                type="button"
                onClick={onOpenReasoning}
                className="w-full rounded-2xl bg-white hover:bg-[#eef7f4] border border-[#cde0d9] p-5 sm:p-6 text-left flex items-center justify-between gap-4 transition-colors no-print focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e]"
              >
                <div className="flex items-start gap-3.5">
                  <div className="w-10 h-10 rounded-xl bg-[#e3f3ee] text-[#0f766e] flex items-center justify-center shrink-0">
                    <Brain className="w-5 h-5" />
                  </div>
                  <div className="space-y-0.5">
                    <h2 className="text-base font-semibold text-[#142421]">
                      {COPY.result.reasoningCardTitle[lang]}
                    </h2>
                    <p className="text-xs sm:text-sm text-[#4b615d]">
                      {COPY.result.reasoningCardSub[lang]}
                    </p>
                    <p className="text-xs font-mono-num text-[#617874] pt-0.5">
                      Decision Tree · Random Forest · {result.versions.model_version}
                    </p>
                  </div>
                </div>
                <ChevronRight className="w-5 h-5 text-[#0f766e] shrink-0" />
              </button>
            )}
          </div>

          {/* Recommended Next Steps */}
          {nextSteps.length > 0 && (
            <section className="rounded-2xl bg-white border border-[#d8e6e0] p-5 sm:p-6 space-y-3">
              <h2 className="text-base font-semibold text-[#142421]">
                {COPY.result.nextStepsTitle[lang]}
              </h2>
              <ol className="space-y-2.5 text-sm text-[#354c48] leading-relaxed">
                {nextSteps.map((st, idx) => (
                  <li key={idx} className="flex items-start gap-3">
                    <span className="font-mono-num text-xs font-semibold text-[#0f766e] mt-1 shrink-0">
                      {idx + 1}.
                    </span>
                    <span>{st}</span>
                  </li>
                ))}
              </ol>
            </section>
          )}
        </>
      )}

      {/* Report Export & Consent-based History Actions */}
      <section className="rounded-2xl bg-white border border-[#d8e6e0] p-5 sm:p-6 space-y-5 no-print">
        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={handleDownloadPdf}
            disabled={pdfBusy}
            className="min-h-[46px] px-5 rounded-2xl bg-[#0f766e] hover:bg-[#0d655e] text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors disabled:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#0f766e]"
          >
            {pdfBusy ? <Loader2 className="w-4 h-4 animate-spin" /> : <Download className="w-4 h-4" />}
            <span>{pdfBusy ? COPY.result.pdfGenerating[lang] : COPY.result.pdfBtn[lang]}</span>
          </button>

          <button
            type="button"
            onClick={() => window.print()}
            className="min-h-[46px] px-4 rounded-2xl border border-[#cde0d9] text-[#142421] hover:bg-[#f0f7f4] text-sm font-medium inline-flex items-center gap-2 transition-colors"
          >
            <Printer className="w-4 h-4" />
            <span>{COPY.result.printBtn[lang]}</span>
          </button>

          <button
            type="button"
            onClick={onStartNew}
            className="min-h-[46px] px-4 rounded-2xl border border-[#cde0d9] text-[#142421] hover:bg-[#f0f7f4] text-sm font-medium transition-colors"
          >
            {COPY.result.newCheck[lang]}
          </button>
        </div>

        {pdfError && <p className="text-xs text-[#991b1b]">{pdfError}</p>}

        {/* Consent-gated SQLite save */}
        <div className="pt-4 border-t border-[#e3eeea] space-y-3">
          <p className="text-sm font-semibold text-[#142421]">
            {COPY.result.saveHistoryTitle[lang]}
          </p>
          {savedHistory ? (
            <div className="inline-flex items-center gap-2 text-sm font-medium text-[#0f766e]">
              <BookmarkCheck className="w-4 h-4" />
              <span>{COPY.result.savedDone[lang]}</span>
            </div>
          ) : !authToken ? (
            <div className="flex flex-wrap items-center justify-between gap-3 text-xs sm:text-sm text-[#3c524e]">
              <span>
                {lang === 'hi'
                  ? 'निजी रूप से इतिहास सहेजने के लिए कृपया साइन इन करें या नया खाता बनाएं।'
                  : 'Sign in inside History to save this summary privately to your account.'}
              </span>
              <button
                type="button"
                onClick={onOpenHistory}
                className="min-h-[42px] px-4 rounded-xl bg-[#142421] hover:bg-[#233a35] text-white text-xs sm:text-sm font-semibold"
              >
                {lang === 'hi' ? 'साइन इन / खाता खोलें' : 'Sign in to save'}
              </button>
            </div>
          ) : (
            <>
              <label className="flex items-start gap-2.5 text-xs sm:text-sm text-[#3c524e] cursor-pointer leading-relaxed">
                <input
                  type="checkbox"
                  checked={consentChecked}
                  onChange={(e) => setConsentChecked(e.target.checked)}
                  className="mt-1 w-4 h-4 accent-[#0f766e] rounded"
                />
                <span>{COPY.result.saveHistoryConsent[lang]}</span>
              </label>
              <button
                type="button"
                disabled={!consentChecked || savingHistory}
                onClick={handleSaveHistory}
                className="min-h-[42px] px-4 rounded-xl bg-[#142421] hover:bg-[#233a35] disabled:bg-[#c8d8d2] disabled:text-[#4b615d] text-white text-xs sm:text-sm font-semibold inline-flex items-center gap-2 transition-colors"
              >
                {savingHistory && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                <span>{COPY.result.saveBtn[lang]}</span>
              </button>
              {saveError && <p className="text-xs text-[#991b1b]">{saveError}</p>}
            </>
          )}
        </div>
      </section>

      {/* Version traceability metadata */}
      <p className="text-[11px] text-[#617874] font-mono-num text-center">
        Model {result.versions.model_version} · Dataset {result.versions.dataset_version} · Safety{' '}
        {result.versions.safety_rule_version} · Mapping {result.versions.mapping_version}
      </p>
    </div>
  );
}
