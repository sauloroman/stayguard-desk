import { useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  onClearBatchResult,
  onClearLatestPrediction,
  onClearPredictionsError,
} from '../store/slices/predictions.slice';
import type { AppDispatch, RootState } from '../store/store';
import {
  startBatchPredict,
  startCreatePrediction,
  startDeletePrediction,
  startGetOperationalSummary,
  startGetPredictionById,
  startGetPredictions,
  startUpdatePrediction,
} from '../store/thunks/predictions.thunks';
import type {
  BatchPredictionPayload,
  CreatePredictionPayload,
  PredictionRecord,
  UpdatePredictionPayload,
} from '../types/prediction.types';
import type { QueryPayload } from '../types/query.types';

export const usePredictionsStore = () => {
  const dispatch = useDispatch<AppDispatch>();
  const {
    predictions,
    selectedPrediction,
    latestPrediction,
    batchResult,
    summary,
    total,
    page,
    limit,
    totalPages,
    isLoading,
    isSaving,
    errorMessage,
  } = useSelector((state: RootState) => state.predictions);

  const startLoadingPredictions = useCallback(
    (query?: QueryPayload<PredictionRecord>) => {
      return dispatch(startGetPredictions(query));
    },
    [dispatch]
  );

  const startLoadingSummary = useCallback(() => {
    return dispatch(startGetOperationalSummary());
  }, [dispatch]);

  const startLoadingPredictionById = useCallback(
    (id: string) => {
      return dispatch(startGetPredictionById(id));
    },
    [dispatch]
  );

  const startSavingPrediction = useCallback(
    (payload: CreatePredictionPayload) => {
      return dispatch(startCreatePrediction(payload));
    },
    [dispatch]
  );

  const startEditingPrediction = useCallback(
    (id: string, payload: UpdatePredictionPayload) => {
      return dispatch(startUpdatePrediction(id, payload));
    },
    [dispatch]
  );

  const startRemovingPrediction = useCallback(
    (id: string) => {
      return dispatch(startDeletePrediction(id));
    },
    [dispatch]
  );

  const startBatchPredicting = useCallback(
    (payload: BatchPredictionPayload) => {
      return dispatch(startBatchPredict(payload));
    },
    [dispatch]
  );

  const clearPredictionsError = useCallback(() => {
    dispatch(onClearPredictionsError());
  }, [dispatch]);

  const clearLatestPrediction = useCallback(() => {
    dispatch(onClearLatestPrediction());
  }, [dispatch]);

  const clearBatchResult = useCallback(() => {
    dispatch(onClearBatchResult());
  }, [dispatch]);

  return {
    predictions,
    selectedPrediction,
    latestPrediction,
    batchResult,
    summary,
    total,
    page,
    limit,
    totalPages,
    isLoading,
    isSaving,
    errorMessage,
    startLoadingPredictions,
    startLoadingSummary,
    startLoadingPredictionById,
    startSavingPrediction,
    startBatchPredicting,
    startEditingPrediction,
    startRemovingPrediction,
    clearPredictionsError,
    clearLatestPrediction,
    clearBatchResult,
  };
};
