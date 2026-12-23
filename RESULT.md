head=ac2eec04b10bfed7b1deb2d5ae143d806c7b79a0
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=f0f36222c7bcd8e9c6fc77081d44ac845ddab53c
run.sh rc=n/a MODE: not captured (gate stopped by STOP before its MODE line was read)
selftests rc=n/a 18 of 137 replay steps finished rc=0 before STOP (no failures among them); replay stopped, not complete
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0 (owed-reds rc=0, printed only)
VERDICT: SETUP-REFUSED (withdrawn, covered by the batch)

## replay summary
rc=0      0s launch
rc=0      0s scope
rc=0    224s policy-lint-mutants
rc=0      1s fragment-check
rc=0      0s lane-skip-decision
rc=0      0s probe-bridge
rc=0      2s plan-public
rc=0     16s outside-intake
rc=0      1s bottleneck-alert
rc=0      4s scorecard
rc=0      2s toolchain
rc=0      0s replay_draws
rc=0     55s round-metrics
rc=0      2s token-ledger
rc=0      3s session-yield
rc=0      4s plant-recall
rc=0      2s finder-overlap
rc=0     92s owner-only-launcher

## last 60 lines of gate log
lane count: nproc=4 as the environment answers it, nproc=4 with OMP_NUM_THREADS and OMP_THREAD_LIMIT unset (OMP_NUM_THREADS=''); lanes = min(that, 3)

########## environment ##########
  python   3.14.7 (linux)
  cpu      Intel(R) Xeon(R) Processor @ 2.10GHz
  blas     Haswell
  stack    numpy 2.5.5, scipy 1.18.1
########## scoped gate ##########
  MODE: FULL -- every test script runs, nothing is scoped out.
  reason: tests/closure.py changes the gate itself, so every closure is suspect

########## 3 lanes in parallel: units golden e2e ##########
  [09:43:53] start  python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
  [09:43:53] start  python3 tests/validate.py
  [09:43:53] start  python3 tests/env_drift.py --all 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
  [09:43:53] ok     python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0 (0s)
  [09:43:53] start  python3 tests/closure.py selftest
  [09:43:57] ok     python3 tests/closure.py selftest (4s)
  [09:43:57] start  python3 tests/features.py
  [09:44:27] ok     python3 tests/validate.py (34s)
  [09:44:27] start  python3 tests/edge.py
  [09:45:25] ok     python3 tests/edge.py (58s)
  [09:45:26] start  python3 tests/backtest.py
  [09:47:10] ok     python3 tests/backtest.py (105s)
  [09:47:10] start  python3 tests/boost_drift_replay.py
  [09:50:15] ok     python3 tests/env_drift.py --all 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0 (382s)
  [09:50:15] start  python3 tests/arch_score.py
  [09:52:30] ok     python3 tests/boost_drift_replay.py (320s)
  [09:52:30] start  python3 tests/optimality.py

########## alone on the box: stress, then harness_headers ##########
  [09:54:00] start  python3 tests/stress.py
rm: cannot remove '/tmp/hpo-gate-4iUXRM': Directory not empty
RC=143

TOKENS input_tokens=84 output_tokens=24059 cache_creation_input_tokens=80279 cache_read_input_tokens=3072640 turns=42
METER started=2026-12-23T09:38:57Z finished=2026-12-23T09:54:12Z wall_s=915 logs_bytes=94059 model=claude-haiku-5-5
