import { useReservationEditForm } from '../../hooks/useReservationEditForm';
import type {
  PredictionRecord,
  UpdatePredictionPayload,
} from '../../types/prediction.types';
import { AlertBanner } from '../common/AlertBanner';
import { FormActions } from '../common/FormActions';
import { FormInput } from '../common/FormInput';
import { FormSelect } from '../common/FormSelect';
import { FormTextarea } from '../common/FormTextarea';
import { Modal } from '../common/Modal';

interface ReservationEditModalProps {
  isOpen: boolean;
  reservation: PredictionRecord | null;
  isSaving: boolean;
  onClose: () => void;
  onSubmit: (payload: UpdatePredictionPayload) => Promise<void>;
}

export const ReservationEditModal = ({
  isOpen,
  reservation,
  isSaving,
  onClose,
  onSubmit,
}: ReservationEditModalProps) => {
  const { register, errors, submitError, handleFormSubmit } =
    useReservationEditForm({
      reservation,
      onSubmit,
    });

  return (
    <Modal isOpen={isOpen} title="Actualizar estado de reserva" onClose={onClose}>
      <form onSubmit={handleFormSubmit} className="space-y-4">
        {submitError && <AlertBanner message={submitError} />}

        <FormInput
          label="Huésped o referencia"
          registration={register('booking_label', { required: 'Campo obligatorio.' })}
          error={errors.booking_label?.message}
        />

        <FormSelect
          label="Estado operativo"
          registration={register('actual_outcome')}
          options={[
            { value: 'pending', label: 'Por llegar (Pendiente)' },
            { value: 'checked_in', label: 'Check-In realizado' },
            { value: 'canceled', label: 'Cancelada' },
          ]}
        />

        <FormTextarea
          label="Notas de seguimiento"
          rows={3}
          placeholder="Ej. Confirmó llegada por WhatsApp..."
          registration={register('notes')}
        />

        <FormActions
          onCancel={onClose}
          submitLabel="Guardar cambios"
          isSubmitting={isSaving}
        />
      </form>
    </Modal>
  );
};
