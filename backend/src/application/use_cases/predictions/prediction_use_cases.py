"""Use cases for hotel reservation risk predictions (injecting Repositories)."""

from __future__ import annotations

from typing import Any

from src.application.dtos.prediction_dto import (
    BatchPredictionDto,
    CreatePredictionDto,
    UpdatePredictionDto,
)
from src.domain.entities.booking import BookingInput
from src.domain.entities.prediction import PredictionRecord, RiskLevel
from src.domain.errors.domain_errors import NotFoundDomainError
from src.domain.interfaces.query_options import PaginatedResult, QueryOptions
from src.domain.repositories.model_inference_repository import ModelInferenceRepository
from src.domain.repositories.prediction_repository import PredictionRepository


def _build_recommended_action(booking: BookingInput, risk_level: RiskLevel) -> str:
    if risk_level == "Alto":
        if booking.previous_cancellations > 0:
            return "Historial con cancelaciones: solicitar tarjeta en garantía o prepago antes de confirmar."
        if booking.deposit_type == "No Deposit":
            return "Riesgo alto sin depósito: enviar confirmación por WhatsApp/correo 72h antes o pedir garantía."
        return "Monitorear de cerca y mantener lista de espera activa para cubrir la habitación."
    if risk_level == "Moderado":
        if booking.total_of_special_requests == 0:
            return "Enviar recordatorio amable 48h antes y ofrecer preferencias de estancia para asegurar asistencia."
        return "Seguimiento estándar: confirmar hora estimada de llegada un día antes del check-in."
    return "Reserva estable: preparar bienvenida y asignación estándar de habitación."


class CreatePredictionUseCase:
    """Run XGBoost + Baseline inference, attach PMS action, and optionally persist."""

    def __init__(
        self,
        prediction_repository: PredictionRepository,
        model_repository: ModelInferenceRepository,
    ) -> None:
        self._prediction_repo = prediction_repository
        self._model_repo = model_repository

    async def execute(self, dto: CreatePredictionDto) -> PredictionRecord:
        booking = dto.to_domain_booking()
        inference = self._model_repo.predict(booking)
        xgb_result = inference["xgboost_result"]

        estimated_revenue = round(float(booking.adr) * booking.total_nights, 2)
        recommended_action = _build_recommended_action(booking, xgb_result.risk_level)

        record = PredictionRecord(
            booking_label=dto.booking_label,
            booking_input=inference["booking_input"],
            xgboost_result=xgb_result,
            baseline_result=inference["baseline_result"],
            top_factors=inference["top_factors"],
            actual_outcome="pending",
            notes=dto.notes,
            check_in_date=dto.check_in_date.isoformat() if dto.check_in_date else None,
            check_out_date=dto.check_out_date.isoformat() if dto.check_out_date else None,
            estimated_revenue=estimated_revenue,
            recommended_action=recommended_action,
        )

        if dto.save_to_history:
            return await self._prediction_repo.create(record)
        return record


class ListPredictionsUseCase:
    """List saved reservations using dynamic QueryOptions."""

    def __init__(self, prediction_repository: PredictionRepository) -> None:
        self._prediction_repo = prediction_repository

    async def execute(
        self, options: QueryOptions | None = None
    ) -> PaginatedResult[dict[str, Any]]:
        return await self._prediction_repo.find_many(options)


class GetPredictionByIdUseCase:
    """Retrieve a single reservation record by its ID."""

    def __init__(self, prediction_repository: PredictionRepository) -> None:
        self._prediction_repo = prediction_repository

    async def execute(self, record_id: str) -> PredictionRecord:
        record = await self._prediction_repo.find_by_id(record_id)
        if record is None:
            raise NotFoundDomainError(
                f"No se encontró la reserva con id '{record_id}'."
            )
        return record


