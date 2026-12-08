"""Booking domain entity and business integrity validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from src.domain.errors.domain_errors import ValidationDomainError

VALID_HOTELS = frozenset({"City Hotel", "Resort Hotel"})
VALID_MONTHS = frozenset(
    {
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
    }
)
VALID_DEPOSIT_TYPES = frozenset({"No Deposit", "Non Refund", "Refundable"})


@dataclass
class BookingInput:
    """Domain representation of a hotel booking before cancellation prediction."""

    hotel: str
    lead_time: int
    arrival_date_month: str
    arrival_date_week_number: int
    arrival_date_day_of_month: int
    stays_in_weekend_nights: int
    stays_in_week_nights: int
    adults: int
    children: int
    babies: int
    meal: str
    market_segment: str
    distribution_channel: str
    is_repeated_guest: int
    previous_cancellations: int
    previous_bookings_not_canceled: int
    reserved_room_type: str
    booking_changes: int
    deposit_type: str
    has_agent: int
    has_company: int
    days_in_waiting_list: int
    customer_type: str
    adr: float
    required_car_parking_spaces: int
    total_of_special_requests: int

    def __post_init__(self) -> None:
        if self.hotel not in VALID_HOTELS:
            raise ValidationDomainError(f"Invalid hotel '{self.hotel}'.")
        if self.arrival_date_month not in VALID_MONTHS:
            raise ValidationDomainError(
                f"Invalid arrival_date_month '{self.arrival_date_month}'."
            )
        if self.deposit_type not in VALID_DEPOSIT_TYPES:
            raise ValidationDomainError(f"Invalid deposit_type '{self.deposit_type}'.")
        if self.total_guests <= 0:
            raise ValidationDomainError("La reserva debe incluir al menos 1 huésped.")
        if self.total_nights <= 0:
            raise ValidationDomainError("La estancia debe ser de al menos 1 noche.")
        if self.adr < 0 or self.adr > 1000:
            raise ValidationDomainError("La tarifa diaria (adr) debe estar entre 0 y 1000.")
        if self.lead_time < 0 or self.lead_time > 737:
            raise ValidationDomainError("Los días de anticipación (lead_time) deben estar entre 0 y 737.")

    @property
    def total_nights(self) -> int:
        return self.stays_in_weekend_nights + self.stays_in_week_nights

    @property
    def total_guests(self) -> int:
        return self.adults + self.children + self.babies

    @property
    def is_family(self) -> int:
        return 1 if (self.children + self.babies) > 0 else 0

    def to_model_features(self) -> dict[str, Any]:
        """Return the exact 29 feature dictionary expected by preprocessing.py."""
        data = asdict(self)
        data["total_nights"] = self.total_nights
        data["total_guests"] = self.total_guests
        data["is_family"] = self.is_family
        return data
