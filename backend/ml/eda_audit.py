"""Exploratory Data Analysis (EDA) and data quality audit for Hotel Booking Demand."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "hotel_bookings.csv"
FIGURES_DIR = PROJECT_ROOT / "docs" / "figures"
SUMMARY_PATH = PROJECT_ROOT / "docs" / "eda-summary.json"


def compute_audit_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Compute exact quality, leakage, anomaly, and target statistics."""
    total_rows, total_cols = df.shape
    duplicate_rows = int(df.duplicated().sum())

    target_counts = df["is_canceled"].value_counts().sort_index().to_dict()
    target_rates = (df["is_canceled"].value_counts(normalize=True).sort_index() * 100).round(2).to_dict()

    missing_series = df.isna().sum()
    missing_cols = {
        col: {
            "count": int(count),
            "pct": round(float(count) / total_rows * 100, 3),
        }
        for col, count in missing_series.items()
        if count > 0
    }

    total_guests = df["adults"].fillna(0) + df["children"].fillna(0) + df["babies"].fillna(0)
    zero_guest_rows = int((total_guests == 0).sum())
    zero_nights_rows = int(
        ((df["stays_in_weekend_nights"] + df["stays_in_week_nights"]) == 0).sum()
    )
    negative_adr_rows = int((df["adr"] < 0).sum())
    zero_adr_rows = int((df["adr"] == 0).sum())
    extreme_adr_rows = int((df["adr"] > 1000).sum())

    leakage_crosstab = pd.crosstab(df["reservation_status"], df["is_canceled"]).to_dict()

    cancel_by_hotel = (
        df.groupby("hotel")["is_canceled"].agg(["count", "mean"]).reset_index().to_dict("records")
    )
    for row in cancel_by_hotel:
        row["cancel_rate_pct"] = round(float(row.pop("mean")) * 100, 2)

    cancel_by_deposit = (
        df.groupby("deposit_type")["is_canceled"]
        .agg(["count", "mean"])
        .reset_index()
        .to_dict("records")
    )
    for row in cancel_by_deposit:
        row["cancel_rate_pct"] = round(float(row.pop("mean")) * 100, 2)

    cancel_by_segment = (
        df.groupby("market_segment")["is_canceled"]
        .agg(["count", "mean"])
        .reset_index()
        .to_dict("records")
    )
    for row in cancel_by_segment:
        row["cancel_rate_pct"] = round(float(row.pop("mean")) * 100, 2)

    top_countries = df["country"].value_counts(dropna=False).head(10).to_dict()
    top_countries_clean = {str(k): int(v) for k, v in top_countries.items()}

    return {
        "shape": {"rows": int(total_rows), "columns": int(total_cols)},
        "duplicate_rows": duplicate_rows,
        "duplicate_pct": round(duplicate_rows / total_rows * 100, 2),
        "target_distribution": {
            "not_canceled_0": int(target_counts.get(0, 0)),
            "canceled_1": int(target_counts.get(1, 0)),
            "not_canceled_pct": float(target_rates.get(0, 0.0)),
            "canceled_pct": float(target_rates.get(1, 0.0)),
        },
        "missing_values": missing_cols,
        "anomalies": {
            "zero_guests_rows": zero_guest_rows,
            "zero_nights_rows": zero_nights_rows,
            "negative_adr_rows": negative_adr_rows,
            "zero_adr_rows": zero_adr_rows,
            "extreme_adr_over_1000_rows": extreme_adr_rows,
            "adr_min": round(float(df["adr"].min()), 2),
            "adr_median": round(float(df["adr"].median()), 2),
            "adr_max": round(float(df["adr"].max()), 2),
            "lead_time_min": int(df["lead_time"].min()),
            "lead_time_median": round(float(df["lead_time"].median()), 2),
            "lead_time_max": int(df["lead_time"].max()),
        },
        "leakage_check": {
            "reservation_status_vs_is_canceled": {
                str(k): {str(inner_k): int(inner_v) for inner_k, inner_v in v.items()}
                for k, v in leakage_crosstab.items()
            },
            "assigned_vs_reserved_room_diff_count": int(
                (df["reserved_room_type"] != df["assigned_room_type"]).sum()
            ),
        },
        "bias_audit": {
            "country_unique_count": int(df["country"].nunique(dropna=True)),
            "top_10_countries": top_countries_clean,
        },
        "breakdowns": {
            "by_hotel": cancel_by_hotel,
            "by_deposit_type": cancel_by_deposit,
            "by_market_segment": cancel_by_segment,
        },
    }


