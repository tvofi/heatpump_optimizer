Fix review: blocked 3015b840ef53dab58b5a11d2786d7e2c0cf2c5c6 mutation-vacuous: 3 value mutants on manual-plan refusal lines this PR adds survive (mp_overlap_next_start manual_plan.py:158, mp_beyond_window_first_slot manual_plan.py:345, mp_nonstr_value_blank manual_plan.py:104); svc_no_prices_as_no_plan services.py:483 survives the fast scripts

bus-nonce: b24df5a552ad50048f531501d1696db9

## Block

Round 3, as the packet scopes it: `## Review scope: full`, because no verdict names the reviewed head 803b7b558d. Review e24bc92569 returned `merge` at 565149cf7c. Between that head and this one the production code is byte-identical: `git diff 565149cf7c 3015b840ef -- custom_components` is empty. The only changes are `tests/closures.json` (CI autofix) and two comment sentences split in `tests/features_actuation.py` and `tests/features_surface.py`. `review_carry.py 565149cf7 3015b840e` reads `FRESH-REVIEW`, so I reviewed the whole diff. In doing so I drew value mutants of my own, not the previous reviewer's.

The #3798 fix says a `ManualPlanError` "carries `reason` and the caller's own values", and that `services.py` raises `manual_plan_<reason>` filled from `err.placeholders`. `## Mutation proof` says the killing span drives "each window reason, overlap kind, wood code, manual-plan rule and diagnose failure ... through its service ... and read for its translation key **and its placeholder values**". For the manual-plan rules that is not so. Of the seven `manual_plan_<reason>` rules, only `end_not_after_start` is driven with its values (`tests/features_surface.py` "apply_manual_plan refuses a slot ending before it starts ..."). The other six are checked by key name only, in `tests/features.py:42764-42767` (placeholder *name* sets) and in the `_sp_raise_census` / `_sp_unworded` census (names, not values). No check reads the value a raise puts into a placeholder. A wrong value therefore reaches the sv/de message unseen, which is the defect class review f1576f0f blocked for the window rules.

I applied each mutant alone in a worktree at this head and ran `tests/features_surface.py`, `tests/manual_plan.py` and `tests/features_actuation.py`, then restored it (`ev/drive.py`, `ev/mutants.txt`; the tree was clean afterwards):

- `manual_plan.py:158` `next_start=next_start.isoformat()` -> `next_start=prev_start.isoformat()` (`mp_overlap_next_start`): SURVIVED. The slots-overlap refusal names the wrong slot's start.
- `manual_plan.py:345` `start=_slots[-1][0].isoformat()` -> `start=_slots[0][0].isoformat()` (`mp_beyond_window_first_slot`): SURVIVED. The beyond-window refusal names a slot that is inside the window.
- `manual_plan.py:104` `value=str(value)` -> `value=""` (`mp_nonstr_value_blank`): SURVIVED. The invalid-datetime refusal shows an empty value.
- `services.py:483` `translation_key="simulate_plan_no_prices"` -> `"simulate_plan_no_plan"` (`svc_no_prices_as_no_plan`): SURVIVED the three scripts above. This line was moved into `_simulate_refused`, not newly written. By reading, `tests/features.py:28607` "simulate_plan with a plan but no prices raises the no-prices error" kills it. I did not run that kill: `tests/features.py` exceeds an hour here. It is listed so that the repair can confirm the kill.
- Control: `null_comment` (a comment added on services.py) SURVIVED, as a control should.

`tests/features.py` is the one script I did not run under these mutants: the body reports it outran a 3600 s timeout. I read every check in it, and in `tests/entities.py` and `tests/dst_checks.py`, that names `ManualPlanError` or a `manual_plan_*` key. Those checks are `:42764-42767` (name sets), `:43157-43172` (the key `manual_plan_end_not_after_start` only), `:61150-61154` (`isinstance`) and `:69750` (`str(err) is not None`). None of them reads a placeholder value or `err.reason` for the three manual-plan rules above. So the three manual-plan survivors also survive `tests/features.py` by construction. That conclusion is from reading the code, not from a run.

The vacuous probe passes (`VACUOUS-PROBE: PASS ... rule A 0, B 0, C 0 (19 line revert(s), 0 hand-owed)`, `ev/vp.txt`). Its rule C reverts whole lines, and reverting these raises back to their base text kills by `TypeError` (no `reason=`). That is the gap the round note's "fails on the mutated line for the reason the fix states" asks a reviewer to close.

