import { useEffect, useState } from 'react';
import { AlertCircle, Loader2 } from 'lucide-react';
import type { Language, ModelInfoPayload } from '../types/rogniti';
import { LanguageToggle } from './LanguageToggle';

interface ModelComparisonViewProps {
  lang: Language;
  onLangChange: (lang: Language) => void;
}

export function ModelComparisonView({ lang, onLangChange }: ModelComparisonViewProps) {
  const [data, setData] = useState<ModelInfoPayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [matrixModel, setMatrixModel] = useState<'random_forest' | 'decision_tree'>('random_forest');

  const fetchInfo = () => {
    setError(null);
    setData(null);
    fetch('/api/model-info')
      .then(async (res) => {
        if (!res.ok) throw new Error('Model evaluation metrics are temporarily unavailable.');
        const payload = await res.json();
        return payload.model_info as ModelInfoPayload;
      })
      .then((info) => setData(info))
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load model metrics.'));
  };

  useEffect(() => {
    fetchInfo();
  }, []);

  if (error) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-4">
        <AlertCircle className="w-8 h-8 text-[#991b1b] mx-auto" />
        <p className="text-sm text-[#4b615d]">{error}</p>
        <button
          type="button"
          onClick={fetchInfo}
          className="px-4 py-2 rounded-xl bg-[#0f766e] text-white text-sm font-semibold"
        >
          {lang === 'hi' ? 'पुनः प्रयास करें' : 'Retry'}
        </button>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-24 flex flex-col items-center gap-3 text-[#4b615d]">
        <Loader2 className="w-6 h-6 animate-spin text-[#0f766e]" />
        <p className="text-sm">
          {lang === 'hi' ? 'मॉडल मूल्यांकन डेटा लोड हो रहा है...' : 'Loading held-out model evaluation report...'}
        </p>
      </div>
    );
  }

  const dt = data.decision_tree;
  const rf = data.random_forest;
  const activeBlock = matrixModel === 'random_forest' ? rf : dt;
  const maxImp = Math.max(0.01, ...data.rf_feature_importances.map((f) => f.importance));

  const shortLabel = (name: string) => (name.length > 14 ? name.slice(0, 13) + '…' : name);

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 pt-5 pb-28 md:pb-14 space-y-8">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="space-y-1.5 max-w-2xl">
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-[#142421]">
            {lang === 'hi'
              ? 'डिसीजन ट्री बनाम रैंडम फॉरेस्ट तुलना'
              : 'Decision Tree vs Random Forest Evaluation'}
          </h1>
          <p className="text-sm sm:text-base text-[#4b615d]">
            {lang === 'hi'
              ? 'यह सभी आंकड़े वास्तविक आयोजित परीक्षण विभाजन (25% held-out test split) और 5-fold क्रॉस-वैलिडेशन से सीधे प्राप्त हैं।'
              : 'Computed live from the real stratified 75/25 held-out test split and 5-fold cross-validation in Scikit-learn.'}
          </p>
          <p className="text-xs font-mono-num text-[#617874]">
            {data.model_version} · {data.dataset_version} · Python {data.environment.python} · scikit-learn{' '}
            {data.environment.scikit_learn} · pandas {data.environment.pandas}
          </p>
        </div>
        <LanguageToggle lang={lang} onChange={onLangChange} />
      </div>

      {/* Headline comparison row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-1">
          <p className="text-xs text-[#5b716d]">Random Forest Accuracy</p>
          <p className="text-2xl sm:text-3xl font-bold font-mono-num text-[#0f766e]">
            {(rf.accuracy * 100).toFixed(1)}%
          </p>
          <p className="text-xs font-mono-num text-[#617874]">
            Macro F1 {(rf.macro_f1 * 100).toFixed(1)}%
          </p>
        </div>
        <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-1">
          <p className="text-xs text-[#5b716d]">Decision Tree Accuracy</p>
          <p className="text-2xl sm:text-3xl font-bold font-mono-num text-[#142421]">
            {(dt.accuracy * 100).toFixed(1)}%
          </p>
          <p className="text-xs font-mono-num text-[#617874]">
            Macro F1 {(dt.macro_f1 * 100).toFixed(1)}%
          </p>
        </div>
        <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-1">
          <p className="text-xs text-[#5b716d]">Test Agreement Rate</p>
          <p className="text-2xl sm:text-3xl font-bold font-mono-num text-[#142421]">
            {(data.comparison.test_agreement_rate * 100).toFixed(1)}%
          </p>
          <p className="text-xs font-mono-num text-[#617874]">
            {data.comparison.test_disagreement_count} disagreements / {data.split.test_rows}
          </p>
        </div>
        <div className="rounded-2xl bg-white border border-[#d8e6e0] p-5 space-y-1">
          <p className="text-xs text-[#5b716d]">Cleaned Dataset Rows</p>
          <p className="text-2xl sm:text-3xl font-bold font-mono-num text-[#142421]">
            {data.data_audit.clean_rows.toLocaleString()}
          </p>
          <p className="text-xs font-mono-num text-[#617874]">
            {data.data_audit.feature_count} features · {data.data_audit.class_count} classes
          </p>
        </div>
      </div>

      {/* Side-by-side metric comparison table */}
      <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-4">
        <div className="space-y-1">
          <h2 className="text-lg font-semibold text-[#142421]">
            {lang === 'hi' ? 'मुख्य मूल्यांकन मापदंड' : 'Side-by-side model metrics'}
          </h2>
          <p className="text-xs sm:text-sm text-[#4b615d]">{data.comparison.selection_note}</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left border-collapse">
            <thead>
              <tr className="border-b border-[#d8e6e0] text-xs text-[#5b716d]">
                <th className="py-2.5 pr-4 font-medium">Metric</th>
                <th className="py-2.5 px-4 font-medium text-right">Decision Tree</th>
                <th className="py-2.5 px-4 font-medium text-right">Random Forest</th>
                <th className="py-2.5 pl-4 font-medium text-right">Delta (RF − DT)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#eaf2ef] font-mono-num text-[#142421]">
              {[
                ['Test Accuracy', dt.accuracy, rf.accuracy],
                ['Balanced Accuracy', dt.balanced_accuracy, rf.balanced_accuracy],
                ['Macro Precision', dt.macro_precision, rf.macro_precision],
                ['Macro Recall', dt.macro_recall, rf.macro_recall],
                ['Macro F1-Score', dt.macro_f1, rf.macro_f1],
                ['5-Fold CV Accuracy (mean)', dt.cv_accuracy_mean, rf.cv_accuracy_mean],
                ['5-Fold CV Macro F1 (mean)', dt.cv_macro_f1_mean, rf.cv_macro_f1_mean],
                ['Train Accuracy', dt.train_accuracy, rf.train_accuracy],
                ['Train–Test Gap', dt.overfit_gap, rf.overfit_gap],
              ].map(([label, dtVal, rfVal]) => {
                const delta = (Number(rfVal) - Number(dtVal)) * 100;
                return (
                  <tr key={String(label)}>
                    <td className="py-2.5 pr-4 font-sans text-[#354c48]">{label}</td>
                    <td className="py-2.5 px-4 text-right">{(Number(dtVal) * 100).toFixed(2)}%</td>
                    <td className="py-2.5 px-4 text-right font-semibold text-[#0f766e]">
                      {(Number(rfVal) * 100).toFixed(2)}%
                    </td>
                    <td className="py-2.5 pl-4 text-right text-[#4b615d]">
                      {delta >= 0 ? '+' : ''}
                      {delta.toFixed(2)}%
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="text-xs text-[#5b716d]">
          Tree complexity: depth {dt.tree_depth}, {dt.tree_leaves} leaves, {dt.tree_nodes} nodes · Random Forest:{' '}
          {rf.n_estimators} trees · {data.calibration_note}
        </p>
      </section>

      {/* Confusion Matrix + Global RF Feature Importance */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <section className="lg:col-span-7 rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-base font-semibold text-[#142421]">
              {lang === 'hi' ? 'कन्फ्यूज़न मैट्रिक्स (Test Set)' : 'Confusion Matrix (Held-Out Test Set)'}
            </h2>
            <div className="inline-flex items-center gap-1 p-1 rounded-xl bg-[#edf5f1]">
              <button
                type="button"
                onClick={() => setMatrixModel('random_forest')}
                className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-colors whitespace-nowrap ${
                  matrixModel === 'random_forest'
                    ? 'bg-white text-[#0f766e] shadow-xs'
                    : 'text-[#4b615d]'
                }`}
              >
                Random Forest
              </button>
              <button
                type="button"
                onClick={() => setMatrixModel('decision_tree')}
                className={`px-3 py-1.5 text-xs font-semibold rounded-lg transition-colors whitespace-nowrap ${
                  matrixModel === 'decision_tree'
                    ? 'bg-white text-[#0f766e] shadow-xs'
                    : 'text-[#4b615d]'
                }`}
              >
                Decision Tree
              </button>
            </div>
          </div>
          <p className="text-xs text-[#5b716d]">
            Rows = actual dataset labels · Columns = model-predicted labels. Diagonal cells indicate correct test matches.
          </p>
          <div className="overflow-x-auto pb-1">
            <table className="border-collapse text-[10px] font-mono-num">
              <thead>
                <tr>
                  <th className="p-1 text-left text-[#5b716d]">Actual \ Pred</th>
                  {data.labels.map((lbl, cIdx) => (
                    <th key={lbl} className="p-1 text-center font-normal text-[#5b716d]" title={lbl}>
                      {cIdx + 1}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {activeBlock.confusion_matrix.map((row, rIdx) => (
                  <tr key={data.labels[rIdx]}>
                    <td className="pr-2 py-0.5 font-sans text-[11px] text-[#354c48] whitespace-nowrap" title={data.labels[rIdx]}>
                      <span className="font-mono-num text-[#6b827d] mr-1">{rIdx + 1}.</span>
                      {shortLabel(data.labels[rIdx])}
                    </td>
                    {row.map((val, cIdx) => {
                      const isDiag = rIdx === cIdx;
                      const intensity = val === 0 ? 0 : Math.min(1, val / 28);
                      const bg = isDiag
                        ? `rgba(15, 118, 110, ${0.14 + intensity * 0.72})`
                        : val > 0
                          ? `rgba(217, 119, 6, ${0.15 + intensity * 0.55})`
                          : '#f6faf8';
                      return (
                        <td
                          key={cIdx}
                          title={`Actual: ${data.labels[rIdx]} → Predicted: ${data.labels[cIdx]} (${val})`}
                          className="w-6 h-6 text-center border border-white"
                          style={{
                            backgroundColor: bg,
                            color: isDiag && intensity > 0.5 ? '#ffffff' : '#142421',
                          }}
                        >
                          {val > 0 ? val : '·'}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Global Feature Importance */}
        <section className="lg:col-span-5 rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-4">
          <div className="space-y-1">
            <h2 className="text-base font-semibold text-[#142421]">
              {lang === 'hi' ? 'प्रमुख लक्षण महत्व (Random Forest)' : 'Top Random Forest Feature Importances'}
            </h2>
            <p className="text-xs text-[#5b716d]">
              Global Gini importance indicates model reliance across the training split — not medical causation.
            </p>
          </div>
          <div className="space-y-2.5 max-h-[380px] overflow-y-auto pr-1">
            {data.rf_feature_importances.slice(0, 14).map((feat) => {
              const pct = Math.round((feat.importance / maxImp) * 100);
              return (
                <div key={feat.symptom_id} className="space-y-1">
                  <div className="flex items-center justify-between gap-2 text-xs">
                    <span className="text-[#142421] truncate">
                      {lang === 'hi' ? feat.label_hi : feat.label_en}
                    </span>
                    <span className="font-mono-num text-[#4b615d] shrink-0">
                      {feat.importance.toFixed(4)}
                    </span>
                  </div>
                  <div className="h-1.5 rounded-full bg-[#e8f2ee] overflow-hidden">
                    <div
                      className="h-full rounded-full bg-[#0f766e]"
                      style={{ width: `${Math.max(3, pct)}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      </div>

      {/* Per-class performance table */}
      <section className="rounded-3xl bg-white border border-[#d8e6e0] p-6 space-y-4">
        <h2 className="text-base font-semibold text-[#142421]">
          {lang === 'hi' ? 'वर्ग-वार प्रदर्शन (Random Forest)' : 'Per-class test performance (Random Forest)'}
        </h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left border-collapse">
            <thead>
              <tr className="border-b border-[#d8e6e0] text-xs text-[#5b716d]">
                <th className="py-2 pr-4 font-medium">Condition Category</th>
                <th className="py-2 px-3 font-medium text-right">Precision</th>
                <th className="py-2 px-3 font-medium text-right">Recall</th>
                <th className="py-2 px-3 font-medium text-right">F1-Score</th>
                <th className="py-2 pl-3 font-medium text-right">Test Support</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#ecf3f0] font-mono-num">
              {rf.per_class.map((row) => (
                <tr key={row.condition}>
                  <td className="py-2 pr-4 font-sans text-[#142421]">{row.condition}</td>
                  <td className="py-2 px-3 text-right">{(row.precision * 100).toFixed(1)}%</td>
                  <td className="py-2 px-3 text-right">{(row.recall * 100).toFixed(1)}%</td>
                  <td className="py-2 px-3 text-right font-semibold text-[#0f766e]">
                    {(row.f1 * 100).toFixed(1)}%
                  </td>
                  <td className="py-2 pl-3 text-right text-[#4b615d]">{row.support}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="pt-3 border-t border-[#e3eeea] text-xs text-[#5b716d] flex flex-wrap gap-x-6 gap-y-1 font-mono-num">
          <span>Raw rows: {data.data_audit.raw_rows}</span>
          <span>Exact duplicates removed: {data.data_audit.exact_duplicates_removed}</span>
          <span>Missing cells imputed: {data.data_audit.missing_symptom_cells_imputed}</span>
          <span>Single-feature leakage flags: {data.data_audit.single_feature_leakage_flags.length}</span>
          <span>Rare classes (&lt;30): {data.data_audit.rare_classes_under_30.length}</span>
        </div>
      </section>
    </div>
  );
}
