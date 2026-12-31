"""D9.M2: a scenario's cost since its budget row was recorded, against that budget.

Metric: `per_step[label]` = kernel CPU (thermal_model:ThermalModel.simulate_step,
simulate_trajectory_batch and simulate_dhw_step, as tests/stress.py:SolverWork meters
them) per simulate step-equivalent of one solve at the baseline, over the same at REF;
each round's trees are solved back to back, the figure is the median of ROUNDS paired
ratios. `over_budget` = rounds in which the baseline's solve CPU over reference_solve
exceeds the scenario's recorded budget (scenario_budget).

Command (from the export root, about a minute):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s3/valve_drift.py [REF]
REF defaults to 39b77a4679 (v7.0.0, 2026-10-15); it is checked out under $TMPDIR.
Expected (provisional): per_step[summer/1z/space/valve] about 4, against about 1 for the
control summer/1z/space; see REPORT.md.
Perturbation: REF=9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (the baseline against
itself) brings every ratio to 1.0 +- 0.1.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux microVM.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import contextlib
import io
import json
import statistics
import subprocess
import sys
import tempfile

ROUNDS = 9
LABELS = ("summer/1z/space", "summer/1z/space/valve", "summer/2z/space/valve-direct-slab",
          "summer/2z/space/wood-two-tank")


def child(root):
    os.chdir(root)
    sys.path[:0] = [os.path.join(root, p) for p in ("tests/hastub", "custom_components", "tests")]
    with contextlib.redirect_stdout(io.StringIO()):
        import stress
    combos = {c["label"]: {k: v for k, v in c.items() if k != "label"} for c in stress.sweep_combinations()}
    table = stress.load_budget_table()
    for lb in LABELS:
        stress.build_case(**combos[lb])
    print("READY", flush=True)
    for line in sys.stdin:
        lb = line.strip()
        a = stress.reference_solve()[1]
        run = stress.build_case(**combos[lb])
        ref = (a + stress.reference_solve()[1]) / 2.0
        print(json.dumps({"kernel": run["solver_kernel_ms"], "steps": run["solver_simulate_steps"],
                          "cpu": run["solve_cpu_ms"], "thread": run["solve_thread_ms"],
                          "ratio": run["solve_cpu_ms"] / ref,
                          "budget": stress.scenario_budget(lb, table)}), flush=True)


def main():
    if sys.argv[1:2] == ["--child"]:
        return child(sys.argv[2])
    ref = sys.argv[1] if len(sys.argv) > 1 else "39b77a4679"
    root = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        old = os.path.join(tmp, "old")
        subprocess.run(["git", "worktree", "add", "-q", "--detach", old, ref], check=True)
        try:
            procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--child", t],
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
                     for t in (root, old)]
            for p in procs:
                assert p.stdout.readline().strip() == "READY"

            def ask(p, lb):
                p.stdin.write(lb + "\n")
                p.stdin.flush()
                return json.loads(p.stdout.readline())
            every = []
            for lb in LABELS:
                pairs = []
                for i in range(ROUNDS):
                    order = (0, 1) if i % 2 == 0 else (1, 0)
                    got = {k: ask(procs[k], lb) for k in order}
                    pairs.append((got[0], got[1]))
                every += [x for p in pairs for x in p]
                per = sorted((n["kernel"] / n["steps"]) / (o["kernel"] / o["steps"]) for n, o in pairs)
                cpu = statistics.median(n["cpu"] / o["cpu"] for n, o in pairs)
                over = sum(n["ratio"] > n["budget"] for n, _ in pairs)
                print(f"RESULT per_step[{lb}]={statistics.median(per):.3f} [{per[0]:.2f}..{per[-1]:.2f}] ratio "
                      f"solve_cpu={cpu:.3f} steps={pairs[0][1]['steps']}->{pairs[0][0]['steps']} "
                      f"over_reference={statistics.median(o['ratio'] for _, o in pairs):.2f}->"
                      f"{statistics.median(n['ratio'] for n, _ in pairs):.2f} budget={pairs[0][0]['budget']:.2f} "
                      f"over_budget={over} of {ROUNDS}", flush=True)
            for p in procs:
                p.stdin.close()
                p.wait()
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", old], capture_output=True)
    print(f"RESULT thread_factor={sum(x['cpu'] for x in every) / sum(x['thread'] for x in every):.4f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    with open("/proc/vmstat") as fh:
        print("RESULT swapins=" + next(x.split()[1] for x in fh if x.startswith("pswpin")) + " count")


if __name__ == "__main__":
    main()
