"""Clean and prepare the Hotel Booking Demand dataset for leak-free modeling."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "hotel_bookings.csv"
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "hotel_bookings_clean.csv"
CLEANING_SUMMARY_PATH = PROJECT_ROOT / "docs" / "cleaning-summary.json"

LEAKAGE_COLUMNS = [
    "reservation_status",
    "reservation_status_date",
    "assigned_room_type",
]
BIAS_AND_ID_COLUMNS = [
    "country",
    "agent",
    "company",
]
NON_GENERALIZING_TEMPORAL_COLUMNS = [
    "arrival_date_year",
]
DROPPED_COLUMNS = LEAKAGE_COLUMNS + BIAS_AND_ID_COLUMNS + NON_GENERALIZING_TEMPORAL_COLUMNS

FEATURE_COLUMNS = [
    "hotel",
    "lead_time",
    "arrival_date_month",
    "arrival_date_week_number",
    "arrival_date_day_of_month",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "total_nights",
    "adults",
    "children",
    "babies",
    "total_guests",
    "is_family",
    "meal",
    "market_segment",
    "distribution_channel",
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "reserved_room_type",
    "booking_changes",
    "deposit_type",
    "has_agent",
    "has_company",
    "days_in_waiting_list",
    "customer_type",
    "adr",
    "required_car_parking_spaces",
    "total_of_special_requests",
]
TARGET_COLUMN = "is_canceled"


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Apply deterministic cleaning, leak removal, feature engineering, and deduplication."""
    stats: dict[str, Any] = {"raw_rows": int(len(df)), "raw_columns": int(df.shape[1])}

    work = df.copy()

    # 1. Impute missing children count
    work["children"] = work["children"].fillna(0).astype(int)

    # 2. Engineer domain features before dropping raw IDs
    work["has_agent"] = work["agent"].notna().astype(int)
    work["has_company"] = work["company"].notna().astype(int)
    work["total_nights"] = work["stays_in_weekend_nights"] + work["stays_in_week_nights"]
    work["total_guests"] = work["adults"] + work["children"] + work["babies"]
    work["is_family"] = ((work["children"] + work["babies"]) > 0).astype(int)

    # 3. Remove invalid / anomalous records
    before_guests = len(work)
    work = work[work["total_guests"] > 0]
    stats["removed_zero_guests"] = int(before_guests - len(work))

    before_nights = len(work)
    work = work[work["total_nights"] > 0]
    stats["removed_zero_nights"] = int(before_nights - len(work))

    before_adr = len(work)
    work = work[(work["adr"] >= 0) & (work["adr"] <= 1000)]
    stats["removed_invalid_adr"] = int(before_adr - len(work))

    # 4. Drop leakage, bias/ID, and non-generalizing temporal columns
    work = work[FEATURE_COLUMNS + [TARGET_COLUMN]].copy()

    # 5. Deduplicate exact rows after column selection to prevent train/test leakage
    before_dedup = len(work)
    work = work.drop_duplicates().reset_index(drop=True)
    stats["removed_exact_duplicates"] = int(before_dedup - len(work))

    target_counts = work[TARGET_COLUMN].value_counts().sort_index().to_dict()
    target_pcts = (
        work[TARGET_COLUMN].value_counts(normalize=True).sort_index().mul(100).round(2).to_dict()
    )

    stats["clean_rows"] = int(len(work))
    stats["clean_feature_count"] = len(FEATURE_COLUMNS)
    stats["dropped_columns"] = {
        "leakage": LEAKAGE_COLUMNS,
        "bias_and_ids": BIAS_AND_ID_COLUMNS,
        "non_generalizing_temporal": NON_GENERALIZING_TEMPORAL_COLUMNS,
    }
    stats["engineered_features"] = [
        "has_agent",
        "has_company",
        "total_nights",
        "total_guests",
        "is_family",
    ]
    stats["clean_target_distribution"] = {
        "not_canceled_0": int(target_counts.get(0, 0)),
        "canceled_1": int(target_counts.get(1, 0)),
        "not_canceled_pct": float(target_pcts.get(0, 0.0)),
        "canceled_pct": float(target_pcts.get(1, 0.0)),
    }
    stats["remaining_missing_values"] = int(work.isna().sum().sum())

    return work, stats


def main() -> None:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_DATA_PATH}")

    raw_df = pd.read_csv(RAW_DATA_PATH)
    clean_df, stats = clean_dataset(raw_df)

    CLEAN_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(CLEAN_DATA_PATH, index=False)

    CLEANING_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    CLEANING_SUMMARY_PATH.write_text(
        json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"Clean dataset saved to: {CLEAN_DATA_PATH}")
    print(f"Cleaning summary saved to: {CLEANING_SUMMARY_PATH}")
    print(json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
