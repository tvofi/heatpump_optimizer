Fix review: merge 08ea2f7480c9572564324ce0c0241df91cd7c6c5

bus-nonce: rev4038-1796253209
pending-ci: gate

## Evidence

Round 1 (first review). Test-only diff: `tests/guard_pins.py`, 16 mutation-ledger rows and the delivery row; no `custom_components/` change.

- RESULT mutation proof: each of the nine killed anchors' mutants, applied by hand to a head worktree, reddens `tests/guard_pins.py` (rc=1) on its own `R11-D3-mutant-survivors <hash>` check: b65ba388, dd84d80c, 03186ecd, e00915fb (both sites; the `margin < 0.0` site also reddens `R11-D3-PINS-fabric c7054b2e`), 4fdd8846, 4f3bbbac, 6428a6b2 (ev/mutants_by_hand.txt). 0486e863, 440ee7e3 and dd84d80c were also re-run through `mutation_table.py --anchor ... --scripts tests/guard_pins.py`: each prints `killed by tests/guard_pins.py`, `PIN RE-VERIFICATION: 1 reproduced`.
- RESULT null control: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 396 GUARD PIN CHECKS PASSED` at the head and `ALL 387` at 7c9ffb60.
- RESULT figures: `python3 tests/mutation_table.py` prints `1098 unpinned site(s) of 8742 candidate sites, 1115 at the ratchet base 7c9ffb60` at the head and 1115 at 7c9ffb60. `tests/closure.py select` prints `MODE: SCOPED -- 3 script(s) run, 35 scoped out`. The nightly survivor set, re-derived from the four job logs by the body's rule (deduplicated `UNPINNED ... -- lives`), is 40 sites, 16 in optimizer/coordinator/thermal_model/dhw_planner/sensor, none in sysid (ev/nightly_survivors.txt). Each of those 16 has a row in the diff, so the class is closed.
- RESULT triage rows: bafde796 (`[:n_steps]` slice then concat of zeros(0)), 5b813303 (`_step_wood_refused` reset to 0.0 at line 4007 before the branch; at equality the write is 0.0 and `dT_wood` keeps its value) and d7923b87 (a trailing `return None`) were checked against source and are equivalent. fc97300a, b8ab8111, d5301036 and 8291ce8c (`gap`) were read as the body argues them and not re-run.
- RESULT merge: `git merge-tree --write-tree origin/main 08ea2f74` exits 0. VERSION, the manifest, RELEASE_NOTES, golden files and budgets are untouched. Roles are unchanged between the merge base and origin/main.
- RESULT CI: `merge_train.py classify 08ea2f74 --pr 4038` printed `WAIT 08ea2f7480c9572564324ce0c0241df91cd7c6c5 pending: gate red: none` on every run from 23:21 to 23:52 UTC. That is about 30 minutes of WAIT, so this verdict is returned with `pending-ci: gate`. No red was seen at this head.
