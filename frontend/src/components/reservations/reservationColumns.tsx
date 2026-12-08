import { Check, Eye, Pencil, Trash2, XCircle } from 'lucide-react';
import type { ActualOutcome, PredictionRecord } from '../../types/prediction.types';
import type { TableColumn } from '../common/DataTable';
import { RiskBadge } from './RiskBadge';

const OUTCOME_BADGES: Record<ActualOutcome, { text: string; style: string }> = {
  pending: { text: 'Por llegar', style: 'bg-stone-100 text-stone-700' },
  checked_in: { text: 'Check-In', style: 'bg-forest-100 text-forest-900' },
  canceled: { text: 'Cancelada', style: 'bg-rose-100 text-rose-800' },
};

interface BuildReservationColumnsParams {
  onViewDetail: (record: PredictionRecord) => void;
  onQuickOutcome: (record: PredictionRecord, outcome: ActualOutcome) => void;
  onEdit: (record: PredictionRecord) => void;
  onDelete: (record: PredictionRecord) => void;
}

export const buildReservationColumns = ({
  onViewDetail,
  onQuickOutcome,
  onEdit,
  onDelete,
}: BuildReservationColumnsParams): TableColumn<PredictionRecord>[] => [
  {
    key: 'booking_label',
    header: 'Huésped / Estancia',
    sortField: 'booking_label',
    render: (item) => (
      <div>
        <p className="font-semibold text-stone-900">{item.booking_label}</p>
        <p className="text-xs text-stone-500">
          {item.booking_input.hotel} ·{' '}
          {item.check_in_date && item.check_out_date
            ? `${item.check_in_date} → ${item.check_out_date}`
            : `${item.booking_input.total_nights ?? 1} noches (${item.booking_input.lead_time}d ant.)`}
        </p>
      </div>
    ),
  },
  {
    key: 'revenue',
    header: 'Importe',
    sortField: 'estimated_revenue',
    render: (item) => (
      <div className="tabular-nums">
        <p className="font-medium text-stone-900">
          €{(item.estimated_revenue ?? item.booking_input.adr ?? 0).toLocaleString('es-MX')}
        </p>
        <p className="text-[11px] text-stone-500">{item.booking_input.deposit_type}</p>
      </div>
    ),
  },
  {
    key: 'risk',
    header: 'Alerta de cancelación',
    sortField: 'cancel_probability',
    render: (item) => (
      <div className="flex flex-col items-start gap-1">
        <div className="flex items-center gap-2">
          <RiskBadge level={item.xgboost_result.risk_level} />
          <span className="text-xs font-semibold text-stone-700 tabular-nums">
            {(item.xgboost_result.cancel_probability * 100).toFixed(0)}%
          </span>
        </div>
        {item.recommended_action && (
          <p className="max-w-xs truncate text-[11px] text-stone-500" title={item.recommended_action}>
            {item.recommended_action}
          </p>
        )}
      </div>
    ),
  },
  {
    key: 'actual_outcome',
    header: 'Estado',
    sortField: 'actual_outcome',
    render: (item) => {
      const badge = OUTCOME_BADGES[item.actual_outcome] ?? OUTCOME_BADGES.pending;
      return (
        <span
          className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold ${badge.style}`}
        >
          {badge.text}
        </span>
      );
    },
  },
  {
    key: 'actions',
    header: 'Acciones',
    render: (item) => (
      <div className="flex items-center gap-1">
        <button
          type="button"
          onClick={() => onViewDetail(item)}
          className="rounded-lg p-1.5 text-stone-500 hover:bg-stone-100 hover:text-stone-900"
          title="Ver análisis de riesgo"
        >
          <Eye className="h-4 w-4" />
        </button>
        {item.actual_outcome === 'pending' && (
          <>
            <button
              type="button"
              onClick={() => onQuickOutcome(item, 'checked_in')}
              className="rounded-lg p-1.5 text-forest-800 hover:bg-forest-50"
              title="Confirmar Check-In"
            >
              <Check className="h-4 w-4" />
            </button>
            <button
              type="button"
              onClick={() => onQuickOutcome(item, 'canceled')}
              className="rounded-lg p-1.5 text-amber-700 hover:bg-amber-50"
              title="Marcar Cancelada"
            >
              <XCircle className="h-4 w-4" />
            </button>
          </>
        )}
        <button
          type="button"
          onClick={() => onEdit(item)}
          className="rounded-lg p-1.5 text-stone-500 hover:bg-stone-100 hover:text-stone-900"
          title="Editar seguimiento"
        >
          <Pencil className="h-4 w-4" />
        </button>
        <button
          type="button"
          onClick={() => onDelete(item)}
          className="rounded-lg p-1.5 text-stone-500 hover:bg-rose-50 hover:text-rose-700"
          title="Eliminar reserva"
        >
          <Trash2 className="h-4 w-4" />
        </button>
      </div>
    ),
  },
];
