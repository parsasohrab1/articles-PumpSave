from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from pumpsave.baselines import mae_rmse, predict_persistence, predict_rolling_mean
from pumpsave.config import (
    CAL_FRAC_OF_TRAIN,
    CONFORMAL_ALPHA,
    LOW_EFF_PERCENTILE,
    MATURITY_STATEMENT,
    OPSD_HEAT_PUMP_COL,
    TEMPORAL_TEST_FRAC,
    ZENODO_RECORD,
)
from pumpsave.ingest import add_lag_features, load_hydraulic_cycles
from pumpsave.model import FEATURE_COLS, fit_conformal_persistence, fit_ridge, matrix_from_frame


def _temporal_split(df: pd.DataFrame, test_frac: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    n_test = max(1, int(len(df) * test_frac))
    split = len(df) - n_test
    return df.iloc[:split].copy(), df.iloc[split:].copy()


def _train_cal_split(train: pd.DataFrame, cal_frac: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    n_cal = max(10, int(len(train) * cal_frac))
    split = len(train) - n_cal
    return train.iloc[:split].copy(), train.iloc[split:].copy()


def evaluate_temporal_holdout(df: pd.DataFrame) -> dict:
    train_full, test = _temporal_split(df, TEMPORAL_TEST_FRAC)
    train, cal = _train_cal_split(train_full, CAL_FRAC_OF_TRAIN)
    y_train = train["se"].to_numpy()
    y_cal = cal["se"].to_numpy()
    y_test = test["se"].to_numpy()

    bundle = fit_conformal_persistence(cal["se"].to_numpy(), cal["se_lag1"].to_numpy(), alpha=CONFORMAL_ALPHA)
    pred = bundle.predict_point(test["se_lag1"].to_numpy())
    lower = bundle.predict_lower(test["se_lag1"].to_numpy())
    mae, rmse = mae_rmse(y_test, pred)
    coverage = float(np.mean(y_test >= lower))

    base_persist = predict_persistence(test)
    base_roll = predict_rolling_mean(train_full, test)
    mae_p, _ = mae_rmse(y_test, base_persist)
    mae_r, _ = mae_rmse(y_test, base_roll)

    ridge = fit_ridge(matrix_from_frame(train_full, FEATURE_COLS), train_full["se"].to_numpy())
    x_test = matrix_from_frame(test, FEATURE_COLS)
    mae_ridge, _ = mae_rmse(y_test, ridge.predict_point(x_test))

    return {
        "split": "temporal_holdout_last_fraction",
        "n_train": int(len(train_full)),
        "n_test": int(len(test)),
        "production_persistence_conformal": {
            "mae": mae,
            "rmse": rmse,
            "lower_interval_coverage": coverage,
            "conformal_q": bundle.conformal_q,
        },
        "baselines": {
            "persistence_mae": mae_p,
            "rolling_mean_mae": mae_r,
            "plain_ridge_mae": float(mae_ridge),
        },
    }


def evaluate_leave_one_cooler_out(df: pd.DataFrame) -> dict:
    per_cooler = {}
    for cooler in sorted(df["cooler"].unique()):
        train = df[df["cooler"] != cooler]
        test = df[df["cooler"] == cooler]
        if len(test) < 30:
            continue
        train, cal = _train_cal_split(train, CAL_FRAC_OF_TRAIN)
        bundle = fit_conformal_persistence(cal["se"].to_numpy(), cal["se_lag1"].to_numpy(), alpha=CONFORMAL_ALPHA)
        mae, _ = mae_rmse(test["se"].to_numpy(), bundle.predict_point(test["se_lag1"].to_numpy()))
        per_cooler[str(int(cooler))] = {"n": int(len(test)), "mae": mae}
    return per_cooler


def evaluate_opsd_heat_pump(path: Path) -> dict | None:
    if not path.exists():
        return None
    series = pd.read_csv(path, usecols=[OPSD_HEAT_PUMP_COL])[OPSD_HEAT_PUMP_COL].astype(float)
    series = series.dropna()
    if len(series) < 100:
        return None
    y = series.to_numpy()
    pred = np.roll(y, 1)
    pred[0] = y[0]
    mae, rmse = mae_rmse(y[1:], pred[1:])
    return {
        "dataset": f"OPSD household_data heat_pump series {OPSD_HEAT_PUMP_COL}",
        "n": int(len(y)),
        "method_transfer": "persistence baseline on load (not hydraulic efficiency labels)",
        "mae": mae,
        "rmse": rmse,
    }


def evaluate_centrifugal_dir(cdir: Path) -> dict | None:
    if not cdir.exists():
        return None
    files = sorted(cdir.glob("*.csv"))
    if not files:
        return None
    out = {}
    for fp in files[:3]:
        df = pd.read_csv(fp)
        num = df.select_dtypes(include=[np.number])
        if num.shape[1] < 2:
            continue
        x = num.to_numpy()
        model = IsolationForest(random_state=42, contamination="auto")
        scores = model.fit_predict(x)
        anomaly_rate = float((scores == -1).mean())
        out[fp.name] = {
            "n": int(len(df)),
            "anomaly_rate": anomaly_rate,
            "mean_anomaly_score": float(-model.score_samples(x).mean()),
        }
    return out or None


def run_all_evaluations(data_root: Path) -> dict:
    raw = load_hydraulic_cycles()
    df = add_lag_features(raw)
    temporal = evaluate_temporal_holdout(df)
    loo = evaluate_leave_one_cooler_out(df)
    external: dict = {}
    opsd = evaluate_opsd_heat_pump(data_root / "household_60min.csv")
    if opsd:
        external["opsd_heat_pump"] = opsd
    cent = evaluate_centrifugal_dir(data_root / "centrifugal")
    if cent:
        external["centrifugal_pump_zenodo"] = cent
    return {
        "product": "pumpsave",
        "maturity_level": 5,
        "maturity_claim": MATURITY_STATEMENT,
        "primary_dataset": "UCI hydraulic systems efficiency factor SE (condition monitoring)",
        "temporal_heldout": {
            "n": temporal["n_test"],
            **temporal["production_persistence_conformal"],
            "baselines": temporal["baselines"],
        },
        "leave_one_cooler_out": loo,
        "external_validation": external,
        "zenodo_record": f"10.5281/zenodo.{ZENODO_RECORD}",
    }


def write_results(metrics: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")