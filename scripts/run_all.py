#!/usr/bin/env python3
"""One-command maturity level 5 validation pipeline for PumpSave."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pumpsave.config import FIGURES, RESULTS, ROOT as PKG_ROOT  # noqa: E402
from pumpsave.download import download_all  # noqa: E402
from pumpsave.evaluate import run_all_evaluations, write_results  # noqa: E402
from pumpsave.figures import plot_efficiency_replay  # noqa: E402
from pumpsave.operational import run_operational_replay  # noqa: E402


def main() -> int:
    RESULTS.mkdir(parents=True, exist_ok=True)
    download_all()
    metrics = run_all_evaluations(PKG_ROOT / "data")
    metrics["operational_replay"] = run_operational_replay()
    write_results(metrics, RESULTS / "results.json")
    plot_efficiency_replay(FIGURES / "fig_efficiency_replay.png")
    print(json.dumps({"status": "ok", "results": str(RESULTS / "results.json")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())