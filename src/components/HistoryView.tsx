import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  Clock,
  Download,
  Eye,
  HelpCircle,
  Loader2,
  ShieldAlert,
  ShieldCheck,
  Trash2,
} from 'lucide-react';
import type { AssessmentResponse, HistoryItem, Language } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface HistoryViewProps {
  lang: Language;
  onLangChange: (lang: Language) => void;
  refreshSignal: number;
  onOpenResult: (res: AssessmentResponse) => void;
}

export function HistoryView({ lang, onLangChange, refreshSignal, onOpenResult }: HistoryViewProps) {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [privacyNotice, setPrivacyNotice] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [confirmClearAll, setConfirmClearAll] = useState(false);

  const loadHistory = () => {
    setLoading(true);
    setError(null);
    fetch('/api/history')
      .then(async (res) => {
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
  }, [refreshSignal, lang]);

  const handleDeleteOne = async (id: string) => {
    try {
      const res = await fetch(`/api/history/${encodeURIComponent(id)}`, { method: 'DELETE' });
      if (res.ok) {
        setItems((prev) => prev.filter((item) => item.id !== id));
      }
    } catch {
      setError(lang === 'hi' ? 'प्रविष्टि हटाई नहीं जा सकी।' : 'Could not delete entry.');
    }
  };

  const handleClearAll = async () => {
    try {
      const res = await fetch('/api/history', { method: 'DELETE' });
      if (res.ok) {
        setItems([]);
        setConfirmClearAll(false);
      }
    } catch {
      setError(lang === 'hi' ? 'इतिहास साफ नहीं किया जा सका।' : 'Could not clear history.');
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
            {lang === 'hi' ? 'सहेजा गया स्वास्थ्य इतिहास' : 'Saved Assessment History'}
          </h1>
          <p className="text-xs sm:text-sm text-[#4b615d] max-w-2xl leading-relaxed">
            {privacyNotice ||
              (lang === 'hi'
                ? 'केवल आपकी स्पष्ट सहमति से सहेजे गए मूल्यांकन यहां दिखाए जाते हैं।'
                : 'Only assessments you explicitly consented to save are stored locally in SQLite without personal identifiers.')}
          </p>
        </div>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {error && (
        <div className="rounded-2xl bg-[#fef2f2] border border-[#f5c2c2] p-4 text-sm text-[#991b1b]">
          {error}
        </div>
      )}

      {loading ? (
        <div className="py-16 flex justify-center">
          <Loader2 className="w-6 h-6 animate-spin text-[#0f766e]" />
        </div>
      ) : items.length === 0 ? (
        <div className="rounded-3xl bg-white border border-[#d8e6e0] p-10 text-center space-y-3">
          <Clock className="w-8 h-8 text-[#6b827d] mx-auto" />
          <h2 className="text-base font-semibold text-[#142421]">
            {lang === 'hi' ? 'अभी कोई इतिहास सहेजा नहीं गया है' : 'No saved assessments yet'}
          </h2>
          <p className="text-sm text-[#4b615d] max-w-md mx-auto">
            {lang === 'hi'
              ? 'मूल्यांकन पूरा करने के बाद आप अपनी सहमति से सारांश को यहां सहेज सकते हैं।'
              : 'After completing a symptom assessment, you can opt in with explicit consent to save the summary here.'}
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between gap-4">
            <p className="text-xs font-mono-num text-[#5b716d]">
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
                ? lang === 'hi'
                  ? 'आपातकालीन चेतावनी'
                  : 'Emergency warning triggered'
                : item.inconclusive
                  ? lang === 'hi'
                    ? 'अनिर्णायक परिणाम'
                    : 'Inconclusive result'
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
                          isEm ? 'text-[#991b1b]' : isCau ? 'text-[#92400e]' : item.inconclusive ? 'text-[#475569]' : 'text-[#0f766e]'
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
                      <span className="text-[#9cb5ac]" aria-hidden="true">·</span>
                      <span className="font-mono-num text-[#5b716d]">
                        {new Date(item.created_at).toLocaleString()}
                      </span>
                    </div>
                    <h2 className="text-base font-bold text-[#142421]">{title}</h2>
                    <p className="text-xs text-[#4b615d]">
                      {item.symptom_ids.length} {lang === 'hi' ? 'लक्षण' : 'symptoms'}
                      {(lang === 'hi' ? item.specialist_hi : item.specialist_en) && (
                        <>
                          {' '}· {lang === 'hi' ? item.specialist_hi : item.specialist_en}
                        </>
                      )}
                    </p>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => onOpenResult(item.result)}
                      className="min-h-[38px] px-3 rounded-xl bg-[#eef6f2] hover:bg-[#dceee7] text-[#0d4d47] text-xs font-semibold inline-flex items-center gap-1.5"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      <span>{lang === 'hi' ? 'देखें' : 'View'}</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => handlePdf(item)}
                      className="min-h-[38px] px-3 rounded-xl border border-[#cde0d9] hover:bg-[#f2f8f5] text-[#142421] text-xs font-medium inline-flex items-center gap-1.5"
                      aria-label="Download PDF"
                    >
                      <Download className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDeleteOne(item.id)}
                      className="min-h-[38px] px-3 rounded-xl border border-[#f0c7c7] hover:bg-[#fef2f2] text-[#991b1b] text-xs inline-flex items-center"
                      aria-label="Delete assessment"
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
    </div>
  );
}
