import {
  Activity,
  BarChart3,
  Clock,
  ShieldCheck,
} from 'lucide-react';
import { COPY } from '../i18n/translations';
import type { AppView, Language } from '../types/rogniti';

interface TopNavProps {
  currentView: AppView;
  lang: Language;
  onNavigate: (view: AppView) => void;
  onStartNew: () => void;
}

export function TopNav({ currentView, lang, onNavigate, onStartNew }: TopNavProps) {
  const navItems: Array<{ id: AppView; label: string; icon: typeof Activity }> = [
    { id: 'assess', label: COPY.nav.assess[lang], icon: Activity },
    { id: 'models', label: COPY.nav.models[lang], icon: BarChart3 },
    { id: 'history', label: COPY.nav.history[lang], icon: Clock },
    { id: 'safety', label: COPY.nav.safety[lang], icon: ShieldCheck },
  ];

  const isNavActive = (id: AppView) => {
    if (id === 'assess' && (currentView === 'welcome' || currentView === 'assess' || currentView === 'result' || currentView === 'reasoning')) {
      return true;
    }
    return currentView === id;
  };

  return (
    <>
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:px-4 focus:py-2 focus:rounded-xl focus:bg-[#0f766e] focus:text-white focus:text-sm focus:font-semibold"
      >
        Skip to main content
      </a>

      {/* Desktop & Mobile Top Header — Strict 3-zone contract on desktop */}
      <header className="sticky top-0 z-30 h-14 bg-[#f3f9f6]/95 backdrop-blur-md border-b border-[#d8e6e0]">
        <div className="max-w-6xl mx-auto h-full px-4 sm:px-6 flex items-center justify-between gap-8">
          {/* Zone 1: Single text element wordmark */}
          <button
            type="button"
            onClick={() => onNavigate('welcome')}
            className="text-lg font-bold tracking-tight text-[#142421] whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] rounded-md px-1"
          >
            RogNiti
          </button>

          {/* Zone 2: 4 clean single-line text navigation links */}
          <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-[#3c524e]" aria-label="Primary navigation">
            {navItems.map((item) => {
              const active = isNavActive(item.id);
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => onNavigate(item.id)}
                  className={`py-1 whitespace-nowrap shrink-0 transition-colors border-b-2 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] rounded-sm ${
                    active
                      ? 'text-[#0f766e] border-[#0f766e]'
                      : 'border-transparent hover:text-[#142421] hover:border-[#b7d1c8]'
                  }`}
                >
                  {item.label}
                </button>
              );
            })}
          </nav>

          {/* Zone 3: 1 primary action */}
          <div className="flex items-center shrink-0">
            <button
              type="button"
              onClick={onStartNew}
              className="px-4 py-2 text-xs sm:text-sm font-semibold text-white bg-[#0f766e] hover:bg-[#0d655e] active:scale-[0.98] rounded-xl transition-all whitespace-nowrap shrink-0 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#0f766e]"
            >
              {COPY.nav.startCheck[lang]}
            </button>
          </div>
        </div>
      </header>

      {/* Mobile Fixed Bottom Tab Bar (compact 60px, well under 15% cap with top bar) */}
      <nav
        className="md:hidden fixed bottom-0 left-0 right-0 z-40 h-15 bg-white/95 backdrop-blur-md border-t border-[#d8e6e0] grid grid-cols-4 items-center"
        aria-label="Mobile navigation"
      >
        {navItems.map((item) => {
          const Icon = item.icon;
          const active = isNavActive(item.id);
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onNavigate(item.id)}
              className={`min-h-[44px] flex flex-col items-center justify-center gap-0.5 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-[#0f766e] ${
                active ? 'text-[#0f766e]' : 'text-[#5b716d]'
              }`}
            >
              <Icon className="w-5 h-5" strokeWidth={active ? 2.2 : 1.75} />
              <span className="text-[10px] font-medium truncate max-w-[82px]">{item.label}</span>
            </button>
          );
        })}
      </nav>
    </>
  );
}
