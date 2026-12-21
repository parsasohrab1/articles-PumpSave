from __future__ import annotations

import time

import numpy as np

from pumpsave.config import CAL_FRAC_OF_TRAIN, CONFORMAL_ALPHA, LOW_EFF_PERCENTILE, TEMPORAL_TEST_FRAC
from pumpsave.ingest import add_lag_features, load_hydraulic_cycles
from pumpsave.model import fit_conformal_persistence


def run_operational_replay() -> dict:
    full = add_lag_features(load_hydraulic_cycles())
    n_test = max(1, int(len(full) * TEMPORAL_TEST_FRAC))
    train_full = full.iloc[:-n_test].copy()
    stream = full.iloc[-n_test:].copy()
    n_cal = max(10, int(len(train_full) * CAL_FRAC_OF_TRAIN))
    cal = train_full.iloc[-n_cal:].copy()
    bundle = fit_conformal_persistence(cal["se"].to_numpy(), cal["se_lag1"].to_numpy(), alpha=CONFORMAL_ALPHA)
    threshold = float(np.percentile(train_full["se"], LOW_EFF_PERCENTILE))

    latencies = []
    alerts = []
    true_low = []
    for _, row in stream.iterrows():
        lag = np.array([row["se_lag1"]], dtype=float)
        t0 = time.perf_counter()
        lower = float(bundle.predict_lower(lag)[0])
        latencies.append((time.perf_counter() - t0) * 1000.0)
        is_low = bool(row["se"] < threshold)
        true_low.append(is_low)
        alerts.append(lower < threshold)

    alerts_arr = np.array(alerts, dtype=bool)
    true_arr = np.array(true_low, dtype=bool)
    tp = int((alerts_arr & true_arr).sum())
    fp = int((alerts_arr & ~true_arr).sum())
    fn = int((~alerts_arr & true_arr).sum())
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    false_alert_rate = fp / len(stream) if len(stream) else 0.0

    first_half = stream.iloc[: len(stream) // 2]
    second_half = stream.iloc[len(stream) // 2 :]
    mae_first = float(np.mean(np.abs(first_half["se"] - first_half["se_lag1"])))
    mae_second = float(np.mean(np.abs(second_half["se"] - second_half["se_lag1"])))
    drift_ratio = mae_second / mae_first if mae_first else 0.0

    return {
        "mean_infer_latency_ms": float(np.mean(latencies)),
        "p95_infer_latency_ms": float(np.percentile(latencies, 95)),
        "efficiency_low_alerts": int(alerts_arr.sum()),
        "true_low_efficiency_steps": int(true_arr.sum()),
        "recall_low_efficiency": float(recall),
        "false_alert_rate": float(false_alert_rate),
        "low_efficiency_threshold_se": threshold,
        "drift_mae_ratio": drift_ratio,
        "n_stream_cycles": int(len(stream)),
    }