Repair: add one driven check per `manual_plan_<reason>` (invalid_slot, invalid_datetime, slots_not_a_list, slots_overlap, expiry_not_future, slot_beyond_window) through `apply_manual_plan`. Each check should assert the key **and** the placeholder values against the caller's own input, as the `end_not_after_start` check already does. Then re-run the three named mutants, and confirm `svc_no_prices_as_no_plan` is killed by `tests/features.py`.

Body figures to correct in the same round (paperwork, not the block):
- `Structure:` states `class_excess_loc` 17034 -> 17031 and `module_excess_loc` 21683 -> 21680. The diff records 16995 -> 16992 and 21671 -> 21668, and `tests/structure.py` at this head reads `class_excess_loc=16992` and `module_excess_loc=21668`.
- `## Figures` D6-s6-01 states `true` 1119 -> 1132. At this head `ledger.py` reads `RESULT true=1135` (`false=0`, `stale=0` agree; `ev/figures-head.txt`).

## Findings

none beyond the block

## Evidence

- RESULT head: dispatched and measured at 3015b840ef53dab58b5a11d2786d7e2c0cf2c5c6 (`ev/HEAD.txt`). Re-read before this verdict, the PR head is dcbc73664e6638b9df072c4083f8228483e516fb (`ci: merge main`, a merge of main 004f30d3f5 -> 3f27f27d60). The branch's own changes to `manual_plan.py`, `services.py`, `tests/features_surface.py` and `tests/manual_plan.py` are line-identical at both heads, and the merge adds no manual-plan check to `tests/features.py` or `tests/features_actuation.py`. The block therefore stands at dcbc73664e as well.
- RESULT classify: `GREEN 3015b840ef53dab58b5a11d2786d7e2c0cf2c5c6 pending: none red: none` (`ev/classify.txt`). `tests / replay` is red in the packet's digest, but it is not in `merge_train.py owed-reds` (`ev/owed-reds.txt`), so no `## Red checks` answer is owed.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 3015b840ef` rc=0 (`LEDGER-MERGE: resolved tests/closures.json`; `ev/merge-tree.txt`).
- RESULT my other mutants were KILLED by `tests/features_surface.py`, each on the rule's own key or value (`ev/mutants.txt`):
  - `dhw_empty_range_reason`: got `windows_invalid_range`.
  - `dhw_selector_token_blank`: got `{'token': ''}`.
  - `dhw_invalid_range_token_msg`: got the English text in `{token}`.
- RESULT vacuous_probe (proto/vacuous-probe), base 7eec6bb935: PASS, rule A 0, B 0, C 0 (`ev/vp.txt`).
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_surface.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels-surface.txt`).
- RESULT unmutated head: `ALL 102 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`ev/actuation-head.txt`).
- RESULT fix reverted: with `custom_components/` at the merge base under this head's tests, `tests/features_surface.py` exits 1 at import (`ImportError: cannot import name 'WOOD_SLOT_ERRORS'`; `ev/fix-reverted-surface.txt`).
- RESULT step 14: the structure re-record is earned by the change. With the three `config_flow.py` lines restored, `tests/structure.py` reads `FAIL class_excess_loc 16995 > 16992 (+3)` and `FAIL module_excess_loc 21671 > 21668 (+3)`.
- RESULT step 5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/` and `tests/card_golden/` are untouched in the three-dot diff against 7eec6bb935.
- RESULT figures at this head (`ev/figures-head.txt`), each matching the body:
  - `m3_text.py`: `en_title_case_titles=0`, `sv_title_case_titles=0`, `de_straight_spans=2`, `en_typographic_spans=0`, `sv_typographic_spans=0`, `mixed_languages=1`, `en_degree_without_sign=0`.
  - `dead_placeholder.py`: `unrendered=0`.
  - `exc_translations.py`: `sites=39`, `bad=0`.
  - `services_icons.py`: `exception_strings_missing=0`, `exception_placeholders_unsupplied=0`.
- RESULT D12: the body's matrix enumerates the reached axes: hot water, secondary heat (wood) and quiet windows. Every row is a check that runs and passes at this head. Manual plans are not a D12 axis, and no reachable row is missing.
