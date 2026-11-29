Fix review: merge 61de925b2d06005896c039a305d37d10d96c401a

bus-nonce: 4f03a8fdbd9d7baed2de55c5a48d0474
pending-ci: gate

Round 1 (first review; no earlier reviewed head). Reviewed at head 61de925b2d06005896c039a305d37d10d96c401a, merge base b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba.

## Evidence

- Head: the live branch tip read `61de925b2d06005896c039a305d37d10d96c401a` at verdict time (git ls-remote). `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role contract is current. `git merge-tree --write-tree origin/main <head>` exits 0 against origin/main 1059c04a8b, so there is no conflict.
- Scope of the diff: three production files changed only in docstrings and one comment (presets.py, setpoint_check.py, thermal_model.py), new checks in tests/entities.py and tests/config_flow_steps.py, a structure re-record, and the delivery row. VERSION, the manifest, RELEASE_NOTES.md, tests/golden/ and both claim files are byte-identical to the merge base, so step 5 holds. No executable production line moved, so no fixture can drift. I did not run env_drift.py --all for that reason.
- Mutation proof (step 1), re-run here in detached worktrees at the head under PYTHONPATH=tests/hastub. At this head the unmutated suite reads 3 of 2807 failing (the features.py freeze, see Red checks). Each mutant's failures beyond those 3:
  - m1: narrative.py reverted from dabc6d30af. Fails "no dhw_preheat sentence claims a price and no dhw_window sentence claims the present, in any language".
  - m2: the rain description reverted in strings.json only. Fails the rain-rate check and the en.json parity check.
  - m3: `precipitation > 0.0`. Fails the rain-rate check and "the rain-rate check refuses a text that names other rates".
  - m4: `/ 1.0`. Fails the same two checks.
  - m5: `len(prices) < 3`. Fails "the no-prices message's step count is the run's own minimum" (runs={3: None, 4: None}).
  - m6: the preview built with _prefill_schema. config_flow_steps.py reads 9 of 731 failing, the new check included.
  - All six agree with the body.
- My own mutants:
  - m7: the rain description reverted consistently in all four files (strings.json and translations/en, sv, de). Only the new rain-rate check fails, and parity stays green, so the new pin covers the case the base could not catch.
  - m8: the device_prefill error re-render built with _prefill_schema. Fails the existing "the setup pre-fill page posts no after_save" check, so the step's second rendered form is covered too.
- Null control at the base (step 3): merge base b0a4ae22, with the narrative revert, the four-file rain revert and `< 3` applied together, reads 3 of 2801 failing. Those are the same 3 inherited freeze checks and nothing else. So at the base all three defects survive tests/entities.py, and at the head m1, m5 and m7 each fail.
- Unmutated head: tests/config_flow_steps.py reads ALL 731 checks PASSED. tests/entities.py reads 3 of 2807 failing, all three in the features.py freeze block.
- Figures (step 8): the body's 2800 and 2794 were taken on merge base ac9045c2. At this head's base b0a4ae22 I re-derived 2807 at the head and 2801 at the base, the same difference of 6 new checks. The mutant failure counts match the body once the inherited 3 are taken out.
- Structure (step 14): tests/structure.py at the head prints STRUCTURE RATCHET PASSED, with class_excess_loc=17190 and module_excess_loc=21589. With thermal_model.py restored to the merge base it prints 17191 and 21590 and fails both. So the move down by one is earned by the shortened comment, not by the instrument. arch-score is success in CI; I did not re-run it.
- Class (step 6): each carry names a single site, so these are one-seam items. A rule returning nothing means a one-seam class; I did not read that as compliance. The open sibling I found:
  - The same "fewer than four electricity price steps" sentence in simulate_plan_no_prices, guarded at coordinator.py:11132.
  - Its bound is already pinned behaviourally by features.py's "a what-if needs four priced quarters: three answer no_prices, four do not".
  - The carry does not name it.
- Docstrings: I checked each one against the code it describes.
  - preset_from_config reads structure, era, foundation, heated area, and the upper and lower emitters from answers.
  - setpoint_check._space sets only space_setpoint_unreadable.
  - pump_arbiter documents that it writes the space set-point.
  - In the rain docstring, "in proportion between" matches `min(p/2, 1)` above 0.1, which the new check pins at the midpoint.
- Step 16 does not apply: the diff adds no refusal on an actuator write. Forward-carry: the body names none, and the PR settles all five of the group's carries.

## Red checks

- `gate` and `tests / fast (3.14, 1/4)` (owed set: gate and tests / fast (3.14)). These are inherited and not caused by this branch.
  - The failing checks are tests/entities.py's features.py freeze: "tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records", plus its two null controls.
  - Both numbers are main's own at b0a4ae22. This diff touches neither tests/features.py nor its manifest.
  - Main re-recorded the manifest at 105273 in 0c60d03229, landed by #3946 (1059c04a8b). The head merges cleanly with that main, so the red clears once main is merged, with no fixer work.
  - classify reads `RED 61de925b2d06005896c039a305d37d10d96c401a pending: none red: gate`, hence the pending-ci line above.
  - The body's "## Red checks: none" predates this re-run. That is paperwork for the inherited red, and no answer is owed by this branch.

## Findings

- Follow-up: the no-prices step-count pin reads the count from the English strings.json message only. A sv or de message stating another count would not fail it. Today sv says "fyra" and de says "vier", both correct. Carry: dismissed: the carry names the run_optimization sentence, which the pin holds; the translations are correct at this head and are translations of the pinned source.

## Notes

- Note: stale-body: the body's figures and its "## Red checks: none" were taken at merge base ac9045c2 before the 01:02 re-run; at this head the counts are 2807 and 2801, and the gate is red on the inherited freeze answered above.
