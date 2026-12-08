interface FormActionsProps {
  onCancel?: () => void;
  submitLabel: string;
  isSubmitting?: boolean;
}

export const FormActions = ({
  onCancel,
  submitLabel,
  isSubmitting = false,
}: FormActionsProps) => {
  return (
    <div className="flex justify-end gap-2 pt-2">
      {onCancel && (
        <button
          type="button"
          onClick={onCancel}
          disabled={isSubmitting}
          className="rounded-lg border border-stone-200 px-4 py-2 text-xs font-medium text-stone-700 hover:bg-stone-50"
        >
          Cancelar
        </button>
      )}
      <button
        type="submit"
        disabled={isSubmitting}
        className="rounded-lg bg-forest-900 px-4 py-2 text-xs font-medium text-white shadow-2xs hover:bg-forest-800 disabled:opacity-50"
      >
        {isSubmitting ? 'Guardando...' : submitLabel}
      </button>
    </div>
  );
};
