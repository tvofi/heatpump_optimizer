import subprocess, sys, pathlib
wt = pathlib.Path(sys.argv[1]); f = wt/"tools/audit/seat/merge_train.py"
orig = f.read_text()
M = [
 ("M17 main() drops only=a.only (round-2 block item)", "front=a.front, only=a.only)", "front=a.front)"),
 ("M18 except Stop narrowed to KeyError (round-2 block item)", "        except Stop as s:\n            code, line = None, s.why", "        except KeyError as s:\n            code, line = None, str(s)"),
]
for name, a, b in M:
    n = orig.count(a)
    if n != 1:
        print(f"{name}: NOT-APPLIED (pattern count {n})"); continue
    f.write_text(orig.replace(a, b))
    try:
        r = subprocess.run([sys.executable, "tools/audit/seat/merge_train.py", "--self-test"], cwd=wt, capture_output=True, text=True, timeout=600)
        out = r.stdout + r.stderr
        summ = [l for l in out.splitlines() if "checks," in l and "failed" in l]
        fails = [l.strip() for l in out.splitlines() if l.startswith("  FAIL")]
        print(f"{name}: {'KILLED' if (r.returncode or fails) else 'SURVIVED'} rc={r.returncode} {summ[-1] if summ else ''}")
        for l in fails[:4]: print("    " + l[:200])
    finally:
        f.write_text(orig)
print("restored:", f.read_text() == orig)
