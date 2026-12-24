#!/usr/bin/env python3
"""table.py WEIGH.json PIN_VECTOR.json OUT.json: the proposed weights, by a fixed rule, from weigh.py's behaviour-only fit.
Scale: the arm worth most per halving gets today's largest weight (8.93), so the table keeps today's unit. Then per arm:
 no stock at the PIN -> gate-only (any rise is refused already; a weight pays nothing until the fault is planted first);
 interval clear of 0 and p < 0.05 -> the estimate;  today's weight above the interval -> 1.0 if the interval holds 1.0, else gate-only;
 otherwise today's weight stays, marked undecided.  An arm with no per-function reading keeps today's weight, marked untested."""
import json, math, sys
W, V, OUT = sys.argv[1:4]; w = json.load(open(W))["behaviour"]; both = json.load(open(W))["all"]; v = json.load(open(V))
l = lambda c: math.log2(1 + c)
today = {"hub_solve_writes": l(42.5), "shared_inplace_writes": l(42.5), "duplication_copies": l(486), "untyped_payload_keys": l(118.8), "family_splits": l(43.2)}
SCORE = ["coord_footprint", "coordinator_multiassigned_attrs", "coordinator_private_reach", "params_over_10", "duplication_copies", "literal_clone_copies", "private_cross_module",
         "layer_violations", "card_clone_copies", "card_dead_definitions", "dead_members", "public_unused", "import_cycle_modules", "hub_solve_writes", "shared_inplace_writes", "untyped_payload_keys", "family_splits"]
GATE = ["shape_copies", "card_rule_copies", "reflective_writes", "computed_attr_access", "family_orphan_overrides", "unread_private_globals", "unused_boundary_imports"]
scale = max(today.values()) / max(x["halving_pct"] for x in w.values()); out = {}
for a in SCORE + GATE:
    t = 0. if a in GATE else today.get(a, 1.0); r = {"pin": v[a], "today": round(t, 2)}
    if a in w and v[a]:
        e, (lo, hi) = w[a]["halving_pct"], w[a]["halving_ci"]; r |= {"estimate": round(e * scale, 2), "interval": [round(lo * scale, 2), round(hi * scale, 2)], "all_fixes_estimate": round(both[a]["halving_pct"] * scale, 2), "p_null": w[a]["p"]}
        if lo > 0 and w[a]["p"] < .05: p, why = round(e * scale, 2), "holds: estimate used"
        elif t > hi * scale: p, why = (1.0, "today's weight is above the interval: lowered to the floor") if hi * scale >= 1 else (0., "today's weight is above the interval: gate-only")
        else: p, why = t, "undecided: today's treatment stays"
    elif not v[a]: p, why = 0., "no stock at the PIN: gate-only"
    else: p, why = t, "untested: no per-function reading; today's treatment stays"
    out[a] = r | {"proposed": round(p, 2), "why": why}
json.dump({"scale_weight_per_pct": round(scale, 3), "arms": out}, open(OUT, "w"), indent=1)
print(f"scale {scale:.2f}")
for a, r in out.items(): print(f"{a:32s} {r['pin']:5d} {r['today']:5.2f} -> {r['proposed']:5.2f}  {str(r.get('estimate','-')):>6s} {str(r.get('interval','-')):16s} p {r.get('p_null','-')}  {r['why']}")
