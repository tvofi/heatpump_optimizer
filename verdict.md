Fix review: blocked 6c4a0c703bdce78f7d121c1e11b3b1c91a749a5b tests-red: the main merge leaves tests/features_surface.py with 50 copies of tests/plants.py bindings, which the features freeze refuses, so tests/entities.py fails 2 checks and the required gate is red

bus-nonce: f0bfabf4e8e1c7a28de18ed011872f86

## Block

This is round 2: the delta `git diff ab71824b 6c4a0c70`, a merge of origin/main `aa8f3a2fe3` that brings in #3973 (R11-ARBITER-PLANT, `tests/plants.py`).

Main's #3973 moved the `_CP_*`/`_cp_*`, `_MR_*`/`_mr_*`, `_FB_*`/`_fb_*`, `_DSP_*`/`_dsp_*` and `_spread_prices` fixtures into `tests/plants.py`. It also made the features freeze refuse a seam script that binds a copy of a `tests/plants.py` binding. This PR adds 1634 lines to `tests/features_surface.py` (the part B block), and they bind their own copies of those fixtures. The merge resolution moved the `_cp_begin` edit into `tests/plants.py`, but it left the copies in `tests/features_surface.py` and did not change them to imports.

- `python3 dev/audit/harnesses/features_freeze.py --check` at this head: `FEATURES FREEZE: REFUSED (50 refusal(s))` (exit 1). Each refusal is `copy: tests/features_surface.py:<n> binds <name>, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py`. The copied names include `_cp_begin` (features_surface.py:694), `_CP_T0`, `_CP_OPTS`, `_cp_cfg`, `_FbCoord`, `_mr_plain`, `_dsp_solve` and `_spread_prices` (the full list is in ev/freeze_head.txt).
- The same check at origin/main `aa8f3a2fe3`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. The PR introduced this red. Main did not.
- CI shows the same failure. `tests / fast (3.14, 1/4)` (job 142585236934) reports `2 of 2829 ENTITY CHECKS FAILED`. The two failures are "tests/features.py keeps the freeze ..." and "null control (copy) ...", and both name the copies above. `gate` is red as a result. `classify` prints `RED ... pending: gate red`.

Repair: in `tests/features_surface.py`, import each refused binding from `tests/plants.py` and delete the local copy. Where a copy's text differs on purpose, keep it under its own name. Then re-run `features_freeze.py --check` and `tests/entities.py`.

## Evidence

- The two prior-finding checks the orchestrator asked for:
  - The moved `_cp_begin` edit is sound and needed. The PR's own three-dot diff is the same at both heads, except that the `_cp_begin` hunk moved from `tests/features.py` to `tests/plants.py:431`, and the `tests/closures.json` context line (`seconds` 1.3 -> 0.9) is main's (ev/own_diff_compare.txt). `tests/features.py` imports `_cp_begin` from plants (features.py:147).
  - Mutant: I reverted `tests/plants.py:431` to main's `probe=_cp_dr.DrawRange()`. The fit check at features.py:94924 went from `(True, 1.5)` to `(False, 0.0)` and failed, and the probe check stayed `aborted`. I restored the line afterwards (ev/cp_begin_mutant.txt, ev/cp_begin_probe.py).
- The re-routed carry (body item 45aacf7d) is held, but not in the group it names (see the Note below). Of the plants the dismissal says #3973 built, `_CP_`, `_MR_`, `_fb_`/`_FbCoord` and `_PA_` plus `FakeHass` are bound in `tests/plants.py` at this head. `_sw_`/`_SwCoord`/`_SwEntry` are not (0 matches), as the dismissal says. #3973 merged at 2026-12-01T10:07:06Z as `ce099b49a4`.
- `git merge-tree --write-tree origin/main 6c4a0c70`: exit 0, no conflict.
- `review_carry.py ab71824b 6c4a0c70`: `FRESH-REVIEW` (the head is not the automatic merge of its parents), so this is the delta review.
- CI at this head, from `classify --pr 3933`: `RED 6c4a0c70... pending: gate red: none introduced: 2`. The red required context is `gate` (its failing component is `tests / fast (3.14, 1/4)`, which is in the owed-reds set). `budget-raise-gate` is also red, which is the approval the raise is owed. When the packet was rendered, `tests / mutation`, `tests / coverage`, `tests / closures` and `tests / replay` were still in progress.
- `governance / instrument-self-tests` is not required and not in owed-reds. It fails one step: `RESULT arms=48 failed=1`, `OWNER-ONLY CHANNEL BROKEN: SCOPES null: the planned shape ... passes check_scopes` (ev/instrument_self_tests_tail.txt). The PR's three-dot diff touches nothing under `tools/audit/` or `dev/audit/config/`. Under the brief this is neither answered nor a block, and I did not judge it further.
- I did not re-derive the body figures. The delta moves none of them.

## Red checks

- `gate` / `tests / fast (3.14)`: a cheaper detector existed. `python3 dev/audit/harnesses/features_freeze.py --check` takes seconds and exits 1 on the merged tree, and running `tests/entities.py` locally at the merge before pushing would also have caught it. The body's merge note does not record running either at `6c4a0c70`. Note: root-cause-detectable: features_freeze.py --check.

## Notes

- Note: carry-misrouted: body item 45aacf7d's dismissal says the `_sw_*` plant and the seam for `button`, `entry_config` and `store` are "held in roster R11-SEAM-learners at handoff/audit-r11-roster f33b9bd46e". At f33b9bd46e (the roster branch tip) the item, body item 76e9daca, is R11-ARBITER-PLANT's carry 2, at stage `carries-open`. Neither R11-SEAM-learners carry names `_sw_`, `_SwCoord` or a seam for those modules (ev/roster_f33b9bd46e.txt). The work is held. The dismissal should name R11-ARBITER-PLANT, which also holds the `_map_inputs` floor-path test the original item carried.
