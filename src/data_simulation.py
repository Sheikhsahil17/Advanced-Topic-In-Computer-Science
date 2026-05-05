"""Synthetic Arcis-style transaction generator."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import DATASET_PATH, FEATURE_COLUMNS, RANDOM_STATE, TARGET_COLUMN


@dataclass(frozen=True)
class SimulationConfig:
    n_samples: int = 12000
    fraud_rate_floor: float = 0.002


def _sigmoid(values: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-values))


def generate_dataset(config: SimulationConfig = SimulationConfig()) -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_STATE)
    n = config.n_samples

    amount_gbp = np.clip(rng.lognormal(mean=3.7, sigma=1.0, size=n), 3, 4500)
    account_age_days = np.clip(rng.gamma(shape=4.0, scale=180.0, size=n), 1, 3650)
    transactions_last_24h = np.clip(rng.poisson(lam=4.2, size=n), 0, 40)
    avg_amount_7d = np.clip(amount_gbp * rng.normal(loc=0.72, scale=0.35, size=n), 5, 3200)
    amount_deviation_ratio = np.clip(amount_gbp / np.maximum(avg_amount_7d, 1.0), 0.05, 12.0)
    device_trust_score = np.clip(rng.beta(a=4.5, b=2.2, size=n), 0.02, 0.99)
    hours_since_last_tx = np.clip(rng.exponential(scale=14.0, size=n), 0.02, 96.0)
    failed_logins_24h = np.clip(rng.poisson(lam=0.35, size=n), 0, 8)
    merchant_risk_score = np.clip(rng.beta(a=2.0, b=5.0, size=n), 0.01, 0.99)
    velocity_1h = np.clip(rng.poisson(lam=1.4, size=n), 0, 15)
    is_foreign_transaction = rng.binomial(1, 0.16, size=n)
    is_high_risk_country = rng.binomial(1, 0.08, size=n)
    is_digital_wallet = rng.binomial(1, 0.42, size=n)
    night_transaction = rng.binomial(1, 0.24, size=n)
    cross_border = rng.binomial(1, 0.11, size=n)

    risk_logit = (
        -10.5
        + 0.9 * np.log1p(amount_gbp)
        + 1.35 * np.maximum(amount_deviation_ratio - 1.8, 0)
        + 1.1 * (1 - device_trust_score)
        + 0.18 * transactions_last_24h
        + 0.24 * velocity_1h
        + 0.55 * failed_logins_24h
        + 1.7 * is_high_risk_country
        + 1.15 * is_foreign_transaction
        + 0.95 * cross_border
        + 0.7 * night_transaction
        + 1.0 * merchant_risk_score
        - 0.00038 * account_age_days
        - 0.035 * hours_since_last_tx
        + 0.18 * is_digital_wallet
    )

    fraud_probability = np.maximum(_sigmoid(risk_logit), config.fraud_rate_floor)
    is_fraud = rng.binomial(1, np.clip(fraud_probability, 0, 0.92))

    frame = pd.DataFrame(
        {
            "amount_gbp": amount_gbp.round(2),
            "account_age_days": account_age_days.round(0).astype(int),
            "transactions_last_24h": transactions_last_24h,
            "avg_amount_7d": avg_amount_7d.round(2),
            "amount_deviation_ratio": amount_deviation_ratio.round(3),
            "device_trust_score": device_trust_score.round(3),
            "hours_since_last_tx": hours_since_last_tx.round(2),
            "failed_logins_24h": failed_logins_24h,
            "merchant_risk_score": merchant_risk_score.round(3),
            "velocity_1h": velocity_1h,
            "is_foreign_transaction": is_foreign_transaction,
            "is_high_risk_country": is_high_risk_country,
            "is_digital_wallet": is_digital_wallet,
            "night_transaction": night_transaction,
            "cross_border": cross_border,
            "is_fraud": is_fraud,
        }
    )

    return frame


def create_dataset_file() -> pd.DataFrame:
    DATASET_PATH.parent.mkdir(parents=True, exist_ok=True)
    dataset = generate_dataset()
    dataset.to_csv(DATASET_PATH, index=False)
    return dataset


def sample_transaction() -> dict[str, float]:
    return {
        "amount_gbp": 380.0,
        "account_age_days": 145,
        "transactions_last_24h": 11,
        "avg_amount_7d": 62.0,
        "amount_deviation_ratio": 6.13,
        "device_trust_score": 0.19,
        "hours_since_last_tx": 0.45,
        "failed_logins_24h": 3,
        "merchant_risk_score": 0.82,
        "velocity_1h": 5,
        "is_foreign_transaction": 1,
        "is_high_risk_country": 1,
        "is_digital_wallet": 1,
        "night_transaction": 1,
        "cross_border": 1,
    }


def feature_frame(rows: list[dict[str, float]] | dict[str, float]) -> pd.DataFrame:
    if isinstance(rows, dict):
        rows = [rows]
    return pd.DataFrame(rows)[FEATURE_COLUMNS]
