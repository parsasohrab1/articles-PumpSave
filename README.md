# PumpSave — pump efficiency decision support

**Host note:** Product repository for the accompanying manuscript; TRL5 evidence below.

**Author:** Mohammad Parsa Sohrabi <oil.ms.sohrabi@gmail.com>
**Affiliation:** Petro Pala Toos, Tehran, Iran; Parsa International Group, Istanbul, Turkey
**Slug:** `pumpsave`

## TRL claim (honest)

TRL5 — integrated prototype validated on real UCI hydraulic-systems efficiency signals (SE/CE/CP) in a relevant operational-replay environment (cycle-stream efficiency lower-bound alerts with latency/drift/failure-case reporting), with external validation on OPSD household heat-pump load and CIRA centrifugal-pump operating days (Zenodo 10.5281/zenodo.15301820). Not plant energy-management deployment.

## Evidence table

| Evidence | Present | Location |
|---|---|---|
| Download script | yes | scripts/download_data.py |
| Integrated prototype + results | yes | run.py, results/, figures/ |
| Unit tests | yes | tests/ |
| Held-out / temporal / LOO splits | yes | results.json |
| External independent dataset/unit | yes | results.json external_validation |
| Operational replay (latency/drift/failures) | yes | results.json operational_replay |
| environment.lock | yes | environment.lock |

## One-command run

```bash
python scripts/download_data.py && python run.py && python -m pytest -q
```
