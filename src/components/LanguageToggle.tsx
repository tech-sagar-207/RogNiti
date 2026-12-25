import { Globe } from 'lucide-react';
import type { Language } from '../types/rogniti';

interface LanguageToggleProps {
  lang: Language;
  onChange: (lang: Language) => void;
}

export function LanguageToggle({ lang, onChange }: LanguageToggleProps) {
  return (
    <div
      className="inline-flex items-center gap-1 p-1 rounded-xl bg-[#e7f1ec] border border-[#d2e2dc]"
      role="group"
      aria-label="Language selection"
    >
      <span className="pl-2 pr-1 text-[#4b615d]" aria-hidden="true">
        <Globe className="w-3.5 h-3.5" />
      </span>
      <button
        type="button"
        onClick={() => onChange('en')}
        className={`min-h-[34px] px-3 text-xs font-semibold rounded-lg transition-colors whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
          lang === 'en'
            ? 'bg-white text-[#142421] shadow-xs'
            : 'text-[#4b615d] hover:text-[#142421]'
        }`}
      >
        English
      </button>
      <button
        type="button"
        onClick={() => onChange('hi')}
        className={`min-h-[34px] px-3 text-xs font-semibold rounded-lg transition-colors whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
          lang === 'hi'
            ? 'bg-white text-[#142421] shadow-xs'
            : 'text-[#4b615d] hover:text-[#142421]'
        }`}
      >
        हिन्दी
      </button>
    </div>
  );
}
