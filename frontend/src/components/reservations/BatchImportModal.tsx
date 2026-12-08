import { Download, FileSpreadsheet, Upload } from 'lucide-react';
import { useState, type ChangeEvent } from 'react';
import type {
  BatchPredictionPayload,
  BatchPredictionResponse,
  BatchSaveMode,
  CreatePredictionPayload,
} from '../../types/prediction.types';
import {
  downloadSampleReservationsCsv,
  parseReservationsCsv,
} from '../../utils/csvReservations';
import { AlertBanner } from '../common/AlertBanner';
import { Modal } from '../common/Modal';
import { RiskBadge } from './RiskBadge';

interface BatchImportModalProps {
  isOpen: boolean;
  isProcessing: boolean;
  batchResult: BatchPredictionResponse | null;
  onClose: () => void;
  onRunBatch: (payload: BatchPredictionPayload) => Promise<void>;
}

export const BatchImportModal = ({
  isOpen,
  isProcessing,
  batchResult,
  onClose,
  onRunBatch,
}: BatchImportModalProps) => {
  const [fileName, setFileName] = useState<string>('');
  const [parsedItems, setParsedItems] = useState<CreatePredictionPayload[]>([]);
  const [saveMode, setSaveMode] = useState<BatchSaveMode>('high_risk_only');
  const [parseError, setParseError] = useState<string | null>(null);

  const handleFileChange = async (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setParseError(null);
    setFileName(file.name);

    try {
      const content = await file.text();
      const items = parseReservationsCsv(content);
      setParsedItems(items);
    } catch (error) {
      setParsedItems([]);
      setParseError(
        error instanceof Error ? error.message : 'No se pudo leer el archivo CSV.'
      );
    }
  };

  const handleSubmit = async () => {
    if (parsedItems.length === 0) return;
    setParseError(null);
    try {
      await onRunBatch({ items: parsedItems, save_mode: saveMode });
    } catch (error) {
      setParseError(
        error instanceof Error ? error.message : 'Error al evaluar el lote.'
      );
    }
  };

  return (
    <Modal
      isOpen={isOpen}
      title="Importar lote de reservas (CSV)"
      onClose={onClose}
      maxWidthClass="max-w-3xl"
    >
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-stone-200 bg-ivory p-4">
          <div className="flex items-start gap-3">
            <FileSpreadsheet className="mt-0.5 h-5 w-5 text-forest-900" />
            <div className="text-xs text-stone-600">
              <p className="font-semibold text-stone-900">
                Evaluación masiva de llegadas de agencias
              </p>
              <p>
                Sube un archivo `.csv` para evaluar todas las reservas en una pasada y
                priorizar confirmaciones.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={downloadSampleReservationsCsv}
            className="inline-flex items-center gap-1.5 rounded-lg border border-forest-200 bg-white px-3 py-1.5 text-xs font-semibold text-forest-900 hover:bg-forest-50"
          >
            <Download className="h-3.5 w-3.5" />
            Descargar plantilla CSV
          </button>
        </div>

        {parseError && <AlertBanner message={parseError} />}

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <label className="flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-dashed border-stone-300 bg-white px-4 py-3 text-xs font-medium text-stone-700 hover:border-forest-700 hover:bg-forest-50/30">
            <Upload className="h-4 w-4 text-forest-900" />
            <span>
              {fileName
                ? `${fileName} (${parsedItems.length} reservas)`
                : 'Seleccionar archivo .csv'}
            </span>
            <input
              type="file"
              accept=".csv,text/csv"
              onChange={handleFileChange}
              className="hidden"
            />
          </label>

          <div>
            <label className="mb-1 block text-xs font-semibold text-stone-700">
              Acción al evaluar el lote
            </label>
            <select
              value={saveMode}
              onChange={(e) => setSaveMode(e.target.value as BatchSaveMode)}
              className="w-full rounded-lg border border-stone-200 bg-white px-3 py-2 text-xs text-stone-900"
            >
              <option value="none">Solo analizar (no guardar en Atlas)</option>
              <option value="high_risk_only">Guardar solo reservas de riesgo alto</option>
              <option value="all">Guardar todo el lote en recepción</option>
            </select>
          </div>
        </div>

        <div className="flex justify-end">
          <button
            type="button"
            disabled={parsedItems.length === 0 || isProcessing}
            onClick={handleSubmit}
            className="rounded-lg bg-forest-900 px-4 py-2 text-xs font-semibold text-white hover:bg-forest-800 disabled:opacity-50"
          >
            {isProcessing
              ? 'Evaluando lote...'
              : `Evaluar ${parsedItems.length || ''} reservas`}
          </button>
        </div>

        {batchResult && (
          <div className="space-y-3 border-t border-stone-200 pt-4">
            <div className="grid grid-cols-2 gap-2 text-xs sm:grid-cols-4">
              <div className="rounded-lg border border-stone-200 bg-ivory p-2.5">
                <span className="text-stone-500">Evaluadas:</span>{' '}
                <strong className="text-stone-900">{batchResult.total_evaluated}</strong>
              </div>
              <div className="rounded-lg border border-rose-200 bg-rose-50 p-2.5">
                <span className="text-rose-700">Riesgo alto:</span>{' '}
                <strong className="text-rose-900">{batchResult.high_risk_count}</strong>
              </div>
              <div className="rounded-lg border border-forest-200 bg-forest-50 p-2.5">
                <span className="text-forest-800">Llegadas esp.:</span>{' '}
                <strong className="text-forest-950">{batchResult.expected_arrivals}</strong>
              </div>
              <div className="rounded-lg border border-stone-200 bg-ivory p-2.5">
                <span className="text-stone-500">Guardadas:</span>{' '}
                <strong className="text-stone-900">{batchResult.saved_count}</strong>
              </div>
            </div>

            <div className="max-h-60 overflow-y-auto rounded-xl border border-stone-200">
              <table className="w-full text-left text-xs">
                <thead className="bg-ivory text-stone-600">
                  <tr>
                    <th className="px-3 py-2">Reserva</th>
                    <th className="px-3 py-2">Riesgo</th>
                    <th className="px-3 py-2">Prob.</th>
                    <th className="px-3 py-2">Sugerencia</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-stone-100">
                  {batchResult.items.map((item, idx) => (
                    <tr key={item.id ?? `${item.booking_label}-${idx}`}>
                      <td className="px-3 py-2 font-medium text-stone-900">
                        {item.booking_label}
                      </td>
                      <td className="px-3 py-2">
                        <RiskBadge level={item.xgboost_result.risk_level} />
                      </td>
                      <td className="px-3 py-2 tabular-nums font-semibold">
                        {(item.xgboost_result.cancel_probability * 100).toFixed(0)}%
                      </td>
                      <td className="px-3 py-2 text-stone-600">
                        {item.recommended_action}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </Modal>
  );
};
