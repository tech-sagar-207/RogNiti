import { ArrowRight, BarChart3, ShieldAlert, Check } from 'lucide-react';
import { COPY } from '../i18n/translations';
import type { Language } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface WelcomeViewProps {
  lang: Language;
  onLangChange: (lang: Language) => void;
  onStart: () => void;
  onOpenModels: () => void;
}

export function WelcomeView({ lang, onLangChange, onStart, onOpenModels }: WelcomeViewProps) {
  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 pt-6 pb-24 md:pb-14 space-y-10">
      {/* Subtle workspace toolbar row for bilingual toggle */}
      <div className="flex items-center justify-between gap-4">
        <p className="text-xs sm:text-sm text-[#4b615d]">{COPY.welcome.eyebrow[lang]}</p>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {/* Balanced 2-column hero split */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-stretch">
        <div className="lg:col-span-7 flex flex-col justify-center space-y-6">
          <h1 className="text-3xl sm:text-4xl lg:text-[2.75rem] font-bold tracking-tight text-[#142421] leading-[1.15] text-balance">
            {COPY.welcome.title[lang]}
          </h1>
          <p className="text-base sm:text-[1.0625rem] text-[#4b615d] leading-relaxed max-w-2xl">
            {COPY.welcome.subtitle[lang]}
          </p>

          <div className="flex flex-wrap items-center gap-3 pt-1">
            <button
              type="button"
              onClick={onStart}
              className="min-h-[48px] px-6 py-3 rounded-2xl bg-[#0f766e] hover:bg-[#0d655e] active:scale-[0.98] text-white text-sm sm:text-base font-semibold inline-flex items-center gap-2 transition-all whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#0f766e]"
            >
              <span>{COPY.welcome.startCta[lang]}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
            <button
              type="button"
              onClick={onOpenModels}
              className="min-h-[48px] px-5 py-3 rounded-2xl bg-white hover:bg-[#eef6f2] border border-[#cde0d9] text-[#142421] text-sm sm:text-base font-medium inline-flex items-center gap-2 transition-colors whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e]"
            >
              <BarChart3 className="w-4 h-4 text-[#0f766e]" />
              <span>{COPY.welcome.secondaryCta[lang]}</span>
            </button>
          </div>

          {/* Emergency guidance line */}
          <div className="flex items-start gap-2.5 pt-2 text-xs sm:text-sm text-[#8a2323]">
            <ShieldAlert className="w-4 h-4 mt-0.5 shrink-0" />
            <span>{COPY.welcome.emergencyQuick[lang]}</span>
          </div>
        </div>

        {/* Calm notice card inspired by reference hierarchy */}
        <div className="lg:col-span-5 bg-white rounded-3xl border border-[#d8e6e0] p-6 sm:p-7 flex flex-col justify-between gap-6">
          {/* Minimal abstract wellness visual — calm, non-diagnostic */}
          <div className="flex items-center justify-center rounded-2xl bg-[#ecf6f2] py-7">
            <svg
              width="128"
              height="88"
              viewBox="0 0 128 88"
              fill="none"
              role="img"
              aria-label="Calm health guidance emblem"
            >
              <circle cx="64" cy="44" r="38" fill="#d3ede4" />
              <circle cx="64" cy="44" r="26" fill="#0f766e" fillOpacity="0.14" />
              <circle cx="64" cy="44" r="18" fill="#0f766e" />
              <path
                d="M52 44h6l3.2-7.5L65 51.5l3.8-10 2.6 2.5H76"
                stroke="#ffffff"
                strokeWidth="2.4"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          </div>

          <div className="space-y-3.5">
            <h2 className="text-base font-semibold text-[#142421]">
              {COPY.welcome.noticeTitle[lang]}
            </h2>
            <ul className="space-y-2.5 text-sm text-[#425854] leading-relaxed">
              {COPY.welcome.noticePoints[lang].map((pt, i) => (
                <li key={i} className="flex items-start gap-2.5">
                  <Check className="w-4 h-4 text-[#0f766e] mt-1 shrink-0" />
                  <span>{pt}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>

      {/* Simple 3-step how-it-works strip */}
      <div className="pt-5 border-t border-[#d8e6e0] grid grid-cols-1 md:grid-cols-3 gap-6">
        {[
          {
            n: 'Step 1',
            t_en: 'Pick your symptoms',
            t_hi: 'अपने लक्षण चुनें',
            d_en: 'Tap common options or search in English or Hindi.',
            d_hi: 'सामान्य विकल्प चुनें या नाम से खोजें।',
          },
          {
            n: 'Step 2',
            t_en: 'Answer 3–7 quick questions',
            t_hi: 'कुछ संक्षिप्त उत्तर दें',
            d_en: 'Simple duration, severity, and safety check questions.',
            d_hi: 'अवधि, गंभीरता और सुरक्षा से जुड़े सरल प्रश्न।',
          },
          {
            n: 'Step 3',
            t_en: 'See clear next steps',
            t_hi: 'सरल अगले कदम देखें',
            d_en: 'Possible category, specialist suggestion, and PDF summary.',
            d_hi: 'संभावित पैटर्न, विशेषज्ञ सुझाव और PDF रिपोर्ट।',
          },
        ].map((step) => (
          <div key={step.n} className="space-y-1">
            <p className="text-xs font-semibold font-mono-num text-[#0f766e]">{step.n}</p>
            <h3 className="text-base font-bold text-[#142421]">
              {lang === 'hi' ? step.t_hi : step.t_en}
            </h3>
            <p className="text-sm text-[#3c524e] leading-relaxed">
              {lang === 'hi' ? step.d_hi : step.d_en}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
