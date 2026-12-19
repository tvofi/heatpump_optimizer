"""D6 harness: docs/how-it-works.md claims vs the production code that decides them.

Run from the worktree root:
    PYTHONPATH=tests/hastub python3 -I <this file>
(-I is fine: the script puts the cwd on sys.path itself.)

Count key: one per doc unit whose stated fact the executed production symbol contradicts.
Instrumented symbols: optimizer:_space_only_starts, optimizer:_dhw_space_starts (multi-start sets),
sysid:SWEEP_FRACTIONS (sweep run order), strings.json entity names (button names),
strings.json options entities_pump step (pump signal slots).
"""
from __future__ import annotations

import json
import os
import re
import sys
from types import SimpleNamespace

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tests", "hastub"))

import numpy as np  # noqa: E402

from custom_components.heatpump_optimizer import optimizer as opt  # noqa: E402
from custom_components.heatpump_optimizer import sysid  # noqa: E402

DOC = open("docs/how-it-works.md", encoding="utf-8").read()
FLAT = re.sub(r"\s+", " ", DOC)
STRINGS = json.load(open("custom_components/heatpump_optimizer/strings.json", encoding="utf-8"))
rows: list[tuple[str, bool, str]] = []

# 1. "each space solve scores five candidate profiles cheaply (... two price-ranked profiles ...,
#     a flat half-headroom guess, and the all-off plan ...), refines each with L-BFGS-B"
m = re.search(r"each space solve scores (\w+) candidate\s+profiles", DOC)
words = {"three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
claimed = words.get(m.group(1)) if m else None
n = 96
dt = 0.25
p_max = 5.0
rng = np.random.default_rng(0)
prices = 1.0 + rng.random(n)
bounds = [(0.0, p_max)] * n
headroom = np.full(n, p_max)
base = np.full(n, 1.2)
ref = np.full(n, 1.5)
counts = {}
for zones, two in (("one-zone", False), ("two-zone", True)):
    model = SimpleNamespace(params=SimpleNamespace(two_zone_enabled=two, two_tank_modelled=False))
    so = opt._space_only_starts(model, SimpleNamespace(wood_tank_temperature=None), 21.0, base, ref, prices, bounds, p_max, dt)
    # two-zone space-only solves add one half-price continuation start (move_starts)
    counts[f"space-only {zones}"] = len(so) + (1 if two else 0)
    counts[f"beside-DHW {zones}"] = len(opt._dhw_space_starts(base, base, ref, headroom, prices, p_max, dt, two))
for k, v in counts.items():
    rows.append((f"candidates[{k}]", claimed is None or v == claimed, f"doc {claimed}, solve refines {v}"))

# 2. "trigger it with the **Run System Identification** button"
names = {v.get("name", "").lower() for d in STRINGS["entity"].values() for v in d.values()}
for btn in ("Run System Identification",):
    if f"**{btn}** button" in FLAT:
        rows.append((f"button[{btn}]", btn.lower() in names, "entity name exists" if btn.lower() in names else
                     "no entity carries this name; " + ", ".join(sorted(x for x in names if btn.lower() in x))))

# 3. "Four optional slots read the pump itself: operating mode, defrosting, online status and fault alarm."
m = re.search(r"(\w+) optional slots read the pump\s+itself", DOC)
claimed = words.get(m.group(1).lower()) if m else None
pump = [k for k in STRINGS["options"]["step"]["entities_pump"]["data"] if re.fullmatch(r"heat_pump_\w+_entity", k)]
rows.append(("pump_slots", claimed is None or len(pump) == claimed, f"doc {claimed}, Heat pump telemetry page has {len(pump)}: {', '.join(pump)}"))

# 4. power-response sweep: "commands up to five levels across the configured power range, half an hour each, lowest first"
if re.search(r"half an hour each,\s+lowest first", DOC):
    order = list(sysid.SWEEP_FRACTIONS)
    rows.append(("sweep_order", order == sorted(order), f"run order (fractions of the band) {order}"))

# Null controls: true claims of the same kinds through the same machinery.
nulls = []
nulls.append(("null_button[Learning Reset Heat Loss]", "learning reset heat loss" in names and "**Learning Reset Heat Loss** button" in FLAT))
nulls.append(("null_button[Learning Measure Power Response]", "learning measure power response" in names))
m = re.search(r"commands up to (\w+) levels", DOC)
nulls.append(("null_sweep_levels", bool(m) and words.get(m.group(1)) == len(sysid.SWEEP_FRACTIONS)))

for name, ok, detail in rows:
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {detail}")
for name, ok in nulls:
    print(f"{'ok  ' if ok else 'FAIL'} {name}")
print(f"NULL checked={len(nulls)} mismatches={sum(not ok for _, ok in nulls)}")
print(f"RESULT checked={len(rows)} mismatches={sum(not ok for _, ok, _ in rows)}")
