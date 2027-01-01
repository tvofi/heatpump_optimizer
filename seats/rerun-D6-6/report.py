"""Merge the shard rows, take again the rows with thread_factor over 1.05, and write rows.json, rows.md, REPORT.json."""
import glob, json, os, re, subprocess
from pathlib import Path
RR = Path(__file__).resolve().parent
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

def res(cmd):
    p = subprocess.run(["bash", "-c", cmd], env=env, capture_output=True, text=True, timeout=600)
    return dict(re.findall(r"^RESULT (\S+?)=(\S+)", p.stdout, re.M))

findings = {f["id"]: f for f in json.load(open(RR / "INPUT.json"))}
rows, md = {}, []
for i in range(1, 9):
    d = json.load(open(RR / f"rows_{i}.json"))
    for r in (d if isinstance(d, list) else d["rows"]):
        rows[r["id"]] = r
    md.append((RR / f"rows_{i}.md").read_text())
assert set(rows) == set(findings), (len(rows), len(findings))
loo = json.load(open(RR / "loo.json"))
out = []
for i, f in findings.items():
    r, jb, ev = rows[i], f["judge_batch"], f["evidence"]
    exp, nul = ev["value"], f.get("null_control") or {}
    got, pert, move, how, notes = r.get("got"), r.get("perturbed"), r.get("perturbation"), "batch", []
    load1, tf, cmd = r.get("load1"), r.get("thread_factor"), jb["run"]
    if i == "D6-s5-02":
        sed = " | sed -n 's/^RESULT budget_overstatement\\[4\\]=/RESULT budget_overstatement_4=/p;s/^RESULT budget_overstatement\\[8\\]=/RESULT budget_overstatement_8=/p;s/^RESULT budget_overstatement\\[12\\]=/RESULT budget_overstatement_12=/p;/thread_factor\\|load1/p'"
        a, b = res(jb["run"] + sed), res(jb["perturb"] + sed)
        ks = [f"budget_overstatement_{n}" for n in (4, 8, 12)]
        got = a.get(ks[0]) if len({a.get(k) for k in ks}) == 1 else "/".join(str(a.get(k)) for k in ks)
        pert = "/".join(str(b.get(k)) for k in ks)
        move = "moved" if all(b.get(k) == "0" for k in ks) and got == "1" else "not-moved"
        pert = "0" if pert == "0/0/0" else pert
        load1, tf, how, cmd = a.get("load1"), a.get("thread_factor"), "hand", jb["run"] + " (bracketed RESULT names read at budgets 4, 8 and 12; perturbed with --perturb)"
        notes.append("judge_batch did not parse the bracketed metric name; run by hand")
    retake = None
    if tf is not None and float(tf) > 1.05 and i != "D6-s5-02":
        a = res(jb["run"])
        retake = (a.get(jb["metric"]), a.get("thread_factor"), a.get("load1"), a.get("undecided_checks"))
        notes.append(f"thread_factor {tf} over 1.05, taken again: got {retake[0]}, thread_factor {retake[1]}, load1 {retake[2]}; the harness header says four worker threads put it above 1 by design and every RESULT is a count")
        if retake[0] != got:
            notes.append(f"the two takes differ: {got} then {retake[0]}")
    ok = got is not None and float(got) == float(exp) and (retake is None or retake[0] == got)
    other = r.get("other") or {}
    if "undecided_checks" in other:
        notes.append(f"undecided_checks={other['undecided_checks']}")
        if str(other["undecided_checks"]) != "0":
            notes.append("some checks of this document did not decide")
    if "run_checks.py" in jb["run"]:
        notes.append("run with HPO_GIT set to a clone with history, as the harness header states")
    notes.append("expected is the finding's evidence.value (the header prints no RESULT value); tree is not a git worktree, so judge_batch marks it unchecked; the perturbation is in memory")
    if r.get("rc") not in (0, None):
        notes.append(f"rc={r.get('rc')}")
    if "null" in jb:
        nv = r.get("null_value")
        null = "holds" if nv is not None and float(nv) == float(re.match(r"[0-9.]+", str(nul["value"])).group()) else "fails"
    else:
        nv, null = "the finding states no null control", "not stated"
    out.append({"id": i, "reproduced": "yes" if ok else "no", "expected": exp, "got": got if got is not None else "no value printed",
                "tolerance": "exact", "perturbation": move if move in ("moved", "not-moved", "wrong-direction") else "not run",
                "perturbed": pert if pert is not None else "no value printed", "null": null, "null_value": nv,
                "leave_one_out": loo[i], "load1": load1, "thread_factor": tf, "how": how, "command": cmd, "note": "; ".join(notes)})
json.dump([rows[i] for i in findings], open(RR / "rows.json", "w"), indent=1)
(RR / "rows.md").write_text("\n".join(md))
json.dump({"unit": "rerun-D6-6", "rows": out}, open(RR / "REPORT.json", "w"), indent=1, ensure_ascii=False)
for i in range(1, 9):
    (RR / f"rows_{i}.json").unlink(); (RR / f"rows_{i}.md").unlink()
from collections import Counter
print("reproduced", Counter(x["reproduced"] for x in out))
print("perturbation", Counter(x["perturbation"] for x in out), "null", Counter(x["null"] for x in out))
for x in out:
    if x["reproduced"] != "yes" or x["perturbation"] != "moved" or "did not decide" in x["note"] or "differ" in x["note"]:
        print("CHECK", x["id"], x["expected"], x["got"], x["perturbation"], x["leave_one_out"])
print("LOO", Counter(str(x["leave_one_out"]).split(" with")[0][:40] for x in out))
bad = [x["id"] for x in out if str(x["leave_one_out"]).split()[0] not in (str(x["expected"] - 1),) and "D6-s5-0" + x["id"][-1] not in ("D6-s5-02", "D6-s5-03")]
print("LOO not expected-1:", bad)
