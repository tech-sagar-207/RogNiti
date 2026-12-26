import { useCallback, useEffect, useState } from 'react';
import { AdminOverviewView } from './components/AdminOverviewView';
import { AIReasoningView } from './components/AIReasoningView';
import { AssessmentWizard } from './components/AssessmentWizard';
import { HistoryView } from './components/HistoryView';
import { LegalPagesView } from './components/LegalPagesView';
import { ModelComparisonView } from './components/ModelComparisonView';
import { ResultView } from './components/ResultView';
import { SafetyDataView } from './components/SafetyDataView';
import { TopNav } from './components/TopNav';
import { WelcomeView } from './components/WelcomeView';
import type {
  AppView,
  AssessmentContext,
  AssessmentResponse,
  AuthUser,
  CatalogueResponse,
  Language,
} from './types/rogniti';

const INITIAL_CONTEXT: AssessmentContext = {
  age_band: '18_39',
  duration: '1_3_days',
  severity: 'mild',
};

export default function App() {
  const [view, setView] = useState<AppView>('welcome');
  const [lang, setLang] = useState<Language>('en');

  // Auth token kept strictly in JS memory (never localStorage / sessionStorage)
  const [authToken, setAuthToken] = useState<string | null>(null);
  const [authUser, setAuthUser] = useState<AuthUser | null>(null);

  const [catalogue, setCatalogue] = useState<CatalogueResponse | null>(null);
  const [catalogueError, setCatalogueError] = useState<string | null>(null);

  const [selectedSymptoms, setSelectedSymptoms] = useState<string[]>([]);
  const [unsupportedTerms, setUnsupportedTerms] = useState<string[]>([]);
  const [context, setContext] = useState<AssessmentContext>(INITIAL_CONTEXT);
  const [followUpAnswers, setFollowUpAnswers] = useState<Record<string, string>>({});

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [result, setResult] = useState<AssessmentResponse | null>(null);
  const [historyRefresh, setHistoryRefresh] = useState(0);

  const loadCatalogue = useCallback(() => {
    setCatalogueError(null);
    fetch('/api/symptoms')
      .then(async (res) => {
        if (!res.ok) throw new Error('Unable to reach the RogNiti symptom catalogue service.');
        return res.json() as Promise<CatalogueResponse>;
      })
      .then((data) => setCatalogue(data))
      .catch((err) =>
        setCatalogueError(
          err instanceof Error
            ? err.message
            : 'Assessment service is temporarily unavailable.'
        )
      );
  }, []);

  useEffect(() => {
    loadCatalogue();
  }, [loadCatalogue]);

  const handleAuthSuccess = (token: string, user: AuthUser) => {
    setAuthToken(token);
    setAuthUser(user);
  };

  const handleLogout = () => {
    if (authToken) {
      fetch('/api/auth/logout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${authToken}` },
      }).catch(() => {});
    }
    setAuthToken(null);
    setAuthUser(null);
  };

  const handleStartNew = () => {
    setSelectedSymptoms([]);
    setUnsupportedTerms([]);
    setContext(INITIAL_CONTEXT);
    setFollowUpAnswers({});
    setSubmitError(null);
    setResult(null);
    setView('assess');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleNavigate = (target: AppView) => {
    setView(target);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSubmit = async () => {
    setIsSubmitting(true);
    setSubmitError(null);
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 20000);

      const res = await fetch('/api/assess', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          symptoms: [...selectedSymptoms, ...unsupportedTerms],
          context,
          follow_ups: followUpAnswers,
          language: lang,
        }),
        signal: controller.signal,
      });
      clearTimeout(timeoutId);

      const payload = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(payload.error || 'Unable to complete assessment. Please check your entries.');
      }

      setResult(payload as AssessmentResponse);
      setView('result');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    } catch (err) {
      if (err instanceof Error && err.name === 'AbortError') {
        setSubmitError(
          lang === 'hi'
            ? 'अनुरोध का समय समाप्त हो गया। कृपया पुनः प्रयास करें।'
            : 'The request timed out. Please retry your submission.'
        );
      } else {
        setSubmitError(
          err instanceof Error
            ? err.message
            : lang === 'hi'
              ? 'मूल्यांकन सेवा अभी उपलब्ध नहीं है।'
              : 'Assessment service is temporarily unavailable. Please try again.'
        );
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const isLegalView =
    view === 'privacy' ||
    view === 'terms' ||
    view === 'cookies' ||
    view === 'refund' ||
    view === 'business';

  return (
    <div className="min-h-screen flex flex-col bg-[#f3f9f6] text-[#142421]">
      <TopNav
        currentView={view}
        lang={lang}
        onNavigate={handleNavigate}
        onStartNew={handleStartNew}
      />

      <main id="main-content" className="flex-1" tabIndex={-1}>
        {view === 'welcome' && (
          <WelcomeView
            lang={lang}
            onLangChange={setLang}
            onStart={handleStartNew}
            onOpenModels={() => handleNavigate('models')}
          />
        )}

        {view === 'assess' && (
          <AssessmentWizard
            catalogue={catalogue}
            catalogueError={catalogueError}
            onRetryCatalogue={loadCatalogue}
            lang={lang}
            onLangChange={setLang}
            selectedSymptoms={selectedSymptoms}
            unsupportedTerms={unsupportedTerms}
            context={context}
            followUpAnswers={followUpAnswers}
            isSubmitting={isSubmitting}
            submitError={submitError}
            onSelectedSymptomsChange={setSelectedSymptoms}
            onUnsupportedTermsChange={setUnsupportedTerms}
            onContextChange={setContext}
            onFollowUpAnswersChange={setFollowUpAnswers}
            onSubmit={handleSubmit}
          />
        )}

        {view === 'result' && result && (
          <ResultView
            result={result}
            lang={lang}
            authToken={authToken}
            onLangChange={setLang}
            onOpenReasoning={() => handleNavigate('reasoning')}
            onEditInputs={() => handleNavigate('assess')}
            onStartNew={handleStartNew}
            onSavedToHistory={() => setHistoryRefresh((n) => n + 1)}
            onOpenHistory={() => handleNavigate('history')}
          />
        )}

        {view === 'reasoning' && result && (
          <AIReasoningView
            result={result}
            lang={lang}
            onLangChange={setLang}
            onBack={() => handleNavigate('result')}
          />
        )}

        {view === 'models' && (
          <ModelComparisonView lang={lang} onLangChange={setLang} />
        )}

        {view === 'history' && (
          <HistoryView
            lang={lang}
            onLangChange={setLang}
            authToken={authToken}
            authUser={authUser}
            onAuthSuccess={handleAuthSuccess}
            onLogout={handleLogout}
            refreshSignal={historyRefresh}
            onOpenResult={(saved) => {
              setResult(saved);
              handleNavigate('result');
            }}
            onNavigate={handleNavigate}
          />
        )}

        {view === 'safety' && (
          <SafetyDataView lang={lang} onLangChange={setLang} />
        )}

        {isLegalView && (
          <LegalPagesView
            activePage={view}
            lang={lang}
            onLangChange={setLang}
            onNavigate={handleNavigate}
          />
        )}

        {view === 'admin' && (
          <AdminOverviewView
            lang={lang}
            onLangChange={setLang}
            authToken={authToken}
            authUser={authUser}
            onAuthSuccess={handleAuthSuccess}
            onLogout={handleLogout}
          />
        )}
      </main>

      {/* Accessible Footer with Legal, Privacy, DPDP Act & Admin links */}
      <footer className="border-t border-[#d8e6e0] bg-[#eef6f2]/60 py-6 pb-20 md:pb-6 text-xs text-[#3c524e]">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <p className="font-semibold text-[#142421]">RogNiti</p>
            <p>
              {lang === 'hi'
                ? 'केवल सूचनात्मक मूल्यांकन — यह चिकित्सीय निदान या दवा का पर्चा नहीं है।'
                : 'Informational assessment only — not a medical diagnosis or prescription.'}
            </p>
          </div>
          <nav className="flex flex-wrap items-center gap-x-5 gap-y-2" aria-label="Legal and compliance links">
            <button type="button" onClick={() => handleNavigate('privacy')} className="hover:text-[#0f766e] hover:underline whitespace-nowrap">
              Privacy Policy
            </button>
            <button type="button" onClick={() => handleNavigate('terms')} className="hover:text-[#0f766e] hover:underline whitespace-nowrap">
              Terms
            </button>
            <button type="button" onClick={() => handleNavigate('cookies')} className="hover:text-[#0f766e] hover:underline whitespace-nowrap">
              Cookie Policy
            </button>
            <button type="button" onClick={() => handleNavigate('refund')} className="hover:text-[#0f766e] hover:underline whitespace-nowrap">
              Refund Policy
            </button>
            <button type="button" onClick={() => handleNavigate('business')} className="hover:text-[#0f766e] hover:underline whitespace-nowrap">
              Business & DPDP
            </button>
            <button type="button" onClick={() => handleNavigate('admin')} className="hover:text-[#0f766e] hover:underline whitespace-nowrap">
              Admin
            </button>
          </nav>
        </div>
      </footer>
    </div>
  );
}
