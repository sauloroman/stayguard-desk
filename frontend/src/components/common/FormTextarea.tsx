import type { TextareaHTMLAttributes } from 'react';
import type { UseFormRegisterReturn } from 'react-hook-form';
import { FormField } from './FormField';

interface FormTextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  label: string;
  registration: UseFormRegisterReturn;
  error?: string;
}

export const FormTextarea = ({
  label,
  registration,
  error,
  className = '',
  ...props
}: FormTextareaProps) => {
  return (
    <FormField label={label} error={error}>
      <textarea
        {...registration}
        {...props}
        className={`w-full rounded-lg border bg-white px-3 py-2 text-sm text-stone-900 focus:outline-none focus:ring-2 ${
          error
            ? 'border-rose-300 focus:border-rose-500 focus:ring-rose-500/20'
            : 'border-stone-200 focus:border-forest-800 focus:ring-forest-800/15'
        } ${className}`}
      />
    </FormField>
  );
};
