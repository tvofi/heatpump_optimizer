"""Prints results/loop_dhw.jsonl: realised hot-water arm `moved` against production (no measurement of its own).
Command: python3 dev/audit/rounds/round13/D0/s3/dhwsum.py"""
import json, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "loop_dhw.jsonl")
T = {}
for r in sorted(map(json.loads, open(H)), key=lambda r: (r["replan"], r["cell"])):
    if "error" in r: print(r["cell"], r["replan"], r["error"]); continue
    p, m = r["arms"]["prod"], r["arms"]["moved"]; g = p["realised"] - m["realised"]
    print(f"{r['cell']:52s} r{r['replan']:<4d} bill={p['cost']:.3f} dhw={p['dhw_sek']:.3f} saved={g:+.4f} dhw_saved={p['dhw_sek']-m['dhw_sek']:+.4f} plan_gain={m['plan_gain']:.2f} tank_short={p['tank_short'][1]:.3f}/{m['tank_short'][1]:.3f} tank_end={p['end']['dhw_temperature']:.2f}/{m['end']['dhw_temperature']:.2f} dhw_starts={p['dhw_starts']}/{m['dhw_starts']}")
    T.setdefault((r["replan"], r["cell"].startswith("flat")), []).append((g, p["dhw_sek"], p["cost"]))
for (q, f), v in sorted(T.items()):
    g = sorted(x[0] for x in v)
    print(f"RESULT realised_{'flat' if f else 'priced'}_r{q}={sum(g):.4f} SEK over {len(v)} days (min {g[0]:.4f}, max {g[-1]:.4f}, drop best {sum(g[:-1]):.4f}), hot water {sum(x[1] for x in v):.2f} SEK, bill {sum(x[2] for x in v):.2f} SEK")
