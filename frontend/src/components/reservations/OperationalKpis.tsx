import { AlertTriangle, CalendarCheck2, Euro, ShieldCheck } from 'lucide-react';
import type { OperationalSummary } from '../../types/prediction.types';

interface OperationalKpisProps {
  summary: OperationalSummary | null;
}

export const OperationalKpis = ({ summary }: OperationalKpisProps) => {
  const pendingCount = summary?.pending_count ?? 0;
  const expectedArrivals = summary?.expected_arrivals ?? 0;
  const expectedCancellations = summary?.expected_cancellations ?? 0;

  const cards = [
    {
      label: 'Llegadas esperadas',
      value: summary ? `${expectedArrivals.toFixed(1)} / ${pendingCount}` : '0 / 0',
      subtext: `~${expectedCancellations.toFixed(1)} bajas probables · ${
        summary?.high_risk_pending_count ?? 0
      } alerta alta`,
      icon: CalendarCheck2,
      tone: 'text-forest-900 bg-forest-50',
    },
    {
      label: 'Ingresos activos',
      value: `€${(summary?.active_projected_revenue ?? 0).toLocaleString('es-MX', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0,
      })}`,
      subtext: `Ajustado por riesgo: €${(
        summary?.expected_confirmed_revenue ?? 0
      ).toLocaleString('es-MX', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0,
      })}`,
      icon: Euro,
      tone: 'text-stone-800 bg-stone-100',
    },
    {
      label: 'Ingresos en riesgo',
      value: `€${(summary?.revenue_at_risk ?? 0).toLocaleString('es-MX', {
        minimumFractionDigits: 0,
        maximumFractionDigits: 0,
      })}`,
      subtext: 'Reservas pendientes riesgo medio/alto',
      icon: AlertTriangle,
      tone: 'text-amber-800 bg-amber-50',
    },
    {
      label: 'Check-ins confirmados',
      value: summary ? String(summary.checked_in_count) : '0',
      subtext: `${summary?.canceled_count ?? 0} cancelaciones registradas`,
      icon: ShieldCheck,
      tone: 'text-forest-900 bg-forest-50',
    },
  ];

  return (
    <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {cards.map(({ label, value, subtext, icon: Icon, tone }) => (
        <div
          key={label}
          className="rounded-xl border border-stone-200 bg-white p-4 transition-colors hover:border-stone-300"
        >
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-stone-500">{label}</span>
            <span className={`rounded-lg p-1.5 ${tone}`}>
              <Icon className="h-4 w-4" />
            </span>
          </div>
          <p className="mt-2 text-2xl font-bold tracking-tight text-stone-900 tabular-nums">
            {value}
          </p>
          <p className="mt-1 text-xs text-stone-500">{subtext}</p>
        </div>
      ))}
    </div>
  );
};
