import { HttpClientAdapter } from '../../api/httpClient.adapter';
import { predictionService } from '../../services/prediction.service';
import type {
  BatchPredictionPayload,
  BatchPredictionResponse,
  CreatePredictionPayload,
  PredictionRecord,
  UpdatePredictionPayload,
} from '../../types/prediction.types';
import type { QueryPayload } from '../../types/query.types';
import {
  onAddPrediction,
  onDeletePrediction,
  onSetBatchResult,
  onSetPredictions,
  onSetPredictionsError,
  onSetSelectedPrediction,
  onSetSummary,
  onStartLoadingPredictions,
  onStartSavingPrediction,
  onStopSavingPrediction,
  onUpdatePrediction,
} from '../slices/predictions.slice';
import type { AppDispatch } from '../store';

export const startGetPredictions = (query: QueryPayload<PredictionRecord> = {}) => {
  return async (dispatch: AppDispatch): Promise<void> => {
    dispatch(onStartLoadingPredictions());
    try {
      const data = await predictionService.getAll(query);
      dispatch(onSetPredictions(data));
    } catch (error) {
      dispatch(onSetPredictionsError(HttpClientAdapter.getErrorMessage(error)));
    }
  };
};

export const startGetOperationalSummary = () => {
  return async (dispatch: AppDispatch): Promise<void> => {
    try {
      const summary = await predictionService.getSummary();
      dispatch(onSetSummary(summary));
    } catch {
      // Keep UI responsive if summary fails silently while table handles errors
    }
  };
};

export const startGetPredictionById = (id: string) => {
  return async (dispatch: AppDispatch): Promise<void> => {
    dispatch(onStartLoadingPredictions());
    try {
      const prediction = await predictionService.getById(id);
      dispatch(onSetSelectedPrediction(prediction));
    } catch (error) {
      dispatch(onSetPredictionsError(HttpClientAdapter.getErrorMessage(error)));
    }
  };
};

export const startCreatePrediction = (payload: CreatePredictionPayload) => {
  return async (dispatch: AppDispatch): Promise<PredictionRecord> => {
    dispatch(onStartSavingPrediction());
    try {
      const created = await predictionService.create(payload);
      dispatch(onAddPrediction(created));
      if (created.id) {
        const summary = await predictionService.getSummary();
        dispatch(onSetSummary(summary));
      }
      return created;
    } catch (error) {
      dispatch(onStopSavingPrediction());
      throw new Error(HttpClientAdapter.getErrorMessage(error), { cause: error });
    }
  };
};

export const startUpdatePrediction = (id: string, payload: UpdatePredictionPayload) => {
  return async (dispatch: AppDispatch): Promise<PredictionRecord> => {
    dispatch(onStartSavingPrediction());
    try {
      const updated = await predictionService.update(id, payload);
      dispatch(onUpdatePrediction(updated));
      const summary = await predictionService.getSummary();
      dispatch(onSetSummary(summary));
      return updated;
    } catch (error) {
      dispatch(onStopSavingPrediction());
      throw new Error(HttpClientAdapter.getErrorMessage(error), { cause: error });
    }
  };
};

export const startDeletePrediction = (id: string) => {
  return async (dispatch: AppDispatch): Promise<void> => {
    dispatch(onStartSavingPrediction());
    try {
      await predictionService.deleteById(id);
      dispatch(onDeletePrediction(id));
      const summary = await predictionService.getSummary();
      dispatch(onSetSummary(summary));
    } catch (error) {
      dispatch(onStopSavingPrediction());
      throw new Error(HttpClientAdapter.getErrorMessage(error), { cause: error });
    }
  };
};

export const startBatchPredict = (payload: BatchPredictionPayload) => {
  return async (dispatch: AppDispatch): Promise<BatchPredictionResponse> => {
    dispatch(onStartSavingPrediction());
    try {
      const result = await predictionService.batchPredict(payload);
      dispatch(onSetBatchResult(result));
      if (result.saved_count > 0) {
        const summary = await predictionService.getSummary();
        dispatch(onSetSummary(summary));
      }
      return result;
    } catch (error) {
      dispatch(onStopSavingPrediction());
      throw new Error(HttpClientAdapter.getErrorMessage(error), { cause: error });
    }
  };
};
