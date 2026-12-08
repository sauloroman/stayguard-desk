"""Train baseline models and tuned XGBoost using strictly train and val splits."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

from preprocessing import ALL_FEATURES, RANDOM_STATE, TARGET_COLUMN

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SPLITS_DIR = PROJECT_ROOT / "data" / "processed" / "splits"
ARTIFACTS_DIR = PROJECT_ROOT / "backend" / "artifacts"
VAL_COMPARISON_PATH = PROJECT_ROOT / "docs" / "validation-comparison.json"


def evaluate_on_split(
    name: str,
    model: Any,
    X_proc: np.ndarray,
    y_true: pd.Series,
    train_time_sec: float,
) -> dict[str, Any]:
    """Compute standard binary classification metrics on a given split."""
    y_pred = model.predict(X_proc)
    y_proba = model.predict_proba(X_proc)[:, 1]

    return {
        "model": name,
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_proba)), 4),
        "pr_auc": round(float(average_precision_score(y_true, y_proba)), 4),
        "train_time_sec": round(train_time_sec, 3),
    }


def tune_xgboost(
    X_train: np.ndarray,
    y_train: pd.Series,
    X_val: np.ndarray,
    y_val: pd.Series,
) -> tuple[XGBClassifier, dict[str, Any], list[dict[str, Any]]]:
    """Evaluate a reproducible set of XGBoost configurations on validation data."""
    candidates = [
        {"max_depth": 5, "learning_rate": 0.08, "min_child_weight": 3, "subsample": 0.85, "colsample_bytree": 0.85, "reg_lambda": 1.0},
        {"max_depth": 6, "learning_rate": 0.06, "min_child_weight": 3, "subsample": 0.85, "colsample_bytree": 0.85, "reg_lambda": 1.5},
        {"max_depth": 7, "learning_rate": 0.05, "min_child_weight": 5, "subsample": 0.85, "colsample_bytree": 0.80, "reg_lambda": 2.0},
        {"max_depth": 8, "learning_rate": 0.04, "min_child_weight": 5, "subsample": 0.80, "colsample_bytree": 0.80, "reg_lambda": 2.0},
    ]

    trials: list[dict[str, Any]] = []
    best_model: XGBClassifier | None = None
    best_metrics: dict[str, Any] = {}
    best_roc_auc = -1.0

    for idx, params in enumerate(candidates, start=1):
        start = time.perf_counter()
        model = XGBClassifier(
            n_estimators=1000,
            early_stopping_rounds=40,
            eval_metric="logloss",
            random_state=RANDOM_STATE,
            n_jobs=-1,
            **params,
        )
        model.fit(
            X_train,
            y_train,
            eval_set=[(X_val, y_val)],
            verbose=False,
        )
        elapsed = time.perf_counter() - start

        metrics = evaluate_on_split(
            f"XGBoost Tuned #{idx}", model, X_val, y_val, elapsed
        )
        metrics["best_iteration"] = int(model.best_iteration)
        metrics["params"] = params
        trials.append(metrics)

        if metrics["roc_auc"] > best_roc_auc:
            best_roc_auc = metrics["roc_auc"]
            best_model = model
            best_metrics = metrics

    assert best_model is not None
    return best_model, best_metrics, trials


def main() -> None:
    train_df = pd.read_csv(SPLITS_DIR / "train.csv")
    val_df = pd.read_csv(SPLITS_DIR / "val.csv")
    preprocessor = joblib.load(ARTIFACTS_DIR / "preprocessor.joblib")

    X_train = preprocessor.transform(train_df[ALL_FEATURES])
    y_train = train_df[TARGET_COLUMN].astype(int)

    X_val = preprocessor.transform(val_df[ALL_FEATURES])
    y_val = val_df[TARGET_COLUMN].astype(int)

    results: list[dict[str, Any]] = []
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Baseline 1: DummyClassifier
    t0 = time.perf_counter()
    dummy = DummyClassifier(strategy="most_frequent")
    dummy.fit(X_train, y_train)
    results.append(
        evaluate_on_split("Dummy (Most Frequent)", dummy, X_val, y_val, time.perf_counter() - t0)
    )
    joblib.dump(dummy, ARTIFACTS_DIR / "dummy_model.joblib")

    # 2. Baseline 2: Logistic Regression
    t0 = time.perf_counter()
    logreg = LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)
    logreg.fit(X_train, y_train)
    results.append(
        evaluate_on_split("Logistic Regression (Baseline)", logreg, X_val, y_val, time.perf_counter() - t0)
    )
    joblib.dump(logreg, ARTIFACTS_DIR / "logistic_baseline.joblib")

    # 3. Baseline 3: Single Decision Tree
    t0 = time.perf_counter()
    dtree = DecisionTreeClassifier(max_depth=8, min_samples_leaf=20, random_state=RANDOM_STATE)
    dtree.fit(X_train, y_train)
    results.append(
        evaluate_on_split("Decision Tree (max_depth=8)", dtree, X_val, y_val, time.perf_counter() - t0)
    )
    joblib.dump(dtree, ARTIFACTS_DIR / "decision_tree_baseline.joblib")

    # 4. Default XGBoost
    t0 = time.perf_counter()
    xgb_base = XGBClassifier(
        n_estimators=200,
        max_depth=6,
        learning_rate=0.1,
        eval_metric="logloss",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    xgb_base.fit(X_train, y_train)
    results.append(
        evaluate_on_split("XGBoost (Default)", xgb_base, X_val, y_val, time.perf_counter() - t0)
    )
    joblib.dump(xgb_base, ARTIFACTS_DIR / "xgboost_baseline.joblib")

    # 5. Tuned XGBoost with early stopping on validation set
    xgb_tuned, best_tuned_metrics, trials = tune_xgboost(X_train, y_train, X_val, y_val)
    tuned_summary = {
        **best_tuned_metrics,
        "model": "XGBoost (Tuned)",
    }
    results.append(tuned_summary)
    joblib.dump(xgb_tuned, ARTIFACTS_DIR / "xgboost_tuned.joblib")

    payload = {
        "evaluated_on": "validation_set (12,527 rows; test_set untouched)",
        "random_state": RANDOM_STATE,
        "comparison": results,
        "tuning_trials": trials,
    }

    VAL_COMPARISON_PATH.parent.mkdir(parents=True, exist_ok=True)
    VAL_COMPARISON_PATH.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("Validation comparison:")
    for row in results:
        print(
            f"  - {row['model']:<32} | Acc={row['accuracy']:.4f} "
            f"| Prec={row['precision']:.4f} | Rec={row['recall']:.4f} "
            f"| F1={row['f1_score']:.4f} | ROC-AUC={row['roc_auc']:.4f} "
            f"| PR-AUC={row['pr_auc']:.4f}"
        )
    print(f"\nSaved models to: {ARTIFACTS_DIR}")
    print(f"Saved validation summary to: {VAL_COMPARISON_PATH}")


if __name__ == "__main__":
    main()
