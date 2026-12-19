#!/usr/bin/env python3
"""A05 D5 harness: narrative.build's comment says "These two carry no energy by definition"
(naming idle and pump_mode); count the reasons build() actually keeps at zero kWh.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
Key: for each code in payload's reason vocabulary (REASON_* constants), one all-zero-power
24-step schedule tagged with it is passed through narrative.build; a code whose item survives
at 0 kWh is "kept". stated = the number word in the comment above the filter.
Null control: a non-idle code (cheap_price) at zero kWh is dropped, as the comment says of
"every other zero-energy group".
"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root); sys.path.insert(0, root); sys.path.insert(0, os.path.join(root, "tests/hastub"))
from custom_components.heatpump_optimizer import narrative, payload
codes = sorted({v for k, v in vars(payload).items() if k.startswith("REASON_") and isinstance(v, str)})
kept = [c for c in codes if narrative.build({"powers": [0.0] * 24, "prices": [1.0] * 24, "reasons": [c] * 24},
                                            {}, 0.25)]
src = open(os.path.join(root, "custom_components/heatpump_optimizer/narrative.py"), encoding="utf-8").read()
m = re.search(r"# These (\w+) carry no energy by definition", src)
words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
stated = words.get(m.group(1), -1) if m else -1
print(f"RESULT kept_at_zero_kwh={len(kept)}")
print(f"RESULT stated={stated}")
print(f"RESULT mismatch={int(stated != len(kept))}")
print(f"RESULT null_cheap_price_dropped={int('cheap_price' not in kept)}")
print("kept:", ",".join(kept))
