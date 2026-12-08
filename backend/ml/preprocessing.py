"""Reproducible stratified data splitting and preprocessing pipeline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RANDOM_STATE = 42

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "hotel_bookings_clean.csv"
SPLITS_DIR = PROJECT_ROOT / "data" / "processed" / "splits"
ARTIFACTS_DIR = PROJECT_ROOT / "backend" / "artifacts"
SPLIT_SUMMARY_PATH = PROJECT_ROOT / "docs" / "split-summary.json"

TARGET_COLUMN = "is_canceled"

NUMERIC_FEATURES: list[str] = [
    "lead_time",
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
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "booking_changes",
    "has_agent",
    "has_company",
    "days_in_waiting_list",
    "adr",
    "required_car_parking_spaces",
    "total_of_special_requests",
]

CATEGORICAL_FEATURES: list[str] = [
    "hotel",
    "arrival_date_month",
    "meal",
    "market_segment",
    "distribution_channel",
    "reserved_room_type",
    "deposit_type",
    "customer_type",
]

ALL_FEATURES: list[str] = NUMERIC_FEATURES + CATEGORICAL_FEATURES


@dataclass
class DatasetSplits:
    """Container for stratified train, validation, and test splits."""

    X_train: pd.DataFrame
    X_val: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_val: pd.Series
    y_test: pd.Series


def split_dataset(
    df: pd.DataFrame,
    random_state: int = RANDOM_STATE,
) -> DatasetSplits:
    """Split clean dataset into stratified 70% train, 15% val, and 15% test sets."""
    X = df[ALL_FEATURES].copy()
    y = df[TARGET_COLUMN].astype(int).copy()

    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.30,
        stratify=y,
        random_state=random_state,
    )

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        stratify=y_temp,
        random_state=random_state,
    )

    return DatasetSplits(
        X_train=X_train.reset_index(drop=True),
        X_val=X_val.reset_index(drop=True),
        X_test=X_test.reset_index(drop=True),
        y_train=y_train.reset_index(drop=True),
        y_val=y_val.reset_index(drop=True),
        y_test=y_test.reset_index(drop=True),
    )


def build_preprocessor() -> ColumnTransformer:
    """Create the scikit-learn ColumnTransformer for numeric and categorical features."""
    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "onehot",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
            ),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )


def _split_stats(name: str, y: pd.Series) -> dict[str, Any]:
    counts = y.value_counts().sort_index().to_dict()
    cancel_rate = round(float(y.mean()) * 100, 2)
    return {
        "split": name,
        "rows": int(len(y)),
        "not_canceled_0": int(counts.get(0, 0)),
        "canceled_1": int(counts.get(1, 0)),
        "cancel_rate_pct": cancel_rate,
    }


def save_splits(splits: DatasetSplits) -> None:
    """Persist stratified splits as CSVs so downstream steps use identical partitions."""
    SPLITS_DIR.mkdir(parents=True, exist_ok=True)
    for split_name, X_df, y_s in [
        ("train", splits.X_train, splits.y_train),
        ("val", splits.X_val, splits.y_val),
        ("test", splits.X_test, splits.y_test),
    ]:
        combined = X_df.copy()
        combined[TARGET_COLUMN] = y_s
        combined.to_csv(SPLITS_DIR / f"{split_name}.csv", index=False)


def main() -> None:
    if not CLEAN_DATA_PATH.exists():
        raise FileNotFoundError(f"Clean dataset not found at {CLEAN_DATA_PATH}")

    df = pd.read_csv(CLEAN_DATA_PATH)
    splits = split_dataset(df, random_state=RANDOM_STATE)
    save_splits(splits)

    # Fit preprocessor strictly on training features to prevent statistical leakage
    preprocessor = build_preprocessor()
    X_train_proc = preprocessor.fit_transform(splits.X_train)
    X_val_proc = preprocessor.transform(splits.X_val)
    X_test_proc = preprocessor.transform(splits.X_test)

    feature_names_out = list(preprocessor.get_feature_names_out())

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    preprocessor_path = ARTIFACTS_DIR / "preprocessor.joblib"
    joblib.dump(preprocessor, preprocessor_path)

    summary = {
        "random_state": RANDOM_STATE,
        "split_ratios": {"train": 0.70, "val": 0.15, "test": 0.15},
        "raw_feature_counts": {
            "numeric": len(NUMERIC_FEATURES),
            "categorical": len(CATEGORICAL_FEATURES),
            "total": len(ALL_FEATURES),
        },
        "transformed_feature_count": len(feature_names_out),
        "transformed_shapes": {
            "X_train": list(X_train_proc.shape),
            "X_val": list(X_val_proc.shape),
            "X_test": list(X_test_proc.shape),
        },
        "splits": [
            _split_stats("train", splits.y_train),
            _split_stats("val", splits.y_val),
            _split_stats("test", splits.y_test),
        ],
        "transformed_feature_names_sample": feature_names_out,
    }

    SPLIT_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SPLIT_SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"Preprocessor saved to: {preprocessor_path}")
    print(f"Splits saved to: {SPLITS_DIR}")
    print(f"Split summary saved to: {SPLIT_SUMMARY_PATH}")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
