from __future__ import annotations

import numpy as np
import pandas as pd

from pumpsave.config import HYDRAULIC


def _cycle_mean(row: np.ndarray) -> float:
    vals = row[row > 0]
    return float(vals.mean()) if len(vals) else float(row[0])


def load_hydraulic_cycles() -> pd.DataFrame:
    """One row per UCI hydraulic test-rig cycle with efficiency means and condition profile."""
    profile = pd.read_csv(HYDRAULIC / "profile.txt", sep="\t", header=None)
    profile.columns = ["cooler", "valve", "pump_leak", "accumulator", "stable"]
    rows = []
    for name, col in [("se", "SE.txt"), ("ce", "CE.txt"), ("cp", "CP.txt")]:
        mat = pd.read_csv(HYDRAULIC / col, sep="\t", header=None).to_numpy()
        rows.append(np.array([_cycle_mean(r) for r in mat]))
    eff = pd.DataFrame({"se": rows[0], "ce": rows[1], "cp": rows[2]})
    df = pd.concat([profile.reset_index(drop=True), eff], axis=1)
    df.insert(0, "cycle", np.arange(len(df), dtype=int))
    return df


def add_lag_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for c in ("se", "ce", "cp"):
        out[f"{c}_lag1"] = out[c].shift(1)
    return out.dropna().reset_index(drop=True)