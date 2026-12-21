#!/usr/bin/env python3
"""Download UCI hydraulic, OPSD household, and Zenodo centrifugal pump CSVs."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pumpsave.download import download_all  # noqa: E402

if __name__ == "__main__":
    download_all()
    print("done")