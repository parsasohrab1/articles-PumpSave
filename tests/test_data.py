from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_no_forbidden_trl_label():
    r = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
    blob = json.dumps(r)
    assert "TRL4" not in blob
    assert r.get("maturity_level") == 5


def test_hydraulic_data_present():
    assert (ROOT / "data" / "hydraulic" / "SE.txt").exists()


def test_run_py_exits_zero():
    proc = subprocess.run([sys.executable, str(ROOT / "run.py")], cwd=ROOT, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr