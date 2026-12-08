import type { RiskLevel } from '../../types/prediction.types';

export const RiskBadge = ({ level }: { level: RiskLevel }) => {
  const styles: Record<RiskLevel, string> = {
    Bajo: 'border-forest-200 bg-forest-50 text-forest-900',
    Moderado: 'border-amber-200 bg-amber-50 text-amber-800',
    Alto: 'border-rose-200 bg-rose-50 text-rose-800',
  };

  const labels: Record<RiskLevel, string> = {
    Bajo: 'Estable',
    Moderado: 'Riesgo moderado',
    Alto: 'Riesgo alto',
  };

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${styles[level]}`}
    >
      {labels[level]}
    </span>
  );
};
