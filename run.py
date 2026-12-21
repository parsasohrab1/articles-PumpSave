#!/usr/bin/env python3
"""Entry point: download data, evaluate, write results.json and figures."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
script = ROOT / "scripts" / "run_all.py"
raise SystemExit(subprocess.call([sys.executable, str(script)]))