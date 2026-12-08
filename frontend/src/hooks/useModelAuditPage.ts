import { useEffect } from 'react';
import { envs } from '../config/envs';
import { useAnalyticsStore } from './useAnalyticsStore';
import { usePredictionsStore } from './usePredictionsStore';

export const useModelAuditPage = () => {
  const {
    experiments,
    datasetSummary,
    isLoading,
    errorMessage,
    startLoadingExperiments,
    startLoadingDatasetSummary,
  } = useAnalyticsStore();
  const { summary, startLoadingSummary } = usePredictionsStore();

  useEffect(() => {
    void startLoadingExperiments();
    void startLoadingDatasetSummary();
    void startLoadingSummary();
  }, [startLoadingExperiments, startLoadingDatasetSummary, startLoadingSummary]);

  const figureUrl = (filename: string) => `${envs.API_URL}/figures/${filename}`;

  return {
    experiments,
    datasetSummary,
    liveFeedback: summary?.live_feedback ?? null,
    isLoading,
    errorMessage,
    figureUrl,
  };
};
