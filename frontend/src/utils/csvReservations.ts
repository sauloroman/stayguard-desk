import type { CreatePredictionPayload } from '../types/prediction.types';

function futureIsoDate(offsetDays: number): string {
  const d = new Date();
  d.setDate(d.getDate() + offsetDays);
  return d.toISOString().slice(0, 10);
}

export function downloadSampleReservationsCsv(): void {
  const headers = [
    'booking_label',
    'hotel',
    'check_in_date',
    'check_out_date',
    'adults',
    'children',
    'adr',
    'market_segment',
    'deposit_type',
    'previous_cancellations',
    'required_car_parking_spaces',
    'total_of_special_requests',
    'notes',
  ];

  const rows = [
    [
      'Lote OTA - Carlos Méndez',
      'City Hotel',
      futureIsoDate(195),
      futureIsoDate(199),
      '2',
      '0',
      '130',
      'Online TA',
      'No Deposit',
      '1',
      '0',
      '0',
      'Reserva anticipada de agencia online',
    ],
    [
      'Lote Directo - Familia Vega',
      'Resort Hotel',
      futureIsoDate(8),
      futureIsoDate(11),
      '2',
      '1',
      '165',
      'Direct',
      'No Deposit',
      '0',
      '1',
      '2',
      'Solicitó cuna y estacionamiento',
    ],
    [
      'Lote Grupo - Congreso Norte',
      'City Hotel',
      futureIsoDate(95),
      futureIsoDate(98),
      '2',
      '0',
      '110',
      'Groups',
      'No Deposit',
      '0',
      '0',
      '0',
      'Bloqueo de evento corporativo',
    ],
    [
      'Lote Corp - Laura Jiménez',
      'City Hotel',
      futureIsoDate(18),
      futureIsoDate(20),
      '1',
      '0',
      '98',
      'Corporate',
      'Refundable',
      '0',
      '0',
      '1',
      'Viaje de negocios',
    ],
  ];

  const csvContent = [headers.join(','), ...rows.map((r) => r.join(','))].join('\n');
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'plantilla_reservas_hotel.csv';
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}

export function parseReservationsCsv(csvText: string): CreatePredictionPayload[] {
  const lines = csvText
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean);

  if (lines.length < 2) {
    throw new Error('El archivo CSV debe incluir encabezados y al menos una fila de reserva.');
  }

  const headers = lines[0].split(',').map((h) => h.trim());
  const required = ['booking_label', 'hotel', 'check_in_date', 'check_out_date'];
  for (const col of required) {
    if (!headers.includes(col)) {
      throw new Error(`Falta la columna obligatoria '${col}' en el CSV.`);
    }
  }

  return lines.slice(1).map((line, index) => {
    const cells = line.split(',').map((c) => c.trim());
    const row: Record<string, string> = {};
    headers.forEach((h, i) => {
      row[h] = cells[i] ?? '';
    });

    const hotel = row.hotel === 'Resort Hotel' ? 'Resort Hotel' : 'City Hotel';
    const segment = (row.market_segment || 'Online TA') as CreatePredictionPayload['market_segment'];
    const deposit = (row.deposit_type || 'No Deposit') as CreatePredictionPayload['deposit_type'];

    if (!row.booking_label || !row.check_in_date || !row.check_out_date) {
      throw new Error(`La fila ${index + 2} tiene campos obligatorios vacíos.`);
    }

    return {
      booking_label: row.booking_label,
      hotel,
      check_in_date: row.check_in_date,
      check_out_date: row.check_out_date,
      lead_time: 0,
      arrival_date_month: 'July',
      arrival_date_week_number: 1,
      arrival_date_day_of_month: 1,
      stays_in_weekend_nights: 1,
      stays_in_week_nights: 1,
      adults: Number(row.adults || 2),
      children: Number(row.children || 0),
      babies: Number(row.babies || 0),
      meal: 'BB',
      market_segment: segment,
      distribution_channel: segment === 'Direct' ? 'Direct' : 'TA/TO',
      is_repeated_guest: 0,
      previous_cancellations: Number(row.previous_cancellations || 0),
      previous_bookings_not_canceled: 0,
      reserved_room_type: 'A',
      booking_changes: 0,
      deposit_type: deposit,
      has_agent: segment === 'Direct' ? 0 : 1,
      has_company: segment === 'Corporate' ? 1 : 0,
      days_in_waiting_list: 0,
      customer_type: 'Transient',
      adr: Number(row.adr || 110),
      required_car_parking_spaces: Number(row.required_car_parking_spaces || 0),
      total_of_special_requests: Number(row.total_of_special_requests || 0),
      notes: row.notes || '',
      save_to_history: false,
    };
  });
}
