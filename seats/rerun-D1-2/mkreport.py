import json, os
H = os.environ["HOME"] + "/rerun-D1-2/"
inp = {e["id"]: e for e in json.load(open(H + "INPUT.json"))}
rows = {r["id"]: r for r in json.load(open(H + "rows.json"))}
loo = {"D1-s2-03": "1 of the 2 paths remains with one dropped",
       "D1-s2-71": "9 of the 10 savers remain with one dropped",
       "D1-s2-74": "2 of the 3 helpers remain with one dropped",
       "D1-s2-75": "1 of the 2 readers remains with one dropped"}
out = []
for i in sorted(inp):
    f, r = inp[i], rows[i]
    o = r.get("other") or {}
    want, got = f["evidence"]["value"], r["got"]
    nstate, nval = "not stated", "no null control in the finding record"
    note = "expected is the finding's evidence.value; the harness header yields no expected value to judge_batch. Tree is not a git worktree (tree unchecked)."
    if i == "D1-s2-01":
        short = round(float(o["raise_first_plan12h"]) - float(o["empty_first_plan12h"]), 2)
        ok = abs(short - want) <= 0.5 and float(got) == 20.0
        exp, shown = "38.42 kWh short; input error 20.0 K", f"{short} kWh short (raise_first {o['raise_first_plan12h']}, empty_first {o['empty_first_plan12h']}); input error {got} K"
        vals = {k: o[k] for k in ("healthy", "raise_first", "ended_healthy")}
        nstate = "holds" if all(float(v) == 0 for v in vals.values()) else "fails"
        nval = " ".join(f"{k}={v}" for k, v in vals.items())
        note += " The batch metric is the empty_first input error in K, the quantity the stated perturbation moves to zero; the kWh figure is read by hand from the same run. thread_factor is a literal 1.0 in this harness."
    else:
        exp, shown = want, got
        ok = float(got) == float(want)
    if i == "D1-s2-02":
        vals = {k: o[k] for k in ("steady", "step_off_at_5", "gap_2min_back")}
        want_n = {"steady": 0.75, "step_off_at_5": 0.25, "gap_2min_back": 0.75}
        nstate = "holds" if all(float(vals[k]) == want_n[k] for k in want_n) else "fails"
        nval = " ".join(f"{k}={v}" for k, v in vals.items())
    if i in ("D1-s2-01", "D1-s2-02"):
        note += " Null read by hand from the main run's other RESULT lines."
    if i in ("D1-s2-02", "D1-s2-03"):
        note += " thread_factor is a literal 1.0 in this harness."
    if i in loo:
        note += " Leave-one-out is arithmetic on the cells of the same run, not a separate run."
    out.append({"id": i, "reproduced": "yes" if ok else "no", "expected": exp, "got": shown,
                "tolerance": f["evidence"]["tolerance"], "perturbation": r["perturbation"],
                "perturbed": r["perturbed"], "null": nstate, "null_value": nval,
                "leave_one_out": loo.get(i, "not an aggregate: a single value"),
                "load1": r["load1"], "thread_factor": r["thread_factor"], "how": "batch",
                "command": f"{f['judge_batch']['run']} ; perturb: {f['judge_batch']['perturb']}", "note": note})
json.dump({"unit": "rerun-D1-2", "rows": out}, open(H + "REPORT.json", "w"), indent=1)
for x in out:
    print(x["id"], x["reproduced"], x["got"], x["perturbation"], x["null"], x["null_value"])
