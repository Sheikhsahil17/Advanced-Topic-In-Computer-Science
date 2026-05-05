"""Shared project configuration."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"
METRICS_DIR = RESULTS_DIR / "metrics"
GRAPHS_DIR = RESULTS_DIR / "graphs"
ASSETS_DIR = RESULTS_DIR / "assets"

RANDOM_STATE = 42
DATASET_PATH = DATA_DIR / "arcis_transactions.csv"
MODEL_BUNDLE_PATH = MODELS_DIR / "model_bundle.joblib"
METRICS_PATH = METRICS_DIR / "model_comparison.csv"
SUMMARY_PATH = METRICS_DIR / "summary.json"

FEATURE_COLUMNS = [
    "amount_gbp",
    "account_age_days",
    "transactions_last_24h",
    "avg_amount_7d",
    "amount_deviation_ratio",
    "device_trust_score",
    "hours_since_last_tx",
    "failed_logins_24h",
    "merchant_risk_score",
    "velocity_1h",
    "is_foreign_transaction",
    "is_high_risk_country",
    "is_digital_wallet",
    "night_transaction",
    "cross_border",
]

TARGET_COLUMN = "is_fraud"

MODEL_ORDER = [
    "Logistic Regression",
    "Random Forest",
    "Gradient Boosting",
]
