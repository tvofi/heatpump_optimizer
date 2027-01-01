Fix review: merge 6752fa39441151e440d574f1f1e9e590e5bd1187

Round 2, on the delta `git diff 4ee90bafc7b8 6752fa394411`. Round 1's one finding, stale-pins, is settled. Base 1af297f6c854, main fb1038e395e2.

## 1. The delta

Every path it touches is under `tests/mutation_ledger/killed_by/`: eight files deleted, nine added. No production, budget, golden, claim or version file differs. `git merge-tree --write-tree origin/main 6752fa39...` exits 0.

## 2. The ledger

Each of the eight deleted rows names a line that occurs 0 times in its file at the head.

`tests/mutation_table.py --scope changed --base <merge base> --max 0`:

| tree | result |
|---|---|
| round 1's head 4ee90bafc7b8 (control) | rc 1, refused, the eight stale rows |
| 6752fa394411 | rc 0, `the ledger agrees with the deterministic inventory`, 0 unpinned |
| 6752fa394411 merged with main | rc 0, the same |

The nine added rows, each driven alone with `--anchor <row> --scripts <its recorded script>`. In all nine the script's baseline is rc 0 with 0 failed, and the tool prints `1 reproduced`:

| row | killed by |
|---|---|
| `dhw_planner.py:hot_water_gaps CLAMP_DROP 4326ba1a` | `tests/guard_pins.py` |
| `dhw_planner.py:hot_water_gaps CMP_BOUND 4326ba1a` | `tests/guard_pins.py` |
| `dhw_planner.py:hot_water_gaps RETURN_DEL 4326ba1a` | `tests/typing_ruler.py` |
| `runs.py:running_share CLAMP_DROP f1bedf0a` | `tests/features_plan.py` |
| `runs.py:running_share RETURN_DEL c68e39b8` | `tests/typing_ruler.py` |
| `setup_history.py:_kept BOOLOP 3f8745d5` | `tests/setup_check.py` |
| `setup_history.py:_kept RETURN_DEL d78a0d21` | `tests/setup_check.py` |
| `valve_store.py:wood_share RETURN_DEL 121496e6` | `tests/typing_ruler.py` |
| `zone_solver.py:_binding RETURN_DEL 388053dd` | `tests/guard_pins.py` |

## 3. mypy

`tests/typing_ruler.py --mypy`, Python 3.14, each lock installed with `--require-hashes`:

| tree | main's pins (numpy 2.5.5, scipy-stubs 1.18.1.1) | #5056's (2.6.0, 1.18.1.3) |
|---|---|---|
| 6752fa394411 | 0 errors, 51 s | 0 errors, 1223 s |
| merged with main | 0 errors, 41 s | 0 errors, 1166 s |

The times were taken with three other runs on a four-core box.

## 4. BODY.md and TITLE.txt

Beside this file. `node tools/policy/policy_lint.mjs --pr-body`: 0 errors. The red history was not read here: boxlint prints it UNCHECKED. The mypy count without the change (7 errors under the bumped pins) is round 1's measurement, not repeated.

## Notes

Note: typing-pins: three RETURN_DEL rows record `tests/typing_ruler.py`, which checks a mutant only where `HPO_TYPING_PYTHON` names an interpreter with the typing lock. No workflow sets it, so CI's mutation lanes skip that driver and cannot re-verify these rows. This is the ledger's existing practice, not new here: 352 rows on main name that script. The behaviour is still checked: the older drivers still go red on the same mutants, `tests/guard_pins.py` for `wood_share` and `tests/manual_plan.py` for `hot_water_gaps` (baseline and null control green for both), and `tests/features.py` for `running_share` (mutant red, baseline green; its null control was stopped unfinished).
Carry: dismissed: existing ledger practice on main

Note: box-environment: in this box the preinstalled typing interpreter reads 29 errors in four files this change does not touch, on the unmodified head. The three typing rows driven with it gave no verdict. They were driven again with an environment built from main's lock, where the baseline is 0, and that is the run recorded above. Cause not looked for.
Carry: dismissed: a fault of this box's image

Note: typing-job-time: mypy under #5056's pins is still 20 to 30 times slower than under main's. Round 1 read 13 min 54 s for CI's typing job against its limit of 15 min, so it may time out after this lands.
Carry: #5056
