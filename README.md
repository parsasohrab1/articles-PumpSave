# PumpSave — pump efficiency decision support

**Author:** محمد پارسا سهرابی (Mohammad Parsa Sohrabi) <oil.ms.sohrabi@gmail.com>  
**Affiliation:** Petro Pala Toos, Tehran, Iran; Parsa International Group, Istanbul, Türkiye  
**Slug:** `pumpsave`

## Maturity claim (honest)

maturity level 5 — integrated prototype validated on real UCI hydraulic-systems efficiency signals (SE/CE/CP) in a cycle-stream operational-replay environment (conformal lower-bound efficiency alerts with latency, drift, and failure-case reporting), with external method-transfer checks on OPSD household heat-pump load and CIRA centrifugal-pump operating-day CSVs (Zenodo 10.5281/zenodo.15301820). Not plant energy-management deployment.

## Evidence table

| Evidence | Present | Location |
|---|---|---|
| Download script | yes | `scripts/download_data.py`, `src/pumpsave/download.py` |
| Integrated prototype + results | yes | `run.py`, `results/results.json`, `figures/` |
| Unit tests | yes | `tests/` |
| Held-out / temporal / LOO splits | yes | `results.json` |
| External independent datasets | yes | `results.json` → `external_validation` |
| Operational replay (latency/drift/alerts) | yes | `results.json` → `operational_replay` |
| Baselines | yes | `results.json` → `temporal_heldout.baselines` |
| environment.lock | yes | `environment.lock` |

## One-command run

```bash
python3 run.py && python3 -m pytest -q
```

Or:

```bash
python3 scripts/download_data.py && python3 scripts/run_all.py && python3 -m pytest -q
```