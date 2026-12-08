import { useState } from 'react';
import { useForm } from 'react-hook-form';
import type {
  ActualOutcome,
  PredictionRecord,
  UpdatePredictionPayload,
} from '../types/prediction.types';

export interface ReservationEditFormValues {
  booking_label: string;
  actual_outcome: ActualOutcome;
  notes: string;
}

interface UseReservationEditFormOptions {
  reservation: PredictionRecord | null;
  onSubmit: (payload: UpdatePredictionPayload) => Promise<void>;
}

export const useReservationEditForm = ({
  reservation,
  onSubmit,
}: UseReservationEditFormOptions) => {
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ReservationEditFormValues>({
    values: {
      booking_label: reservation?.booking_label ?? '',
      actual_outcome: reservation?.actual_outcome ?? 'pending',
      notes: reservation?.notes ?? '',
    },
  });

  const handleFormSubmit = handleSubmit(async (values) => {
    setSubmitError(null);
    try {
      await onSubmit({
        booking_label: values.booking_label.trim(),
        actual_outcome: values.actual_outcome,
        notes: values.notes.trim(),
      });
    } catch (error) {
      const message =
        error instanceof Error ? error.message : 'No se pudo actualizar la reserva.';
      setSubmitError(message);
    }
  });

  return {
    register,
    errors,
    submitError,
    handleFormSubmit,
  };
};
