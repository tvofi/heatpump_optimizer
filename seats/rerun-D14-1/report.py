"""Write REPORT.json from rows.json, with the by-hand steps judge_batch cannot read."""
import json
from pathlib import Path
RR = Path(__file__).resolve().parent
findings = json.load(open(RR / "INPUT.json"))
d = json.load(open(RR / "rows.json"))
rows = {r["id"]: r for r in (d if isinstance(d, list) else d["rows"])}
loo = json.load(open(RR / "loo.json"))
num = lambda v: None if v is None else float(v)
out = []
for f in findings:
    i, jb, r = f["id"], f["judge_batch"], rows[f["id"]]
    exp, nul, direction = f["evidence"]["value"], f.get("null_control") or {}, (f.get("perturbation") or {}).get("expected_direction")
    got, pert, nv = r.get("got"), r.get("perturbed"), r.get("null_value")
    move, how = r.get("perturbation"), "batch"
    notes = [f"run from a scratch copy of the baseline tree with this seat's report directory laid over it (the seat worktree holds only dev/); judge_batch perturbation column: {move}"]
    ok = "not run" if got is None else ("yes" if abs(float(got) - float(exp)) <= (0.001 if "0.001" in str(jb["tolerance"]) else 0) else "no")
    if i[-2:] in ("71", "73", "74", "75"):
        how = "hand"
        if None not in (num(pert), num(nv)):
            move = "moved" if num(pert) > num(nv) else "not-moved"
        notes.append(f"the finding states the perturbation against its --null arm, not the default run: null {nv} to perturbed {pert}, direction {direction}; against the default run ({got}) the value {'is unchanged' if got == pert else 'differs'}")
    if i.endswith("01"):
        notes.append("the finding names --null as the to_zero arm; by hand, --perturb printed copy_minority=24")
    if i.endswith("74"):
        how = "hand"
        notes.append("the default command reads d14-gh-inputs.json from the home directory, which is not in this box; GitHub is not read, so the main value is not run")
    if r.get("rc") not in (0, None):
        notes.append(f"rc={r.get('rc')}")
    if "null" in jb:
        null = "not run" if nv is None else ("holds" if float(nv) == float(nul["value"]) else "fails")
    else:
        null, nv = "not stated", "the finding states no null control"
    out.append({"id": i, "reproduced": ok, "expected": exp, "got": got if got is not None else "not run: input file absent",
                "tolerance": jb["tolerance"], "perturbation": move if move in ("moved", "not-moved", "wrong-direction") else "not run",
                "perturbed": pert if pert is not None else "no value printed", "null": null, "null_value": nv if nv is not None else "no value printed",
                "leave_one_out": loo[i], "load1": r.get("load1") or "not printed", "thread_factor": r.get("thread_factor") or "not printed",
                "how": how, "command": jb["run"] + "; perturb: " + jb["perturb"].split()[-1], "note": "; ".join(notes)})
json.dump({"unit": "rerun-D14-1", "rows": out}, open(RR / "REPORT.json", "w"), indent=1, ensure_ascii=False)
for x in out:
    print(x["id"], x["reproduced"], x["expected"], x["got"], x["perturbation"], x["perturbed"], x["null"], x["null_value"], x["load1"], x["thread_factor"])
