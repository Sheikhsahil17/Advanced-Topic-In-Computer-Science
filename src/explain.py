"""Prediction explanation utilities."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import shap

from .config import FEATURE_COLUMNS

FEATURE_LABELS = {
    "amount_gbp": "high transaction amount",
    "account_age_days": "young account age",
    "transactions_last_24h": "unusual 24-hour transaction volume",
    "avg_amount_7d": "elevated recent average spend",
    "amount_deviation_ratio": "sharp deviation from normal spending",
    "device_trust_score": "low device trust score",
    "hours_since_last_tx": "rapid repeat activity",
    "failed_logins_24h": "recent failed login attempts",
    "merchant_risk_score": "risky merchant profile",
    "velocity_1h": "high one-hour transaction velocity",
    "is_foreign_transaction": "foreign transaction activity",
    "is_high_risk_country": "high-risk destination country",
    "is_digital_wallet": "digital wallet channel usage",
    "night_transaction": "out-of-hours transaction timing",
    "cross_border": "cross-border payment routing",
}


def _plain_english(feature: str, value: float, direction: float) -> str:
    label = FEATURE_LABELS.get(feature, feature.replace("_", " "))
    if feature in {"device_trust_score", "account_age_days", "hours_since_last_tx"} and direction > 0:
        return label
    if feature in {"device_trust_score", "account_age_days", "hours_since_last_tx"} and direction < 0:
        return f"stabilising effect from {label}"
    if value in {0, 1}:
        return label if value >= 1 else f"absence of {label}"
    return label


def explain_prediction(model: Any, X_background: pd.DataFrame, row: pd.DataFrame, top_n: int = 4) -> dict[str, Any]:
    estimator = model.named_steps["model"]
    scaler = model.named_steps["scaler"]

    background_scaled = scaler.transform(X_background)
    row_scaled = scaler.transform(row)

    explainer = shap.Explainer(estimator, background_scaled[:300])
    shap_values = explainer(row_scaled)
    values = shap_values.values[0]
    if np.ndim(values) == 2:
        values = values[:, -1]

    contributions = []
    for feature, value, contribution in zip(FEATURE_COLUMNS, row.iloc[0].tolist(), values):
        contributions.append(
            {
                "feature": feature,
                "value": float(value),
                "shap_value": float(contribution),
                "direction": "raises risk" if contribution >= 0 else "lowers risk",
                "narrative": _plain_english(feature, float(value), float(contribution)),
            }
        )

    ranked = sorted(contributions, key=lambda item: abs(item["shap_value"]), reverse=True)[:top_n]
    positive = [item["narrative"] for item in ranked if item["shap_value"] > 0]
    negative = [item["narrative"] for item in ranked if item["shap_value"] < 0]

    if positive:
        summary = "Flagged mainly because of " + ", ".join(positive[:3]) + "."
    else:
        summary = "Prediction was driven mostly by stabilising signals rather than fraud indicators."

    if negative:
        summary += " Lower-risk signals included " + ", ".join(negative[:2]) + "."

    return {
        "summary": summary,
        "top_features": ranked,
    }
