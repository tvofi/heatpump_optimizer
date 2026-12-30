STOPPED
VERDICT: INCOMPLETE (stopped)

Job: brc-pins2-5 (shard 5/6 of the mutation table, changed-scope, head ff5653914737eb098b188cf9931dfa50e7ae45cc, N = a5b4956115a9a399e00bf0a157b2f22779569653).

Command:
    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 5/6

rc: not recorded. The run was stopped by the orchestrator's STOP order and killed by hand while still running, so the process has no exit code. The log has no rc= line.

Result: the run refused to drive any site.
- Sites driven: 0
- Killed: 0
- Surviving: 0
- Not run: all sites in shard 5/6 (count not produced by the tool before the stop)

Why it refused: the baseline is red before any mutant runs. The tool printed MUTATION TABLE INCONCLUSIVE three times, for:
- tests/typing_ruler.py: rc=1 failed=1. Errors grew by 2 (recorded 0, measured 2); no-untyped-call grew by 2; the pinned census exited 1 under HPO_TYPING_PYTHON=/opt/hpo/venv-ha/bin/python.
- tests/guard_pins.py: rc=1 failed=1, IndexError: tuple index out of range.
- tests/config_flow_steps.py: rc=1 failed=2. An install from the full initial walk reloads ['building'] where no untouched page should reload; the null control reloads ['tuning', 'building'].

The earlier shard-4 STOP note from the orchestrator recorded the same two suites (typing_ruler.py, guard_pins.py) red at start on this tree.

Survivors: none reported. The one survival line in the log is the tool's null control, not a mutant verdict:
    null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived every driver

Ledger: tests/mutation_ledger/ has no changes; the tool wrote nothing there.

Baselines that passed: tests/env_drift.py rc=0 failed=0 (372s).

Full log: brc-pins2-5.log at the root of this ref.
