#!/usr/bin/env python3
"""Download UCI hydraulic (primary efficiency) + OPSD household + centrifugal pump CSVs."""
from pathlib import Path
import io, shutil, urllib.request, zipfile
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"; DATA.mkdir(parents=True, exist_ok=True)
hyd = DATA / "hydraulic"; hyd.mkdir(exist_ok=True)
if not (hyd/"SE.txt").exists():
    url = "https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip"
    print("fetch", url)
    req = urllib.request.Request(url, headers={"User-Agent":"pumpsave/1.0"})
    blob = urllib.request.urlopen(req, timeout=300).read()
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        for name in ["profile.txt","FS1.txt","FS2.txt","SE.txt","CE.txt","CP.txt","VS1.txt","TS1.txt"]:
            with zf.open(name) as src, open(hyd/name,"wb") as dst: shutil.copyfileobj(src, dst)
hh = DATA/"household_60min.csv"
if not hh.exists():
    url = "https://data.open-power-system-data.org/household_data/2020-04-15/household_data_60min_singleindex.csv"
    print("fetch", url)
    req = urllib.request.Request(url, headers={"User-Agent":"pumpsave/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(hh,"wb") as w: w.write(r.read())
print("centrifugal CSVs: place Zenodo 10.5281/zenodo.15301820 files under data/centrifugal/ if missing")
print("done")
