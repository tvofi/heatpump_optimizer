#!/usr/bin/env python3
"""D11.M5: who starts each mechanism, a machine or a sentence.

metric: mechanism files no machine starts: no workflow, hook, beat job, gate runner or other tool runs or imports the file in its working
        mode (a workflow line running only its self-test is not a start), split by whether a policy file tells a seat to run it
count key: the file path; a start is a non-comment line of a machine source naming the basename (or importing the module)
run:    python3 dev/audit/rounds/round12/D11/s3/wiring.py [root] [--list]
expect: exact at the baseline   baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64
Files that only list mechanisms (INDEX) and docstrings do not count as a start.
Classes: wired = a machine starts it; seat-run = only policy text does; undirected = neither.
"""
import sys as _sys; from pathlib import Path as _P; _sys.path.insert(0, str(_P(__file__).resolve().parent)); from footer import footer
import ast, os, re, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else ".")
HERE = Path(__file__).resolve().parent
uni = subprocess.run([sys.executable, str(HERE / "mechanisms.py"), str(R)], capture_output=True, text=True, check=True).stdout.split("\n")
rows = [u.split(" ", 1)[1] for u in uni if u and u.split()[0] not in ("lint-class", "workflow-job")]
ls = subprocess.run(["git", "ls-files"], cwd=R, capture_output=True, text=True, check=True).stdout.split("\n")
def code(p): return p.startswith((".github/workflows/", ".claude/hooks/", "tools/", ".githooks/")) and p.endswith((".yml", ".sh", ".py", ".mjs", ".js", ".json")) and "/rounds/" not in p and "/round" not in p and "fixtures" not in p or p in (".claude/settings.json", ".agents/hooks.json", "tests/run.sh") or p.startswith(".claude/workflows/") and p.endswith(".js")
INDEX = {"tools/ci/selftest_closures.json", "tests/closures.json", "tools/audit/seat/selftest_wiring.py", "tools/ci/shards.py", "tools/audit/seat/ref_privacy.py", "tools/audit/seat/closeout.py", "tools/audit/seat/pr_args.sh", "tools/pr/ci_predict.py"}  # these list files, they do not start them
def policy(p): return p == "CLAUDE.md" or p.startswith(("dev/governance/", ".claude/skills/")) and p.endswith(".md") or p in ("dev/audit/README.md", "tests/README.md", "tools/pr/README.md") or p.startswith("tools/audit/seat/INSTR") or p.startswith("tools/audit/seat/instruments/")
def strip(p, t):
    if p.endswith(".py"):  # a docstring names a tool, it does not start one
        drop = set()
        for n in ast.walk(ast.parse(t)):
            if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str): drop.update(range(n.lineno, n.end_lineno + 1))
        return [(i + 1, l.split("  #")[0]) for i, l in enumerate(t.split("\n")) if i + 1 not in drop and not l.lstrip().startswith("#")]
    c = "//" if p.endswith((".mjs", ".js")) else "#"
    return [(i + 1, l) for i, l in enumerate(t.split("\n")) if not l.lstrip().startswith((c, "*", "/*"))]
src = {p: strip(p, (R / p).read_text(errors="replace")) for p in ls if code(p) and p not in INDEX and (R / p).is_file()}
pol = {p: (R / p).read_text(errors="replace").split("\n") for p in ls if policy(p) and (R / p).is_file()}
txt = {p: "\n".join(l for _, l in ll) for p, ll in src.items()}; ptx = {p: "\n".join(ll) for p, ll in pol.items()}
res = []
for f in rows:
    b = os.path.basename(f); mod = b.rsplit(".", 1)[0]
    pat = re.compile(r"(?<![\w.-])" + re.escape(b) + r"(?![\w-])"); imp = re.compile(rf"^\s*(?:import|from)\s+(?:[\w.]+\.)?{re.escape(mod)}\b|\bimport_module\(['\"]{re.escape(mod)}|^\s*import .*\b{re.escape(mod)}\b")
    st = [f"{p}:{i}" for p, ll in src.items() if p != f and mod in txt[p] for i, l in ll if mod in l
          if (pat.search(l) and not (p.startswith(".github/") and re.search(r"self-?test|\bpath|^\s*- ['\"]?[\w/.*-]+['\"]?\s*$|^\s*['\"][^'\"]+['\"]\s*\\?$", l))) or (b.endswith(".py") and imp.search(l))]
    if f.startswith("tests/"): st = st or ["tests/run.sh or a lane (closures.json)"]
    po = [f"{p}:{i+1}" for p, ll in pol.items() if b in ptx[p] for i, l in enumerate(ll) if b in l and pat.search(l)]
    res.append((f, "wired" if st else "seat-run" if [x for x in po if "/instruments/" not in x and "INSTR" not in x] else "undirected", st[:3], po[:3]))
if "--list" in sys.argv:
    for r in res: print("\t".join([r[0], r[1], ",".join(r[2]), ",".join(r[3])]))
for k in ("wired", "seat-run", "undirected"): print(f"RESULT {k.replace('-', '_')}={sum(r[1] == k for r in res)} count")
footer()
