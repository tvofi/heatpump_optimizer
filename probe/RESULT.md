Stand-in: headers 0, replay 1 at 6dffabea80855e1c460fd10e641a7ef639ef719c

Stand-in for #5048 on a timed box. Verdict: headers green; replay red on both runs, the same single check.

## Setup
- Tree 6dffabea80855e1c460fd10e641a7ef639ef719c, full history.
- CPU: Intel(R) Xeon(R) Processor @ 2.10GHz (lscpu model name).
- host_probe: 23.273 s before the runs, 24.659 s after (fixed-work checksum 173938904679337691, identical).
- fast-job step, harness_headers: Python 3.14 venv with --require-hashes pins from tests/requirements-ci.txt, PYTHONPATH=tests/hastub, OMP/OPENBLAS/MKL_NUM_THREADS=1, run under `tests/gate_lock.py auto-lease` (needs-lease = lease).
- replay-job step, tests/replay.py: Python 3.13 venv with the same pins, PYTHONPATH=tests/hastub.

## 1. harness_headers (logs: probe/headers.log)
- Exit status: 0.
- Count line: `ALL 120 HARNESS HEADER CHECKS PASSED`.
- Frontier CPU line (dev/audit/rounds/round4/D7/sysid_estimator_frontier.py): `cpu=166.9s of the 480s bound`, exits 0, costs at most 50% of its bound.

## 2. replay (logs: probe/replay-run1.log, probe/replay2.log)
- Run 1 exit 1, run 2 exit 1.
- Both: `1 of 234 replay checks FAILED`.
- The single failure in both runs: `FAIL synthetic-dhw-only.json: cycle_cost`, offenders cpu_ratio over budget (2.903 run 1, 2.97 run 2, budget 2.708) and loop_cpu_ratio over budget (0.2062 run 1, 0.2147 run 2, budget 0.1838).
- The same file was flagged in-run as a CPU spike and re-measured (`confirming with 1x re-measure`), and the re-measure stayed over budget in both runs.
- Other `cost {` lines (run 1 / run 2): cpu_ratio of the first scenario 719.8 / 751.3 (16 cycles, 1124.5 s / 1137.6 s, the long install scenario); the remaining scenarios sit in the 2.9–6.3 cpu_ratio range, with the injected "cpu doubled" arm at 6.05 / 6.30.
- `lane wall time within the pull-request replay job's headroom`: ok in both runs.

## Not done
- The replay job's second step (`tools/replay/install_replay.py --self-test`) was not run; the brief names only tests/replay.py.
- Nothing changed, nothing raised.

Logs have home and temp paths replaced by <home> and <tmp>.
