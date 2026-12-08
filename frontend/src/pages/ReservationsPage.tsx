import { Plus, Upload } from 'lucide-react';
import { useMemo } from 'react';
import { ConfirmDialog } from '../components/common/ConfirmDialog';
import { DataTable } from '../components/common/DataTable';
import { PageHeader } from '../components/common/PageHeader';
import { Pagination } from '../components/common/Pagination';
import { SearchBar } from '../components/common/SearchBar';
import { BatchImportModal } from '../components/reservations/BatchImportModal';
import { OperationalKpis } from '../components/reservations/OperationalKpis';
import { ReservationDetailModal } from '../components/reservations/ReservationDetailModal';
import { ReservationEditModal } from '../components/reservations/ReservationEditModal';
import { ReservationFormModal } from '../components/reservations/ReservationFormModal';
import { buildReservationColumns } from '../components/reservations/reservationColumns';
import { useReservationsPage } from '../hooks/useReservationsPage';

export const ReservationsPage = () => {
  const {
    reservations,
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
  } = useReservationsPage();

  const columns = useMemo(
    () =>
      buildReservationColumns({
        onViewDetail: detailModal.open,
        onQuickOutcome: handleQuickOutcome,
        onEdit: editModal.open,
        onDelete: deleteDialog.requestConfirm,
      }),
    [detailModal.open, handleQuickOutcome, editModal.open, deleteDialog.requestConfirm]
  );

  return (
    <section>
      <PageHeader
        title="Recepción y Reservas"
        description="Administra reservaciones activas, confirma llegadas y detecta a tiempo reservas con riesgo de cancelación."
        totalLabel={`${total} en libro`}
        actions={
          <>
            <button
              type="button"
              onClick={handleOpenBatchModal}
              className="inline-flex items-center gap-1.5 rounded-lg border border-stone-200 bg-white px-3.5 py-2.5 text-xs font-semibold text-stone-700 hover:bg-stone-50"
            >
              <Upload className="h-4 w-4 text-forest-900" />
              Importar lote CSV
            </button>
            <button
              type="button"
              onClick={() => createModal.open()}
              className="inline-flex items-center gap-1.5 rounded-lg bg-forest-900 px-4 py-2.5 text-xs font-semibold text-white shadow-2xs transition-colors hover:bg-forest-800"
            >
              <Plus className="h-4 w-4" />
              Nueva reserva
            </button>
          </>
        }
      />

      <OperationalKpis summary={summary} />

      <SearchBar
        value={searchTerm}
        onChange={handleSearchChange}
        placeholder="Buscar por nombre de huésped o referencia..."
      >
        <select
          value={statusFilter}
          onChange={(e) => handleStatusFilterChange(e.target.value)}
          className="rounded-lg border border-stone-200 bg-white px-3 py-2 text-xs font-medium text-stone-700"
          aria-label="Filtrar por estado"
        >
          <option value="">Todos los estados</option>
          <option value="pending">Por llegar</option>
          <option value="checked_in">Check-In</option>
          <option value="canceled">Cancelada</option>
        </select>

        <select
          value={riskFilter}
          onChange={(e) => handleRiskFilterChange(e.target.value)}
          className="rounded-lg border border-stone-200 bg-white px-3 py-2 text-xs font-medium text-stone-700"
          aria-label="Filtrar por nivel de riesgo"
        >
          <option value="">Cualquier riesgo</option>
          <option value="Alto">Riesgo alto</option>
          <option value="Moderado">Riesgo moderado</option>
          <option value="Bajo">Estable (bajo)</option>
        </select>

        <select
          value={hotelFilter}
          onChange={(e) => handleHotelFilterChange(e.target.value)}
          className="rounded-lg border border-stone-200 bg-white px-3 py-2 text-xs font-medium text-stone-700"
          aria-label="Filtrar por propiedad"
        >
          <option value="">Todas las propiedades</option>
          <option value="City Hotel">City Hotel</option>
          <option value="Resort Hotel">Resort Hotel</option>
        </select>
      </SearchBar>

      <DataTable
        data={reservations}
        columns={columns}
        keyExtractor={(item) => item.id ?? `${item.booking_label}-${item.created_at}`}
        isLoading={isLoading}
        errorMessage={errorMessage}
        emptyMessage="No hay reservas registradas todavía. Haz clic en 'Nueva reserva' para crear la primera."
        sort={sort}
        onToggleSort={handleToggleSort}
      />

      <Pagination
        page={page}
        totalPages={totalPages}
        total={total}
        onPageChange={setPage}
      />

      <ReservationFormModal
        isOpen={createModal.isOpen}
        isSaving={isSaving}
        onClose={createModal.close}
        onSubmit={handleCreateReservation}
      />

      <BatchImportModal
        isOpen={batchModal.isOpen}
        isProcessing={isSaving}
        batchResult={batchResult}
        onClose={batchModal.close}
        onRunBatch={handleRunBatch}
      />

      <ReservationDetailModal
        isOpen={detailModal.isOpen}
        reservation={detailModal.selectedItem}
        onClose={detailModal.close}
      />

      <ReservationEditModal
        isOpen={editModal.isOpen}
        reservation={editModal.selectedItem}
        isSaving={isSaving}
        onClose={editModal.close}
        onSubmit={handleSaveEdit}
      />

      <ConfirmDialog
        isOpen={deleteDialog.isOpen}
        title="Eliminar reserva"
        message={`¿Seguro que deseas eliminar la reserva "${deleteDialog.target?.booking_label ?? ''}"? Esta acción la borrará de MongoDB Atlas.`}
        isLoading={deleteDialog.isConfirming}
        errorMessage={deleteDialog.errorMessage}
        onConfirm={handleConfirmDelete}
        onCancel={deleteDialog.cancel}
      />
    </section>
  );
};
