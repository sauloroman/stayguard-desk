import { useCallback, useEffect, useState } from 'react';
import type {
  ActualOutcome,
  BatchPredictionPayload,
  CreatePredictionPayload,
  PredictionRecord,
  UpdatePredictionPayload,
} from '../types/prediction.types';
import type { FilterCriteria } from '../types/query.types';
import { useConfirmDialog } from './useConfirmDialog';
import { useModal } from './useModal';
import { usePredictionsStore } from './usePredictionsStore';
import { useQueryControls } from './useQueryControls';

export const useReservationsPage = () => {
  const {
    predictions,
    summary,
    batchResult,
    total,
    page,
    totalPages,
    isLoading,
    isSaving,
    errorMessage,
    startLoadingPredictions,
    startLoadingSummary,
    startSavingPrediction,
    startBatchPredicting,
    startEditingPrediction,
    startRemovingPrediction,
    clearBatchResult,
  } = usePredictionsStore();

  const [statusFilter, setStatusFilter] = useState<ActualOutcome | ''>('');
  const [riskFilter, setRiskFilter] = useState<string>('');
  const [hotelFilter, setHotelFilter] = useState<string>('');

  const createModal = useModal('reservation-create');
  const batchModal = useModal('reservation-batch');
  const detailModal = useModal<PredictionRecord>('reservation-detail');
  const editModal = useModal<PredictionRecord>('reservation-edit');
  const deleteDialog = useConfirmDialog<PredictionRecord>('reservation-delete');

  const {
    searchTerm,
    debouncedSearch,
    page: currentPage,
    limit,
    sort,
    setPage,
    resetPage,
    handleSearchChange,
    handleToggleSort,
  } = useQueryControls<PredictionRecord>({
    initialSort: { field: 'created_at', direction: 'desc' },
    initialLimit: 10,
  });

  useEffect(() => {
    void startLoadingSummary();
  }, [startLoadingSummary]);

  useEffect(() => {
    const filters: FilterCriteria<PredictionRecord> = {};

    if (debouncedSearch) {
      filters.booking_label = { contains: debouncedSearch };
    }
    if (statusFilter) {
      filters.actual_outcome = statusFilter;
    }
    if (riskFilter) {
      filters.risk_level = riskFilter;
    }
    if (hotelFilter) {
      filters.hotel = hotelFilter;
    }

    startLoadingPredictions({
      filters,
      sort: sort ? [sort] : undefined,
      page: currentPage,
      limit,
    });
  }, [
    debouncedSearch,
    statusFilter,
    riskFilter,
    hotelFilter,
    sort,
    currentPage,
    limit,
    startLoadingPredictions,
  ]);

  const handleStatusFilterChange = useCallback(
    (value: string) => {
      setStatusFilter(value as ActualOutcome | '');
      resetPage();
    },
    [resetPage]
  );

  const handleRiskFilterChange = useCallback(
    (value: string) => {
      setRiskFilter(value);
      resetPage();
    },
    [resetPage]
  );

  const handleHotelFilterChange = useCallback(
    (value: string) => {
      setHotelFilter(value);
      resetPage();
    },
    [resetPage]
  );

  const handleCreateReservation = useCallback(
    async (payload: CreatePredictionPayload) => {
      const created = await startSavingPrediction(payload);
      createModal.close();
      if (created.xgboost_result.risk_level === 'Alto') {
        detailModal.open(created);
      }
    },
    [createModal, detailModal, startSavingPrediction]
  );

  const handleOpenBatchModal = useCallback(() => {
    clearBatchResult();
    batchModal.open();
  }, [batchModal, clearBatchResult]);

  const handleRunBatch = useCallback(
    async (payload: BatchPredictionPayload) => {
      const result = await startBatchPredicting(payload);
      if (result.saved_count > 0) {
        await startLoadingPredictions({
          sort: sort ? [sort] : undefined,
          page: 1,
          limit,
        });
      }
    },
    [limit, sort, startBatchPredicting, startLoadingPredictions]
  );

  const handleQuickOutcome = useCallback(
    async (record: PredictionRecord, outcome: ActualOutcome) => {
      if (!record.id) return;
      await startEditingPrediction(record.id, { actual_outcome: outcome });
    },
    [startEditingPrediction]
  );

  const handleSaveEdit = useCallback(
    async (payload: UpdatePredictionPayload) => {
      if (!editModal.selectedItem?.id) return;
      await startEditingPrediction(editModal.selectedItem.id, payload);
      editModal.close();
    },
    [editModal, startEditingPrediction]
  );

  const handleConfirmDelete = useCallback(() => {
    return deleteDialog.confirm(async (record) => {
      if (!record.id) return;
      await startRemovingPrediction(record.id);
    });
  }, [deleteDialog, startRemovingPrediction]);

  return {
    reservations: predictions,
    summary,
    batchResult,
    total,
    page,
    totalPages,
    isLoading,
    isSaving,
    errorMessage,
    searchTerm,
    statusFilter,
    riskFilter,
    hotelFilter,
    sort,
    createModal,
    batchModal,
    detailModal,
    editModal,
    deleteDialog,
    setPage,
    handleSearchChange,
    handleToggleSort,
    handleStatusFilterChange,
    handleRiskFilterChange,
    handleHotelFilterChange,
    handleCreateReservation,
    handleOpenBatchModal,
    handleRunBatch,
    handleQuickOutcome,
    handleSaveEdit,
    handleConfirmDelete,
  };
};
