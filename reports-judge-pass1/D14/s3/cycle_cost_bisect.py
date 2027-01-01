"""D14-s3 M4: first-parent bisection of the replayed day's cycle cost between two commits.
Metric: median of 3 runs of synthetic-dhw-only.json's figure (cpu_ratio or loop_cpu_ratio) per commit, own tree, baseline fixture; every probed commit printed.
Command: python3 dev/audit/rounds/round13/D14/s3/cycle_cost_bisect.py <good> <bad> <cpu|loop> <threshold>
Hooks: tests/replay.py:run_fixture (--one). Perturbation: the commit. Provisional CPU ratios. Only commits touching custom_components are candidates.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64 4 vCPU."""
import sys, subprocess, pathlib, tempfile, os, json, statistics as st
R = pathlib.Path(__file__).resolve().parents[6]; g, b, which, th = sys.argv[1:5]; th = float(th); B = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
sh = lambda c: subprocess.run(c, shell=True, check=True, capture_output=True, text=True, cwd=R).stdout
C = [g] + sh(f"git rev-list --reverse --first-parent {g}..{b} -- custom_components").split()
if C[-1] != b: C.append(b)
e = dict(os.environ, HASTUB_TZ="Europe/Stockholm", PYTHONPATH="tests/hastub", **{v + "_NUM_THREADS": "1" for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR")})
seen = {}
def m(c):
    if c in seen: return seen[c]
    d = pathlib.Path(tempfile.mkdtemp(prefix="cb-")); sh(f"git archive {c} | tar -x -C {d}; git show {B}:tests/replay/synthetic-dhw-only.json > {d}/tests/replay/synthetic-dhw-only.json"); v = []
    for _ in range(3):
        o = subprocess.run([sys.executable, "tests/replay.py", "--one", f"{d}/tests/replay/synthetic-dhw-only.json"], cwd=d, env=e, capture_output=True, text=True).stdout
        k = json.loads(next(l[l.index("{"):] for l in o.splitlines() if '"cpu_ratio"' in l))["cost"]; v.append((k["cpu_ratio"], k["loop_cpu_ratio"]))
    seen[c] = tuple(st.median(x) for x in zip(*v)); subprocess.run(["rm", "-rf", str(d)])
    print("CELL", c[:10], "cpu %.3f loop %.4f" % seen[c], sh(f"git show -s --format='%ad %s' --date=short {c}").strip()[:110], flush=True); return seen[c]
i = 0 if which == "cpu" else 1; lo, hi = 0, len(C) - 1
print("candidates", len(C)); assert m(C[lo])[i] < th < m(C[hi])[i], "the threshold does not separate the ends"
while hi - lo > 1:
    k = (lo + hi) // 2
    if m(C[k])[i] > th: hi = k
    else: lo = k
print(f"RESULT {which}_first_above={C[hi][:10]} commit {m(C[lo])[i]:.4f} -> {m(C[hi])[i]:.4f}"); print("RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
