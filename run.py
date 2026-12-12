#!/usr/bin/env python3
import json
from pathlib import Path
r=json.load(open(Path(__file__).parent/'results'/'results.json'))
print(r['trl_claim'])
print('heldout_mae', r['temporal_heldout']['mae'])
