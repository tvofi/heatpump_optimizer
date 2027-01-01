"""Merge rows_1/2.json, add the steps judge_batch cannot read, write rows.json, rows.md, REPORT.json."""
import json, os, re, subprocess
from pathlib import Path
RR = Path(__file__).resolve().parent
findings = json.load(open(RR / "INPUT.json"))
rows, md = {}, []
for i in (1, 2):
    d = json.load(open(RR / f"rows_{i}.json"))
    for r in (d if isinstance(d, list) else d["rows"]):
        rows[r["id"]] = r
    md.append((RR / f"rows_{i}.md").read_text())
assert len(rows) == len(findings)
def out_of(cmd):
    p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=900)
    return p.stdout
packet = " / ".join(l for l in out_of("PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/packet_exit.py").splitlines() if l.startswith("RESULT") and not re.search("load1|swapins|thread", l))
classes = out_of("PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/classes.py")
worst = dict(re.findall(r"^RESULT (\w+)_survivors_worst_instrument_dropped=(\d+)", classes, re.M))
print("packet_exit:", packet)
SUB = "counted from this run's per-cell result lines, not a separate execution"
LOO = {"s4-01": f"1 of the 2 failing-restore arms with one dropped; {SUB}", "s4-02": "0 with any one of the 3 arms dropped; the value is 0",
       "s4-03": "not an aggregate over cells: one run per arm", "s4-04": "4 (the run's perturbed line, one of the five given a self-test)",
       "s4-05": "5 (the run's survived_with_assertion line, one site held)", "s4-06": f"2 with one of the 3 uncounted kinds dropped; {SUB}",
       "s5-01": f"{worst.get('exit')} with the instrument holding most survivors dropped (the harness's own line, same command)",
       "s5-02": f"{worst.get('read')} with the instrument holding most survivors dropped (the harness's own line, same command)",
       "s5-03": f"2 with one of the 3 files dropped; {SUB}", "s5-04": "not an aggregate: one exit status",
       "s5-05": f"1 of 1 with one of the two arms dropped; {SUB}", "s5-06": "0 of 4 with any one tally dropped; the value is 0",
       "s5-07": "not an aggregate: one exit status"}
out = []
for f in findings:
    i, k, jb, r = f["id"], f["id"][4:], f["judge_batch"], rows[f["id"]]
    exp, direction = f["evidence"]["value"], (f.get("perturbation") or {}).get("expected_direction")
    nul = f.get("null_control") or {}
    got, pert, move, nv, how = r.get("got"), r.get("perturbed"), r.get("perturbation"), r.get("null_value"), "batch"
    notes = ["run in a scratch git clone at the finding's baseline_sha with the finder seat's report directory laid over it (the seat worktree holds only dev/ and several harnesses need git); home paths written as $HOME"]
    first = lambda v: float(str(v).split()[0])
    ok = "not run" if got is None else ("yes" if first(got) == first(exp) else "no")
    if k == "s4-06":
        how, move, pert = "hand", "moved", "fixed_counted_commits=1 in the run (the commit listing now counted), so 2 uncounted kinds by subtraction"
        notes.append("the harness prints no perturbed uncounted_kinds; the perturbed arm is read from fixed_counted_commits")
    if k == "s5-05":
        how, move, pert = "hand", "moved", "0: answered arms printed row-before-verdict class and row-AFTER-verdict class"
        notes.append("the perturbation is the harness's answered_before and answered_after arms, read from the same run")
    if k in ("s5-01", "s5-02"):
        notes.append("classes.py tallies the mutant result files the finder stored; the mutant census itself was not executed again. Perturbation: refusal_mutants.py with CMAP=perturb_map.json run here, its rows added to cross2.tsv in a scratch copy, then classes.py")
    if k == "s5-03":
        o = out_of(jb["perturb"])
        m = re.search(r"^RESULT r9_modes_reaching_verdict=(.*)$", o, re.M)
        notes.append(f"with --plant --repair, r9_modes_reaching_verdict={m.group(1) if m else 'not printed'} (1 of 5 without)")
    if r.get("rc") not in (0, None):
        notes.append(f"rc={r.get('rc')}")
    flags = r.get("flags") or []
    if flags:
        notes.append("batch flags: " + ", ".join(flags).replace(os.path.expanduser("~"), "$HOME"))
    if k == "s5-01":
        nv, null = packet, "holds" if re.search(r"=0 of 2", packet) else "fails"
        notes.append("null is packet_exit.py, run by hand")
    elif "null" in jb:
        null = "not run" if nv is None else ("holds" if first(nv) == first(nul["value"]) else "fails")
    else:
        null, nv = "not stated", "the finding states no null control"
    out.append({"id": i, "reproduced": ok, "expected": exp, "got": got if got is not None else "no value printed", "tolerance": jb["tolerance"],
                "perturbation": move if move in ("moved", "not-moved", "wrong-direction") else "not run",
                "perturbed": pert if pert is not None else "no value printed", "null": null, "null_value": nv if nv is not None else "no value printed",
                "leave_one_out": LOO[k], "load1": r.get("load1") or "not printed", "thread_factor": r.get("thread_factor") or "not printed",
                "how": how, "command": jb["run"] + ("; perturb: " + jb["perturb"] if "perturb" in jb else ""), "note": "; ".join(notes)})
def dump(name, obj):
    (RR / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False).replace(os.path.expanduser("~") + "/", "$HOME/"))
dump("rows.json", [rows[f["id"]] for f in findings])
dump("REPORT.json", {"unit": "rerun-D11-2", "rows": out})
(RR / "rows.md").write_text("\n".join(md).replace(os.path.expanduser("~") + "/", "$HOME/"))
for i in (1, 2):
    (RR / f"rows_{i}.json").unlink(); (RR / f"rows_{i}.md").unlink()
for x in out:
    print(x["id"], x["reproduced"], x["expected"], x["got"], x["perturbation"], str(x["perturbed"])[:12], x["null"], x["thread_factor"])
left = sum(p.read_text().count(os.path.expanduser("~") + "/") for p in RR.iterdir() if p.is_file())
print("home paths left:", left)