class UpdatePredictionUseCase:
    """Update real outcome or notes of an existing reservation record."""

    def __init__(self, prediction_repository: PredictionRepository) -> None:
        self._prediction_repo = prediction_repository

    async def execute(
        self, record_id: str, dto: UpdatePredictionDto
    ) -> PredictionRecord:
        updates = dto.model_dump(exclude_none=True)
        if not updates:
            existing = await self._prediction_repo.find_by_id(record_id)
            if existing is None:
                raise NotFoundDomainError(
                    f"No se encontró la reserva con id '{record_id}'."
                )
            return existing

        updated = await self._prediction_repo.update_by_id(record_id, updates)
        if updated is None:
            raise NotFoundDomainError(
                f"No se encontró la reserva con id '{record_id}'."
            )
        return updated


class DeletePredictionUseCase:
    """Delete a saved reservation record by ID."""

    def __init__(self, prediction_repository: PredictionRepository) -> None:
        self._prediction_repo = prediction_repository

    async def execute(self, record_id: str) -> None:
        deleted = await self._prediction_repo.delete_by_id(record_id)
        if not deleted:
            raise NotFoundDomainError(
                f"No se encontró la reserva con id '{record_id}'."
            )


class GetOperationalSummaryUseCase:
    """Return real-time PMS KPIs aggregated from MongoDB Atlas."""

    def __init__(self, prediction_repository: PredictionRepository) -> None:
        self._prediction_repo = prediction_repository

    async def execute(self) -> dict[str, Any]:
        return await self._prediction_repo.get_operational_summary()


class BatchPredictUseCase:
    """Evaluate a batch of reservations in one vectorized ML pass and optionally persist."""

    def __init__(
        self,
        prediction_repository: PredictionRepository,
        model_repository: ModelInferenceRepository,
    ) -> None:
        self._prediction_repo = prediction_repository
        self._model_repo = model_repository

    async def execute(self, dto: BatchPredictionDto) -> dict[str, Any]:
        bookings = [item.to_domain_booking() for item in dto.items]
        inferences = self._model_repo.predict_batch(bookings)

        records: list[PredictionRecord] = []
        saved_count = 0
        high_risk = 0
        moderate_risk = 0
        low_risk = 0
        expected_arrivals = 0.0

        for item_dto, booking, inference in zip(dto.items, bookings, inferences):
            xgb_result = inference["xgboost_result"]
            if xgb_result.risk_level == "Alto":
                high_risk += 1
            elif xgb_result.risk_level == "Moderado":
                moderate_risk += 1
            else:
                low_risk += 1

            expected_arrivals += 1.0 - xgb_result.cancel_probability
            estimated_revenue = round(float(booking.adr) * booking.total_nights, 2)
            recommended_action = _build_recommended_action(booking, xgb_result.risk_level)

            record = PredictionRecord(
                booking_label=item_dto.booking_label,
                booking_input=inference["booking_input"],
                xgboost_result=xgb_result,
                baseline_result=inference["baseline_result"],
                top_factors=inference["top_factors"],
                actual_outcome="pending",
                notes=item_dto.notes,
                check_in_date=item_dto.check_in_date.isoformat() if item_dto.check_in_date else None,
                check_out_date=item_dto.check_out_date.isoformat() if item_dto.check_out_date else None,
                estimated_revenue=estimated_revenue,
                recommended_action=recommended_action,
            )

            should_save = dto.save_mode == "all" or (
                dto.save_mode == "high_risk_only" and xgb_result.risk_level == "Alto"
            )
            if should_save:
                record = await self._prediction_repo.create(record)
                saved_count += 1

            records.append(record)

        records.sort(key=lambda r: r.xgboost_result.cancel_probability, reverse=True)
        return {
            "total_evaluated": len(records),
            "saved_count": saved_count,
            "high_risk_count": high_risk,
            "moderate_risk_count": moderate_risk,
            "low_risk_count": low_risk,
            "expected_arrivals": round(expected_arrivals, 1),
            "records": records,
        }
