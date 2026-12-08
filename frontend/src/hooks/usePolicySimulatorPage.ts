import { useCallback, useEffect, useState } from 'react';
import type {
  BookingInputPayload,
  PredictionRecord,
  RepresentativeCase,
} from '../types/prediction.types';
import { useAnalyticsStore } from './useAnalyticsStore';
import { usePredictionsStore } from './usePredictionsStore';

const DEFAULT_SIMULATION: BookingInputPayload = {
  hotel: 'City Hotel',
  lead_time: 120,
  arrival_date_month: 'July',
  arrival_date_week_number: 29,
  arrival_date_day_of_month: 18,
  stays_in_weekend_nights: 1,
  stays_in_week_nights: 3,
  adults: 2,
  children: 0,
  babies: 0,
  meal: 'BB',
  market_segment: 'Online TA',
  distribution_channel: 'TA/TO',
  is_repeated_guest: 0,
  previous_cancellations: 0,
  previous_bookings_not_canceled: 0,
  reserved_room_type: 'A',
  booking_changes: 0,
  deposit_type: 'No Deposit',
  has_agent: 1,
  has_company: 0,
  days_in_waiting_list: 0,
  customer_type: 'Transient',
  adr: 120,
  required_car_parking_spaces: 0,
  total_of_special_requests: 0,
};

export const usePolicySimulatorPage = () => {
  const { testCases, isLoading, errorMessage, startLoadingTestCases } =
    useAnalyticsStore();
  const { startSavingPrediction, isSaving } = usePredictionsStore();

  const [scenarioLabel, setScenarioLabel] = useState('Escenario personalizado');
  const [scenario, setScenario] = useState<BookingInputPayload>(DEFAULT_SIMULATION);
  const [simulationResult, setSimulationResult] = useState<PredictionRecord | null>(null);
  const [simError, setSimError] = useState<string | null>(null);

  useEffect(() => {
    void startLoadingTestCases();
  }, [startLoadingTestCases]);

  const updateField = useCallback(
    <K extends keyof BookingInputPayload>(field: K, value: BookingInputPayload[K]) => {
      setScenario((prev) => ({ ...prev, [field]: value }));
    },
    []
  );

  const runSimulation = useCallback(
    async (
      input: BookingInputPayload = scenario,
      label: string = scenarioLabel,
      saveToAtlas = false
    ) => {
      setSimError(null);
      try {
        const result = await startSavingPrediction({
          ...input,
          booking_label: label,
          notes: saveToAtlas ? 'Registrada desde Simulador de Políticas' : '',
          save_to_history: saveToAtlas,
        });
        setSimulationResult(result);
      } catch (error) {
        const msg =
          error instanceof Error ? error.message : 'No se pudo evaluar el escenario.';
        setSimError(msg);
      }
    },
    [scenario, scenarioLabel, startSavingPrediction]
  );

  const loadRepresentativeCase = useCallback(
    async (testCase: RepresentativeCase, saveToAtlas = false) => {
      setScenarioLabel(testCase.title);
      setScenario(testCase.features);
      await runSimulation(testCase.features, testCase.title, saveToAtlas);
    },
    [runSimulation]
  );

  return {
    testCases,
    isLoading,
    isSaving,
    errorMessage,
    simError,
    scenarioLabel,
    setScenarioLabel,
    scenario,
    simulationResult,
    updateField,
    runSimulation,
    loadRepresentativeCase,
  };
};
