from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def test_trl5():
  r=json.load(open(ROOT/'results'/'results.json'))
  assert r['trl_claim'].startswith('TRL5')
  assert 'TRL4' not in json.dumps(r)
def test_data():
  assert (ROOT/'data'/'hydraulic'/'SE.txt').exists()
