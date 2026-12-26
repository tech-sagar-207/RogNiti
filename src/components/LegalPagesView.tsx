import { ArrowLeft, CheckCircle2, FileText, Info, ShieldAlert } from 'lucide-react';
import type { AppView, Language } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

export type LegalTab = 'privacy' | 'terms' | 'cookies' | 'refund' | 'business';

interface LegalPagesViewProps {
  activePage: LegalTab;
  lang: Language;
  onLangChange: (lang: Language) => void;
  onNavigate: (view: AppView) => void;
}

const UPDATED_DATE = 'December 25, 2026';

export function LegalPagesView({
  activePage,
  lang,
  onLangChange,
  onNavigate,
}: LegalPagesViewProps) {
  const tabs: Array<{ id: LegalTab; label_en: string; label_hi: string }> = [
    { id: 'privacy', label_en: 'Privacy Policy', label_hi: 'गोपनीयता नीति' },
    { id: 'terms', label_en: 'Terms & Conditions', label_hi: 'नियम व शर्तें' },
    { id: 'cookies', label_en: 'Cookie Policy', label_hi: 'कुकी नीति' },
    { id: 'refund', label_en: 'Refund Policy', label_hi: 'रिफंड नीति' },
    { id: 'business', label_en: 'Business & DPDP', label_hi: 'व्यवसाय व DPDP' },
  ];

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => onNavigate('welcome')}
          className="min-h-[40px] text-sm font-medium text-[#0f766e] hover:underline inline-flex items-center gap-1.5 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] rounded-md px-1"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>{lang === 'hi' ? 'होम पर वापस जाएं' : 'Back to home'}</span>
        </button>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {/* Sub-navigation tabs */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1" role="tablist" aria-label="Legal and compliance pages">
        {tabs.map((tab) => {
          const active = tab.id === activePage;
          return (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => onNavigate(tab.id)}
              className={`min-h-[40px] px-4 rounded-xl text-xs sm:text-sm font-medium whitespace-nowrap shrink-0 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0f766e] ${
                active
                  ? 'bg-[#0f766e] text-white'
                  : 'bg-white border border-[#cde0d9] text-[#283e3a] hover:bg-[#edf6f2]'
              }`}
            >
              {lang === 'hi' ? tab.label_hi : tab.label_en}
            </button>
          );
        })}
      </div>

      <article className="bg-white rounded-3xl border border-[#d8e6e0] p-6 sm:p-8 space-y-6 text-sm text-[#2d4440] leading-relaxed">
        {/* PRIVACY POLICY */}
        {activePage === 'privacy' && (
          <>
            <header className="space-y-1.5 border-b border-[#e3eeea] pb-4">
              <div className="flex items-center gap-2 text-xs font-medium text-[#0f766e]">
                <FileText className="w-4 h-4" />
                <span>Last updated: {UPDATED_DATE} · Aligned with India DPDP Act, 2023</span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#142421]">
                {lang === 'hi' ? 'गोपनीयता नीति (Privacy Policy)' : 'Privacy Policy'}
              </h1>
            </header>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">1. Data We Collect (Only What Is Necessary)</h2>
              <ul className="list-disc pl-5 space-y-1.5">
                <li><strong>Anonymous symptom assessments:</strong> Selected symptoms, age band, symptom duration, severity, and optional follow-up answers. These are processed in memory to produce your summary and are <strong>not saved</strong> unless you create an account and explicitly opt in.</li>
                <li><strong>Optional account & saved history:</strong> Email address, a salted <code>scrypt</code> password hash (never your plaintext password), explicit consent timestamp/version, and only the assessment summaries you choose to save.</li>
                <li><strong>What we do NOT collect:</strong> No legal name, phone number, Aadhaar/ID numbers, GPS location, payment cards, advertising identifiers, or browsing profiles.</li>
              </ul>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">2. Purpose Limitation & Zero Selling</h2>
              <p>
                Data is used strictly to run emergency warning checks, generate educational machine-learning summaries, suggest specialist categories, and export PDF reports you request. We never sell, rent, or share personal or health data with advertisers, brokers, or third-party AI APIs.
              </p>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">3. Your Rights Under India’s DPDP Act, 2023</h2>
              <p>As a Data Principal in India, you may exercise these rights directly inside the app or via the Grievance Officer listed under Business & DPDP:</p>
              <ul className="list-disc pl-5 space-y-1.5">
                <li><strong>Right to Informed Consent & Withdrawal:</strong> You choose whether to submit a check or save history. Consent is never pre-checked for saving history or account creation.</li>
                <li><strong>Right to Access & Portability:</strong> Signed-in users can export all their stored data in JSON format from the History screen at any time.</li>
                <li><strong>Right to Erasure:</strong> Signed-in users can delete any single entry, clear all history, or permanently erase their entire account and associated records immediately.</li>
                <li><strong>Right to Grievance Redressal:</strong> Contact the Grievance Officer listed on the Business & DPDP page.</li>
              </ul>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">4. Security & Retention</h2>
              <p>
                Passwords are stored with salted <code>scrypt</code> hashing, session tokens are held only in browser memory and stored hashed (SHA-256) server-side with a 12-hour expiry, API requests are rate-limited, and server logs omit raw symptom inputs. Saved records remain until you delete them or delete your account.
              </p>
            </section>
          </>
        )}

        {/* TERMS & CONDITIONS */}
        {activePage === 'terms' && (
          <>
            <header className="space-y-1.5 border-b border-[#e3eeea] pb-4">
              <p className="text-xs font-medium text-[#0f766e]">Last updated: {UPDATED_DATE}</p>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#142421]">
                {lang === 'hi' ? 'नियम एवं शर्तें (Terms & Conditions)' : 'Terms & Conditions'}
              </h1>
            </header>

            <div className="rounded-2xl bg-[#fef2f2] border border-[#f5c2c2] p-4 flex items-start gap-2.5 text-[#7f1d1d]">
              <ShieldAlert className="w-5 h-5 mt-0.5 shrink-0" />
              <p>
                <strong>Medical Disclaimer:</strong> RogNiti is an educational prototype — NOT a medical device, diagnosis, prescription, or substitute for a licensed healthcare professional. For medical emergencies, call <strong>112 / 108</strong> (India) or go to the nearest emergency department immediately.
              </p>
            </div>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">1. Permitted Use</h2>
              <p>
                You may use RogNiti only for lawful, personal educational exploration and structured symptom organization before speaking with a qualified clinician. You must not use the service to delay emergency care, prescribe medication, or diagnose other individuals.
              </p>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">2. Age & Guardian Notice</h2>
              <p>
                If an assessment is completed for anyone under 18 years of age, it must be performed under the supervision and consent of a parent or legal guardian, consistent with India’s DPDP Act, 2023.
              </p>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">3. No Warranties & Limitation of Liability</h2>
              <p>
                Model predictions are generated from an educational dataset (<code>rogniti-edu-v1.0</code>) and may be incomplete, inaccurate, or inconclusive. The service is provided on an “as is” basis without warranties of clinical accuracy or fitness for medical decisions.
              </p>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">4. Intellectual Property & Governing Law</h2>
              <p>
                All custom interface code, inline SVG graphics, and original documentation belong to the RogNiti project maintainers. No third-party stock images or scraped content are embedded. These terms are intended to be governed by the laws of India, subject to customization of legal entity jurisdiction prior to public launch.
              </p>
            </section>
          </>
        )}

        {/* COOKIE POLICY */}
        {activePage === 'cookies' && (
          <>
            <header className="space-y-1.5 border-b border-[#e3eeea] pb-4">
              <p className="text-xs font-medium text-[#0f766e]">Last updated: {UPDATED_DATE}</p>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#142421]">
                {lang === 'hi' ? 'कुकी नीति व सहमति जांच (Cookie Policy)' : 'Cookie Policy & Consent Check'}
              </h1>
            </header>

            <div className="rounded-2xl bg-[#e8f6f0] border border-[#b7ddd0] p-4 flex items-start gap-2.5 text-[#0d4d47]">
              <CheckCircle2 className="w-5 h-5 mt-0.5 shrink-0" />
              <p>
                <strong>Do you need a cookie consent banner right now? No.</strong> RogNiti sets <strong>zero</strong> tracking, advertising, or analytics cookies, stores <strong>zero</strong> authentication tokens in browser <code>localStorage</code> or <code>sessionStorage</code>, and loads <strong>zero</strong> third-party font CDNs, iframes, or analytics scripts.
              </p>
            </div>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">How Session State Works</h2>
              <ul className="list-disc pl-5 space-y-1.5">
                <li>Your optional sign-in token is kept strictly in temporary JavaScript memory and cleared immediately when you refresh the page, close the tab, or click Sign Out.</li>
                <li>Language preference (English / Hindi) is kept strictly in memory for the current session.</li>
                <li>No cross-site tracking pixels, Google Analytics, Meta Pixel, or ad networks are installed.</li>
              </ul>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">If You Add Optional Cookies Later</h2>
              <p>
                If you ever add analytics, persistent cookies, maps, or third-party embeds in a future release, you must update this policy and display an opt-in consent banner <em>before</em> loading any non-essential script or cookie.
              </p>
            </section>
          </>
        )}

        {/* REFUND POLICY */}
        {activePage === 'refund' && (
          <>
            <header className="space-y-1.5 border-b border-[#e3eeea] pb-4">
              <p className="text-xs font-medium text-[#0f766e]">Last updated: {UPDATED_DATE}</p>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#142421]">
                {lang === 'hi' ? 'रिफंड नीति (Refund Policy)' : 'Refund Policy'}
              </h1>
            </header>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">Free Prototype — No Charges Apply</h2>
              <p>
                RogNiti is currently a <strong>100% free</strong> educational and research prototype. We do not charge fees, accept online payments, process subscriptions, or sell doctor consultations inside the application. Because no payments are collected, refunds are not currently applicable.
              </p>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">Before Launching Any Paid Plan</h2>
              <p>
                If paid features are introduced in a future commercial version, update this page with clear pricing, cancellation windows, refund eligibility timelines (in INR), tax/GST invoice details, and a verified support email address before enabling checkout.
              </p>
            </section>
          </>
        )}

        {/* BUSINESS DETAILS, DPDP & RISK CHECKLIST */}
        {activePage === 'business' && (
          <>
            <header className="space-y-1.5 border-b border-[#e3eeea] pb-4">
              <p className="text-xs font-medium text-[#0f766e]">Action required before public launch</p>
              <h1 className="text-2xl sm:text-3xl font-bold text-[#142421]">
                {lang === 'hi' ? 'व्यवसाय विवरण, शिकायत अधिकारी व जोखिम जांच' : 'Business Details, DPDP Grievance Officer & Launch Checklist'}
              </h1>
            </header>

            <div className="rounded-2xl bg-[#fffbeb] border border-[#f5d07a] p-4 flex items-start gap-2.5 text-[#7c3b06]">
              <Info className="w-5 h-5 mt-0.5 shrink-0" />
              <p>
                No fake company registrations, reviews, doctor ratings, or external links are fabricated here. Replace the bracketed placeholders below with your verified real details before deploying publicly.
              </p>
            </div>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">Business & Data Fiduciary Details (Customize Before Launch)</h2>
              <dl className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm pt-1">
                <div className="p-3.5 rounded-2xl bg-[#f7fbf9] border border-[#dceae4]">
                  <dt className="text-xs text-[#4b615d]">Project / Brand Name</dt>
                  <dd className="font-semibold text-[#142421]">RogNiti (Educational Prototype)</dd>
                </div>
                <div className="p-3.5 rounded-2xl bg-[#f7fbf9] border border-[#dceae4]">
                  <dt className="text-xs text-[#4b615d]">Legal Entity Name</dt>
                  <dd className="font-medium text-[#142421]">[Add Registered Name / Individual]</dd>
                </div>
                <div className="p-3.5 rounded-2xl bg-[#f7fbf9] border border-[#dceae4]">
                  <dt className="text-xs text-[#4b615d]">Registered Business Address</dt>
                  <dd className="font-medium text-[#142421]">[Add City, State, PIN Code, India]</dd>
                </div>
                <div className="p-3.5 rounded-2xl bg-[#f7fbf9] border border-[#dceae4]">
                  <dt className="text-xs text-[#4b615d]">DPDP Grievance Officer Email</dt>
                  <dd className="font-medium text-[#142421]">[Add grievance@yourdomain.in]</dd>
                </div>
              </dl>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">Checks Verified in This Build</h2>
              <ul className="list-disc pl-5 space-y-1.5">
                <li><strong>No fake reviews or claims:</strong> Zero fabricated testimonials, doctor ratings, wait times, or clinic counts.</li>
                <li><strong>Zero third-party embeds & analytics:</strong> No external iframes, trackers, or external font CDNs.</li>
                <li><strong>Image copyright safe:</strong> Uses only custom inline SVG visuals — no external stock images.</li>
                <li><strong>India DPDP Act alignment:</strong> Unchecked opt-in consent, minimal collection, JSON data export, and instant account/record deletion.</li>
                <li><strong>Security checks:</strong> Salted <code>scrypt</code> password hashing, user-isolated SQLite history, rate limiting, same-origin checks, security headers, blocked internal file paths, and <code>debug=False</code>.</li>
              </ul>
            </section>

            <section className="space-y-2">
              <h2 className="text-base font-bold text-[#142421]">Remaining Legal & Clinical Risks to Flag Before Public Release</h2>
              <ul className="list-disc pl-5 space-y-1.5">
                <li><strong>Clinical validation & CDSCO review:</strong> Treating real patients requires formal review by qualified physicians and evaluation under India’s Medical Device Rules (CDSCO) before making clinical claims.</li>
                <li><strong>Licensed clinical dataset:</strong> Replace the educational dataset (<code>rogniti-edu-v1.0</code>) with a properly licensed, ethically approved clinical dataset before real-world deployment.</li>
                <li><strong>Production secrets & HTTPS:</strong> Configure a strong <code>ADMIN_PASSWORD</code> environment variable (or claim the one-time admin account immediately), enforce HTTPS via your reverse proxy, and review retention backups.</li>
                <li><strong>Git repository check:</strong> This workspace does not currently include a <code>.git</code> history. Before pushing to GitHub, confirm <code>.gitignore</code> keeps <code>*.db</code>, <code>.env*</code>, and <code>backend/.pydeps/</code> excluded.</li>
                <li><strong>Legal review:</strong> Have a qualified Indian lawyer review the customized Privacy Policy, Terms, and Grievance Officer details prior to commercial launch.</li>
              </ul>
            </section>
          </>
        )}
      </article>
    </div>
  );
}
