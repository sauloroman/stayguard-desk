import { HttpClientAdapter } from '../../api/httpClient.adapter';
import { analyticsService } from '../../services/analytics.service';
import {
  onSetAnalyticsError,
  onSetDatasetSummary,
  onSetExperiments,
  onSetHealth,
  onSetTestCases,
  onStartLoadingAnalytics,
} from '../slices/analytics.slice';
import type { AppDispatch } from '../store';

export const startGetHealth = () => {
  return async (dispatch: AppDispatch): Promise<void> => {
    try {
      const health = await analyticsService.getHealth();
      dispatch(onSetHealth(health));
    } catch {
      dispatch(
        onSetHealth({
          status: 'offline',
          service: 'stayguard-ai-backend',
          databaseConnected: false,
        })
      );
    }
  };
};

export const startGetExperiments = () => {
  return async (dispatch: AppDispatch): Promise<void> => {
    dispatch(onStartLoadingAnalytics());
    try {
      const data = await analyticsService.getExperiments();
      dispatch(onSetExperiments(data));
    } catch (error) {
      dispatch(onSetAnalyticsError(HttpClientAdapter.getErrorMessage(error)));
    }
  };
};

export const startGetTestCases = () => {
  return async (dispatch: AppDispatch): Promise<void> => {
    dispatch(onStartLoadingAnalytics());
    try {
      const data = await analyticsService.getTestCases();
      dispatch(onSetTestCases(data.data));
    } catch (error) {
      dispatch(onSetAnalyticsError(HttpClientAdapter.getErrorMessage(error)));
    }
  };
};

export const startGetDatasetSummary = () => {
  return async (dispatch: AppDispatch): Promise<void> => {
    dispatch(onStartLoadingAnalytics());
    try {
      const data = await analyticsService.getDatasetSummary();
      dispatch(onSetDatasetSummary(data));
    } catch (error) {
      dispatch(onSetAnalyticsError(HttpClientAdapter.getErrorMessage(error)));
    }
  };
};
