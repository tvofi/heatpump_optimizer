STOPPED (shard 3/6, brc-pins2-3): the run was stopped by the orchestrator's STOP before any mutant verdict was recorded. Nothing below is a judgement on survivors.

Command (run from the repository root, checked out at ff5653914737eb098b188cf9931dfa50e7ae45cc):

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 3/6

N = `git merge-base origin/main ff5653914737eb098b188cf9931dfa50e7ae45cc` = a5b4956115a9a399e00bf0a157b2f22779569653.

rc: none. The process was killed by this seat after the STOP; the wrapper would have written `RC=` to the log, and it did not reach that line.

Counts:
- sites in shard 3/6: 26 of 160 (split by anchor)
- sites driven: 0
- killed: 0
- surviving: 0
- not run: 26 (none had a verdict when the run stopped)

Survivors: none recorded. Sites not run: 26 mutants over 48 files, as the log's "PIN KILLED" block states; the tool printed no per-site lines before the stop, so no site line is quoted here.

Blocking facts found at start (these are why the run cannot yield verdicts):
- baseline tests/typing_ruler.py: rc=1 failed=1 (errors did not grow, by_code[no-untyped-call] measured 2 vs recorded 0; the pinned census exited 1 under HPO_TYPING_PYTHON)
- baseline tests/guard_pins.py: rc=1 failed=1, IndexError: tuple index out of range
- baseline tests/config_flow_steps.py: rc=1 failed=2 (64s), seen in the log after the other two baselines
- baseline tests/env_drift.py: rc=0 failed=0 (401s)
- null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived every driver (this was the one null-control line printed)
- The tool printed "MUTATION TABLE INCONCLUSIVE" twice, once for typing_ruler and once for guard_pins.

Not read here: red history for the commits between main and this head (boxlint skipped it on this box, as the brief allows).

Log: run.log at the repository root (full output of the run up to the stop).
tests/mutation_ledger/: the tool wrote nothing before the stop; no ledger file is committed.
Not done: no checkpoint of a finished shard; the frozen head's repairs (905afe72cb and the tests that stop part-way) were not exercised.
