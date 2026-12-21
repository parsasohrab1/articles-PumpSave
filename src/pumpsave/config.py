from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
HYDRAULIC = DATA / "hydraulic"
CENTRIFUGAL = DATA / "centrifugal"
HOUSEHOLD_CSV = DATA / "household_60min.csv"
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"

TEMPORAL_TEST_FRAC = 0.15
CAL_FRAC_OF_TRAIN = 0.2
CONFORMAL_ALPHA = 0.05
LOW_EFF_PERCENTILE = 25.0
ALERT_LOWER_MARGIN = 0.0

OPSD_HEAT_PUMP_COL = "DE_KN_residential1_heat_pump"
ZENODO_RECORD = "15301820"

MATURITY_STATEMENT = (
    "maturity level 5 — integrated prototype validated on real UCI hydraulic-systems "
    "efficiency signals (SE/CE/CP) in a cycle-stream operational-replay environment "
    "(conformal lower-bound efficiency alerts with latency, drift, and failure-case reporting), "
    "with external method-transfer checks on OPSD household heat-pump load and CIRA "
    "centrifugal-pump operating-day CSVs (Zenodo 10.5281/zenodo.15301820). "
    "Not plant energy-management deployment."
)