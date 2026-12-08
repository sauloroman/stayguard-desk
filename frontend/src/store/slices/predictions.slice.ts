import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type {
  BatchPredictionResponse,
  OperationalSummary,
  PredictionRecord,
} from '../../types/prediction.types';
import type { PaginatedResult } from '../../types/query.types';

export interface PredictionsState {
  predictions: PredictionRecord[];
  selectedPrediction: PredictionRecord | null;
  latestPrediction: PredictionRecord | null;
  batchResult: BatchPredictionResponse | null;
  summary: OperationalSummary | null;
  total: number;
  page: number;
  limit: number;
  totalPages: number;
  isLoading: boolean;
  isSaving: boolean;
  errorMessage: string | null;
}

const initialState: PredictionsState = {
  predictions: [],
  selectedPrediction: null,
  latestPrediction: null,
  batchResult: null,
  summary: null,
  total: 0,
  page: 1,
  limit: 20,
  totalPages: 0,
  isLoading: false,
  isSaving: false,
  errorMessage: null,
};

export const predictionsSlice = createSlice({
  name: 'predictions',
  initialState,
  reducers: {
    onStartLoadingPredictions: (state) => {
      state.isLoading = true;
      state.errorMessage = null;
    },
    onSetPredictions: (state, { payload }: PayloadAction<PaginatedResult<PredictionRecord>>) => {
      state.predictions = payload.data;
      state.total = payload.total;
      state.page = payload.page;
      state.limit = payload.limit;
      state.totalPages = payload.totalPages;
      state.isLoading = false;
      state.errorMessage = null;
    },
    onSetSummary: (state, { payload }: PayloadAction<OperationalSummary>) => {
      state.summary = payload;
    },
    onSetSelectedPrediction: (state, { payload }: PayloadAction<PredictionRecord | null>) => {
      state.selectedPrediction = payload;
      state.isLoading = false;
      state.errorMessage = null;
    },
    onStartSavingPrediction: (state) => {
      state.isSaving = true;
      state.errorMessage = null;
    },
    onStopSavingPrediction: (state) => {
      state.isSaving = false;
    },
    onAddPrediction: (state, { payload }: PayloadAction<PredictionRecord>) => {
      state.latestPrediction = payload;
      if (payload.id) {
        state.predictions.unshift(payload);
        state.total += 1;
      }
      state.isSaving = false;
    },
    onUpdatePrediction: (state, { payload }: PayloadAction<PredictionRecord>) => {
      state.predictions = state.predictions.map((item) =>
        item.id === payload.id ? payload : item
      );
      if (state.selectedPrediction?.id === payload.id) {
        state.selectedPrediction = payload;
      }
      state.isSaving = false;
    },
    onDeletePrediction: (state, { payload }: PayloadAction<string>) => {
      state.predictions = state.predictions.filter((item) => item.id !== payload);
      state.total = Math.max(0, state.total - 1);
      if (state.selectedPrediction?.id === payload) {
        state.selectedPrediction = null;
      }
      state.isSaving = false;
    },
    onSetPredictionsError: (state, { payload }: PayloadAction<string>) => {
      state.isLoading = false;
      state.isSaving = false;
      state.errorMessage = payload;
    },
    onClearPredictionsError: (state) => {
      state.errorMessage = null;
    },
    onClearLatestPrediction: (state) => {
      state.latestPrediction = null;
    },
    onSetBatchResult: (state, { payload }: PayloadAction<BatchPredictionResponse>) => {
      state.batchResult = payload;
      state.isSaving = false;
      state.errorMessage = null;
    },
    onClearBatchResult: (state) => {
      state.batchResult = null;
    },
  },
});

export const {
  onStartLoadingPredictions,
  onSetPredictions,
  onSetSummary,
  onSetSelectedPrediction,
  onStartSavingPrediction,
  onStopSavingPrediction,
  onAddPrediction,
  onUpdatePrediction,
  onDeletePrediction,
  onSetPredictionsError,
  onClearPredictionsError,
  onClearLatestPrediction,
  onSetBatchResult,
  onClearBatchResult,
} = predictionsSlice.actions;
