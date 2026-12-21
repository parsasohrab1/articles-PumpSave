from __future__ import annotations

import io
import json
import shutil
import urllib.request
import zipfile
from pathlib import Path

from pumpsave.config import CENTRIFUGAL, DATA, HOUSEHOLD_CSV, HYDRAULIC, ZENODO_RECORD


def _fetch(url: str, dest: Path, timeout: int = 300) -> None:
    if dest.exists():
        return
    print("fetch", url)
    req = urllib.request.Request(url, headers={"User-Agent": "pumpsave/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp, open(dest, "wb") as out:
        shutil.copyfileobj(resp, out)


def download_hydraulic() -> None:
    HYDRAULIC.mkdir(parents=True, exist_ok=True)
    if (HYDRAULIC / "SE.txt").exists():
        return
    url = "https://archive.ics.uci.edu/static/public/447/condition+monitoring+of+hydraulic+systems.zip"
    req = urllib.request.Request(url, headers={"User-Agent": "pumpsave/1.0"})
    blob = urllib.request.urlopen(req, timeout=300).read()
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        for name in ["profile.txt", "SE.txt", "CE.txt", "CP.txt", "VS1.txt", "TS1.txt"]:
            if name in zf.namelist():
                with zf.open(name) as src, open(HYDRAULIC / name, "wb") as dst:
                    shutil.copyfileobj(src, dst)


def download_household() -> None:
    url = (
        "https://data.open-power-system-data.org/household_data/"
        "2020-04-15/household_data_60min_singleindex.csv"
    )
    _fetch(url, HOUSEHOLD_CSV)


def download_centrifugal(max_files: int = 3) -> None:
    CENTRIFUGAL.mkdir(parents=True, exist_ok=True)
    existing = list(CENTRIFUGAL.glob("*.csv"))
    if len(existing) >= max_files:
        return
    api = f"https://zenodo.org/api/records/{ZENODO_RECORD}/files"
    req = urllib.request.Request(api, headers={"User-Agent": "pumpsave/1.0"})
    meta = json.loads(urllib.request.urlopen(req, timeout=60).read())
    for entry in meta.get("entries", [])[:max_files]:
        key = entry["key"]
        dest = CENTRIFUGAL / key
        if dest.exists():
            continue
        content_url = entry["links"]["content"]
        _fetch(content_url, dest, timeout=600)


def download_all() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    download_hydraulic()
    download_household()
    download_centrifugal()