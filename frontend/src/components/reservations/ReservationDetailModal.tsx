import { ArrowDownRight, ArrowUpRight, CheckCircle2, Info } from 'lucide-react';
import type { PredictionRecord } from '../../types/prediction.types';
import { Modal } from '../common/Modal';
import { RiskBadge } from './RiskBadge';

interface ReservationDetailModalProps {
  isOpen: boolean;
  reservation: PredictionRecord | null;
  onClose: () => void;
}

const FEATURE_LABELS: Record<string, string> = {
  lead_time: 'Días de anticipación',
  deposit_type: 'Tipo de depósito',
  required_car_parking_spaces: 'Estacionamiento solicitado',
  market_segment: 'Canal de reserva',
  previous_cancellations: 'Cancelaciones previas',
  previous_bookings_not_canceled: 'Estancias previas cumplidas',
  total_of_special_requests: 'Peticiones especiales',
  adr: 'Tarifa promedio por noche',
  customer_type: 'Tipo de cliente',
  hotel: 'Propiedad',
  booking_changes: 'Cambios en la reserva',
  has_agent: 'Intermediario de agencia',
  total_nights: 'Noches totales',
  is_repeated_guest: 'Huésped frecuente',
  arrival_date_month: 'Mes de llegada',
  reserved_room_type: 'Categoría de habitación',
  meal: 'Plan de alimentos',
};

export const ReservationDetailModal = ({
  isOpen,
  reservation,
  onClose,
}: ReservationDetailModalProps) => {
  if (!reservation) return null;

  const probPct = (reservation.xgboost_result.cancel_probability * 100).toFixed(1);
  const basePct = (reservation.baseline_result.cancel_probability * 100).toFixed(1);

  return (
    <Modal
      isOpen={isOpen}
      title="Análisis de riesgo de la reserva"
      onClose={onClose}
      maxWidthClass="max-w-xl"
    >
      <div className="space-y-5">
        <div className="flex flex-wrap items-start justify-between gap-3 border-b border-stone-200 pb-4">
          <div>
            <h4 className="text-lg font-bold text-stone-900">
              {reservation.booking_label}
            </h4>
            <p className="text-xs text-stone-500">
              {reservation.booking_input.hotel} ·{' '}
              {reservation.check_in_date && reservation.check_out_date
                ? `${reservation.check_in_date} → ${reservation.check_out_date}`
                : `${reservation.booking_input.total_nights ?? 1} noches (${reservation.booking_input.lead_time}d anticipación)`}
            </p>
          </div>
          <RiskBadge level={reservation.xgboost_result.risk_level} />
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div className="rounded-xl border border-stone-200 bg-ivory p-4">
            <span className="text-xs font-medium text-stone-500">
              Probabilidad de cancelación
            </span>
            <p className="mt-1 text-3xl font-bold text-stone-900 tabular-nums">
              {probPct}%
            </p>
            <p className="mt-1 text-[11px] text-stone-500">
              Referencia lineal: {basePct}%
            </p>
          </div>

          <div className="rounded-xl border border-forest-200 bg-forest-50/70 p-4">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-forest-900">
              <CheckCircle2 className="h-4 w-4" />
              Acción sugerida para recepción
            </div>
            <p className="mt-1.5 text-xs leading-relaxed text-forest-950">
              {reservation.recommended_action ||
                'Revisar confirmación previa antes de la fecha de llegada.'}
            </p>
          </div>
        </div>

        <div>
          <h5 className="mb-2.5 flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-stone-500">
            <Info className="h-3.5 w-3.5" />
            Factores principales detectados en esta reserva
          </h5>
          <div className="space-y-2">
            {reservation.top_factors.map((factor) => {
              const raisesRisk = factor.importance >= 0;
              const friendlyName =
                FEATURE_LABELS[factor.feature] ?? factor.feature;
              return (
                <div
                  key={factor.feature}
                  className="flex items-center justify-between rounded-lg border border-stone-200 bg-white px-3.5 py-2 text-xs"
                >
                  <div>
                    <span className="font-medium text-stone-900">{friendlyName}</span>
                    <span className="ml-2 text-stone-500">
                      ({String(factor.input_value)})
                    </span>
                  </div>
                  <span
                    className={`inline-flex items-center gap-1 font-semibold ${
                      raisesRisk ? 'text-rose-700' : 'text-forest-800'
                    }`}
                  >
                    {raisesRisk ? (
                      <>
                        <ArrowUpRight className="h-3.5 w-3.5" />
                        Sube riesgo
                      </>
                    ) : (
                      <>
                        <ArrowDownRight className="h-3.5 w-3.5" />
                        Reduce riesgo
                      </>
                    )}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </Modal>
  );
};