def generate_figures(df: pd.DataFrame) -> list[Path]:
    """Generate exploratory charts for the report and user review."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    saved_paths: list[Path] = []

    # 1. Target distribution overall & by hotel type
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    counts = df["is_canceled"].value_counts().sort_index()
    labels = ["No cancelada (0)", "Cancelada (1)"]
    colors = ["#2563eb", "#dc2626"]
    bars = axes[0].bar(labels, [counts.get(0, 0), counts.get(1, 0)], color=colors)
    axes[0].set_title("Distribución de cancelaciones (Global)")
    axes[0].set_ylabel("Número de reservas")
    for bar in bars:
        height = bar.get_height()
        pct = height / len(df) * 100
        axes[0].annotate(
            f"{int(height):,}\n({pct:.1f}%)",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            fontsize=9,
        )
    axes[0].set_ylim(0, max(counts.values) * 1.18)

    hotel_rates = (
        df.groupby("hotel")["is_canceled"].mean().mul(100).reset_index()
    )
    sns.barplot(data=hotel_rates, x="hotel", y="is_canceled", hue="hotel", legend=False, ax=axes[1], palette=["#0ea5e9", "#f97316"])
    axes[1].set_title("Tasa de cancelación por tipo de hotel")
    axes[1].set_ylabel("Tasa de cancelación (%)")
    axes[1].set_xlabel("Tipo de hotel")
    axes[1].set_ylim(0, 55)
    for container in axes[1].containers:
        axes[1].bar_label(container, fmt="%.1f%%", padding=3, fontsize=9)

    fig.tight_layout()
    path1 = FIGURES_DIR / "01_target_distribution.png"
    fig.savefig(path1, dpi=150)
    plt.close(fig)
    saved_paths.append(path1)

    # 2. Cancellation drivers: deposit_type & lead_time buckets
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    dep_rates = df.groupby("deposit_type")["is_canceled"].mean().mul(100).reset_index()
    sns.barplot(data=dep_rates, x="deposit_type", y="is_canceled", hue="deposit_type", legend=False, ax=axes[0], palette="viridis")
    axes[0].set_title("Tasa de cancelación según tipo de depósito")
    axes[0].set_ylabel("Tasa de cancelación (%)")
    axes[0].set_xlabel("Tipo de depósito")
    axes[0].set_ylim(0, 110)
    for container in axes[0].containers:
        axes[0].bar_label(container, fmt="%.1f%%", padding=3, fontsize=9)

    lead_bins = pd.cut(
        df["lead_time"],
        bins=[-1, 7, 30, 90, 180, 1000],
        labels=["0-7d", "8-30d", "31-90d", "91-180d", ">180d"],
    )
    lead_rates = (
        df.assign(lead_bucket=lead_bins)
        .groupby("lead_bucket", observed=False)["is_canceled"]
        .mean()
        .mul(100)
        .reset_index()
    )
    sns.barplot(data=lead_rates, x="lead_bucket", y="is_canceled", hue="lead_bucket", legend=False, ax=axes[1], palette="magma")
    axes[1].set_title("Tasa de cancelación por anticipación (lead_time)")
    axes[1].set_ylabel("Tasa de cancelación (%)")
    axes[1].set_xlabel("Días de anticipación")
    axes[1].set_ylim(0, 75)
    for container in axes[1].containers:
        axes[1].bar_label(container, fmt="%.1f%%", padding=3, fontsize=9)

    fig.tight_layout()
    path2 = FIGURES_DIR / "02_cancellation_drivers.png"
    fig.savefig(path2, dpi=150)
    plt.close(fig)
    saved_paths.append(path2)

    # 3. Data leakage proof: reservation_status vs is_canceled
    ct = pd.crosstab(df["reservation_status"], df["is_canceled"])
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    sns.heatmap(ct, annot=True, fmt=",", cmap="Blues", ax=ax)
    ax.set_title("Evidencia de fuga de datos: reservation_status vs is_canceled")
    ax.set_xlabel("is_canceled (0 = No, 1 = Sí)")
    ax.set_ylabel("reservation_status")
    fig.tight_layout()
    path3 = FIGURES_DIR / "03_leakage_reservation_status.png"
    fig.savefig(path3, dpi=150)
    plt.close(fig)
    saved_paths.append(path3)

    return saved_paths


def main() -> None:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_DATA_PATH}")

    df = pd.read_csv(RAW_DATA_PATH)
    summary = compute_audit_summary(df)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    figures = generate_figures(df)
    print(f"Summary written to: {SUMMARY_PATH}")
    print("Figures generated:")
    for fig_path in figures:
        print(f"  - {fig_path}")


if __name__ == "__main__":
    main()
