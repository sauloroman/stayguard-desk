import { AlertCircle } from 'lucide-react';

interface AlertBannerProps {
  message: string;
  variant?: 'error' | 'info';
}

export const AlertBanner = ({ message, variant = 'error' }: AlertBannerProps) => {
  const styles =
    variant === 'error'
      ? 'border-rose-200 bg-rose-50 text-rose-700'
      : 'border-indigo-200 bg-indigo-50 text-indigo-700';

  return (
    <div className={`mb-4 flex items-center gap-2.5 rounded-lg border px-4 py-3 text-sm ${styles}`}>
      <AlertCircle className="h-4 w-4 shrink-0" />
      <span>{message}</span>
    </div>
  );
};
