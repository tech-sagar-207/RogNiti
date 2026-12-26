import { useEffect, useState, type FormEvent } from 'react';
import { Loader2, Lock, LogOut, ShieldCheck } from 'lucide-react';
import type { AuthStatusPayload, AuthUser, Language } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface AdminOverviewViewProps {
  lang: Language;
  onLangChange: (lang: Language) => void;
  authToken: string | null;
  authUser: AuthUser | null;
  onAuthSuccess: (token: string, user: AuthUser) => void;
  onLogout: () => void;
}

interface AdminOverviewData {
  model_loaded: boolean;
  versions: Record<string, string>;
  stats: {
    total_users: number;
    total_saved_assessments: number;
    active_sessions: number;
    urgency_breakdown: Record<string, number>;
  };
  note: string;
}

export function AdminOverviewView({
  lang,
  onLangChange,
  authToken,
  authUser,
  onAuthSuccess,
  onLogout,
}: AdminOverviewViewProps) {
  const [status, setStatus] = useState<AuthStatusPayload | null>(null);
  const [overview, setOverview] = useState<AdminOverviewData | null>(null);
  const [email, setEmail] = useState('admin@rogniti.local');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadStatus = () => {
    fetch('/api/auth/status', {
      headers: authToken ? { Authorization: `Bearer ${authToken}` } : {},
    })
      .then((res) => res.json())
      .then((data) => setStatus(data as AuthStatusPayload))
      .catch(() => setError('Could not load admin status.'));
  };

  useEffect(() => {
    loadStatus();
  }, [authToken]);

  useEffect(() => {
    if (!authToken || authUser?.role !== 'admin') {
      setOverview(null);
      return;
    }
    fetch('/api/admin/overview', {
      headers: { Authorization: `Bearer ${authToken}` },
    })
      .then(async (res) => {
        if (!res.ok) throw new Error('Unable to load admin overview.');
        return res.json() as Promise<AdminOverviewData>;
      })
      .then((data) => setOverview(data))
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load overview.'));
  }, [authToken, authUser]);

  const handleSubmit = async (e: FormEvent, isClaim: boolean) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const endpoint = isClaim ? '/api/auth/admin-claim' : '/api/auth/login';
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      const payload = await res.json().catch(() => ({}));
      if (!res.ok) {
        throw new Error(payload.error || 'Authentication failed.');
      }
      setPassword('');
      onAuthSuccess(payload.token, payload.user);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1">
          <h1 className="text-2xl sm:text-3xl font-bold text-[#142421]">
            {lang === 'hi' ? 'प्रशासक अवलोकन (Admin)' : 'Protected Admin Overview'}
          </h1>
          <p className="text-sm text-[#3c524e]">
            {lang === 'hi'
              ? 'यह पृष्ठ सुरक्षित है और केवल गैर-पहचान योग्य समग्र आंकड़े दिखाता है।'
              : 'Restricted to verified administrators. Displays aggregate counts only — never personal symptom details.'}
          </p>
        </div>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {error && (
        <div role="alert" className="rounded-2xl bg-[#fef2f2] border border-[#f5c2c2] p-4 text-sm text-[#991b1b]">
          {error}
        </div>
      )}

      {!status ? (
        <div className="py-12 flex justify-center">
          <Loader2 className="w-6 h-6 animate-spin text-[#0f766e]" />
        </div>
      ) : authUser?.role === 'admin' && overview ? (
        <div className="space-y-5">
          <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 flex items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <ShieldCheck className="w-5 h-5 text-[#0f766e]" />
              <div className="text-sm">
                <p className="font-semibold text-[#142421]">{authUser.email}</p>
                <p className="text-xs text-[#4b615d]">Role: administrator</p>
              </div>
            </div>
            <button
              type="button"
              onClick={onLogout}
              className="min-h-[40px] px-4 rounded-xl border border-[#cde0d9] text-xs font-semibold text-[#142421] hover:bg-[#eef6f2] inline-flex items-center gap-1.5"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span>Sign out</span>
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-1">
              <p className="text-xs text-[#4b615d]">Registered accounts</p>
              <p className="text-3xl font-bold font-mono-num text-[#142421]">
                {overview.stats.total_users}
              </p>
            </div>
            <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-1">
              <p className="text-xs text-[#4b615d]">Saved assessments</p>
              <p className="text-3xl font-bold font-mono-num text-[#0f766e]">
                {overview.stats.total_saved_assessments}
              </p>
            </div>
            <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-1">
              <p className="text-xs text-[#4b615d]">Active sessions</p>
              <p className="text-3xl font-bold font-mono-num text-[#142421]">
                {overview.stats.active_sessions}
              </p>
            </div>
          </div>

          <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-2 text-sm text-[#3c524e]">
            <p className="font-semibold text-[#142421]">System versions</p>
            <p className="text-xs font-mono-num">
              {Object.entries(overview.versions)
                .map(([k, v]) => `${k}: ${v}`)
                .join(' · ')}
            </p>
            <p className="text-xs pt-1">{overview.note}</p>
          </div>
        </div>
      ) : (
        <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 sm:p-8 space-y-5">
          <div className="flex items-start gap-3">
            <div className="w-10 h-10 rounded-xl bg-[#e3f3ee] text-[#0f766e] flex items-center justify-center shrink-0">
              <Lock className="w-5 h-5" />
            </div>
            <div className="space-y-1">
              <h2 className="text-lg font-bold text-[#142421]">
                {status.needs_admin_setup
                  ? 'First-run admin setup'
                  : 'Administrator sign in'}
              </h2>
              <p className="text-xs sm:text-sm text-[#3c524e]">
                {status.needs_admin_setup
                  ? 'No ADMIN_PASSWORD environment variable is set yet. Choose a strong password once to claim the admin panel. This setup locks permanently once claimed.'
                  : 'Sign in with your administrator credentials. Regular user accounts cannot view this route.'}
              </p>
            </div>
          </div>

          {authUser && authUser.role !== 'admin' && (
            <div className="rounded-xl bg-[#fffbeb] border border-[#f5d07a] px-4 py-3 text-xs text-[#7c3b06] flex items-center justify-between gap-2">
              <span>You are signed in as {authUser.email} (standard user). Sign out to switch to admin.</span>
              <button type="button" onClick={onLogout} className="font-semibold underline shrink-0">
                Sign out
              </button>
            </div>
          )}

          <form
            onSubmit={(e) => handleSubmit(e, status.needs_admin_setup)}
            className="space-y-4"
          >
            <div className="space-y-1.5">
              <label htmlFor="admin-email" className="text-sm font-medium text-[#142421]">
                Admin email
              </label>
              <input
                id="admin-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full min-h-[46px] px-4 rounded-xl bg-[#f7fbf9] border border-[#c2d8d0] text-sm text-[#142421] focus:outline-none focus:ring-2 focus:ring-[#0f766e]"
              />
            </div>

            <div className="space-y-1.5">
              <label htmlFor="admin-password" className="text-sm font-medium text-[#142421]">
                {status.needs_admin_setup ? 'Create strong admin password (8+ characters)' : 'Password'}
              </label>
              <input
                id="admin-password"
                type="password"
                required
                minLength={8}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full min-h-[46px] px-4 rounded-xl bg-[#f7fbf9] border border-[#c2d8d0] text-sm text-[#142421] focus:outline-none focus:ring-2 focus:ring-[#0f766e]"
              />
            </div>

            <button
              type="submit"
              disabled={busy}
              className="min-h-[46px] px-6 rounded-xl bg-[#0f766e] hover:bg-[#0d655e] text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#0f766e]"
            >
              {busy && <Loader2 className="w-4 h-4 animate-spin" />}
              <span>{status.needs_admin_setup ? 'Claim admin access' : 'Sign in as admin'}</span>
            </button>
          </form>
        </section>
      )}
    </div>
  );
}
