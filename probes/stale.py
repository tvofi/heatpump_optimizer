"""Ledger rows whose mutated line is no longer in the file, on a tree (nzone-publish)."""
import json, os, sys
root = sys.argv[1]
files = ("sensor.py", "inputs.py", "thermal_learning.py", "services.py", "rooms.py", "published_plan.py", "topology.py", "coordinator.py", "payload.py")
for f in files:
    src = open(os.path.join(root, "custom_components/heatpump_optimizer", f)).read()
    lines = set(src.splitlines())
    for d in ("killed_by", "survivor_triage"):
        p = os.path.join(root, "tests/mutation_ledger", d, f)
        for n in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            row = json.load(open(os.path.join(p, n)))
            old = row.get("old", "")
            first = old.splitlines()[0] if old else ""
            if old and old not in src and first not in lines:
                print(f"{d}/{f}/{n}: {old.strip()[:150]}")
