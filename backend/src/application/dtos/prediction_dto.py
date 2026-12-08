"""Pydantic DTOs for hotel reservation intake and cancellation risk evaluation."""

from __future__ import annotations

from dataclasses import asdict
from datetime import date, timedelta
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

from src.domain.entities.booking import (
    VALID_DEPOSIT_TYPES,
    VALID_HOTELS,
    VALID_MONTHS,
    BookingInput,
)
from src.domain.entities.prediction import PredictionRecord

MONTH_NAMES = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


def _derive_stay_metrics(
    check_in: date,
    check_out: date,
    booking_date: date | None = None,
) -> dict[str, Any]:
    ref_date = booking_date or date.today()
    lead_time = max(0, min(737, (check_in - ref_date).days))

    weekend_nights = 0
    week_nights = 0
    current = check_in
    while current < check_out:
        # Hotel hospitality convention: Friday (4) & Saturday (5) are weekend nights
        if current.weekday() in (4, 5):
            weekend_nights += 1
        else:
            week_nights += 1
        current += timedelta(days=1)

    return {
        "lead_time": lead_time,
        "arrival_date_month": MONTH_NAMES[check_in.month - 1],
        "arrival_date_week_number": int(check_in.isocalendar().week),
        "arrival_date_day_of_month": check_in.day,
        "stays_in_weekend_nights": weekend_nights,
        "stays_in_week_nights": week_nights,
    }


