import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import type { HealthResponse } from '../../services/analytics.service';
import type {
  DatasetSummary,
  EvaluationReport,
  RepresentativeCase,
} from '../../types/prediction.types';

export interface AnalyticsState {
  health: HealthResponse | null;
  experiments: EvaluationReport | null;
  testCases: RepresentativeCase[];
  datasetSummary: DatasetSummary | null;
  isLoading: boolean;
  errorMessage: string | null;
}

const initialState: AnalyticsState = {
  health: null,
  experiments: null,
  testCases: [],
  datasetSummary: null,
  isLoading: false,
  errorMessage: null,
};

export const analyticsSlice = createSlice({
  name: 'analytics',
  initialState,
  reducers: {
    onStartLoadingAnalytics: (state) => {
      state.isLoading = true;
      state.errorMessage = null;
    },
    onSetHealth: (state, { payload }: PayloadAction<HealthResponse>) => {
      state.health = payload;
    },
    onSetExperiments: (state, { payload }: PayloadAction<EvaluationReport>) => {
      state.experiments = payload;
      state.isLoading = false;
      state.errorMessage = null;
    },
    onSetTestCases: (state, { payload }: PayloadAction<RepresentativeCase[]>) => {
      state.testCases = payload;
      state.isLoading = false;
      state.errorMessage = null;
    },
    onSetDatasetSummary: (state, { payload }: PayloadAction<DatasetSummary>) => {
      state.datasetSummary = payload;
      state.isLoading = false;
      state.errorMessage = null;
    },
    onSetAnalyticsError: (state, { payload }: PayloadAction<string>) => {
      state.isLoading = false;
      state.errorMessage = payload;
    },
    onClearAnalyticsError: (state) => {
      state.errorMessage = null;
    },
  },
});

export const {
  onStartLoadingAnalytics,
  onSetHealth,
  onSetExperiments,
  onSetTestCases,
  onSetDatasetSummary,
  onSetAnalyticsError,
  onClearAnalyticsError,
} = analyticsSlice.actions;
