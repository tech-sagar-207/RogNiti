import { useEffect, useState, type FormEvent } from 'react';
import {
  AlertTriangle,
  Clock,
  Download,
  Eye,
  HelpCircle,
  Loader2,
  LogOut,
  ShieldAlert,
  ShieldCheck,
  Trash2,
  UserCheck,
} from 'lucide-react';
import type {
  AppView,
  AssessmentResponse,
  AuthUser,
  HistoryItem,
  Language,
} from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface HistoryViewProps {
  lang: Language;
  onLangChange: (lang: Language) => void;
  authToken: string | null;
  authUser: AuthUser | null;
  onAuthSuccess: (token: string, user: AuthUser) => void;
  onLogout: () => void;
  refreshSignal: number;
  onOpenResult: (res: AssessmentResponse) => void;
  onNavigate: (view: AppView) => void;
}

export function HistoryView({
  lang,
  onLangChange,
  authToken,
  authUser,
  onAuthSuccess,
  onLogout,
  refreshSignal,
  onOpenResult,
  onNavigate,
}: HistoryViewProps) {
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [registerConsent, setRegisterConsent] = useState(false);
  const [authBusy, setAuthBusy] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);

  const [items, setItems] = useState<HistoryItem[]>([]);
  const [privacyNotice, setPrivacyNotice] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [confirmClearAll, setConfirmClearAll] = useState(false);
  const [confirmDeleteAccount, setConfirmDeleteAccount] = useState(false);

  const loadHistory = () => {
    if (!authToken) {
      setItems([]);
      return;
    }
    setLoading(true);
    setError(null);
    fetch('/api/history', {
      headers: { Authorization: `Bearer ${authToken}` },
    })
      .then(async (res) => {
        if (res.status === 401) {
          onLogout();
          throw new Error('Your session expired. Please sign in again.');
        }
        if (!res.ok) throw new Error('Unable to load saved history.');
        return res.json();
      })
      .then((data) => {
        setItems(Array.isArray(data.items) ? data.items : []);
        setPrivacyNotice(lang === 'hi' ? data.privacy_notice_hi : data.privacy_notice_en);
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load history.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadHistory();
  }, [authToken, refreshSignal, lang]);

  const handleAuthSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    if (mode === 'register' && !registerConsent) {
      setAuthError(
        lang === 'hi'
          ? 'कृपया खाता बनाने से पहले गोपनीयता नीति और सहमति स्वीकार करें।'
          : 'Please tick the consent box to create your account.'
      );
      return;
    }
    setAuthBusy(true);
    try {
      const endpoint = mode === 'register' ? '/api/auth/register' : '/api/auth/login';
      const body =
        mode === 'register'
          ? { email, password, consent: registerConsent }
          : { email, password };
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      const payload = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(payload.error || 'Authentication failed.');
      }
      setPassword('');
      onAuthSuccess(payload.token, payload.user);
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'Authentication failed.');
    } finally {
      setAuthBusy(false);
    }
  };

  const handleDeleteOne = async (id: string) => {
    if (!authToken) return;
    try {
      const res = await fetch(`/api/history/${encodeURIComponent(id)}`, {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${authToken}` },
      });
      if (res.ok) {
        setItems((prev) => prev.filter((item) => item.id !== id));
      }
    } catch {
      setError(lang === 'hi' ? 'प्रविष्टि हटाई नहीं जा सकी।' : 'Could not delete entry.');
    }
  };

  const handleClearAll = async () => {
    if (!authToken) return;
    try {
      const res = await fetch('/api/history', {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${authToken}` },
      });
      if (res.ok) {
        setItems([]);
        setConfirmClearAll(false);
      }
    } catch {
      setError(lang === 'hi' ? 'इतिहास साफ नहीं किया जा सका।' : 'Could not clear history.');
    }
  };

  const handleExportData = async () => {
    if (!authToken) return;
    try {
      const res = await fetch('/api/auth/export-my-data', {
        headers: { Authorization: `Bearer ${authToken}` },
      });
      if (!res.ok) throw new Error('Export failed.');
      const blob = new Blob([JSON.stringify(await res.json(), null, 2)], {
        type: 'application/json',
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'RogNiti-My-Data.json';
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch {
      setError('Could not export your data right now.');
    }
  };

  const handleDeleteAccount = async () => {
    if (!authToken) return;
    try {
      const res = await fetch('/api/auth/delete-account', {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${authToken}` },
      });
      if (res.ok) {
        setConfirmDeleteAccount(false);
        setItems([]);
        onLogout();
      }
    } catch {
      setError('Could not delete account right now.');
    }
  };

  const handlePdf = async (item: HistoryItem) => {
    try {
      const res = await fetch('/api/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ assessment: item.result, language: lang }),
      });
      if (!res.ok) return;
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `RogNiti-Assessment-${item.id.slice(0, 8)}-${lang}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch {
      setError(lang === 'hi' ? 'PDF डाउनलोड विफल रहा।' : 'PDF download failed.');
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#142421]">
            {lang === 'hi' ? 'निजी स्वास्थ्य इतिहास' : 'Private Saved History'}
          </h1>
          <p className="text-xs sm:text-sm text-[#3c524e] max-w-2xl leading-relaxed">
            {privacyNotice ||
              (lang === 'hi'
                ? 'आपके सहेजे गए मूल्यांकन केवल आपके खाते के लिए निजी होते हैं।'
                : 'Your saved assessments are private to your signed-in account. Basic symptom checks work without an account.')}
          </p>
        </div>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {!authToken || !authUser ? (
        <section className="max-w-md mx-auto bg-white rounded-3xl border border-[#d8e6e0] p-6 sm:p-7 space-y-5">
          <div className="flex items-center gap-1 p-1 rounded-xl bg-[#edf5f1]" role="tablist">
            <button
              type="button"
              role="tab"
              aria-selected={mode === 'login'}
              onClick={() => {
                setMode('login');
                setAuthError(null);
              }}
              className={`flex-1 min-h-[38px] text-xs sm:text-sm font-semibold rounded-lg transition-colors ${
                mode === 'login' ? 'bg-white text-[#142421] shadow-xs' : 'text-[#3c524e]'
              }`}
            >
              {lang === 'hi' ? 'साइन इन' : 'Sign in'}
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={mode === 'register'}
              onClick={() => {
                setMode('register');
                setAuthError(null);
              }}
              className={`flex-1 min-h-[38px] text-xs sm:text-sm font-semibold rounded-lg transition-colors ${
                mode === 'register' ? 'bg-white text-[#142421] shadow-xs' : 'text-[#3c524e]'
              }`}
            >
              {lang === 'hi' ? 'नया खाता' : 'Create account'}
            </button>
          </div>

          <p className="text-xs text-[#3c524e] leading-relaxed">
            {lang === 'hi'
              ? 'सुरक्षा के लिए आपका साइन-इन टोकन केवल ब्राउज़र मेमोरी में रहता है (localStorage में नहीं) और पासवर्ड scrypt से सुरक्षित रूप से हैश किए जाते हैं।'
              : 'For security, your session token stays strictly in temporary memory (never localStorage) and passwords are stored with salted scrypt hashing.'}
          </p>

          <form onSubmit={handleAuthSubmit} className="space-y-4">
            <div className="space-y-1.5">
              <label htmlFor="auth-email" className="text-sm font-medium text-[#142421]">
                {lang === 'hi' ? 'ईमेल पता' : 'Email address'}
              </label>
              <input
                id="auth-email"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full min-h-[46px] px-4 rounded-xl bg-[#f7fbf9] border border-[#bfd5cd] text-sm text-[#142421] focus:outline-none focus:ring-2 focus:ring-[#0f766e]"
              />
            </div>

            <div className="space-y-1.5">
              <label htmlFor="auth-password" className="text-sm font-medium text-[#142421]">
                {lang === 'hi' ? 'पासवर्ड (कम से कम 8 अक्षर)' : 'Password (8+ characters)'}
              </label>
              <input
                id="auth-password"
                type="password"
                required
                minLength={8}
                autoComplete={mode === 'register' ? 'new-password' : 'current-password'}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full min-h-[46px] px-4 rounded-xl bg-[#f7fbf9] border border-[#bfd5cd] text-sm text-[#142421] focus:outline-none focus:ring-2 focus:ring-[#0f766e]"
              />
            </div>

            {mode === 'register' && (
              <label className="flex items-start gap-2.5 text-xs text-[#3c524e] cursor-pointer leading-relaxed">
                <input
                  type="checkbox"
                  checked={registerConsent}
                  onChange={(e) => setRegisterConsent(e.target.checked)}
                  className="mt-0.5 w-4 h-4 accent-[#0f766e] rounded"
                />
                <span>
                  I agree to the{' '}
                  <button
                    type="button"
                    onClick={() => onNavigate('privacy')}
                    className="underline font-medium text-[#0f766e]"
                  >
                    Privacy Policy
                  </button>{' '}
                  and{' '}
                  <button
                    type="button"
                    onClick={() => onNavigate('terms')}
                    className="underline font-medium text-[#0f766e]"
                  >
                    Terms
                  </button>{' '}
                  for storing my optional assessment history (India DPDP Act consent).
                </span>
              </label>
            )}

            {authError && (
              <div role="alert" className="rounded-xl bg-[#fef2f2] border border-[#f5c2c2] px-3.5 py-2.5 text-xs text-[#991b1b]">
                {authError}
              </div>
            )}

            <button
              type="submit"
              disabled={authBusy}
              className="w-full min-h-[46px] rounded-xl bg-[#0f766e] hover:bg-[#0d655e] text-white text-sm font-semibold inline-flex items-center justify-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#0f766e]"
            >
              {authBusy && <Loader2 className="w-4 h-4 animate-spin" />}
              <span>
                {mode === 'register'
                  ? lang === 'hi' ? 'मेरा खाता बनाएं' : 'Create my account'
                  : lang === 'hi' ? 'इतिहास देखने हेतु साइन इन करें' : 'Sign in to view history'}
              </span>
            </button>
          </form>
        </section>
      ) : (
        <div className="space-y-5">
          {/* Account & DPDP Rights Bar */}
          <div className="rounded-2xl bg-white border border-[#d8e6e0] p-4 sm:p-5 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5 text-sm">
              <UserCheck className="w-4 h-4 text-[#0f766e] shrink-0" />
              <span className="font-medium text-[#142421] truncate max-w-[240px]">{authUser.email}</span>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={handleExportData}
                className="min-h-[38px] px-3 rounded-xl border border-[#cde0d9] hover:bg-[#eef6f2] text-xs font-medium text-[#142421] inline-flex items-center gap-1.5"
              >
                <Download className="w-3.5 h-3.5" />
                <span>{lang === 'hi' ? 'मेरा डेटा डाउनलोड करें' : 'Export my data'}</span>
              </button>
              <button
                type="button"
                onClick={onLogout}
                className="min-h-[38px] px-3 rounded-xl border border-[#cde0d9] hover:bg-[#eef6f2] text-xs font-medium text-[#142421] inline-flex items-center gap-1.5"
              >
                <LogOut className="w-3.5 h-3.5" />
                <span>{lang === 'hi' ? 'साइन आउट' : 'Sign out'}</span>
              </button>
            </div>
          </div>

          {error && (
            <div role="alert" className="rounded-2xl bg-[#fef2f2] border border-[#f5c2c2] p-4 text-sm text-[#991b1b]">
              {error}
            </div>
          )}

          {loading ? (
            <div className="py-16 flex justify-center">
              <Loader2 className="w-6 h-6 animate-spin text-[#0f766e]" />
            </div>
          ) : items.length === 0 ? (
            <div className="rounded-3xl bg-white border border-[#d8e6e0] p-10 text-center space-y-3">
              <Clock className="w-8 h-8 text-[#5b716d] mx-auto" />
              <h2 className="text-base font-semibold text-[#142421]">
                {lang === 'hi' ? 'अभी कोई इतिहास सहेजा नहीं गया है' : 'No saved assessments yet'}
              </h2>
              <p className="text-sm text-[#3c524e] max-w-md mx-auto">
                {lang === 'hi'
                  ? 'मूल्यांकन पूरा करने के बाद आप अपनी सहमति से सारांश को यहां सहेज सकते हैं।'
                  : 'Complete a symptom check and opt in to save the summary privately to your account.'}
              </p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center justify-between gap-4">
                <p className="text-xs font-mono-num text-[#3c524e]">
                  {items.length} {lang === 'hi' ? 'सहेजे गए रिकॉर्ड' : 'saved records'}
                </p>
                {confirmClearAll ? (
                  <div className="inline-flex items-center gap-2 text-xs">
                    <span className="text-[#991b1b] font-medium">
                      {lang === 'hi' ? 'सभी रिकॉर्ड हटाएं?' : 'Delete all saved entries?'}
                    </span>
                    <button
                      type="button"
                      onClick={handleClearAll}
                      className="px-3 py-1.5 rounded-lg bg-[#b91c1c] text-white font-semibold"
                    >
                      {lang === 'hi' ? 'हाँ, हटाएं' : 'Confirm'}
                    </button>
                    <button
                      type="button"
                      onClick={() => setConfirmClearAll(false)}
                      className="px-3 py-1.5 rounded-lg bg-[#eef5f2] text-[#142421]"
                    >
                      {lang === 'hi' ? 'रद्द करें' : 'Cancel'}
                    </button>
                  </div>
                ) : (
                  <button
                    type="button"
                    onClick={() => setConfirmClearAll(true)}
                    className="text-xs font-medium text-[#991b1b] hover:underline inline-flex items-center gap-1"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    <span>{lang === 'hi' ? 'सभी हटाएं' : 'Clear all history'}</span>
                  </button>
                )}
              </div>

              <div className="space-y-3">
                {items.map((item) => {
                  const isEm = item.urgency_level === 'emergency';
                  const isCau = item.urgency_level === 'caution';
                  const title = isEm
                    ? lang === 'hi' ? 'आपातकालीन चेतावनी' : 'Emergency warning triggered'
                    : item.inconclusive
                      ? lang === 'hi' ? 'अनिर्णायक परिणाम' : 'Inconclusive result'
                      : (lang === 'hi' ? item.result.condition_label_hi : item.possible_condition) ||
                        item.possible_condition ||
                        'Assessment';

                  return (
                    <article
                      key={item.id}
                      className="rounded-2xl bg-white border border-[#d8e6e0] p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
                    >
                      <div className="space-y-1.5">
                        <div className="flex flex-wrap items-center gap-2 text-xs">
                          <span
                            className={`inline-flex items-center gap-1 font-semibold ${
                              isEm ? 'text-[#991b1b]' : isCau ? 'text-[#92400e]' : item.inconclusive ? 'text-[#334155]' : 'text-[#0f766e]'
                            }`}
                          >
                            {isEm ? (
                              <ShieldAlert className="w-3.5 h-3.5" />
                            ) : isCau ? (
                              <AlertTriangle className="w-3.5 h-3.5" />
                            ) : item.inconclusive ? (
                              <HelpCircle className="w-3.5 h-3.5" />
                            ) : (
                              <ShieldCheck className="w-3.5 h-3.5" />
                            )}
                            {isEm
                              ? lang === 'hi' ? 'आपातकालीन' : 'Emergency'
                              : isCau
                                ? lang === 'hi' ? 'सावधानी' : 'Caution'
                                : item.inconclusive
                                  ? lang === 'hi' ? 'अनिर्णायक' : 'Inconclusive'
                                  : lang === 'hi' ? 'सामान्य' : 'No urgent flags'}
                          </span>
                          <span className="text-[#8ba69d]" aria-hidden="true">·</span>
                          <span className="font-mono-num text-[#3c524e]">
                            {new Date(item.created_at).toLocaleString()}
                          </span>
                        </div>
                        <h2 className="text-base font-bold text-[#142421]">{title}</h2>
                        <p className="text-xs text-[#3c524e]">
                          {item.symptom_ids.length} {lang === 'hi' ? 'लक्षण' : 'symptoms'}
                          {(lang === 'hi' ? item.specialist_hi : item.specialist_en) && (
                            <> · {lang === 'hi' ? item.specialist_hi : item.specialist_en}</>
                          )}
                        </p>
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        <button
                          type="button"
                          onClick={() => onOpenResult(item.result)}
                          className="min-h-[40px] px-3 rounded-xl bg-[#eef6f2] hover:bg-[#dceee7] text-[#0d4d47] text-xs font-semibold inline-flex items-center gap-1.5"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          <span>{lang === 'hi' ? 'देखें' : 'View summary'}</span>
                        </button>
                        <button
                          type="button"
                          onClick={() => handlePdf(item)}
                          className="min-h-[40px] px-3 rounded-xl border border-[#cde0d9] hover:bg-[#f2f8f5] text-[#142421] text-xs font-medium inline-flex items-center gap-1.5"
                          aria-label="Download PDF report"
                        >
                          <Download className="w-3.5 h-3.5" />
                        </button>
                        <button
                          type="button"
                          onClick={() => handleDeleteOne(item.id)}
                          className="min-h-[40px] px-3 rounded-xl border border-[#f0c7c7] hover:bg-[#fef2f2] text-[#991b1b] text-xs inline-flex items-center"
                          aria-label="Delete my entry"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </article>
                  );
                })}
              </div>
            </div>
          )}

          {/* DPDP Act Right to Erasure */}
          <div className="pt-4 border-t border-[#d8e6e0] flex flex-wrap items-center justify-between gap-3 text-xs text-[#3c524e]">
            <span>
              {lang === 'hi'
                ? 'DPDP अधिनियम 2023 के तहत आप अपना खाता व सारा डेटा स्थायी रूप से हटा सकते हैं।'
                : 'Under India’s DPDP Act, 2023, you can permanently delete your account and all saved records.'}
            </span>
            {confirmDeleteAccount ? (
              <div className="inline-flex items-center gap-2">
                <button
                  type="button"
                  onClick={handleDeleteAccount}
                  className="px-3 py-1.5 rounded-lg bg-[#b91c1c] text-white font-semibold"
                >
                  Yes, permanently delete
                </button>
                <button
                  type="button"
                  onClick={() => setConfirmDeleteAccount(false)}
                  className="px-3 py-1.5 rounded-lg bg-[#eef5f2] text-[#142421]"
                >
                  Cancel
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setConfirmDeleteAccount(true)}
                className="font-semibold text-[#991b1b] hover:underline"
              >
                Delete my account & data
              </button>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
