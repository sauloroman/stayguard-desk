"""Final evaluation on untouched test split, chart generation, and representative test cases."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)

from preprocessing import ALL_FEATURES, TARGET_COLUMN

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SPLITS_DIR = PROJECT_ROOT / "data" / "processed" / "splits"
ARTIFACTS_DIR = PROJECT_ROOT / "backend" / "artifacts"
FIGURES_DIR = PROJECT_ROOT / "docs" / "figures"
TEST_EVAL_PATH = PROJECT_ROOT / "docs" / "test-evaluation.json"
ARTIFACT_REPORT_PATH = ARTIFACTS_DIR / "evaluation_report.json"


REPRESENTATIVE_CASES: list[dict[str, Any]] = [
    {
        "case_id": "case-low-risk",
        "title": "Reserva directa de bajo riesgo",
        "category": "Caso típico (Bajo riesgo)",
        "description": "Pareja que reserva directamente con poca anticipación, solicita estacionamiento y peticiones especiales.",
        "expected_risk": "Bajo",
        "features": {
            "hotel": "Resort Hotel",
            "lead_time": 7,
            "arrival_date_month": "August",
            "arrival_date_week_number": 33,
            "arrival_date_day_of_month": 14,
            "stays_in_weekend_nights": 2,
            "stays_in_week_nights": 2,
            "total_nights": 4,
            "adults": 2,
            "children": 0,
            "babies": 0,
            "total_guests": 2,
            "is_family": 0,
            "meal": "BB",
            "market_segment": "Direct",
            "distribution_channel": "Direct",
            "is_repeated_guest": 0,
            "previous_cancellations": 0,
            "previous_bookings_not_canceled": 0,
            "reserved_room_type": "D",
            "booking_changes": 1,
            "deposit_type": "No Deposit",
            "has_agent": 0,
            "has_company": 0,
            "days_in_waiting_list": 0,
            "customer_type": "Transient",
            "adr": 145.0,
            "required_car_parking_spaces": 1,
            "total_of_special_requests": 2,
        },
    },
    {
        "case_id": "case-high-risk",
        "title": "Reserva OTA de alto riesgo",
        "category": "Caso típico (Alto riesgo)",
        "description": "Reserva con 210 días de anticipación vía Online TA, historial de cancelación previa y sin peticiones especiales.",
        "expected_risk": "Alto",
        "features": {
            "hotel": "City Hotel",
            "lead_time": 210,
            "arrival_date_month": "July",
            "arrival_date_week_number": 29,
            "arrival_date_day_of_month": 18,
            "stays_in_weekend_nights": 1,
            "stays_in_week_nights": 3,
            "total_nights": 4,
            "adults": 2,
            "children": 0,
            "babies": 0,
            "total_guests": 2,
            "is_family": 0,
            "meal": "BB",
            "market_segment": "Online TA",
            "distribution_channel": "TA/TO",
            "is_repeated_guest": 0,
            "previous_cancellations": 1,
            "previous_bookings_not_canceled": 0,
            "reserved_room_type": "A",
            "booking_changes": 0,
            "deposit_type": "No Deposit",
            "has_agent": 1,
            "has_company": 0,
            "days_in_waiting_list": 0,
            "customer_type": "Transient",
            "adr": 125.0,
            "required_car_parking_spaces": 0,
            "total_of_special_requests": 0,
        },
    },
    {
        "case_id": "case-boundary-mixed",
        "title": "Caso límite con señales mixtas",
        "category": "Caso límite (Zona media)",
        "description": "Anticipación media (45 días) en City Hotel vía agencia online, pero con una petición especial que reduce el riesgo.",
        "expected_risk": "Moderado / Límite",
        "features": {
            "hotel": "City Hotel",
            "lead_time": 45,
            "arrival_date_month": "May",
            "arrival_date_week_number": 20,
            "arrival_date_day_of_month": 15,
            "stays_in_weekend_nights": 1,
            "stays_in_week_nights": 2,
            "total_nights": 3,
            "adults": 2,
            "children": 0,
            "babies": 0,
            "total_guests": 2,
            "is_family": 0,
            "meal": "BB",
            "market_segment": "Online TA",
            "distribution_channel": "TA/TO",
            "is_repeated_guest": 0,
            "previous_cancellations": 0,
            "previous_bookings_not_canceled": 0,
            "reserved_room_type": "A",
            "booking_changes": 0,
            "deposit_type": "No Deposit",
            "has_agent": 1,
            "has_company": 0,
            "days_in_waiting_list": 0,
            "customer_type": "Transient",
            "adr": 110.0,
            "required_car_parking_spaces": 0,
            "total_of_special_requests": 1,
        },
    },
    {
        "case_id": "case-edge-same-day-zero-adr",
        "title": "Caso extremo (mismo día y tarifa 0)",
        "category": "Caso límite (Valores frontera)",
        "description": "Huésped frecuente que reserva el mismo día (lead_time=0) con tarifa promocional/cortesía (adr=0.0).",
        "expected_risk": "Bajo (frontera)",
        "features": {
            "hotel": "City Hotel",
            "lead_time": 0,
            "arrival_date_month": "November",
            "arrival_date_week_number": 46,
            "arrival_date_day_of_month": 12,
            "stays_in_weekend_nights": 0,
            "stays_in_week_nights": 1,
            "total_nights": 1,
            "adults": 1,
            "children": 0,
            "babies": 0,
            "total_guests": 1,
            "is_family": 0,
            "meal": "BB",
            "market_segment": "Complementary",
            "distribution_channel": "Direct",
            "is_repeated_guest": 1,
            "previous_cancellations": 0,
            "previous_bookings_not_canceled": 5,
            "reserved_room_type": "A",
            "booking_changes": 0,
            "deposit_type": "No Deposit",
            "has_agent": 0,
            "has_company": 0,
            "days_in_waiting_list": 0,
            "customer_type": "Transient",
            "adr": 0.0,
            "required_car_parking_spaces": 0,
            "total_of_special_requests": 1,
        },
    },
]


def risk_level_from_probability(prob: float) -> str:
    if prob >= 0.65:
        return "Alto"
    if prob >= 0.35:
        return "Moderado"
    return "Bajo"


def evaluate_models_on_test(
    models: dict[str, Any],
    X_test: np.ndarray,
    y_test: pd.Series,
) -> tuple[list[dict[str, Any]], dict[str, np.ndarray]]:
    """Compute final test metrics and store predicted probabilities."""
    results: list[dict[str, Any]] = []
    probas: dict[str, np.ndarray] = {}

    for label, model in models.items():
        y_pred = model.predict(X_test)
        y_proba = model.predict_proba(X_test)[:, 1]
        probas[label] = y_proba

        tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
        results.append(
            {
                "model": label,
                "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
                "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
                "recall": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
                "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
                "roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
                "pr_auc": round(float(average_precision_score(y_test, y_proba)), 4),
                "confusion_matrix": {
                    "tn": int(tn),
                    "fp": int(fp),
                    "fn": int(fn),
                    "tp": int(tp),
                },
            }
        )

    return results, probas


def compute_subgroup_audit(
    test_df: pd.DataFrame,
    y_pred: np.ndarray,
) -> dict[str, list[dict[str, Any]]]:
    """Audit XGBoost performance across hotel types and deposit types."""
    audit: dict[str, list[dict[str, Any]]] = {}
    work = test_df.copy()
    work["y_pred"] = y_pred

    for group_col in ["hotel", "deposit_type"]:
        rows: list[dict[str, Any]] = []
        for group_val, sub in work.groupby(group_col):
            rows.append(
                {
                    "group": str(group_val),
                    "count": int(len(sub)),
                    "actual_cancel_rate": round(float(sub[TARGET_COLUMN].mean()), 4),
                    "accuracy": round(float(accuracy_score(sub[TARGET_COLUMN], sub["y_pred"])), 4),
                    "recall": round(
                        float(recall_score(sub[TARGET_COLUMN], sub["y_pred"], zero_division=0)), 4
                    ),
                    "precision": round(
                        float(precision_score(sub[TARGET_COLUMN], sub["y_pred"], zero_division=0)), 4
                    ),
                }
            )
        audit[group_col] = rows
    return audit


def generate_test_figures(
    results: list[dict[str, Any]],
    probas: dict[str, np.ndarray],
    y_test: pd.Series,
    xgb_cm: dict[str, int],
    feature_importances: list[dict[str, Any]],
) -> list[Path]:
    """Generate final test evaluation plots for the report."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    saved: list[Path] = []

    # 4. Model comparison bar chart (F1 & ROC-AUC on Test)
    comp_df = pd.DataFrame(results)[["model", "f1_score", "roc_auc"]].melt(
        id_vars="model", var_name="metric", value_name="score"
    )
    comp_df["metric"] = comp_df["metric"].map({"f1_score": "F1-Score", "roc_auc": "ROC-AUC"})
    fig, ax = plt.subplots(figsize=(10, 4.8))
    sns.barplot(data=comp_df, x="model", y="score", hue="metric", ax=ax, palette=["#2563eb", "#0ea5e9"])
    ax.set_title("Comparativa final en conjunto de prueba (test, n=12,527)")
    ax.set_ylabel("Puntuación")
    ax.set_xlabel("")
    ax.set_ylim(0, 1.02)
    plt.xticks(rotation=15, ha="right")
    for container in ax.containers:
        ax.bar_label(container, fmt="%.3f", padding=2, fontsize=8)
    fig.tight_layout()
    p4 = FIGURES_DIR / "04_model_comparison_test.png"
    fig.savefig(p4, dpi=150)
    plt.close(fig)
    saved.append(p4)

    # 5. Confusion Matrix of XGBoost Tuned
    cm_arr = np.array([[xgb_cm["tn"], xgb_cm["fp"]], [xgb_cm["fn"], xgb_cm["tp"]]])
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    sns.heatmap(
        cm_arr,
        annot=True,
        fmt=",",
        cmap="Blues",
        xticklabels=["Pred: No Cancela (0)", "Pred: Cancela (1)"],
        yticklabels=["Real: No Cancela (0)", "Real: Cancela (1)"],
        ax=ax,
    )
    ax.set_title("Matriz de confusión — XGBoost (Tuned) en Test")
    fig.tight_layout()
    p5 = FIGURES_DIR / "05_confusion_matrix_xgboost.png"
    fig.savefig(p5, dpi=150)
    plt.close(fig)
    saved.append(p5)

    # 6. ROC & PR Curves
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
    for label, y_prob in probas.items():
        if "Dummy" in label:
            continue
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        roc_val = roc_auc_score(y_test, y_prob)
        axes[0].plot(fpr, tpr, label=f"{label} (AUC={roc_val:.3f})", linewidth=2)

        prec, rec, _ = precision_recall_curve(y_test, y_prob)
        pr_val = average_precision_score(y_test, y_prob)
        axes[1].plot(rec, prec, label=f"{label} (AP={pr_val:.3f})", linewidth=2)

    axes[0].plot([0, 1], [0, 1], "k--", alpha=0.5)
    axes[0].set_title("Curvas ROC en Test")
    axes[0].set_xlabel("Tasa de Falsos Positivos")
    axes[0].set_ylabel("Tasa de Verdaderos Positivos (Recall)")
    axes[0].legend(fontsize=8)

    axes[1].set_title("Curvas Precision-Recall en Test")
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].legend(fontsize=8)

    fig.tight_layout()
    p6 = FIGURES_DIR / "06_roc_pr_curves.png"
    fig.savefig(p6, dpi=150)
    plt.close(fig)
    saved.append(p6)

    # 7. Top 15 Feature Importances
    top_df = pd.DataFrame(feature_importances[:15]).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.barh(top_df["feature"], top_df["importance"], color="#2563eb")
    ax.set_title("Top 15 variables más importantes — XGBoost (Tuned)")
    ax.set_xlabel("Importancia (Gain)")
    fig.tight_layout()
    p7 = FIGURES_DIR / "07_feature_importance_top15.png"
    fig.savefig(p7, dpi=150)
    plt.close(fig)
    saved.append(p7)

    return saved


