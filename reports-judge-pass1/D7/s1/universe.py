#!/usr/bin/env python3
"""D7.M1 enumerator: one line per ratchet metric (the keys of tests/structure_budgets.json less recorded_at).

Run from the repository root:  python3 dev/audit/rounds/round13/D7/s1/universe.py
"""
import json
import pathlib

for key in sorted(json.loads(pathlib.Path("tests/structure_budgets.json").read_text())):
    if key != "recorded_at":
        print(key)
