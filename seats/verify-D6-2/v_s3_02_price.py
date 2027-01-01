#!/usr/bin/env python3
"""verify-D6-2, D6-s3-02 (own harness). Metric: of the ways a PUBLISHED raw_today can lose every row, how many make
prices_from_entity_attributes say "published no"; controls: attribute absent (must say it), one good row left (must return prices).
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/v_s3_02_price.py   Expected: see REPORT.md (count, exact).
"""
import sys; sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa
from custom_components.heatpump_optimizer import price_model as p
T = "2026-01-01T%02d:00:00+01:00"
row = lambda v, h=0, k="value": {"start": T % h, "end": T % (h + 1), k: v}
CASES = {"all implausible (5000/kWh)": [row(5000.0, h) for h in range(24)], "all null": [row(None, h) for h in range(24)],
         "all nan": [row(float("nan"), h) for h in range(24)], "unparseable starts": [{"start": "x", "value": 1.0}] * 24,
         "unknown value key": [row(1.0, h, "cost") for h in range(24)], "published but empty list": []}
n = 0
for name, rows in CASES.items():
    r = p.prices_from_entity_attributes({"raw_today": rows, "unit_of_measurement": "SEK/kWh"})
    hit = isinstance(r, p.PriceFailure) and "published no" in str(r); n += hit and bool(rows)
    print(name, "->", type(r).__name__, str(r)[:160], "| misattributed:", hit)
absent = p.prices_from_entity_attributes({"unit_of_measurement": "SEK/kWh"})
part = p.prices_from_entity_attributes({"raw_today": [row(1.0, 0)] + [row(5000.0, h) for h in range(1, 24)], "unit_of_measurement": "SEK/kWh"})
print("control absent ->", absent); print("control one good row ->", type(part).__name__, len(part) if isinstance(part, list) else part)
print(f"RESULT misattributed_all_dropped={n} of 5 cases")
