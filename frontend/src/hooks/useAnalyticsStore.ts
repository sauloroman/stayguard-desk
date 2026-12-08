import { useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { onClearAnalyticsError } from '../store/slices/analytics.slice';
import type { AppDispatch, RootState } from '../store/store';
import {
  startGetDatasetSummary,
  startGetExperiments,
  startGetHealth,
  startGetTestCases,
} from '../store/thunks/analytics.thunks';

export const useAnalyticsStore = () => {
  const dispatch = useDispatch<AppDispatch>();
  const { health, experiments, testCases, datasetSummary, isLoading, errorMessage } =
    useSelector((state: RootState) => state.analytics);

  const startLoadingHealth = useCallback(() => {
    return dispatch(startGetHealth());
  }, [dispatch]);

  const startLoadingExperiments = useCallback(() => {
    return dispatch(startGetExperiments());
  }, [dispatch]);

  const startLoadingTestCases = useCallback(() => {
    return dispatch(startGetTestCases());
  }, [dispatch]);

  const startLoadingDatasetSummary = useCallback(() => {
    return dispatch(startGetDatasetSummary());
  }, [dispatch]);

  const clearAnalyticsError = useCallback(() => {
    dispatch(onClearAnalyticsError());
  }, [dispatch]);

  return {
    health,
    experiments,
    testCases,
    datasetSummary,
    isLoading,
    errorMessage,
    startLoadingHealth,
    startLoadingExperiments,
    startLoadingTestCases,
    startLoadingDatasetSummary,
    clearAnalyticsError,
  };
};
