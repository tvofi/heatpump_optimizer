#!/usr/bin/env python3
"""Metric: fields of the live rulesets that differ from tools/policy/fixtures/required-contexts.json (volatile ones aside).

Command (export root, a token that reads rulesets): python3 dev/audit/rounds/round13/D11/s1/rulesets.py
Hooks tools/policy/counts.mjs:RULESET_VOLATILE's field list against `ruleset_objects`. Read only.
Perturbation: change one digit of the fixture's required_approving_review_count -> differences 0 -> 1 (up).
Expected: differences=0, exact; a live `bypass_actors` the fixture does not record is listed, not counted.
"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C
VOL = {"node_id", "created_at", "updated_at", "_links", "current_user_can_bypass", "source", "source_type", "name"}
norm = lambda o: sorted((norm(x) for x in o), key=str) if isinstance(o, list) else {k: norm(v) for k, v in o.items()} if isinstance(o, dict) else o
rec = json.loads((C.ROOT / "tools/policy/fixtures/required-contexts.json").read_text())["ruleset_objects"]; n = 0
get = lambda p: json.loads(subprocess.run(["gh", "api", f"repos/tvofi/heatpump_optimizer/rulesets{p}"], capture_output=True, text=True, check=True).stdout)
ids = {str(r["id"]) for r in get("")}
n += len(ids ^ set(rec))
for i in sorted(ids & set(rec)):
    live = {k: v for k, v in get("/" + i).items() if k not in VOL}
    for k in sorted(set(live) | set(rec[i])):
        if k not in rec[i]: print(i, k, "not recorded; live:", live[k]); continue
        if norm(live.get(k)) != norm(rec[i][k]): n += 1; print("DIFF", i, k)
print(f"RESULT rulesets={len(ids)} count\nRESULT differences={n} count"); C.footer()
