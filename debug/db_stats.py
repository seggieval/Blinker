# debug/db_stats.py

import sys
from pathlib import Path

# ---- ADD PROJECT ROOT TO PYTHON PATH ----
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import json
from core.scoring.stats_builder import build_stats
from core.database.db import DB_PATH

OUT_PATH = Path("debug/db_stats_snapshot.json")

stats = build_stats(DB_PATH)

print(f"\nMODELS ANALYZED: {len(stats)}\n")

for k, s in sorted(stats.items(), key=lambda x: -x[1]["n"]):
    print(k)
    print(f"  samples: {s['n']}")
    print(f"  median price: ${int(s['median_price'])}")
    print(f"  p25 price:    ${int(s['p25_price'])}")
    print(f"  p10 price:    ${int(s['p10_price'])}")
    print(f"  median miles: {int(s['median_mileage'])}")
    print("")

# ---- SAVE JSON SNAPSHOT ----
OUT_PATH.parent.mkdir(exist_ok=True)

with open(OUT_PATH, "w") as f:
    json.dump(stats, f, indent=2)

print(f"Stats snapshot saved → {OUT_PATH.resolve()}")
