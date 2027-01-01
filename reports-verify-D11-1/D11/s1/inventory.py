#!/usr/bin/env python3
"""Metric: one row per file of the step's universe (check_scopes.py --seat D11-s1): the mechanism it is or
serves, the refusal sites counted in it, the workflows/hooks/gate scripts that name it, its positive control.

Command (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/inventory.py
Writes inventory.tsv; prints RESULT rows, mechanisms, no_control. Hooks refusals.py:py_sites/sh_sites over the tree.
Perturbation: strip `--self-test` from an instrument's text -> no_control goes up by one.
Expected: see REPORT.md, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import collections, json, os, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as C, refusals as R
ROOT, HERE = C.ROOT, C.HERE
rows = subprocess.run([sys.executable, "tools/audit/check_scopes.py", "--repo", str(ROOT), "--ref", C.BASE, "--seat", "D11-s1"],
                      cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
files = [r.split("\t")[-1] for r in rows if r.strip()]
rc = {json.loads(l)["tool"]: json.loads(l)["rc"] for l in (HERE / "controls.jsonl").open()}
wf = {p.name: p.read_text() for p in (ROOT / ".github/workflows").glob("*.yml")}
starts = dict(wf); starts["run.sh"] = (ROOT / "tests/run.sh").read_text(); starts["settings.json"] = (ROOT / ".claude/settings.json").read_text()
drv = {f: (ROOT / f).read_text(errors="replace") for f in ("tests/entities.py", "tests/doc_claims.py", "tools/policy/policy_lint_mutants.mjs", "tools/policy/check-wave-script.mjs", "tools/pr/prepr.sh")}


def lines_with(txt, name):
    return any(name in l and not l.lstrip().startswith(("#", "//")) for l in txt.splitlines())


out, count = [], collections.Counter()
for f in files:
    p = ROOT / f; name = f.rsplit("/", 1)[-1]
    txt = p.read_text(errors="replace") if p.is_file() else ""
    code = f.endswith((".py", ".sh", ".mjs", ".js"))
    if not p.is_file(): kind = "stripped-from-export"
    elif f.startswith(".github/workflows/"): kind = "workflow"
    elif f.startswith("dev/audit/rounds/"): kind = "round-evidence"
    elif re.match(r"tools/audit/round\d", f): kind = "round-evidence"
    elif "/fixtures/" in f or f.startswith("tests/golden/"): kind = "fixture"
    elif code: kind = "code"
    elif f.endswith((".json", ".jsonl", ".tsv", ".txt", ".csv", ".yml", ".yaml", ".toml", ".cfg")): kind = "data"
    else: kind = "prose"
    n, where, ctl = "", "", ""
    if kind == "code":
        try: n = len(R.sites(ROOT, f)) if not f.endswith((".mjs", ".js")) else len(re.findall(r"process\.exit\([1-9]|throw new|process\.exitCode\s*=", txt))
        except Exception: n = ""
        where = ",".join(k for k, t in starts.items() if lines_with(t, name))
        ctl = f"self-test rc={rc[f]}" if f in rc else ",".join("driven-in:" + k.rsplit("/", 1)[-1] for k, t in drv.items() if k != f and lines_with(t, name)) or "NONE"
        evid = f.startswith(("dev/audit/harnesses/", "dev/audit/rca/", "dev/audit/waves/", "tests/hastub/")) or "/planted/" in f or "/vendor/" in f or name in ("mutants.py",)
        mech = "no refusal site" if not n else "evidence or stub program" if evid and not where else "mechanism"
        if mech == "mechanism" and ctl == "NONE": count["no_control"] += 1
        count[mech.replace(" ", "_")] += 1
    else: mech = "-"
    count["rows"] += 1; count["kind_" + kind] += 1
    out.append("\t".join(map(str, (f, kind, mech, n, where or "-", ctl or "-"))))
(HERE / "inventory.tsv").write_text("file\tkind\trole\trefusal_sites\tstarted_or_named_by\tcontrol\n" + "\n".join(out) + "\n")
for k, v in sorted(count.items()): print(f"RESULT {k}={v} count")
print("NO CONTROL:", *[o.split("\t")[0] + f"({o.split(chr(9))[3]};{o.split(chr(9))[4]})" for o in out if o.endswith("\tNONE") and o.split("\t")[2] == "mechanism"], sep="\n  ")
C.footer()
