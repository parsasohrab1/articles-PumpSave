from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pumpsave.config import CAL_FRAC_OF_TRAIN, CONFORMAL_ALPHA, FIGURES, TEMPORAL_TEST_FRAC
from pumpsave.ingest import add_lag_features, load_hydraulic_cycles
from pumpsave.model import fit_conformal_persistence


def plot_efficiency_replay(out_path) -> None:
    full = add_lag_features(load_hydraulic_cycles())
    n_test = max(1, int(len(full) * TEMPORAL_TEST_FRAC))
    train_full = full.iloc[:-n_test].copy()
    test = full.iloc[-n_test:].copy()
    n_cal = max(10, int(len(train_full) * CAL_FRAC_OF_TRAIN))
    cal = train_full.iloc[-n_cal:].copy()
    bundle = fit_conformal_persistence(cal["se"].to_numpy(), cal["se_lag1"].to_numpy(), alpha=CONFORMAL_ALPHA)
    lag = test["se_lag1"].to_numpy()
    pred = bundle.predict_point(lag)
    lower = bundle.predict_lower(lag)
    threshold = float(train_full["se"].quantile(0.25))

    fig, ax = plt.subplots(figsize=(10, 4))
    cycles = test["cycle"].to_numpy()
    ax.plot(cycles, test["se"], label="Observed SE (%)", color="#1f77b4", linewidth=1.2)
    ax.plot(cycles, pred, label="Persistence forecast", color="#ff7f0e", linewidth=1.0)
    ax.fill_between(cycles, lower, pred, alpha=0.25, color="#ff7f0e", label="Conformal lower band")
    ax.axhline(threshold, color="red", linestyle="--", linewidth=0.8, label="Low-efficiency threshold")
    alert_mask = lower < threshold
    if alert_mask.any():
        ax.scatter(cycles[alert_mask], test["se"].to_numpy()[alert_mask], s=12, c="red", label="Lower-bound alert")
    ax.set_xlabel("Cycle index")
    ax.set_ylabel("Pump efficiency SE (%)")
    ax.set_title("Operational replay — temporal hold-out stream")
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)