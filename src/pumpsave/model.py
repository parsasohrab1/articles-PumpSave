from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.linear_model import Ridge

FEATURE_COLS = [
    "se_lag1",
    "ce_lag1",
    "cp_lag1",
    "cooler",
    "valve",
    "pump_leak",
    "accumulator",
    "stable",
]


@dataclass
class ConformalBundle:
    """Split-conformal lower bounds on persistence forecasts (production decision-support path)."""

    conformal_q: float
    name: str = "persistence_plus_conformal"

    def predict_point(self, se_lag1: np.ndarray) -> np.ndarray:
        return se_lag1.astype(float)

    def predict_lower(self, se_lag1: np.ndarray) -> np.ndarray:
        return self.predict_point(se_lag1) - self.conformal_q


def fit_conformal_persistence(cal_y: np.ndarray, cal_lag: np.ndarray, alpha: float = 0.05) -> ConformalBundle:
    residuals = np.abs(cal_y - cal_lag)
    q = float(np.quantile(residuals, 1.0 - alpha, method="higher"))
    return ConformalBundle(conformal_q=q)


@dataclass
class RidgeBundle:
    model: Ridge

    def predict_point(self, x: np.ndarray) -> np.ndarray:
        return self.model.predict(x)


def fit_ridge(train_x: np.ndarray, train_y: np.ndarray) -> RidgeBundle:
    model = Ridge(alpha=1.0)
    model.fit(train_x, train_y)
    return RidgeBundle(model=model)


def matrix_from_frame(frame, cols: list[str]) -> np.ndarray:
    return frame[cols].to_numpy(dtype=float)