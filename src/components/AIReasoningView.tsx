import {
  AlertTriangle,
  ArrowLeft,
  CheckCircle2,
  GitBranch,
  Info,
} from 'lucide-react';
import { COPY } from '../i18n/translations';
import type { AssessmentResponse, Language } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface AIReasoningViewProps {
  result: AssessmentResponse;
  lang: Language;
  onLangChange: (lang: Language) => void;
  onBack: () => void;
}

export function AIReasoningView({ result, lang, onLangChange, onBack }: AIReasoningViewProps) {
  const pred = result.prediction;
  if (!pred) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-16 text-center space-y-4">
        <p className="text-sm text-[#4b615d]">
          {lang === 'hi'
            ? 'इस मूल्यांकन के लिए मॉडल तर्क उपलब्ध नहीं है।'
            : 'Model reasoning is not available for this assessment.'}
        </p>
        <button
          type="button"
          onClick={onBack}
          className="px-4 py-2 rounded-xl bg-[#0f766e] text-white text-sm font-semibold"
        >
          {COPY.reasoning.backToResult[lang]}
        </button>
      </div>
    );
  }

  const rf = pred.models.random_forest;
  const dt = pred.models.decision_tree;
  const maxDelta = Math.max(
    0.05,
    ...rf.local_signals.map((s) => Math.abs(s.model_reliance_delta))
  );

  const agreeLabel = COPY.reasoning[pred.agreement_status][lang];
  const isDisagree = pred.agreement_status === 'disagree';
  const isPartial = pred.agreement_status === 'partial_agree';

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-6">
      {/* Top toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="min-h-[40px] text-sm font-medium text-[#0f766e] hover:underline inline-flex items-center gap-1.5"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>{COPY.reasoning.backToResult[lang]}</span>
        </button>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {/* Header */}
      <div className="space-y-1.5">
        <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#142421]">
          {COPY.reasoning.title[lang]}
        </h1>
        <p className="text-sm sm:text-base text-[#4b615d]">{COPY.reasoning.subtitle[lang]}</p>
        <p className="text-xs font-mono-num text-[#617874] pt-0.5">
          {pred.model_version} · Dataset {pred.dataset_version} · {result.input.symptom_ids.length}{' '}
          {lang === 'hi' ? 'लक्षण जांचे गए' : 'input signals analyzed'}
        </p>
      </div>

      {/* Dual-Model Agreement Card */}
      <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-5">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="space-y-1">
            <h2 className="text-base font-semibold text-[#142421]">
              {COPY.reasoning.agreementTitle[lang]}
            </h2>
            <p className="text-xs text-[#5b716d]">{COPY.reasoning.agreeCaveat[lang]}</p>
          </div>
          <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold ${
              isDisagree
                ? 'bg-[#fef2f2] text-[#991b1b]'
                : isPartial
                  ? 'bg-[#fef3c7] text-[#92400e]'
                  : 'bg-[#e3f3ee] text-[#0d5952]'
            }`}
          >
            {isDisagree || isPartial ? (
              <AlertTriangle className="w-3.5 h-3.5" />
            ) : (
              <CheckCircle2 className="w-3.5 h-3.5" />
            )}
            <span>{agreeLabel}</span>
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="rounded-2xl bg-[#f6fbf9] border border-[#dcebe5] p-4 space-y-2">
            <p className="text-xs text-[#5b716d]">Random Forest Classifier (Ensemble)</p>
            <p className="text-base font-bold text-[#142421]">{rf.top_label}</p>
            <div className="space-y-1.5 pt-2 border-t border-[#e0ece8]">
              {rf.top_candidates.map((cand) => (
                <div key={cand.condition} className="flex items-center justify-between gap-2 text-xs">
                  <span className="text-[#3f5551] truncate">{cand.condition}</span>
                  <span className="font-mono-num text-[#142421] font-medium shrink-0">
                    {cand.raw_score.toFixed(2)}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-2xl bg-[#f6fbf9] border border-[#dcebe5] p-4 space-y-2">
            <p className="text-xs text-[#5b716d]">Decision Tree Classifier (Baseline)</p>
            <p className="text-base font-bold text-[#142421]">{dt.top_label}</p>
            <div className="space-y-1.5 pt-2 border-t border-[#e0ece8]">
              {dt.top_candidates.map((cand) => (
                <div key={cand.condition} className="flex items-center justify-between gap-2 text-xs">
                  <span className="text-[#3f5551] truncate">{cand.condition}</span>
                  <span className="font-mono-num text-[#142421] font-medium shrink-0">
                    {cand.raw_score.toFixed(2)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Honest non-probability caveat */}
        <div className="rounded-2xl bg-[#eef6f2] px-4 py-3 flex items-start gap-2.5 text-xs sm:text-sm text-[#354c48] leading-relaxed">
          <Info className="w-4 h-4 text-[#0f766e] mt-0.5 shrink-0" />
          <div>
            <span className="font-semibold text-[#142421]">{COPY.reasoning.scoreCaveatTitle[lang]}: </span>
            {lang === 'hi' ? pred.uncertainty_note_hi : pred.uncertainty_note_en}
          </div>
        </div>
      </section>

      {/* Random Forest Local Signal Reliance — inspired by reference signal rows */}
      <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-5">
        <div className="space-y-1">
          <h2 className="text-base font-semibold text-[#142421]">
            {COPY.reasoning.signalsTitle[lang]}
          </h2>
          <p className="text-xs sm:text-sm text-[#4b615d] leading-relaxed">
            {COPY.reasoning.signalsSub[lang]}
          </p>
        </div>

        <div className="space-y-3 divide-y divide-[#e6efeb]">
          {rf.local_signals.map((sig) => {
            const pct = Math.min(100, Math.round((Math.abs(sig.model_reliance_delta) / maxDelta) * 100));
            const signed = `${sig.model_reliance_delta >= 0 ? '+' : ''}${sig.model_reliance_delta.toFixed(3)}`;
            const dirLabel =
              sig.direction === 'supports'
                ? lang === 'hi'
                  ? 'समर्थन'
                  : 'Supports'
                : sig.direction === 'opposes'
                  ? lang === 'hi'
                    ? 'विरोधी'
                    : 'Opposes'
                  : lang === 'hi'
                    ? 'तटस्थ'
                    : 'Neutral';

            return (
              <div key={sig.symptom_id} className="pt-3 first:pt-0 space-y-1.5">
                <div className="flex items-center justify-between gap-4 text-sm">
                  <span className="font-medium text-[#142421]">
                    {lang === 'hi' ? sig.label_hi : sig.label_en}
                  </span>
                  <div className="flex items-center gap-2 shrink-0 text-xs">
                    <span
                      className={`font-medium ${
                        sig.direction === 'supports'
                          ? 'text-[#0f766e]'
                          : sig.direction === 'opposes'
                            ? 'text-[#b45309]'
                            : 'text-[#617874]'
                      }`}
                    >
                      {dirLabel}
                    </span>
                    <span className="font-mono-num text-[#142421]">{signed}</span>
                  </div>
                </div>
                <div className="h-2 w-full rounded-full bg-[#eaf3ef] overflow-hidden">
                  <div
                    className={`h-full rounded-full ${
                      sig.direction === 'supports'
                        ? 'bg-[#0f766e]'
                        : sig.direction === 'opposes'
                          ? 'bg-[#d97706]'
                          : 'bg-[#94a3b8]'
                    }`}
                    style={{ width: `${Math.max(4, pct)}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>

        <p className="text-xs text-[#5b716d]">
          {lang === 'hi' ? pred.causation_note_hi : pred.causation_note_en}
        </p>
      </section>

      {/* Decision Tree Readable Path */}
      <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-4">
        <div className="flex items-start gap-3">
          <div className="w-9 h-9 rounded-xl bg-[#e3f3ee] text-[#0f766e] flex items-center justify-center shrink-0">
            <GitBranch className="w-4 h-4" />
          </div>
          <div className="space-y-1">
            <h2 className="text-base font-semibold text-[#142421]">
              {COPY.reasoning.dtPathTitle[lang]}
            </h2>
            <p className="text-xs sm:text-sm text-[#4b615d]">{COPY.reasoning.dtPathSub[lang]}</p>
          </div>
        </div>

        <ol className="space-y-2.5 pt-1">
          {dt.decision_path.map((step) => (
            <li
              key={step.step}
              className={`rounded-2xl px-4 py-3 text-sm flex items-start justify-between gap-3 border ${
                step.type === 'leaf'
                  ? 'bg-[#e3f3ee] border-[#b7ddd0] text-[#0d4d47] font-medium'
                  : 'bg-[#f8fcfa] border-[#e2ece8] text-[#142421]'
              }`}
            >
              <div className="flex items-start gap-3">
                <span className="font-mono-num text-xs font-semibold text-[#0f766e] mt-0.5 shrink-0">
                  {step.step}.
                </span>
                <span>{lang === 'hi' ? step.summary_hi : step.summary_en}</span>
              </div>
              {step.samples !== undefined && (
                <span className="text-[11px] font-mono-num text-[#5b716d] whitespace-nowrap shrink-0">
                  n={step.samples}
                </span>
              )}
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
