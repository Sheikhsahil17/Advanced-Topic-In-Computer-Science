"""Visual evaluation outputs for the artefact and report."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import ConfusionMatrixDisplay, PrecisionRecallDisplay

from .config import GRAPHS_DIR, METRICS_PATH, MODEL_BUNDLE_PATH, SUMMARY_PATH


def _style() -> None:
    plt.style.use("seaborn-v0_8-whitegrid")


def create_metric_chart(metrics: pd.DataFrame) -> Path:
    _style()
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    metric_names = ["precision", "recall", "f1_score", "roc_auc"]
    x = np.arange(len(metrics))
    width = 0.18
    for offset, metric in enumerate(metric_names):
        ax.bar(x + (offset - 1.5) * width, metrics[metric], width=width, label=metric.replace("_", " ").title())
    ax.set_xticks(x)
    ax.set_xticklabels(metrics["model"], rotation=0)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Score")
    ax.set_title("Model quality comparison")
    ax.legend(frameon=False, ncols=2)
    path = GRAPHS_DIR / "model_quality_comparison.png"
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def create_latency_chart(metrics: pd.DataFrame) -> Path:
    _style()
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(metrics["model"], metrics["inference_ms_per_1000"], color=["#355070", "#6d597a", "#b56576"])
    ax.set_ylabel("Milliseconds per prediction x1000")
    ax.set_title("Inference latency comparison")
    path = GRAPHS_DIR / "latency_comparison.png"
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def create_confusion_matrix_plot(model_name: str, matrix: list[list[int]]) -> Path:
    _style()
    fig, ax = plt.subplots(figsize=(4.8, 4.8))
    disp = ConfusionMatrixDisplay(confusion_matrix=np.array(matrix), display_labels=["Legitimate", "Fraud"])
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    ax.set_title(f"{model_name} confusion matrix")
    path = GRAPHS_DIR / f"{model_name.lower().replace(' ', '_')}_confusion_matrix.png"
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def create_precision_recall_plot(bundle: dict, model_name: str) -> Path:
    _style()
    model = bundle["models"][model_name]
    X_test = bundle["X_test"]
    y_test = bundle["y_test"]
    probabilities = model.predict_proba(X_test)[:, 1]

    fig, ax = plt.subplots(figsize=(6, 5))
    PrecisionRecallDisplay.from_predictions(y_test, probabilities, ax=ax)
    ax.set_title(f"{model_name} precision-recall curve")
    path = GRAPHS_DIR / f"{model_name.lower().replace(' ', '_')}_precision_recall.png"
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def create_feature_importance_plot(bundle: dict, model_name: str) -> Path:
    _style()
    model = bundle["models"][model_name]
    X_test = bundle["X_test"]
    y_test = bundle["y_test"]
    result = permutation_importance(model, X_test, y_test, n_repeats=6, random_state=42, n_jobs=1)
    ranked = (
        pd.DataFrame({"feature": X_test.columns, "importance": result.importances_mean})
        .sort_values("importance", ascending=False)
        .head(8)
        .sort_values("importance")
    )

    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.barh(ranked["feature"], ranked["importance"], color="#457b9d")
    ax.set_title(f"{model_name} permutation importance")
    ax.set_xlabel("Mean importance")
    path = GRAPHS_DIR / f"{model_name.lower().replace(' ', '_')}_feature_importance.png"
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def create_architecture_diagram() -> Path:
    _style()
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.axis("off")
    blocks = [
        (0.03, "Transaction Input"),
        (0.24, "Feature Validation\nand Scaling"),
        (0.46, "Model Inference\n3-model benchmark"),
        (0.68, "Explainability Layer\nSHAP + plain English"),
        (0.88, "Arcis Analyst View\nrisk, reason, action"),
    ]
    for x, label in blocks:
        rect = plt.Rectangle((x, 0.36), 0.14, 0.28, color="#d9eaf4", ec="#355070", lw=2)
        ax.add_patch(rect)
        ax.text(x + 0.07, 0.5, label, ha="center", va="center", fontsize=11)
    for x in [0.17, 0.39, 0.61, 0.83]:
        ax.annotate("", xy=(x + 0.05, 0.5), xytext=(x, 0.5), arrowprops={"arrowstyle": "->", "lw": 2})
    ax.set_title("Arcis explainable fraud detection workflow", fontsize=15, pad=16)
    path = GRAPHS_DIR / "system_architecture.png"
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)
    return path


def create_tradeoff_table_visual(metrics: pd.DataFrame) -> Path:
    _style()
    fig, ax = plt.subplots(figsize=(11, 3.8))
    ax.axis("off")
    rows = [
        ["Logistic Regression", "Fraud capture", "Many false positives", "Fast triage baseline"],
        ["Random Forest", "Best overall balance", "Higher latency than linear model", "Primary analyst-support model"],
        ["Gradient Boosting", "Precision and low friction", "Misses more fraud", "Conservative comparator"],
    ]
    headers = ["Model", "Strength", "Main Risk", "Consultant View"]
    table = ax.table(cellText=rows, colLabels=headers, cellLoc="left", loc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.8)
    for (row, col), cell in table.get_celld().items():
        if row == 0:
            cell.set_text_props(weight="bold", color="white")
            cell.set_facecolor("#355070")
        else:
            cell.set_facecolor("#f7f4ea" if row % 2 else "#ebe3d5")
        cell.set_edgecolor("#c8b79c")
    path = GRAPHS_DIR / "operational_tradeoff_table.png"
    fig.tight_layout()
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return path


def generate_all_charts() -> dict[str, str]:
    metrics = pd.read_csv(METRICS_PATH)
    summary = json.loads(SUMMARY_PATH.read_text())
    bundle = joblib.load(MODEL_BUNDLE_PATH)
    recommended = summary["recommended_model"]

    outputs = {
        "quality_chart": str(create_metric_chart(metrics)),
        "latency_chart": str(create_latency_chart(metrics)),
        "architecture": str(create_architecture_diagram()),
        "recommended_confusion_matrix": str(
            create_confusion_matrix_plot(recommended, summary["reports"][recommended]["confusion_matrix"])
        ),
        "recommended_precision_recall": str(create_precision_recall_plot(bundle, recommended)),
        "recommended_feature_importance": str(create_feature_importance_plot(bundle, recommended)),
        "tradeoff_table": str(create_tradeoff_table_visual(metrics)),
    }
    return outputs


if __name__ == "__main__":
    for key, value in generate_all_charts().items():
        print(f"{key}: {value}")
