import { Play, Save } from 'lucide-react';
import { AlertBanner } from '../components/common/AlertBanner';
import { PageHeader } from '../components/common/PageHeader';
import { RiskBadge } from '../components/reservations/RiskBadge';
import { usePolicySimulatorPage } from '../hooks/usePolicySimulatorPage';

export const PolicySimulatorPage = () => {
  const {
    testCases,
    isLoading,
    isSaving,
    errorMessage,
    simError,
    scenarioLabel,
    setScenarioLabel,
    scenario,
    simulationResult,
    updateField,
    runSimulation,
    loadRepresentativeCase,
  } = usePolicySimulatorPage();

  return (
    <section className="space-y-6">
      <PageHeader
        title="Simulador de Políticas y Casos Representativos"
        description="Evalúa cómo cambian las probabilidades de cancelación al ajustar depósito, anticipación o beneficios, o carga los casos de prueba de referencia."
        totalLabel={`${testCases.length} casos de referencia`}
      />

      {(errorMessage || simError) && (
        <AlertBanner message={errorMessage ?? simError ?? ''} />
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="lg:col-span-7 rounded-xl border border-stone-200 bg-white p-5 space-y-4">
          <h2 className="text-sm font-semibold text-stone-900">
            Parámetros de política comercial
          </h2>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Nombre del escenario
              </label>
              <input
                type="text"
                value={scenarioLabel}
                onChange={(e) => setScenarioLabel(e.target.value)}
                className="w-full rounded-lg border border-stone-200 px-3 py-2 text-sm text-stone-900 focus:border-forest-800 focus:outline-none"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Propiedad
              </label>
              <select
                value={scenario.hotel}
                onChange={(e) =>
                  updateField('hotel', e.target.value as 'City Hotel' | 'Resort Hotel')
                }
                className="w-full rounded-lg border border-stone-200 bg-white px-3 py-2 text-sm text-stone-900"
              >
                <option value="City Hotel">City Hotel</option>
                <option value="Resort Hotel">Resort Hotel</option>
              </select>
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Garantía / Depósito
              </label>
              <select
                value={scenario.deposit_type}
                onChange={(e) =>
                  updateField(
                    'deposit_type',
                    e.target.value as 'No Deposit' | 'Non Refund' | 'Refundable'
                  )
                }
                className="w-full rounded-lg border border-stone-200 bg-white px-3 py-2 text-sm text-stone-900"
              >
                <option value="No Deposit">Sin depósito</option>
                <option value="Refundable">Depósito reembolsable</option>
                <option value="Non Refund">No reembolsable</option>
              </select>
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Canal de reserva
              </label>
              <select
                value={scenario.market_segment}
                onChange={(e) =>
                  updateField(
                    'market_segment',
                    e.target.value as typeof scenario.market_segment
                  )
                }
                className="w-full rounded-lg border border-stone-200 bg-white px-3 py-2 text-sm text-stone-900"
              >
                <option value="Online TA">Agencia en línea (Online TA)</option>
                <option value="Direct">Directa</option>
                <option value="Offline TA/TO">Agencia tradicional</option>
                <option value="Groups">Grupos</option>
                <option value="Corporate">Corporativo</option>
                <option value="Complementary">Cortesía</option>
              </select>
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Anticipación (días): {scenario.lead_time}
              </label>
              <input
                type="range"
                min={0}
                max={365}
                value={scenario.lead_time}
                onChange={(e) => updateField('lead_time', Number(e.target.value))}
                className="w-full accent-forest-900"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Tarifa ADR (EUR): €{scenario.adr}
              </label>
              <input
                type="range"
                min={0}
                max={400}
                step={5}
                value={scenario.adr}
                onChange={(e) => updateField('adr', Number(e.target.value))}
                className="w-full accent-forest-900"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Lugares de estacionamiento
              </label>
              <input
                type="number"
                min={0}
                max={5}
                value={scenario.required_car_parking_spaces}
                onChange={(e) =>
                  updateField('required_car_parking_spaces', Number(e.target.value))
                }
                className="w-full rounded-lg border border-stone-200 px-3 py-2 text-sm text-stone-900"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold text-stone-700">
                Peticiones especiales
              </label>
              <input
                type="number"
                min={0}
                max={5}
                value={scenario.total_of_special_requests}
                onChange={(e) =>
                  updateField('total_of_special_requests', Number(e.target.value))
                }
                className="w-full rounded-lg border border-stone-200 px-3 py-2 text-sm text-stone-900"
              />
            </div>
          </div>

          <div className="flex flex-wrap gap-2 pt-2">
            <button
              type="button"
              disabled={isSaving}
              onClick={() => runSimulation(scenario, scenarioLabel, false)}
              className="inline-flex items-center gap-1.5 rounded-lg bg-forest-900 px-4 py-2 text-xs font-semibold text-white hover:bg-forest-800 disabled:opacity-50"
            >
              <Play className="h-3.5 w-3.5" />
              {isSaving ? 'Evaluando...' : 'Simular escenario'}
            </button>
            <button
              type="button"
              disabled={isSaving}
              onClick={() => runSimulation(scenario, scenarioLabel, true)}
              className="inline-flex items-center gap-1.5 rounded-lg border border-stone-200 px-4 py-2 text-xs font-semibold text-stone-700 hover:bg-stone-50 disabled:opacity-50"
            >
              <Save className="h-3.5 w-3.5" />
              Simular y guardar en recepción
            </button>
          </div>
        </div>

        <div className="lg:col-span-5 rounded-xl border border-stone-200 bg-white p-5">
          <h2 className="text-sm font-semibold text-stone-900">Resultado de simulación</h2>
          {simulationResult ? (
            <div className="mt-4 space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-stone-500">
                  {simulationResult.booking_label}
                </span>
                <RiskBadge level={simulationResult.xgboost_result.risk_level} />
              </div>

              <div className="rounded-xl border border-stone-200 bg-ivory p-4">
                <p className="text-xs text-stone-500">Riesgo estimado (XGBoost)</p>
                <p className="mt-1 text-3xl font-bold text-stone-900 tabular-nums">
                  {(simulationResult.xgboost_result.cancel_probability * 100).toFixed(1)}%
                </p>
                <p className="mt-1 text-xs text-stone-500">
                  Referencia lineal:{' '}
                  {(simulationResult.baseline_result.cancel_probability * 100).toFixed(1)}%
                </p>
              </div>

              {simulationResult.recommended_action && (
                <div className="rounded-xl border border-forest-200 bg-forest-50/70 p-3.5 text-xs text-forest-950">
                  <strong>Sugerencia operativa:</strong>{' '}
                  {simulationResult.recommended_action}
                </div>
              )}
            </div>
          ) : (
            <p className="mt-6 text-xs text-stone-500">
              Ajusta las políticas de la izquierda o haz clic en cualquiera de los casos de
              referencia abajo para ver la evaluación en vivo.
            </p>
          )}
        </div>
      </div>

      <div>
        <h2 className="mb-3 text-sm font-semibold text-stone-900">
          Casos de prueba representativos y límite
        </h2>
        {isLoading ? (
          <div className="rounded-xl border border-stone-200 bg-white p-6 text-center text-xs text-stone-500">
            Cargando casos representativos...
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {testCases.map((tc) => (
              <div
                key={tc.case_id}
                className="flex flex-col justify-between rounded-xl border border-stone-200 bg-white p-4"
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <span className="inline-block rounded-md bg-stone-100 px-2 py-0.5 text-[11px] font-semibold text-stone-600">
                        {tc.category}
                      </span>
                      <h3 className="mt-1 text-sm font-bold text-stone-900">{tc.title}</h3>
                    </div>
                    <RiskBadge level={tc.xgboost_prediction.risk_level} />
                  </div>
                  <p className="mt-1.5 text-xs text-stone-600">{tc.description}</p>
                </div>

                <div className="mt-4 flex items-center justify-between border-t border-stone-100 pt-3 text-xs">
                  <span className="text-stone-500 tabular-nums">
                    XGBoost:{' '}
                    <strong className="text-stone-900">
                      {(tc.xgboost_prediction.cancel_probability * 100).toFixed(1)}%
                    </strong>{' '}
                    · Base:{' '}
                    {(tc.baseline_prediction.cancel_probability * 100).toFixed(1)}%
                  </span>
                  <button
                    type="button"
                    disabled={isSaving}
                    onClick={() => loadRepresentativeCase(tc, false)}
                    className="rounded-lg border border-forest-200 bg-forest-50 px-3 py-1.5 font-semibold text-forest-900 hover:bg-forest-100"
                  >
                    Cargar y simular
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  );
};
