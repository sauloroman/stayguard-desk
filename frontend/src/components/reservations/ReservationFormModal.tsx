import { useReservationForm } from '../../hooks/useReservationForm';
import type { CreatePredictionPayload } from '../../types/prediction.types';
import { AlertBanner } from '../common/AlertBanner';
import { FormActions } from '../common/FormActions';
import { FormInput } from '../common/FormInput';
import { FormSelect } from '../common/FormSelect';
import { FormTextarea } from '../common/FormTextarea';
import { Modal } from '../common/Modal';

interface ReservationFormModalProps {
  isOpen: boolean;
  isSaving: boolean;
  onClose: () => void;
  onSubmit: (payload: CreatePredictionPayload) => Promise<void>;
}

export const ReservationFormModal = ({
  isOpen,
  isSaving,
  onClose,
  onSubmit,
}: ReservationFormModalProps) => {
  const { register, errors, submitError, stayPreview, handleFormSubmit } =
    useReservationForm({ onSubmit });

  return (
    <Modal
      isOpen={isOpen}
      title="Registrar nueva reserva"
      onClose={onClose}
      maxWidthClass="max-w-3xl"
    >
      <form onSubmit={handleFormSubmit} className="space-y-5">
        {submitError && <AlertBanner message={submitError} />}

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <FormInput
            label="Nombre del huésped o referencia"
            placeholder="Ej. Familia Morales · #408"
            registration={register('booking_label', { required: 'Ingresa un nombre o referencia.' })}
            error={errors.booking_label?.message}
          />
          <FormSelect
            label="Propiedad"
            registration={register('hotel')}
            options={[
              { value: 'City Hotel', label: 'City Hotel (Urbano)' },
              { value: 'Resort Hotel', label: 'Resort Hotel (Vacacional)' },
            ]}
          />
          <FormInput
            label="Fecha de entrada (Check-in)"
            type="date"
            registration={register('check_in_date', { required: 'Fecha requerida.' })}
            error={errors.check_in_date?.message}
          />
          <FormInput
            label="Fecha de salida (Check-out)"
            type="date"
            registration={register('check_out_date', { required: 'Fecha requerida.' })}
            error={errors.check_out_date?.message}
          />
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-forest-200 bg-forest-50/70 px-4 py-2.5 text-xs text-forest-950">
          <span>
            Estancia calculada: <strong>{stayPreview.nights} noches</strong> ·{' '}
            <strong>{stayPreview.leadDays} días</strong> de anticipación
          </span>
          <span className="font-semibold tabular-nums">
            Total estimado: €{stayPreview.estimatedTotal.toLocaleString('es-MX')}
          </span>
        </div>

        <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
          <FormInput
            label="Adultos"
            type="number"
            min={1}
            registration={register('adults', { min: 0 })}
          />
          <FormInput
            label="Niños"
            type="number"
            min={0}
            registration={register('children', { min: 0 })}
          />
          <FormInput
            label="Bebés"
            type="number"
            min={0}
            registration={register('babies', { min: 0 })}
          />
          <FormInput
            label="Tarifa / noche (EUR)"
            type="number"
            step="0.5"
            min={0}
            max={1000}
            registration={register('adr', { min: 0, max: 1000 })}
          />
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <FormSelect
            label="Tipo de habitación"
            registration={register('reserved_room_type')}
            options={['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'L'].map((r) => ({
              value: r,
              label: `Categoría ${r}`,
            }))}
          />
          <FormSelect
            label="Plan de alimentos"
            registration={register('meal')}
            options={[
              { value: 'BB', label: 'Desayuno incluido (BB)' },
              { value: 'HB', label: 'Media pensión (HB)' },
              { value: 'FB', label: 'Pensión completa (FB)' },
              { value: 'SC', label: 'Solo habitación (SC)' },
            ]}
          />
          <FormSelect
            label="Garantía / Depósito"
            registration={register('deposit_type')}
            options={[
              { value: 'No Deposit', label: 'Sin depósito previo' },
              { value: 'Refundable', label: 'Depósito reembolsable' },
              { value: 'Non Refund', label: 'Pago no reembolsable' },
            ]}
          />
          <FormSelect
            label="Canal de reserva"
            registration={register('market_segment')}
            options={[
              { value: 'Online TA', label: 'Agencia en línea (OTA)' },
              { value: 'Direct', label: 'Reserva directa' },
              { value: 'Offline TA/TO', label: 'Agencia tradicional' },
              { value: 'Groups', label: 'Grupo / Evento' },
              { value: 'Corporate', label: 'Convenio corporativo' },
              { value: 'Complementary', label: 'Cortesía' },
            ]}
          />
          <FormInput
            label="Lugares de parking"
            type="number"
            min={0}
            registration={register('required_car_parking_spaces', { min: 0 })}
          />
          <FormInput
            label="Peticiones especiales"
            type="number"
            min={0}
            registration={register('total_of_special_requests', { min: 0 })}
          />
          <FormInput
            label="Cancelaciones previas"
            type="number"
            min={0}
            registration={register('previous_cancellations', { min: 0 })}
          />
          <FormInput
            label="Estancias previas ok"
            type="number"
            min={0}
            registration={register('previous_bookings_not_canceled', { min: 0 })}
          />
          <FormSelect
            label="Cliente frecuente"
            registration={register('is_repeated_guest')}
            options={[
              { value: '0', label: 'No (primera vez)' },
              { value: '1', label: 'Sí (huésped recurrente)' },
            ]}
          />
        </div>

        <FormTextarea
          label="Notas de recepción"
          rows={2}
          placeholder="Ej. Llega tarde, solicitó cuna o vista al jardín..."
          registration={register('notes')}
        />

        <FormActions
          onCancel={onClose}
          submitLabel="Registrar reserva"
          isSubmitting={isSaving}
        />
      </form>
    </Modal>
  );
};
