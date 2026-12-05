Fix review: blocked 906ea2f3c48e77e3ce27dc8b7e92282b531a9695 mutation-vacuous: 5 mutants on lines this PR adds survive features.py, features_surface.py and manual_plan.py (dhw_schedule.py:183 reason, dhw_schedule.py:189 token, quiet_windows.py:683 kind, quiet_windows.py:689 day, services.py:490 wood key)

bus-nonce: f691ded3d0513ccb6081fa5122d3fabd

## Block

Round 1 (first review of this PR; no --reviewed-head).

The #3798 fix states that each window refusal is worded by the rule the text broke, filled only with the user's own text, and that each wood and overlap refusal has a key of its own. Five single-line mutants of that production code survive every driver that reads those lines. Each turns a translated refusal wrong or puts English back into it. I applied each one by itself in a separate worktree at the head (`ev/drive.py`, `ev/lane.sh`) and restored it afterwards:

- `dhw_schedule.py:183` `reason="invalid_minute"` -> `reason="invalid_hour"`: a bad minute is now worded as a bad hour. SURVIVED tests/features.py (rc=0), tests/features_surface.py and tests/manual_plan.py. Only `windows_invalid_hour` is driven end to end. No test parses a bad minute, a bad time, an empty or one-sided range, or a selector without a range, and then reads `err.reason`. The census refuses only a reason with no catalogue key, never a wrong key that exists.
- `dhw_schedule.py:189` `token=token` -> `token=f"Invalid hour in '{token}'"`: the English message is spliced back into `{token}` in sv and de, which is exactly #3798. SURVIVED the same three. `_et_check` compares placeholder names, never their values. The except-bound-name census reads only services.py, so a splice at the raise site in dhw_schedule.py is invisible to it.
- `quiet_windows.py:683` `("silent", windows_for_day(s_weekly, ...))` -> `("hot_water", ...)`: an off window that overlaps a silent window is refused with the hot-water wording. SURVIVED the same three. Only `quiet_windows_overlap_hot_water` is driven. `quiet_windows_overlap_silent` appears only in `_ET_KEYS`, and no check reads `Overlap.kind`.
- `quiet_windows.py:689` `Overlap(..., format_day_selector([day]), _DAY_NAMES[day])` -> `_DAY_NAMES[day], _DAY_NAMES[day]`: the English day name ("Monday") fills `{day}` in sv and de. SURVIVED the same three. No check reads `Overlap.day`.
- `services.py:490` `if error in WOOD_SLOT_ERRORS` -> `if False`: both wood refusals fall back to `simulate_plan_failed`, and the two new wood keys are never raised. SURVIVED the same three. The `error` codes are checked at the coordinator (features.py:51132, :51145), but no check drives `simulate_plan` with a wood override through the service and reads the key.

The body's `## Mutation proof` driver runs sliced copies of the PR's own rules (`../mutants.py`, `../slices.py`, out of tree, never landed: fix-review step 9). Its mutants rename or drop keys, which the census catches. None of them swaps a reason for another valid one or changes a placeholder value. CI's `tests / mutation` drew 4 already-pinned sites, all killed (`ev/mutation-lane-tail.txt`), so it evaluated none of these lines.

The repair is one driven check per reason, kind and wood code, asserting key and placeholder values: for example `{"token": "25"}` and `{"day": "Mo"}`, and `simulate_plan_wood_fuel_not_ready` from the service. Rerun these five mutants afterwards.

The same gap, on the D12 axes (owner order 2026-12-04/05): the body carries no combination matrix. Two reachable rows have no test: secondary heat (wood) present, with a wood refusal through `simulate_plan`; and an install whose quiet off window overlaps a silent window while no hot-water window is set (the silent-kind row). Each row is untested, as the wood and kind survivors above show: class-open: axis d12 unenumerated (e.g. wood-configured simulate_plan refusal; silent-only overlap). The null control holds: the diff touches no golden or claim file (`git diff 7eec6bb935...HEAD -- tests/golden/` is empty), and CI's replay is green.

## Findings

none beyond the block

## Evidence

- RESULT head=906ea2f3c48e77e3ce27dc8b7e92282b531a9695, matching the PR head re-read before the verdict (`ev/HEAD.txt`).
- RESULT classify: `GREEN 906ea2f3c48e77e3ce27dc8b7e92282b531a9695 pending: none red: none`, at the start and again before the verdict (`ev/classify-1.txt`, `ev/classify-2.txt`). No red, so no `## Red checks` answer is owed.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 906ea2f3c48e77e3ce27dc8b7e92282b531a9695` rc=0, so the head merges with origin/main 3d17024009 without conflict (`ev/merge-tree.txt`).
- RESULT killed by my mutants (`ev/mutants-features.txt`):
  - `services.py` `translation_placeholders=err.placeholders` -> `{}`: KILLED by features.py, "apply_manual_plan with an invalid slot raises a translatable error [placeholders=[] want=['end', 'start']]".
  - `_windows_refused` placeholders -> `{}`: KILLED by features.py, on the window refusal checks.
  - `coordinator.py` `**err.detail` dropped: KILLED by features.py.
- RESULT the 4 lines above survived features_surface.py and manual_plan.py, and so did a comment-only null mutant (`ev/mutants-fast.txt`). Their kill is in features.py.
- RESULT fix reverted: with production at merge base 7eec6bb935 and tests at the head, tests/features_surface.py stops at import (`ImportError: WOOD_SLOT_ERRORS`, `ev/fix-reverted-features_surface.txt`). So the pinned span does not pass with the fix reverted, though it fails at import, not on a rule.
- RESULT step 14: the structure re-record is earned by the change. `tests/structure.py` at the head gives `class_excess_loc=16992` and `module_excess_loc=21668`. With the three `tibber_info` lines restored, it gives `FAIL class_excess_loc 16995 > 16992 (+3)` and `FAIL module_excess_loc 21671 > 21668 (+3)` (`ev/structure-head.txt`, `ev/structure-null.txt`).
- RESULT step 5: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff. No golden or claim file moved.
- Roles: main's fix-review.md has moved since the merge base. I applied main's text, including step 6's D12 clause.
- Not re-derived: the body's `## Figures` (the finder-harness counts) and its `{error}` slot count of 48 -> 12. The block does not turn on them.
- Not run: `cloud-setup.sh --kernels`. The surviving mutants are on text and refusal paths with no solve, and a survivor under one kernel is a survivor.
