STOPPED: VERDICT: INCOMPLETE (stopped). brc-pins2-1, shard 1/6, tree ff5653914737eb098b188cf9931dfa50e7ae45cc.

Command: python3 tests/mutation_table.py --scope changed --base <N> --pin-killed --shard 1/6
(N = git merge-base origin/main ff5653914737eb098b188cf9931dfa50e7ae45cc)
rc: none. The run was ended by the STOP in the seat inbox before the script printed its rc line.

Result: 0 sites driven, 0 killed, 0 surviving. Every site is not run.

The script refused to produce a verdict. It printed MUTATION TABLE INCONCLUSIVE three times, because the baseline is red before any mutant runs:
- tests/typing_ruler.py: rc=1 failed=1. errors did not grow (recorded 0, measured 2); by_code[no-untyped-call] did not grow (recorded 0, measured 2); the pinned census exited 1 under HPO_TYPING_PYTHON.
- tests/guard_pins.py: rc=1 failed=1. IndexError: tuple index out of range.
- tests/config_flow_steps.py: rc=1 failed=2. An install from the full initial walk reloads ['building'] where no untouched page should reload; the null control reloads ['tuning', 'building'].

Baselines that passed: tests/env_drift.py rc=0 failed=0. Null control comfort_band.py:82 NULL_COMMENT survived every driver, as expected for a comment.

The STOP message from the shard-4 seat says the same tree is red at the start in typing_ruler.py and guard_pins.py, so no shard can drive a site. This seat agrees with that reading. No judgement on survivors, since there are none.

No files under tests/mutation_ledger/ were written. git status was clean at the stop.

Full log: full.log beside this file (paths rewritten to ~ and <tmp>).
