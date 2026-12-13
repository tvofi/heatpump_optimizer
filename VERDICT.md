Fix review: blocked ddf65e5611b0dde22ac271748b962b1160fdf94e code-red: tests / typing is red on a code defect at the head: dhw_planner.py:1031 reads self.config.clamp_planned_levels, which the _PlannerConfig protocol (dhw_planner.py:358) does not declare (mypy attr-defined, recorded 0 measured 1)

bus-nonce: 72aa45b09289708517e8c919c4866093

Round: 1 (first review of #4276).

## Block

- `tests / typing` (in `merge_train.py owed-reds`) concluded failure at ddf65e5611b0dde22ac271748b962b1160fdf94e (job 151079827601): `FAIL errors did not grow [recorded 0, measured 1 (+1)]`, `FAIL by_code[attr-defined] did not grow`, by_module `dhw_planner.py 1`. Reproduced here with the pinned toolchain (`tests/requirements-typing.txt`, mypy 2.4.1): `tests/typing_ruler.py --mypy` rc=1, same two FAILs (ev/typing_ruler_head.log). Cause: the diff's `run_levels(p_max, params.min_electrical_power, self.config.clamp_planned_levels, run_caps, off_steps)` in `DhwPlanner._build_dhw_requirements` reads an attribute the planner's config type `_PlannerConfig` (a Protocol declaring only `pv_export_price`) does not carry. Control: adding `@property def clamp_planned_levels(self) -> bool: ...` to `_PlannerConfig` alone turns the ruler to `ALL 9 typing-ruler checks PASSED` rc=0 (ev/typing_ruler_protocol_control.log), reverted after. The head is red on a required check, so no merge verdict can carry (C8); the body's `## Red checks` names only `tests / mutation`. Fix: declare the attribute on the protocol (or pass the flag in as an argument), then re-run the ruler.
- Same file set, `custom_components/`: `optimizer.py:433`'s new `_dhw_build` docstring cites `dhw_planner._dhw_run_levels`, which does not exist; the function is `dhw_charges.run_levels` (`grep -n _dhw_run_levels custom_components/heatpump_optimizer/*.py` returns only that docstring line). A note on `custom_components/` blocks (fix-review.md C5 line); fix it in the same push.

## Evidence

- Head: PR head re-read via REST at verdict time = ddf65e5611b0dde22ac271748b962b1160fdf94e (ev/HEAD.txt). Review scope full, first round.
- Step 1 mutation proof, re-run here: `coordinator.py:9075` reverted to `floor = CAPACITY_FLOOR_FRACTION * p_max` -> `env PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d12_clamped_floor.py block` rc=1, `3 of 36 CLAMPED SPANS FAILED` (env-unit, env-solve, env-wire rows; ev/block_arm_mutant_9075.log). Unmutated head: `ALL 36 CLAMPED SPANS PASSED` rc=0 in 55 s (ev/block_arm_head.tail.log). Restored, tree clean.
- Round-note probe: `vacuous_probe.py --head HEAD --base 3a96a018 --body <PR body>` -> `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (7 line revert(s), 0 hand-owed)`.
- Step 5: `git diff <merge-base>...HEAD -- VERSION manifest.json RELEASE_NOTES.md` empty; both claim files byte-identical.
- Step 13: `git merge-tree --write-tree origin/main ddf65e5611b0dde22ac271748b962b1160fdf94e` rc=0, no conflict.
- CI at render and at verdict: `tests / typing` failure, `tests / mutation` failure (the body's predicted pin lane, named in `## Red checks`), `gate` failure; fast, closures, coverage, browser, replay, mutation-pins, env-matrix, instrument-self-tests in progress. `merge_train.py classify ... --pr 4276` printed `WAIT ddf65e5611b0dde22ac271748b962b1160fdf94e pending: gate red: none` (rc 3) twice; the typing red is concluded on the check-runs API and reproduced locally, so the verdict does not wait on the remaining lanes.
- Not re-derived this round (left for the next round, after the fix): the finder's matrix figures (`clamped_caps_matrix.py`, wall-clock priced), the dhw-one0 kWh table, the D12 matrix rows beyond the three env rows exercised by the mutant above, and the structure/archscore figures.
