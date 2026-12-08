import type { ReactNode } from 'react';

interface PageHeaderProps {
  title: string;
  description: string;
  totalLabel?: string;
  actions?: ReactNode;
}

export const PageHeader = ({
  title,
  description,
  totalLabel,
  actions,
}: PageHeaderProps) => {
  return (
    <div className="mb-6 flex flex-col gap-4 border-b border-stone-200 pb-5 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <div className="flex items-center gap-2.5">
          <h1 className="text-2xl font-bold tracking-tight text-stone-900">{title}</h1>
          {totalLabel && (
            <span className="rounded-full border border-forest-200 bg-forest-50 px-2.5 py-0.5 text-xs font-semibold text-forest-900">
              {totalLabel}
            </span>
          )}
        </div>
        <p className="mt-1 text-sm text-stone-600">{description}</p>
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  );
};
