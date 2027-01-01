#!/usr/bin/env python3
"""Variants of the closing date, and the day one group is ready. Run from a checkout of the plan.

    closing_variants_r2.py <plan folder> <variant> [<group to time> ...] [-- <closing_mc.py options>]

Variants: asis, bare_after_form, bare_form_split, steppass_after_ledger, objective_before_quick, page_after_honest.
Uses the plan's own closing_mc.py unchanged, seed 13; the day of a group is counted without the time main stands still.
"""
import copy, json, pathlib, sys, tempfile
args, extra = (sys.argv[1:sys.argv.index("--")], sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else (sys.argv[1:], [])
folder, variant, names = pathlib.Path(args[0]), args[1], args[2:]
P = json.loads((folder / "PLAN.json").read_text())
G = {g["group"]: g for g in P["groups"]}
EDGE = {"bare_after_form": ("R13-NZONE-BARE-VALVES", "R13-NZONE-FORM"), "steppass_after_ledger": ("R13-SEAM-STEP-PASS", "R13-SEAM-HOLD-LEDGER"),
        "objective_before_quick": ("R13-QUICK-SOLVE", "R13-SEAM-OBJECTIVE"), "page_after_honest": ("R13-WHAT-IF-PAGE", "R13-HONEST-SAVING")}
if variant in EDGE:
    G[EDGE[variant][0]]["after"].append(EDGE[variant][1])
elif variant == "bare_form_split":
    g = copy.deepcopy(G["R13-NZONE-BARE-VALVES"])
    g.update(group="BARE-FORM", size="S", design="none", after=["R13-NZONE-BARE-VALVES", "R13-NZONE-FORM"])
    for x in G.values():
        if "R13-NZONE-BARE-VALVES" in x["after"]:
            x["after"].append("BARE-FORM")
    P["groups"].append(g)
elif variant != "asis":
    raise SystemExit("unknown variant")
src = (folder / "closing_mc.py").read_text()
src = src.replace("    for c in plan['release_cuts']:", "    for x in G:\n        GD.setdefault(x, []).append(done[x])\n    for c in plan['release_cuts']:").replace("CUT = {}", "CUT, GD = {}, {}")
src += f"\nfor x in {names!r}:\n    h = sorted(GD[x])\n    print(x, [(T0 + dt.timedelta(hours=h[int(p * len(h))])).strftime('%m-%dT%H') for p in (.1, .5, .8)])\n"
with tempfile.TemporaryDirectory() as t:
    f = pathlib.Path(t) / "PLAN.json"
    f.write_text(json.dumps(P))
    sys.argv = ["closing_mc.py", "--plan", str(f), "--runs", "1200", *extra]
    exec(compile(src, "closing_mc.py", "exec"), {"__name__": "__main__"})
