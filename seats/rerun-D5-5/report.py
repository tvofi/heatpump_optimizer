"""Merge the shard rows, take again the rows with thread_factor over 1.05, and write rows.json, rows.md, REPORT.json."""
import json, os, re, subprocess
from collections import Counter
from pathlib import Path
RR = Path(__file__).resolve().parent
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

def res(cmd):
    p = subprocess.run(["bash", "-c", cmd], env=env, capture_output=True, text=True, timeout=600)
    return dict(re.findall(r"^RESULT (\S+?)=(\S+)", p.stdout, re.M))

findings = {f["id"]: f for f in json.load(open(RR / "INPUT.json"))}
rows, md = {}, []
for i in range(1, 5):
    d = json.load(open(RR / f"rows_{i}.json"))
    for r in (d if isinstance(d, list) else d["rows"]):
        rows[r["id"]] = r
    md.append((RR / f"rows_{i}.md").read_text())
assert set(rows) == set(findings), (len(rows), len(findings))
loo = json.load(open(RR / "loo.json"))
out = []
for i, f in findings.items():
    r, jb, exp = rows[i], f["judge_batch"], f["evidence"]["value"]
    got, pert, move, tf, load1 = r.get("got"), r.get("perturbed"), r.get("perturbation"), r.get("thread_factor"), r.get("load1")
    notes, take = [], None
    if tf is not None and float(tf) > 1.05:
        a = res(jb["run"])
        take = a.get(jb["metric"])
        notes.append(f"thread_factor {tf} over 1.05, taken again: got {take}, thread_factor {a.get('thread_factor')}, load1 {a.get('load1')}; a count")
    ok = got is not None and float(got) == float(exp) and (take is None or take == got)
    other = r.get("other") or {}
    notes.append(f"check_errors={other.get('check_errors', 'not printed')}")
    if r.get("rc") not in (0, None):
        notes.append(f"rc={r.get('rc')}")
    notes.append("expected is the finding's evidence.value (the header points to REPORT.md); tree is not a git worktree, so judge_batch marks it unchecked; the perturbation is in memory")
    out.append({"id": i, "reproduced": "yes" if ok else "no", "expected": exp, "got": got if got is not None else "no value printed",
                "tolerance": "exact", "perturbation": move if move in ("moved", "not-moved", "wrong-direction") else "not run",
                "perturbed": pert if pert is not None else "no value printed", "null": "not stated",
                "null_value": "the finding states no null control", "leave_one_out": loo[i], "load1": load1, "thread_factor": tf,
                "how": "batch", "command": jb["run"], "note": "; ".join(notes)})

extra = RR / "harness_imports.txt"
if extra.exists():
    t = extra.read_text().split("--PERTURB--")
    vals = [" ".join(re.findall(r"^RESULT (load_failures\S*=\S+)", x, re.M)) or "no value" for x in t]
    for x in out:
        if x["id"] == "D5-s5-17":
            x["note"] += f"; harness_imports.py by hand: {vals[0]}, with --perturb {vals[-1]}"
json.dump([rows[i] for i in findings], open(RR / "rows.json", "w"), indent=1)
(RR / "rows.md").write_text("\n".join(md))
json.dump({"unit": "rerun-D5-5", "rows": out}, open(RR / "REPORT.json", "w"), indent=1, ensure_ascii=False)
for i in range(1, 5):
    (RR / f"rows_{i}.json").unlink(); (RR / f"rows_{i}.md").unlink()
print("reproduced", Counter(x["reproduced"] for x in out), "perturbation", Counter(x["perturbation"] for x in out))
for x in out:
    if x["reproduced"] != "yes" or x["perturbation"] != "moved" or "check_errors=0" not in x["note"] or not x["leave_one_out"].startswith(str(x["expected"] - 1) + " "):
        print("CHECK", x["id"], x["expected"], x["got"], x["perturbation"], x["leave_one_out"])
