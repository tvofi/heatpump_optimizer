Fix review: blocked a7f26bbb2ab45e8c999dbd92d46285e34a7c87c5 class-open: UnflaggedCharge episode across async_learn_dynamics freeze paths: a Sample.PLANT-frozen interval inside the episode is skipped before step() and an away freeze releases then discards the held falls, so a real 4 K draw books 0.383 or 0.000 kWh where the unmetered learner books 0.928
bus-nonce: 233bdd418739dcd8b165eef91cec7fa1

Round: 2 (round 1: blocked at 26e3493404, verdict probe/rev-4173-e88b4637, refused by push-verdict on a carry marker). This round is its delta: `review_carry.py 26e3493404 a7f26bbb2a` prints CARRY (main merges only); the delta touches no `dhw_learning.py`, `heat_energy.py` or `coordinator.py` line of this PR, so round 1's block is re-measured, not resolved.

## Block

- class-open (re-measured at this head): `DhwProfileLearner.async_learn_dynamics` returns on a `Sample.PLANT` freeze (`if frozen: return frozen`) before `self.unflagged.step(...)`, so the frozen interval's rise enters `_share`'s `rise_k` while its counter heat never enters `heat_kwh`; and on an away (`Sample.TANK_DRAW`) freeze `step()` releases the held falls and `if occupied: return occupied` discards them. Real 4 K draw (`_uf_trace` draw arm): PLANT freeze at sample 3/4/5 books 0.3832/0.3832/0.3846 kWh metered against 0.928 unmetered (the null control); away at 4 books 0.000 against 0.928. `_uf_edges["frozen"]` runs only the dip arm, where 0.0 is right for any implementation, so no check pins this. Clears when every early return and freeze inside an open episode releases-and-learns (or keeps-and-counts) the episode, with the draw arm pinned under a PLANT and an away freeze against the unmetered booking. Carry: R11-RECUT-dhw-charge-heat

## Notes

Note: raise-justification: the dispatch says this PR raises a budget; the three-dot diff of `tests/structure_budgets.json` lowers `class_excess_loc` (16950 -> 16859) and moves `recorded_at` only, no `*_budgets.json` leaf rises, so no `## Raise justification` or `Architecture score: dS` line is owed; the body's `dS +0.0000 NULL` was not re-run. Carry: dismissed: no raise in the diff
Note: stale-body: `## Figures` cites `ALL 38 FEATURE CHECKS (inputs)`; this head prints 53. Carry: dismissed: paperwork, the fixer re-takes the body with the block's repair

## Evidence

- Head: `gh pr view 4173 --json headRefOid` = a7f26bbb2ab45e8c999dbd92d46285e34a7c87c5, measured in a detached worktree at it.
- Roles current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty.
- CI: `merge_train.py classify HEAD --pr 4173` -> `GREEN HEAD pending: none red: none`. No owed red.
- Merge: `git merge-tree --write-tree origin/main HEAD` rc 0.
- Freeze probe (reviewer-built in round 1, not the finder's or the fixer's): `ev/freeze_probe_tail.py` appended to the first 1010 lines of `tests/features_inputs.py`; `ev/freeze_probe.out` identical to round 1's. Clean draw arm: metered 0.928 == unmetered 0.928.
- Finder's harness at head, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D2/s3/m5_tankfall.py`: unplanned_max 3.0160, draw_then_charge_max 3.0160, inputs_equal True (flat by design, no counter).
- Companion `r11_dhw_unflagged_charge_heat.py` at head: learner_takes_heat=True, unplanned_counter_max 0.0000, draw_then_charge_counter_min 0.9280, planned 0.0000, none_min 0.9280, coarse_min 0.9280; matches the body. Base end not re-taken (round 1: the landed harness reads `standby`, absent at base).
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 53 FEATURE CHECKS (inputs) PASSED`.
- Mutation: round 1's targeted mutants (coordinator hand-off revert killed by features_inputs; summary-key reverts killed by features_model and guard_pins) not re-run: the production lines are unchanged in the delta. Heavy `mutation` lane cited from CI (green).
- VERSION, manifest version, RELEASE_NOTES heading, both claim files untouched (three-dot).
