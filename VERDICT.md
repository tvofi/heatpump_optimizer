Fix review: merge e0c1f89a2d5c7ad5525599c616221c86a7bfc606

bus-nonce: 52143a0a23896ef6f1b774824e5d0215

Round 4 of this PR's reviews. This is a delta review (owner 2026-11-09) of `git diff 3d987a7f3f e0c1f89a2d` against the round 3 verdict `Fix review: blocked 3d987a7f… carry-missing: own-group` (ref `verdict/4301`). Head measured: `e0c1f89a2d5c7ad5525599c616221c86a7bfc606`, in a detached worktree. REST `pulls/4301` reads the same head.

## Findings

- Note: stale-line-numbers: `vacuous_probe.py` at this head prints `FAIL -- ... C 14` (`ev/vacuous_probe.txt`). The fourteen line reverts are answered in the body's `## Mutation proof`, but at line numbers from before the merges `f58fcbc45f`, `e0cd76f488`, `9c33758f02` and `e0c1f89a2d`. The coordinator and optimizer lines are 2 off; the config_flow lines are 1673/1675/1676 where the probe reads 1674/1677. The same body against the previous head `3d987a7f3f` prints `PASS -- ... C 0` (`ev/vacuous_probe_prevhead.txt`). The PR's production change set is the same at both heads (Evidence). The 12 non-equivalent reverts are killed again at this head (Evidence), so this is paperwork, not a vacuous site. Carry: dismissed: re-measured killed at this head; the body's numbers move again with every main merge
- Note: claim-union: `9c33758f02` hand-resolves the `MERGE-CLAIM: refused tests/golden/claimed_drift.txt` conflict on `config_flow`. It keeps a single `config_flow` line that joins this branch's claim text and main's R11-OPTIONS-FLOW-CONSOLIDATION text. The driver's instruction was to keep only this branch's lines. `config_flow` is float-free and recorded in `config_flow.json`, and CI is green at this head. Carry: dismissed: one fixture claimed once, the text is wider than the instruction and changes no fixture

## Evidence

- RESULT prior block (carry-missing: own-group): resolved by repair (a). Both own-group carries are now built as checks, and `## Forward-carry` keeps only the #4244 part 2 carry, which round 3 had already routed out of the block.
  - Freeze table per slot shape: `b84e31d0fa` adds `_rs_freeze_table` to `tests/features_inputs.py` over surface-only, flag-only and instant (`air-to-air`) slots. Each slot has a releasing arm and a zero-release arm, and the zero-release arm `==` the unconfigured install (the null control).
  - Observe/off no-write: `c0f4ffd0bb` and `082a7f7a28` add `tests/features_actuation.py`'s span, which records every hass service call for each pump_duty_mode (observe/off/control) with and without a releasing masonry slot. The no-source arm is the null control, and control writing `Heating` either way is the positive control.
- RESULT targeted mutants for the delta's checks (`ev/mut_driver.sh`, `ev/mutants.txt`):
  - Shape-specific mutants: `freeze_fields`' `active = specs(config)` filtered to `s.surface_entity` (B4), `s.flag_entity` (B5) or `s.stored` (B6). Each gives `features_inputs` rc 1 with exactly `1 of 144` failed: `FAIL 17-caller freeze table per slot shape ...`. The pre-existing "both" check survives each one, so only the new check kills it.
  - C, `_is_releasing` changed to `mean_kw >= 0.0` (zero release counts as releasing): rc 1, with the new check failing on its zero arm.
  - A, `pump_arbiter.py:1900`'s observe gate changed to `mode == "off"` (observe writes): `features_actuation` rc 1, `FAIL pump_duty_mode observe and off: a releasing room source writes nothing ...`. The recorded call is `('observe', True): [('select','select_option','Heating')]`.
  - B1 to B3 (`specs()` dropping a shape) give rc 1 by a `KeyError` at `features_inputs.py:2376`. That is a pre-existing check, so these are not attributed to the new one.
  - Every mutant was restored; `git status` is clean afterwards.
  - The room source reaches no actuator path (`pump_arbiter.py` does not import it), so the no-write row is a null-shaped property. Mutant A shows the check reads the writes.
- RESULT clean head: `ALL 144 FEATURE CHECKS (inputs) PASSED` and `ALL 206 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`ev/clean_features_*.txt`).
- RESULT renumbered line reverts: `vacuous_probe.py --spec-out`, then `mutant_run.py --spec`, on the 12 unanswered non-config_flow sites (`ev/spec_*.json`, `ev/mutrun_*.txt`).
  - Null `SURVIVED NULL` in both runs.
  - `KILLED` by `features_inputs`: coordinator.py 6239, 9750, 9770.
  - `KILLED` by `features_model`: optimizer.py 3401, 3590, 4034, 5617, 6119, 6204, 6247, 6315, 6556.
  - The two config_flow reverts are the `_flag_entity()` rows the body marks EQUIVALENT, with identical revert text.
- RESULT delta scope: the PR's own commits in the range are `b84e31d0fa`, `c0f4ffd0bb`, `082a7f7a28` (tests), `1d8b636bb4` (D6 register regenerated: C82/C83, 21 -> 22 `.storage/` files) and `dca291690b` (`features_dhw.py` closure re-record). Every other first-parent commit is a merge.
  - `--remerge-diff`: `3e4ec70114` authors only the `README.md`/`tests/entities.py` unions the body describes, and `9c33758f02` authors only the claimed_drift/config_flow.json resolution. `e0cd76f488` and the bot merges are ledger-driver resolutions.
  - The PR's sorted `-U0` `custom_components` change set against its merge base is the same at `3d987a7f3f` and at this head: 2217 lines each, empty diff (`ev/prod_changeset_diff.txt`). There is no production delta, so the review does not widen and no `--kernels` run is owed.
- RESULT merge: `git merge-tree --write-tree origin/main e0c1f89a2d` rc 0, tree `1e4629caeb` (`ev/merge_tree.txt`).
- RESULT CI: `merge_train.py classify e0c1f89a2d --pr 4301` prints `GREEN e0c1f89a2d5c7ad5525599c616221c86a7bfc606 pending: none red: none`, rc 0, on both runs (`ev/classify_1.txt`, `ev/classify_2.txt`). GitHub CI is green at this head, so the ciproxy carry was not needed. The owed-reds set is in `ev/owed_reds.txt`; no red is owed an answer.
- RESULT paperwork: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched (three-dot diff empty).
- RESULT D12: the rows round 3 held open (observe/off no-write; the surface-only, flag-only and instant freeze rows with a zero-release null arm) are tested at this head. No other reachable row moved in the delta.
- Not re-derived: the architecture score, `stress.py` figures and the body's 4264-leaf union figure. The delta does not move them.
