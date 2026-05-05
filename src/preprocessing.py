"""Dataset loading and train/test preparation."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.model_selection import train_test_split

from .config import DATASET_PATH, FEATURE_COLUMNS, RANDOM_STATE, TARGET_COLUMN
from .data_simulation import create_dataset_file


@dataclass(frozen=True)
class DataSplit:
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    dataset: pd.DataFrame


def load_dataset() -> pd.DataFrame:
    if not DATASET_PATH.exists():
        return create_dataset_file()
    return pd.read_csv(DATASET_PATH)


def prepare_data() -> DataSplit:
    dataset = load_dataset()
    X = dataset[FEATURE_COLUMNS]
    y = dataset[TARGET_COLUMN]
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    return DataSplit(X_train=X_train, X_test=X_test, y_train=y_train, y_test=y_test, dataset=dataset)