def evaluate_representative_cases(
    preprocessor: Any,
    xgb_model: Any,
    logreg_model: Any,
) -> list[dict[str, Any]]:
    """Run representative & boundary test cases through XGBoost and Logistic baseline."""
    evaluated: list[dict[str, Any]] = []
    for case in REPRESENTATIVE_CASES:
        row_df = pd.DataFrame([case["features"]])[ALL_FEATURES]
        X_proc = preprocessor.transform(row_df)

        xgb_prob = float(xgb_model.predict_proba(X_proc)[0, 1])
        xgb_pred = int(xgb_prob >= 0.5)

        base_prob = float(logreg_model.predict_proba(X_proc)[0, 1])
        base_pred = int(base_prob >= 0.5)

        evaluated.append(
            {
                "case_id": case["case_id"],
                "title": case["title"],
                "category": case["category"],
                "description": case["description"],
                "expected_risk": case["expected_risk"],
                "features": case["features"],
                "xgboost_prediction": {
                    "will_cancel": bool(xgb_pred),
                    "cancel_probability": round(xgb_prob, 4),
                    "risk_level": risk_level_from_probability(xgb_prob),
                },
                "baseline_prediction": {
                    "model": "Logistic Regression",
                    "will_cancel": bool(base_pred),
                    "cancel_probability": round(base_prob, 4),
                    "risk_level": risk_level_from_probability(base_prob),
                },
            }
        )
    return evaluated


