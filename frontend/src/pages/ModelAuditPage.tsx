import { AlertBanner } from '../components/common/AlertBanner';
import { PageHeader } from '../components/common/PageHeader';
import { useModelAuditPage } from '../hooks/useModelAuditPage';

const REPORT_FIGURES = [
  { file: '04_model_comparison_test.png', title: 'Comparativa F1 y ROC-AUC en Test' },
  { file: '05_confusion_matrix_xgboost.png', title: 'Matriz de confusión — XGBoost Tuned' },
  { file: '06_roc_pr_curves.png', title: 'Curvas ROC y Precision-Recall' },
  { file: '07_feature_importance_top15.png', title: 'Top 15 variables más influyentes' },
];

export const ModelAuditPage = () => {
  const {
    experiments,
    datasetSummary,
    liveFeedback,
    isLoading,
    errorMessage,
    figureUrl,
  } = useModelAuditPage();

  const xgbRow = experiments?.test_metrics.find((m) => m.model === 'XGBoost (Tuned)');

  return (
    <section className="space-y-6">
      <PageHeader
        title="Auditoría del Modelo y Evidencia Experimental"
        description="Respaldo reproducible sobre el conjunto de prueba intacto (12,527 reservas) comparando líneas base contra XGBoost."
        totalLabel={datasetSummary?.license ?? 'CC BY 4.0'}
      />

      {errorMessage && <AlertBanner message={errorMessage} />}

      {datasetSummary && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-stone-200 bg-white p-4">
            <p className="text-xs text-stone-500">Dataset real ({datasetSummary.license})</p>
            <p className="mt-1 text-base font-bold text-stone-900">{datasetSummary.name}</p>
            <p className="mt-1 text-[11px] text-stone-500">{datasetSummary.authors}</p>
          </div>
          <div className="rounded-xl border border-stone-200 bg-white p-4">
            <p className="text-xs text-stone-500">Registros limpios (sin duplicados)</p>
            <p className="mt-1 text-2xl font-bold text-stone-900 tabular-nums">
              {datasetSummary.cleaning?.clean_rows.toLocaleString() ?? '83,512'}
            </p>
            <p className="mt-1 text-[11px] text-stone-500">
              Original: {datasetSummary.cleaning?.raw_rows.toLocaleString() ?? '119,390'} filas
            </p>
          </div>
          <div className="rounded-xl border border-stone-200 bg-white p-4">
            <p className="text-xs text-stone-500">XGBoost ROC-AUC (Test)</p>
            <p className="mt-1 text-2xl font-bold text-forest-900 tabular-nums">
              {xgbRow ? xgbRow.roc_auc.toFixed(4) : '—'}
            </p>
            <p className="mt-1 text-[11px] text-stone-500">
              F1-Score: {xgbRow?.f1_score.toFixed(4) ?? '—'}
            </p>
          </div>
          <div className="rounded-xl border border-stone-200 bg-white p-4">
            <p className="text-xs text-stone-500">Exactitud en Test</p>
            <p className="mt-1 text-2xl font-bold text-stone-900 tabular-nums">
              {xgbRow ? `${(xgbRow.accuracy * 100).toFixed(2)}%` : '—'}
            </p>
            <p className="mt-1 text-[11px] text-stone-500">
              Precision: {xgbRow ? `${(xgbRow.precision * 100).toFixed(1)}%` : '—'} · Recall:{' '}
              {xgbRow ? `${(xgbRow.recall * 100).toFixed(1)}%` : '—'}
            </p>
          </div>
        </div>
      )}

      {liveFeedback && (
        <div className="rounded-xl border border-forest-200 bg-white p-5">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <span className="inline-block rounded-full border border-forest-200 bg-forest-50 px-2.5 py-0.5 text-[11px] font-semibold text-forest-900">
                Monitoreo en producción · MongoDB Atlas
              </span>
              <h2 className="mt-1.5 text-base font-bold text-stone-900">
                Desempeño en vivo sobre reservas cerradas
              </h2>
              <p className="text-xs text-stone-600">
                Compara lo que predijo XGBoost al crear la reserva frente al resultado real
                confirmado en Recepción (Check-In vs. Cancelada).
              </p>
            </div>
            <div className="text-left sm:text-right">
              <p className="text-3xl font-bold text-forest-900 tabular-nums">
                {liveFeedback.accuracy !== null
                  ? `${(liveFeedback.accuracy * 100).toFixed(1)}%`
                  : 'Sin cierres'}
              </p>
              <p className="text-xs text-stone-500">
                {liveFeedback.correct_count} de {liveFeedback.closed_count} reservas cerradas acertadas
              </p>
            </div>
          </div>

          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4 text-xs">
            <div className="rounded-lg border border-stone-200 bg-ivory p-3">
              <span className="text-stone-500">Llegada prevista y real (TN)</span>
              <p className="mt-1 text-lg font-bold text-stone-900 tabular-nums">
                {liveFeedback.confusion_matrix.tn}
              </p>
            </div>
            <div className="rounded-lg border border-stone-200 bg-ivory p-3">
              <span className="text-stone-500">Cancelación prevista y real (TP)</span>
              <p className="mt-1 text-lg font-bold text-forest-900 tabular-nums">
                {liveFeedback.confusion_matrix.tp}
              </p>
            </div>
            <div className="rounded-lg border border-stone-200 bg-ivory p-3">
              <span className="text-stone-500">Falsa alarma (FP)</span>
              <p className="mt-1 text-lg font-bold text-amber-700 tabular-nums">
                {liveFeedback.confusion_matrix.fp}
              </p>
            </div>
            <div className="rounded-lg border border-stone-200 bg-ivory p-3">
              <span className="text-stone-500">Cancelación no detectada (FN)</span>
              <p className="mt-1 text-lg font-bold text-rose-700 tabular-nums">
                {liveFeedback.confusion_matrix.fn}
              </p>
            </div>
          </div>
        </div>
      )}

      {isLoading ? (
        <div className="rounded-xl border border-stone-200 bg-white p-8 text-center text-sm text-stone-500">
          Cargando métricas de evaluación...
        </div>
      ) : (
        experiments && (
          <>
            <div className="overflow-hidden rounded-xl border border-stone-200 bg-white">
              <div className="border-b border-stone-200 px-5 py-3.5">
                <h2 className="text-sm font-semibold text-stone-900">
                  Comparativa oficial en conjunto de prueba ({experiments.evaluated_on})
                </h2>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="bg-ivory text-xs font-semibold uppercase text-stone-600">
                    <tr>
                      <th className="px-4 py-3">Modelo</th>
                      <th className="px-4 py-3">Accuracy</th>
                      <th className="px-4 py-3">Precision</th>
                      <th className="px-4 py-3">Recall</th>
                      <th className="px-4 py-3">F1-Score</th>
                      <th className="px-4 py-3">ROC-AUC</th>
                      <th className="px-4 py-3">PR-AUC</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-stone-100 tabular-nums">
                    {experiments.test_metrics.map((row) => {
                      const isWinner = row.model === 'XGBoost (Tuned)';
                      return (
                        <tr
                          key={row.model}
                          className={isWinner ? 'bg-forest-50/70 font-semibold' : ''}
                        >
                          <td className="px-4 py-3 text-stone-900">{row.model}</td>
                          <td className="px-4 py-3">{row.accuracy.toFixed(4)}</td>
                          <td className="px-4 py-3">{row.precision.toFixed(4)}</td>
                          <td className="px-4 py-3">{row.recall.toFixed(4)}</td>
                          <td className="px-4 py-3">{row.f1_score.toFixed(4)}</td>
                          <td className="px-4 py-3 text-forest-900">{row.roc_auc.toFixed(4)}</td>
                          <td className="px-4 py-3">{row.pr_auc.toFixed(4)}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
              {REPORT_FIGURES.map((fig) => (
                <div
                  key={fig.file}
                  className="overflow-hidden rounded-xl border border-stone-200 bg-white p-4"
                >
                  <h3 className="mb-3 text-sm font-semibold text-stone-800">{fig.title}</h3>
                  <img
                    src={figureUrl(fig.file)}
                    alt={fig.title}
                    className="w-full rounded-lg border border-stone-100"
                    loading="lazy"
                  />
                </div>
              ))}
            </div>
          </>
        )
      )}
    </section>
  );
};
