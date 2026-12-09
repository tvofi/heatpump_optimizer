# Reviewer's harness (not the finder's; built by the reviewer): group_costs.build on the
# self-test's own fixture plus one carries-open group of size L. The closed history holds
# only M groups, so neither dist["S"] nor dist["L"] exists.
import sys, argparse, json
sys.path.insert(0, "tools/plan"); sys.path.insert(0, "tools/audit/seat")
import group_costs as gc
src = open("tools/plan/group_costs.py").read()
now = gc.iso("2026-12-07T00:00:00Z")
for extra in (None, {"group": "G-CARRY", "size": "L", "model": {"fixer": "opus"}, "resume": {"stage": "carries-open"}}):
    roster = {"groups": [
        {"group": "G-ALPHA-WORK", "size": "M", "model": {"fixer": "opus"}, "resume": {"stage": "done"}},
        {"group": "G-BRAVO-WORK", "size": "M", "model": {"fixer": "opus"}, "resume": {"stage": "done"}},
        {"group": "G-NEW", "size": "S", "model": {"fixer": "opus"}, "resume": {"stage": "not-started"}},
    ] + ([extra] if extra else [])}
    L = []
    t = gc.iso("2026-12-04T18:00:00Z")
    from datetime import timedelta
    for i, g in enumerate(("g-alpha-work", "g-bravo-work", "g-alpha-work", "g-bravo-work")):
        a = t + timedelta(hours=i)
        L += [f"FIRED {gc.zstr(a)} fixer-{g} trig_F{i}", f"{gc.zstr(a + timedelta(hours=2))} RETURNED handoff/{g} abc",
              f"FIRED {gc.zstr(a + timedelta(hours=3))} reviewer-{g} trig_R{i}", f"{gc.zstr(a + timedelta(hours=4))} RETURNED verdict {g} ok"]
    cap = {"measured_at": "2026-12-06T23:46:00Z", "burn_pct_per_hour_A": 1.8,
           "accounts": [{"id": "A", "weekly_used_pct": 50, "week_started_at": "2026-12-04T00:00:00Z"},
                        {"id": "B", "usable_hours_after_reset": 10}],
           "windows": [{"kind": "run", "account": "A", "from": "2026-12-07T00:00:00Z", "to": "2026-12-07T05:00:00Z"}]}
    gc.KNOWN_WASTE = []
    try:
        r = gc.build(argparse.Namespace(sims=50, seed=1), L, roster, [("2026-12-06T12:00:00Z", "orchestrator", 77.0)], cap, None, now)
        print("carries-open group" if extra else "control (no carries-open group)", "-> OK,", len(r["groups"]), "groups")
    except Exception as e:
        print("carries-open group" if extra else "control", "-> RAISED", type(e).__name__ + ":", e)
print("ONE_SEAT_POOL in source:", "ONE_SEAT_POOL" in src, "| REFUSED in source:", "REFUSED" in src,
      "| hard-coded r11 state path:", "r11/capacity/capacity.json" in src)
