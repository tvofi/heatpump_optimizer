import json, os
H = os.environ["HOME"] + "/rerun-D17-2/"
inp = {e["id"]: e for e in json.load(open(H + "INPUT.json"))}
rows = {r["id"]: r for r in json.load(open(H + "rows1.json")) + json.load(open(H + "rows2.json"))}
json.dump([rows[i] for i in sorted(rows)], open(H + "rows.json", "w"), indent=1)
open(H + "rows.md", "w").write(open(H + "rows1.md").read() + "".join(open(H + "rows2.md").readlines()[2:]))
import shutil
shutil.copy(os.environ["HOME"] + "/work/cells.log", H + "cells-F1-F2.log")
loo = {"D17-s3-01": "7.061 kWh with the most favourable of 6 cells dropped (harness RESULT)",
       "D17-s3-02": "2.0 K with the most favourable of 5 floors dropped (harness RESULT)",
       "D17-s3-04": "1 of the 2 modes remains with one dropped",
       "D17-s3-05": "2 of the 3 month ends remain with one dropped",
       "D17-s3-06": "2 of the 3 reload repeats remain with one dropped",
       "D17-s3-71": "1 of the 2 scenarios remains with one dropped",
       "D17-s3-73": "3 of the 4 mismatches remain with one dropped"}
out = []
for i in sorted(inp):
    f, r = inp[i], rows[i]
    o = r.get("other") or {}
    want, got, tol = f["evidence"]["value"], float(r["got"]), f["evidence"]["tolerance"]
    bound = 0.0 if tol == "exact" else float(tol.lstrip("±"))
    ok = abs(got - want) <= bound
    note = "expected is the finding's evidence.value; the harness header yields no expected value to judge_batch. Tree is not a git worktree (tree unchecked)."
    how, pstate, pval = "batch", r["perturbation"], r.get("perturbed")
    nstate, nval = "not stated", "no null control in the finding record"
    if i > "D17-s3-70":
        m = r["metric"][:-len("_base")] + "_perturbed"
        pval = o[m]
        d = f["perturbation"]["expected_direction"]
        p = float(pval)
        pstate = "not-moved" if p == got else ("moved" if (p == 0 if d == "to_zero" else p < got) else "wrong-direction")
        how = "hand"
        note += f" The harness runs its perturbation in the same invocation; {m} read by hand from that run and compared with direction {d}."
        cmd = f["judge_batch"]["run"]
    else:
        cmd = f"{f['judge_batch']['run']} ; perturb: {f['judge_batch']['perturb']}"
        note += " This harness section prints no thread_factor in the batch row beyond the value shown."
    if i == "D17-s3-01":
        nstate, nval = "holds", "forced off 4 h only: 0.0 kWh in 6 of 6 cells, coldest room 19.72 (cells-F1-F2.log)"
    if i == "D17-s3-02":
        nstate, nval = "holds", "block released at 15.25 at comfort floors 18.0, 18.5, 19.0, 19.5, 20.0 (cells-F1-F2.log)"
    if i == "D17-s3-03":
        v = (o["f3_null_no_boost_booked_energy"], o["f3_control_auto_booked_energy"], o["f3_control_auto_pump_writes"])
        nstate = "holds" if (float(v[0]), float(v[1]), float(v[2])) == (0, 10, 5) else "fails"
        nval = f"no boost in Off {v[0]} kWh; boost in Auto {v[1]} kWh with {v[2]} pump writes"
    if i in ("D17-s3-04", "D17-s3-05"):
        nstate = "holds" if float(r["null_value"]) == 0 else "fails"
        nval = r["null_value"]
    if i == "D17-s3-06":
        nval = o["f6_null_no_reload"]; nstate = "holds" if float(nval) == 0 else "fails"
    if i == "D17-s3-07":
        nval = o["f7_control_comfort_temp_day_shift"]; nstate = "holds" if float(nval) == 1.58 else "fails"
    if i in ("D17-s3-01", "D17-s3-02"):
        note += " Null read by hand from a separate run of the same command (F1, F2), after the batch."
    note = note.replace(" This harness section prints no thread_factor in the batch row beyond the value shown.", "")
    out.append({"id": i, "reproduced": "yes" if ok else "no", "expected": want, "got": r["got"], "tolerance": tol,
                "perturbation": pstate, "perturbed": pval, "null": nstate, "null_value": nval,
                "leave_one_out": loo.get(i, "not an aggregate: a single value"),
                "load1": r["load1"], "thread_factor": r["thread_factor"], "how": how, "command": cmd, "note": note})
json.dump({"unit": "rerun-D17-2", "rows": out}, open(H + "REPORT.json", "w"), indent=1)
for x in out:
    print(x["id"], x["reproduced"], x["got"], x["perturbation"], x["perturbed"], x["null"])
