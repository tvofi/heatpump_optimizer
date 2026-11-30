Fix review: merge 70ae6343f908b9a9e1bab76ff6583ae2ea87b09a

bus-nonce: 734ab14cab6e4004435de829aaab4491
pending-ci: gate

## Round

Round 7 on #3933 (earlier verdicts: merge 7c18ebb557, merge 8db54b12cb, blocked d70f2ef0fa, blocked 9e745e558d, merge d0533a3744, blocked 0b3ed12155). The re-cut threshold (fourth round) was passed long ago, and the orchestrator has not ordered a re-cut. This is a delta review against the blocked head `0b3ed121557e82610a57abe2d3979d6921d5b0e9` (fix-review.md step 12). `review_carry.py d0533a3744 70ae6343f9` prints `FRESH-REVIEW` (`ev/review_carry.out`), so the earlier merge verdict does not carry.

## Delta

The PR's own three-dot diff changed in five paths between `0b3ed12155` and this head (`ev/delta_files.txt`): `pump_arbiter.py`, `tests/features_surface.py`, `tests/structure_budgets.json`, `tests/closures.json`, and the deletion of the `_served.RETURN_DEL.416d90ef` pin. The production change (`2cbaa6cc09`, `338656da88`) takes the sweep's hot-water stand-down out of `_share` and puts it into `_served`, as `duty if _sweep_tank_cold(inp) else _share(...)`. It also folds `_experiment_duty` to one expression.

- Prior finding (blocked `0b3ed12155`, features-crash: `_share` read `inp.state` through `_sweep_tank_cold`): resolved. At this head `_share` reads only `inp.plan`, `inp.mode`, `inp.disinfecting` and `inp.config`. The `R10-PROD-RESIDUE-PINS` block, run with `features_block.py` at this head, passes the three `_rp2_share` (#2365) checks that crashed before (`ev/residue_pins_block.out`, lines 5-7).
- Equivalence: `_served` is `_share`'s only caller in `custom_components/` (`pump_arbiter.py:1981` and `:2020`, both through `_served`). At `0b3ed12155`, `_share` returned `duty` whenever `_sweep_tank_cold` held, and `_without_block` then applied. `_served` now applies the same order: frost hold first, then the stand-down, then `_without_block`. The served duty is unchanged on every input. No widening is owed: the delta puts no reviewed functionality at a risk CI would not detect.

## Evidence

- RESULT mutation `_served` stand-down dropped (`duty if _sweep_tank_cold(inp) else _share(...)` turned to `_share(...)`): `tests/features_surface.py` exit 1, 2 of 113 failed. The failures are the sweep-night hot-water check and the new `_served`/`_share` leg check (`ev/surface_mut_served.out`). Restored.
- RESULT mutation `_experiment_duty`'s `"dhw" if _sweep_tank_cold(inp) else` dropped: exit 1, 3 of 113 failed (`ev/surface_mut_expduty.out`). Restored.
- RESULT unmutated `PYTHONPATH=tests/hastub python3 tests/features_surface.py` at this head: `ALL 113 FEATURE CHECKS (surface) PASSED` (`ev/surface_head.out`).
- RESULT `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`ev/structure.out`). Against the current merge base `908956ba3c`, `module_excess_loc` goes 21419 -> 21804 (+385), `class_excess_loc` 17091 -> 17075 and `max_class_loc` 7658 -> 7644. That is the same own movement the body states against `7a9d34db47`: +385, -16 and -14.
- RESULT the delta's own budget move, `module_excess_loc` -1, is earned by the change. `338656da88` removes one line of `pump_arbiter.py` (`_served` folded to one expression), and nothing else in that commit moves the row.
- RESULT `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/freeze.out`).
- RESULT `python3 tools/audit/archscore/score.py --diff 908956ba3c 70ae6343f9`: `Architecture score: dS +0.0006 IMPROVES` (`ev/archscore.out`). This matches the body's figure, which was taken at the earlier merge base `7a9d34db47`.
- RESULT `git merge-tree --write-tree origin/main 70ae6343f9`: rc 0, no conflict (`ev/merge_tree.out`).
- RESULT `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` are untouched three-dot (`ev/version_claims.txt`). No golden fixture is in the diff, so `env_drift.py --all` has nothing to compare and was not run.
- RESULT forward-carries: the `R11-ARBITER-PLANT` and `R11-OUTSIDE-HONEST-DHW-RUNS` items are both in `dev/programme/rosters/wave-r11-groups.json` on origin/main, each with its control. Those controls are `_map_inputs`'s two floor paths, and the `draw_then_charge` arm with a re-measure instruction. `carry_audit` at the head: 3 items routed, 0 unrouted. The third item is dismissed because the owner's bundle is not in the tree.
- RESULT role contracts: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contracts are current.
- Not re-run: the full `tests/features.py` and the mutation table. These are CI's heavy runs (`tests / fast`, `tests / mutation`), cited, not repeated (fix-review.md step 11). The `features_block.py --emit-prelude` for the residue-pins block did not finish within 230 s. The block run with the partial prelude reached and passed the #2365 checks, then stopped later on `NameError: _DOMAIN`, a missing prelude binding, not a check failure.
- The fix's harness is the part B block plus `tests/features_surface.py`, and the earlier reviewer's `ev/flat_starve.py` and `ev/abort_starve.py`. Those were re-run in round 5 (merge at `d0533a3744`). The delta touches neither `sysid.py` nor `draw_range.py`, so their measurements stand.
- CI at this head: `merge_train.py classify` printed WAIT from 08:27 to 08:56 UTC, last line `WAIT 70ae6343f908b9a9e1bab76ff6583ae2ea87b09a pending: gate red: none` (`ev/classify.log`). At the cutoff `prelude` had passed and the required lanes were still queued (`ev/checks_at_cutoff.txt`). The relay posts this verdict only once CI is GREEN at this head.

## Notes

- Note: stale-figure: the body's `## Figures` says `ALL 101 FEATURE CHECKS (surface) PASSED` at this head, and this head prints `ALL 113 FEATURE CHECKS (surface) PASSED`; paperwork, not a block. Carry: dismissed: body figure only, no code or later stage depends on it

## Findings

none
