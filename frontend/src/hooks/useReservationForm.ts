import { useMemo, useState } from 'react';
import { useForm } from 'react-hook-form';
import type { CreatePredictionPayload } from '../types/prediction.types';

export interface ReservationFormValues {
  booking_label: string;
  hotel: 'City Hotel' | 'Resort Hotel';
  check_in_date: string;
  check_out_date: string;
  adults: string;
  children: string;
  babies: string;
  reserved_room_type: 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'H' | 'L';
  meal: 'BB' | 'FB' | 'HB' | 'SC' | 'Undefined';
  market_segment:
    | 'Online TA'
    | 'Offline TA/TO'
    | 'Groups'
    | 'Direct'
    | 'Corporate'
    | 'Complementary'
    | 'Aviation'
    | 'Undefined';
  distribution_channel: 'TA/TO' | 'Direct' | 'Corporate' | 'GDS' | 'Undefined';
  deposit_type: 'No Deposit' | 'Non Refund' | 'Refundable';
  customer_type: 'Transient' | 'Transient-Party' | 'Contract' | 'Group';
  adr: string;
  is_repeated_guest: string;
  previous_cancellations: string;
  previous_bookings_not_canceled: string;
  required_car_parking_spaces: string;
  total_of_special_requests: string;
  has_agent: string;
  has_company: string;
  notes: string;
}

function addDaysIso(offsetDays: number): string {
  const date = new Date();
  date.setDate(date.getDate() + offsetDays);
  return date.toISOString().slice(0, 10);
}

const MONTH_NAMES = [
  'January',
  'February',
  'March',
  'April',
  'May',
  'June',
  'July',
  'August',
  'September',
  'October',
  'November',
  'December',
];

interface UseReservationFormOptions {
  onSubmit: (payload: CreatePredictionPayload) => Promise<void>;
}

export const useReservationForm = ({ onSubmit }: UseReservationFormOptions) => {
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    watch,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<ReservationFormValues>({
    defaultValues: {
      booking_label: '',
      hotel: 'City Hotel',
      check_in_date: addDaysIso(21),
      check_out_date: addDaysIso(24),
      adults: '2',
      children: '0',
      babies: '0',
      reserved_room_type: 'A',
      meal: 'BB',
      market_segment: 'Online TA',
      distribution_channel: 'TA/TO',
      deposit_type: 'No Deposit',
      customer_type: 'Transient',
      adr: '125',
      is_repeated_guest: '0',
      previous_cancellations: '0',
      previous_bookings_not_canceled: '0',
      required_car_parking_spaces: '0',
      total_of_special_requests: '1',
      has_agent: '1',
      has_company: '0',
      notes: '',
    },
  });

  const checkIn = watch('check_in_date');
  const checkOut = watch('check_out_date');
  const adrValue = watch('adr');

  const stayPreview = useMemo(() => {
    const start = new Date(`${checkIn}T00:00:00`);
    const end = new Date(`${checkOut}T00:00:00`);
    const today = new Date();
    today.setHours(0, 0, 0, 0);

    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end <= start) {
      return { nights: 0, leadDays: 0, estimatedTotal: 0 };
    }
    const nights = Math.round((end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24));
    const leadDays = Math.max(0, Math.round((start.getTime() - today.getTime()) / (1000 * 60 * 60 * 24)));
    const rate = Number(adrValue) || 0;
    return {
      nights,
      leadDays,
      estimatedTotal: Number((nights * rate).toFixed(2)),
    };
  }, [checkIn, checkOut, adrValue]);

  const handleFormSubmit = handleSubmit(async (values) => {
    setSubmitError(null);
    const start = new Date(`${values.check_in_date}T00:00:00`);
    const end = new Date(`${values.check_out_date}T00:00:00`);
    if (end <= start) {
      setSubmitError('La fecha de salida debe ser posterior a la fecha de entrada.');
      return;
    }

    const totalGuests =
      Number(values.adults) + Number(values.children) + Number(values.babies);
    if (totalGuests <= 0) {
      setSubmitError('La reserva debe incluir al menos un huésped.');
      return;
    }

    try {
      const payload: CreatePredictionPayload = {
        booking_label: values.booking_label.trim(),
        notes: values.notes.trim(),
        save_to_history: true,
        check_in_date: values.check_in_date,
        check_out_date: values.check_out_date,
        hotel: values.hotel,
        lead_time: stayPreview.leadDays,
        arrival_date_month: MONTH_NAMES[start.getMonth()] ?? 'July',
        arrival_date_week_number: 1,
        arrival_date_day_of_month: start.getDate(),
        stays_in_weekend_nights: 1,
        stays_in_week_nights: Math.max(1, stayPreview.nights - 1),
        adults: Number(values.adults),
        children: Number(values.children),
        babies: Number(values.babies),
        meal: values.meal,
        market_segment: values.market_segment,
        distribution_channel: values.distribution_channel,
        is_repeated_guest: Number(values.is_repeated_guest),
        previous_cancellations: Number(values.previous_cancellations),
        previous_bookings_not_canceled: Number(values.previous_bookings_not_canceled),
        reserved_room_type: values.reserved_room_type,
        booking_changes: 0,
        deposit_type: values.deposit_type,
        has_agent: Number(values.has_agent),
        has_company: Number(values.has_company),
        days_in_waiting_list: 0,
        customer_type: values.customer_type,
        adr: Number(values.adr),
        required_car_parking_spaces: Number(values.required_car_parking_spaces),
        total_of_special_requests: Number(values.total_of_special_requests),
      };

      await onSubmit(payload);
      reset();
    } catch (error) {
      const message =
        error instanceof Error ? error.message : 'No se pudo registrar la reserva.';
      setSubmitError(message);
    }
  });

  return {
    register,
    errors,
    submitError,
    stayPreview,
    handleFormSubmit,
  };
};
