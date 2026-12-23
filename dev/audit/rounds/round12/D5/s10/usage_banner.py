#!/usr/bin/env python3
"""policy_lint.mjs's header comment, executed: do its usage lines start, do its two stated counts hold.

Metric: usage lines naming a script path node cannot load (MODULE_NOT_FOUND), and stated minus listed check classes.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s10/usage_banner.py [--perturb]
Expected at baseline 3b7bae2f984d, exact: dead_usage_lines=10 of 11, corpus_stated=6 corpus_listed=15,
loop_stated=3 loop_listed=4. Machine: 4-core Linux x86_64, node 22.
Key: node's own exit for the path a usage line spells, and the `--list` rows tools/policy/policy_lint.mjs:CHECKS prints.
Hooks tools/policy/policy_lint.mjs:cmdList (CHECKS). Perturbation (--perturb, on a temp copy): the banner's
.claude/workflows/ becomes tools/policy/; dead_usage_lines goes to 0.
The export has no .git and the linter reads `git ls-files`, so it runs in a temp copy with one commit.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
WORD = {"three": 3, "four": 4, "six": 6}
LOOP = {"record", "render", "stats", "sunset"}  # the classes --list documents under fixtures/policy-loop/

t0, h0 = time.process_time(), time.thread_time()
tmp = Path(tempfile.mkdtemp()); w = tmp / "w"
os.environ["HPO_PLANDATA"] = str(tmp / "plandata")
try:
    shutil.copytree(".", w, symlinks=True, ignore=shutil.ignore_patterns("rounds", "__pycache__", "node_modules", ".git"))
    g = ["git", "-c", "user.name=x", "-c", "user.email=x@x", "-C", str(w)]
    subprocess.run(["git", "init", "-q", "-b", "main", str(w)], check=True)
    subprocess.run([*g, "add", "-A", "-f"], check=True); subprocess.run([*g, "commit", "-qm", "x"], check=True)
    f = w / "tools/policy/policy_lint.mjs"; src = f.read_text()
    head = src[:src.index("\nimport ")]
    if "--perturb" in sys.argv: head = head.replace("node .claude/workflows/policy_lint.mjs", "node tools/policy/policy_lint.mjs")
    uses = re.findall(r"^//\s+(?:\.\.\. \| )?node (\S+policy_lint\.mjs)", head, re.M); dead = 0
    for p in uses:
        r = subprocess.run(["node", p, "--list"], cwd=w, capture_output=True, text=True, timeout=60)
        dead += "MODULE_NOT_FOUND" in r.stderr
    out = subprocess.run(["node", "tools/policy/policy_lint.mjs", "--list"], cwd=w, capture_output=True, text=True, timeout=60)
    names = re.findall(r"^  (\S+) +\S.*\n +fixture:", out.stdout, re.M); assert names, out.stderr
    six = WORD[re.search(r"(\w+) check classes over the corpus", head)[1].lower()]
    three = WORD[re.search(r"and (\w+) that measure the LOOP", head)[1]]
    loop = [n for n in names if n in LOOP]
    print(f"RESULT usage_lines={len(uses)} lines\nRESULT dead_usage_lines={dead} lines")
    print(f"RESULT corpus_stated={six} classes\nRESULT corpus_listed={len(names) - len(loop)} classes")
    print(f"RESULT loop_stated={three} classes\nRESULT loop_listed={len(loop)} classes")
finally:
    shutil.rmtree(tmp)
p, h = time.process_time() - t0, time.thread_time() - h0
print(f"RESULT thread_factor={p / h:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")), "0"))
