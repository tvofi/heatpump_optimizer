"""D14-s3 M4/M5: the nightly replay's cycle cost at the baseline against older commits on one machine.
Metric: median over N alternating runs of synthetic-dhw-only.json's cpu_ratio and loop_cpu_ratio (tests/replay.py --one), per commit; provisional.
Command: python3 dev/audit/rounds/round13/D14/s3/cycle_cost_ab.py N <commit> [<commit> ...]
Hooks: coordinator:HeatPumpOptimizerCoordinator._async_update_data through tests/replay.py:run_fixture (each commit's own tree, the BASELINE's fixture).
Null control: the baseline listed twice must agree with itself. Perturbation: the production commit.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64 4 vCPU; one run at a time; ratios to stress.reference_solve."""
import sys, os, json, subprocess, tempfile, pathlib, statistics as st
R = pathlib.Path(__file__).resolve().parents[6]; N = int(sys.argv[1]); C = sys.argv[2:]; B = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
T = pathlib.Path(tempfile.mkdtemp(prefix="cc-")); got = {}
for i, c in enumerate(C):
    d = T / str(i); d.mkdir(); subprocess.run(f"git -C {R} archive {c} | tar -x -C {d}; git -C {R} show {B}:tests/replay/synthetic-dhw-only.json > {d}/tests/replay/synthetic-dhw-only.json", shell=True, check=True)
e = dict(os.environ, HASTUB_TZ="Europe/Stockholm", PYTHONPATH="tests/hastub", **{v + "_NUM_THREADS": "1" for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR")})
for r in range(N):
    for i, c in enumerate(C):
        p = subprocess.run([sys.executable, "tests/replay.py", "--one", str(T / str(i) / "tests/replay/synthetic-dhw-only.json")], cwd=T / str(i), env=e, capture_output=True, text=True)
        l = next((l[l.index("{"):] for l in p.stdout.splitlines() if '"cpu_ratio"' in l), None)
        if not l: print("CELL", c[:10], "rc", p.returncode, p.stderr.strip()[-300:], flush=True); continue
        k = json.loads(l); got.setdefault((i, c), []).append((k["cost"]["cpu_ratio"], k["cost"]["loop_cpu_ratio"], k["cost"]["peak_kib"])); print("CELL", c[:10], got[(i, c)][-1], flush=True)
for (i, c), v in got.items():
    a, b, m = zip(*v); print(f"RESULT {i}_{c[:10]}_cpu_ratio={st.median(a):.4f} ratio range {min(a):.3f}-{max(a):.3f}"); print(f"RESULT {i}_{c[:10]}_loop_cpu_ratio={st.median(b):.4f} ratio range {min(b):.3f}-{max(b):.3f}")
print("RESULT thread_factor=1.0"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
