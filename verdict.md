Fix review: blocked a73b9ffda9bcc19cc8c05c396b6f81ad8c47d675 mutation-vacuous: 5 mutants on lines this PR adds survive features.py, features_surface.py and manual_plan.py (dhw_schedule.py:183 reason, dhw_schedule.py:189 token, quiet_windows.py:683 kind, quiet_windows.py:689 day, services.py:490 wood key)

bus-nonce: ab02eab5e7c56355ff985f2b1db09bf8

## Block

Round 2. The previous verdict was on PR #4104 at 906ea2f3c4 (`probe/rev-4104-f691ded3`, blocked mutation-vacuous). This round reviews the delta from that head. The dispatched head a73b9ffda9 is an ancestor of 906ea2f3c4: 906ea2f3c4 is a73b9ffda9 plus main merges (b047d3fa3c, 906ea2f3c4) and the bot pin e134b64ddb. So the delta adds no code, and none of the previous findings is resolved. The PR's own three-dot diff over `custom_components/`, `tests/features.py`, `tests/features_surface.py` and `tests/manual_plan.py` is byte-identical at both heads (a73b9ffda9 against 37086c73d8, 906ea2f3c4 against 7eec6bb935; `diff` of the two diffs, index lines dropped, is empty). The repair commit 3c3dcde9af ("tests: drive each #3798 window reason, overlap kind and wood key through its service") is on `handoff-wip/r11-seam-product-text`, not at the dispatched head, so this review does not read it.

I re-ran the five surviving mutants independently at this head with my own driver (`ev/apply.py`, `ev/run.sh`). Each was applied alone in its own worktree, and each worktree ran tests/features_surface.py, tests/manual_plan.py and tests/features.py in full. All three exit rc=0, with zero FAIL lines, under every mutant (`ev/run-m1.txt` to `ev/run-m5.txt`, `ev/mutant-m*.diff`):
- m1 `dhw_schedule.py:183` `reason="invalid_minute"` -> `reason="invalid_hour"`: a bad minute is worded as a bad hour. SURVIVED.
- m2 `dhw_schedule.py:189` `token=token` -> `token=f"Invalid hour in '{token}'"`: English is spliced into `{token}` in sv and de. This is #3798 itself. SURVIVED.
- m3 `quiet_windows.py:683` `("silent", ...)` -> `("hot_water", ...)`: an overlap with a silent window is worded as one with a hot-water window. SURVIVED.
- m4 `quiet_windows.py:689` `format_day_selector([day]), _DAY_NAMES[day]` -> `_DAY_NAMES[day], _DAY_NAMES[day]`: the English day name fills `{day}`. SURVIVED.
- m5 `services.py:490` `if error in WOOD_SLOT_ERRORS` -> `if False`: both wood keys are never raised, and every wood refusal becomes `simulate_plan_failed`. SURVIVED.

Null control: the unmutated worktree passes the same three scripts (features 6461, surface 511, manual_plan 132; `ev/run-base.txt`). So each survival is a real survival, not a red baseline.

The round note's `vacuous_probe.py` at this head prints `VACUOUS-PROBE: FAIL`, with rule A 0, B 0 and C 19 (`ev/vacuous-probe.txt`). It lists 19 restored-to-base production lines (button.py 274/277, coordinator.py 10961, dhw_schedule.py 395, quiet_windows.py 654, services.py 432/866/950/958/1286/1287/1414/1417, and wood_fuel.py 349/352/356/360/412/414). The body records no killed-by or disposition for any of them. Under the round note, each is part of this mutation-vacuous block. Answer each in the body: delete the site, add a killing check, or give a survivor_triage.

D12 (owner order 2026-12-04/05): the body carries no combination matrix (`grep -ciE 'D12|matrix'` over BODY.md reads 0). Two reachable rows are untested, as m3 and m5 show: secondary heat (wood) configured, with a wood refusal through `simulate_plan`; and a quiet off window that overlaps a silent window with no hot-water window. class-open: axis d12 unenumerated (e.g. wood-configured simulate_plan refusal; silent-only overlap).

Repair: hand off a head that carries a driven check per window reason, overlap kind and wood code, asserting the key and the placeholder values (for example `{"token": "25"}` and `{"day": "Mo"}`). The fixer's 3c3dcde9af appears to be that commit. Add the body's D12 matrix and the 19 probe answers, then re-run these five mutants at the new head.

## Findings

none beyond the block

## Evidence

- RESULT head: a73b9ffda9bcc19cc8c05c396b6f81ad8c47d675 was measured; `ev/HEAD.txt` holds both the head and the worktree's `rev-parse`. `handoff/r11-seam-product-text` still pointed there at review time. The body's `## Head` names the same SHA.
- RESULT no pull request at this head and no review packet: open PR #4104 is at 906ea2f3c4, a descendant. The check-runs API reports `total_count` 0 for a73b9ffda9, so there is no CI to wait on and no red owed an answer. `merge_train.py owed-reds` was read (`ev/owed-reds.txt`).
- RESULT merge-tree: `git merge-tree --write-tree origin/main a73b9ffda9…` rc=0 against origin/main 004f30d3f5, so the head merges with main without conflict (`ev/merge-tree.txt`).
- RESULT step 5: the three-dot diff from merge base 37086c73d8 touches neither `VERSION`, `manifest.json`, `RELEASE_NOTES.md` nor `tests/golden/`.
- Roles: main's fix-review.md has moved since the merge base (step 6's D12 clause, step 13 wording). I applied main's text, rendered with role_pack.py.
- Not re-derived: the body's `## Figures` and its `{error}`-slot count of 48 -> 12. The block does not turn on them.
- Not run: `cloud-setup.sh --kernels`. The block is five survivors on text and refusal paths with no solve, and there is no killing check whose kernel spread could matter.