class CreatePredictionDto(BaseModel):
    """Input payload for hotel reservations (supports real dates or direct ML fields)."""

    booking_label: str = Field(
        default="Reserva de huésped",
        min_length=1,
        max_length=120,
    )
    notes: str = Field(default="", max_length=500)
    save_to_history: bool = Field(default=True)

    # Natural PMS dates (if provided, lead_time, month, week, day & nights auto-compute)
    check_in_date: date | None = None
    check_out_date: date | None = None
    booking_date: date | None = None

    hotel: Literal["City Hotel", "Resort Hotel"] = "City Hotel"
    lead_time: int = Field(default=30, ge=0, le=737)
    arrival_date_month: str = Field(default="July")
    arrival_date_week_number: int = Field(default=28, ge=1, le=53)
    arrival_date_day_of_month: int = Field(default=15, ge=1, le=31)
    stays_in_weekend_nights: int = Field(default=1, ge=0, le=30)
    stays_in_week_nights: int = Field(default=2, ge=0, le=60)
    adults: int = Field(default=2, ge=0, le=20)
    children: int = Field(default=0, ge=0, le=10)
    babies: int = Field(default=0, ge=0, le=10)
    meal: Literal["BB", "FB", "HB", "SC", "Undefined"] = "BB"
    market_segment: Literal[
        "Online TA",
        "Offline TA/TO",
        "Groups",
        "Direct",
        "Corporate",
        "Complementary",
        "Aviation",
        "Undefined",
    ] = "Online TA"
    distribution_channel: Literal[
        "TA/TO", "Direct", "Corporate", "GDS", "Undefined"
    ] = "TA/TO"
    is_repeated_guest: int = Field(default=0, ge=0, le=1)
    previous_cancellations: int = Field(default=0, ge=0, le=50)
    previous_bookings_not_canceled: int = Field(default=0, ge=0, le=100)
    reserved_room_type: Literal["A", "B", "C", "D", "E", "F", "G", "H", "L"] = "A"
    booking_changes: int = Field(default=0, ge=0, le=30)
    deposit_type: Literal["No Deposit", "Non Refund", "Refundable"] = "No Deposit"
    has_agent: int = Field(default=1, ge=0, le=1)
    has_company: int = Field(default=0, ge=0, le=1)
    days_in_waiting_list: int = Field(default=0, ge=0, le=400)
    customer_type: Literal[
        "Transient", "Transient-Party", "Contract", "Group"
    ] = "Transient"
    adr: float = Field(default=105.0, ge=0.0, le=1000.0)
    required_car_parking_spaces: int = Field(default=0, ge=0, le=10)
    total_of_special_requests: int = Field(default=0, ge=0, le=10)

    @model_validator(mode="after")
    def validate_booking_rules(self) -> CreatePredictionDto:
        if self.check_in_date is not None or self.check_out_date is not None:
            if self.check_in_date is None or self.check_out_date is None:
                raise ValueError(
                    "Debes indicar tanto fecha de entrada como fecha de salida."
                )
            if self.check_out_date <= self.check_in_date:
                raise ValueError(
                    "La fecha de salida debe ser posterior a la fecha de entrada."
                )
            derived = _derive_stay_metrics(
                self.check_in_date, self.check_out_date, self.booking_date
            )
            self.lead_time = derived["lead_time"]
            self.arrival_date_month = derived["arrival_date_month"]
            self.arrival_date_week_number = derived["arrival_date_week_number"]
            self.arrival_date_day_of_month = derived["arrival_date_day_of_month"]
            self.stays_in_weekend_nights = derived["stays_in_weekend_nights"]
            self.stays_in_week_nights = derived["stays_in_week_nights"]

        if self.hotel not in VALID_HOTELS:
            raise ValueError(f"Unsupported hotel: {self.hotel}")
        if self.arrival_date_month not in VALID_MONTHS:
            raise ValueError(f"Unsupported arrival_date_month: {self.arrival_date_month}")
        if self.deposit_type not in VALID_DEPOSIT_TYPES:
            raise ValueError(f"Unsupported deposit_type: {self.deposit_type}")
        if (self.adults + self.children + self.babies) <= 0:
            raise ValueError("La reserva debe incluir al menos 1 huésped.")
        if (self.stays_in_weekend_nights + self.stays_in_week_nights) <= 0:
            raise ValueError("La estancia debe ser de al menos 1 noche.")
        return self

    def to_domain_booking(self) -> BookingInput:
        return BookingInput(
            hotel=self.hotel,
            lead_time=self.lead_time,
            arrival_date_month=self.arrival_date_month,
            arrival_date_week_number=self.arrival_date_week_number,
            arrival_date_day_of_month=self.arrival_date_day_of_month,
            stays_in_weekend_nights=self.stays_in_weekend_nights,
            stays_in_week_nights=self.stays_in_week_nights,
            adults=self.adults,
            children=self.children,
            babies=self.babies,
            meal=self.meal,
            market_segment=self.market_segment,
            distribution_channel=self.distribution_channel,
            is_repeated_guest=self.is_repeated_guest,
            previous_cancellations=self.previous_cancellations,
            previous_bookings_not_canceled=self.previous_bookings_not_canceled,
            reserved_room_type=self.reserved_room_type,
            booking_changes=self.booking_changes,
            deposit_type=self.deposit_type,
            has_agent=self.has_agent,
            has_company=self.has_company,
            days_in_waiting_list=self.days_in_waiting_list,
            customer_type=self.customer_type,
            adr=self.adr,
            required_car_parking_spaces=self.required_car_parking_spaces,
            total_of_special_requests=self.total_of_special_requests,
        )


class UpdatePredictionDto(BaseModel):
    """Input payload to update real outcome or notes of a saved reservation."""

    booking_label: str | None = Field(default=None, min_length=1, max_length=120)
    actual_outcome: Literal["pending", "checked_in", "canceled"] | None = None
    notes: str | None = Field(default=None, max_length=500)


class BatchPredictionDto(BaseModel):
    """Input payload for evaluating a batch of reservations (e.g. from CSV import)."""

    items: list[CreatePredictionDto] = Field(..., min_length=1, max_length=200)
    save_mode: Literal["none", "high_risk_only", "all"] = "none"


def serialize_prediction_record(record: PredictionRecord) -> dict[str, Any]:
    """Convert PredictionRecord entity into a JSON-serializable response dict."""
    return {
        "id": record.id,
        "booking_label": record.booking_label,
        "booking_input": record.booking_input,
        "xgboost_result": asdict(record.xgboost_result),
        "baseline_result": asdict(record.baseline_result),
        "top_factors": [asdict(f) for f in record.top_factors],
        "actual_outcome": record.actual_outcome,
        "notes": record.notes,
        "check_in_date": record.check_in_date,
        "check_out_date": record.check_out_date,
        "estimated_revenue": record.estimated_revenue,
        "recommended_action": record.recommended_action,
        "created_at": record.created_at.isoformat(),
    }
