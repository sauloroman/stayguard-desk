import type { SelectHTMLAttributes } from 'react';
import type { UseFormRegisterReturn } from 'react-hook-form';
import { FormField } from './FormField';

export interface SelectOption {
  value: string | number;
  label: string;
}

interface FormSelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label: string;
  options: SelectOption[];
  registration: UseFormRegisterReturn;
  error?: string;
  hint?: string;
}

export const FormSelect = ({
  label,
  options,
  registration,
  error,
  hint,
  className = '',
  ...props
}: FormSelectProps) => {
  return (
    <FormField label={label} error={error} hint={hint}>
      <select
        {...registration}
        {...props}
        className={`w-full rounded-lg border bg-white px-3 py-2 text-sm text-stone-900 focus:outline-none focus:ring-2 ${
          error
            ? 'border-rose-300 focus:border-rose-500 focus:ring-rose-500/20'
            : 'border-stone-200 focus:border-forest-800 focus:ring-forest-800/15'
        } ${className}`}
      >
        {options.map((opt) => (
          <option key={String(opt.value)} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </FormField>
  );
};
