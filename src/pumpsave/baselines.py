from __future__ import annotations

import numpy as np
import pandas as pd


def predict_persistence(test: pd.DataFrame) -> np.ndarray:
    return test["se_lag1"].to_numpy()


def predict_rolling_mean(train: pd.DataFrame, test: pd.DataFrame, window: int = 5) -> np.ndarray:
    mean_train = float(train["se"].tail(window).mean())
    return np.full(len(test), mean_train)


def mae_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> tuple[float, float]:
    err = y_true - y_pred
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err**2)))
    return mae, rmse