def main() -> None:
    test_df = pd.read_csv(SPLITS_DIR / "test.csv")
    preprocessor = joblib.load(ARTIFACTS_DIR / "preprocessor.joblib")

    models = {
        "Dummy (Most Frequent)": joblib.load(ARTIFACTS_DIR / "dummy_model.joblib"),
        "Logistic Regression (Baseline)": joblib.load(ARTIFACTS_DIR / "logistic_baseline.joblib"),
        "Decision Tree (max_depth=8)": joblib.load(ARTIFACTS_DIR / "decision_tree_baseline.joblib"),
        "XGBoost (Default)": joblib.load(ARTIFACTS_DIR / "xgboost_baseline.joblib"),
        "XGBoost (Tuned)": joblib.load(ARTIFACTS_DIR / "xgboost_tuned.joblib"),
    }

    X_test = preprocessor.transform(test_df[ALL_FEATURES])
    y_test = test_df[TARGET_COLUMN].astype(int)

    results, probas = evaluate_models_on_test(models, X_test, y_test)
    xgb_tuned = models["XGBoost (Tuned)"]
    xgb_preds = (probas["XGBoost (Tuned)"] >= 0.5).astype(int)

    feature_names = list(preprocessor.get_feature_names_out())
    importances_raw = xgb_tuned.feature_importances_
    feature_importances = sorted(
        [
            {"feature": name, "importance": round(float(val), 5)}
            for name, val in zip(feature_names, importances_raw)
        ],
        key=lambda x: x["importance"],
        reverse=True,
    )

    subgroup_audit = compute_subgroup_audit(test_df, xgb_preds)
    xgb_row = next(r for r in results if r["model"] == "XGBoost (Tuned)")
    figures = generate_test_figures(
        results, probas, y_test, xgb_row["confusion_matrix"], feature_importances
    )
    cases = evaluate_representative_cases(
        preprocessor, xgb_tuned, models["Logistic Regression (Baseline)"]
    )

    report = {
        "evaluated_on": f"test_set ({len(test_df):,} untouched rows)",
        "test_metrics": results,
        "xgb_subgroup_audit": subgroup_audit,
        "top_20_feature_importances": feature_importances[:20],
        "representative_cases": cases,
    }

    TEST_EVAL_PATH.parent.mkdir(parents=True, exist_ok=True)
    TEST_EVAL_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    ARTIFACT_REPORT_PATH.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("Final Test Evaluation:")
    for r in results:
        print(
            f"  - {r['model']:<32} | Acc={r['accuracy']:.4f} | Prec={r['precision']:.4f} "
            f"| Rec={r['recall']:.4f} | F1={r['f1_score']:.4f} "
            f"| ROC-AUC={r['roc_auc']:.4f} | PR-AUC={r['pr_auc']:.4f}"
        )
    print("\nRepresentative Test Cases:")
    for c in cases:
        xp = c["xgboost_prediction"]
        bp = c["baseline_prediction"]
        print(
            f"  - {c['title']}: XGB={xp['cancel_probability']*100:.1f}% ({xp['risk_level']}) "
            f"| LogReg={bp['cancel_probability']*100:.1f}% ({bp['risk_level']})"
        )
    print("\nFigures saved:")
    for fig_p in figures:
        print(f"  - {fig_p}")


if __name__ == "__main__":
    main()
