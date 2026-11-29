import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); f = wt/"tools/audit/seat/merge_train.py"
orig = f.read_text()
M = [



 ("only plumb", "front=a.front, only=a.only)", "front=a.front)"),
 ("sha guard", "        h = self.head(pr)\n        if not is_sha(h):\n            return f\"readmit:", "        h = self.head(pr)\n        if False:\n            return f\"readmit:"),
]
for name, a, b in M:
    n = orig.count(a)
    if n != 1: print(f"MUTANT {name}: anchor count {n}, SKIPPED"); continue
    f.write_text(orig.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "tools/audit/seat/merge_train.py", "--self-test"], cwd=wt, capture_output=True, text=True, timeout=500)
        out = (r.stdout + r.stderr).splitlines()
        summ = [l for l in out if "checks," in l and "failed" in l]
        fails = [l for l in out if l.lstrip().startswith("FAIL")]
        print(f"MUTANT {name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {summ[-1] if summ else (out[-1] if out else '')}")
        for l in fails[:3]: print("   ", l[:160])
    finally:
        f.write_text(orig)
subprocess.run(["git","-C",str(wt),"status","--short"])
