"""Training workflow for the Arcis fraud prototype."""

from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import METRICS_PATH, MODEL_BUNDLE_PATH, MODEL_ORDER, RESULTS_DIR, SUMMARY_PATH
from .preprocessing import prepare_data


def _build_models() -> dict[str, Pipeline]:
    return {
        "Logistic Regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", LogisticRegression(max_iter=2000, class_weight="balanced", solver="liblinear")),
            ]
        ),
        "Random Forest": Pipeline(
            [
                ("scaler", StandardScaler()),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=240,
                        max_depth=10,
                        min_samples_leaf=3,
                        class_weight="balanced_subsample",
                        random_state=42,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
        "Gradient Boosting": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", GradientBoostingClassifier(random_state=42)),
            ]
        ),
    }


def train_all_models() -> dict[str, object]:
    split = prepare_data()
    bundles: dict[str, Pipeline] = {}
    metrics_rows: list[dict[str, object]] = []
    detailed_reports: dict[str, object] = {}

    for name, pipeline in _build_models().items():
        started = time.perf_counter()
        pipeline.fit(split.X_train, split.y_train)
        train_seconds = time.perf_counter() - started

        infer_start = time.perf_counter()
        probabilities = pipeline.predict_proba(split.X_test)[:, 1]
        predictions = (probabilities >= 0.5).astype(int)
        infer_seconds = time.perf_counter() - infer_start

        bundles[name] = pipeline
        metrics_rows.append(
            {
                "model": name,
                "accuracy": accuracy_score(split.y_test, predictions),
                "precision": precision_score(split.y_test, predictions, zero_division=0),
                "recall": recall_score(split.y_test, predictions, zero_division=0),
                "f1_score": f1_score(split.y_test, predictions, zero_division=0),
                "roc_auc": roc_auc_score(split.y_test, probabilities),
                "average_precision": average_precision_score(split.y_test, probabilities),
                "train_seconds": train_seconds,
                "inference_ms_per_1000": (infer_seconds / len(split.X_test)) * 1000 * 1000,
                "fraud_predictions": int(predictions.sum()),
            }
        )
        detailed_reports[name] = {
            "classification_report": classification_report(split.y_test, predictions, output_dict=True),
            "confusion_matrix": confusion_matrix(split.y_test, predictions).tolist(),
        }

    metrics = (
        pd.DataFrame(metrics_rows)
        .set_index("model")
        .loc[MODEL_ORDER]
        .reset_index()
        .sort_values(by=["f1_score", "average_precision"], ascending=False)
    )
    recommended_model = metrics.iloc[0]["model"]

    MODEL_BUNDLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(
        {
            "models": bundles,
            "recommended_model": recommended_model,
            "X_train": split.X_train,
            "X_test": split.X_test,
            "y_test": split.y_test,
        },
        MODEL_BUNDLE_PATH,
    )
    metrics.to_csv(METRICS_PATH, index=False)

    summary = {
        "recommended_model": recommended_model,
        "dataset_shape": list(split.dataset.shape),
        "fraud_rate": float(split.dataset["is_fraud"].mean()),
        "class_balance": split.dataset["is_fraud"].value_counts().sort_index().to_dict(),
        "reports": detailed_reports,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2))
    return {"metrics": metrics, "summary": summary}


if __name__ == "__main__":
    outputs = train_all_models()
    print(outputs["metrics"].round(4).to_string(index=False))
