Design review: approve fec90d347cf2d55b4ebb2dfcc832b8e8bda4b28d

Reviewed: design.md at fec90d347c (re-cut of 569de9a7ef); the tree read at the note's base 456613c0cf (the merge base of the design ref with origin/main); roster entry R11-ARBITER-PLANT on handoff/audit-r11-roster c67a91412b; the previous verdict at design-verdict/R11-ARBITER-PLANT 48fb695d72. Seat tokens: not reported by this harness.

## The three revise points of 48fb695d72

1. Acceptance on the tree's binder (design.md section 5, Acceptance): restated against tools/audit/seat/features_block.py at the fixer's merge base, unchanged; the binder change is moved out of the group to a round-end instrument proposal (section 8). The permitted non-import prelude statements are named line by line, and the anchors hold at 456613c0cf: tests/features.py:68787 `_pa_ticks`, :68788 `_pa.async_track_time_interval = (`, :68816 and :68829 `_pa_orig_delete_issue`, :68862 and :68879 `_pa_orig_store`, :69712 `_SI_STHLM`, :69714 and :69776 `dt_util.DEFAULT_TIME_ZONE = _SI_STHLM`. Closed.
2. Guard red at base (section 5, Failing test first): the `copy` refusal is keyed on a top-level binding of tests/features.py (or the plants module once it exists), so at base the live check in tests/entities.py (`_FFZ_LIVE == []`, tests/entities.py:45381-45388 at 456613c0cf) goes red on tests/features_plan.py. `_ds_split` is held by R7: this seat's own AST scan finds it same-text in tests/features_plan.py but reading `_DsArb`, whose `ast.dump` differs between the two files; control B is the shape that removes R7. Closed.
3. Hot files and overlap (section 6): the guard's home dev/audit/harnesses/features_freeze.py, the freeze section of tests/entities.py, tests/closure.py, tests/run.sh, tests/closures.json and tests/features_frozen_budgets.json are listed, and the binder file is no longer edited. Closed.

## Checked and holding

- Seam (step 1): one new test module under tests/; the name avoids features_freeze.py's `_names_frozen` (last import component `features`); `NOT_A_TEST` precedent at tests/closure.py:127 (`worker_deadlines.py`) and tests/run.sh:490 and :844 skip lists at 456613c0cf. No production module, no write path into another module's state. `tree_refusals` globs tests/features_*.py only, so the plants module is not itself a seam script.
- Shape (step 2): `refusals` keeps its three positional parameters and gains a keyword defaulting empty; the copy condition reads `seam_sources` only, so tests/entities.py's null controls calling `refusals(..., {})` are unaffected. No behaviour changes beyond the extraction the roster brief and the carries 7fac3ada/76e9daca name. The guard is the failing test, not the acceptance's grader.
- Sibling sites (step 3): this seat's own scan (top-level def/class/assignment, same name, equal `ast.dump`, no R7) over tests/*.py and dev/audit/harnesses/ at 456613c0cf: the only seam script at base is tests/features_plan.py, and its hits are exactly `_DS_LEG`, `_DS_OPTS`, `_DS_T0`, `_ML_OFF`, `_ds_pkg`, `_ds_plan` plus `_ds_split` (held by R7). The class is closed in the seam scripts.
- Evidence plan (step 4): red at base, green after; null controls A (a planted `_PaCoord` copy refused by name) and B (R7 removed by equalising `_DsArb`) each move under the perturbation the guard exists for; mutation targets name the equality, R7 and one moved body; the full-run comparison keys on every check line.
- Sibling designs (step 5): of the 49 other design/* refs, only R11-CI-CASE-SELECT (approved at 25fa1f763e) and R11-PRE-SHARED-FILES (done, #3708) name features_block.py, which this group no longer edits; none names features_freeze.py, features_frozen_budgets.json or the plants module. R11-CI-CASE-SELECT-P3 (not started) edits tests/closure.py's `GATE_FILES`/`INERT`, a textual neighbour of the `NOT_A_TEST` line, as section 6 states.
- Cost (step 6): nine edited files plus one new module, 60 statements / 367 lines moved, one guard condition with two controls: fits L.

## Decisions routed (no revise points)

- decision: orchestrator — the three `dt_util` store-replay lines (tests/features.py:69712, :69714, :69776 in the P1/P2 prelude) fall outside the routed wording that named the `_pa` lines only; design.md section 5 names them and stops the acceptance on them unless confirmed.
- decision: orchestrator — serial position: after #3845 and #3933 (or each ports its one line into the plants module); before or after #3907 and #3897, whose new copies the guard refuses (design.md section 6).
- decision: orchestrator — the roster's `files` (tests/features.py only) widens to section 6's list; carries 788ffda3 to R11-SEAM-cycle-reporting (#3845) and 76e9daca's move half to R11-SEAM-learners (#3933, the item's producer, receivable as the seam's live owner by finding-propagation.md), moved by `roster_edit.py mark-carry`.
- decision: owner — tests/closure.py and tests/run.sh are code-owned (.github/CODEOWNERS:177, :201 at 456613c0cf); the owner's review is required at merge.

## Carried observations

- Non-seam scripts hold same-text copies of tests/features.py bindings at 456613c0cf (tests/entities.py `_OFFLINE_PRICES`, `_seed_prices`, `_svc_coord`, `_svc_hass`; tests/manual_plan.py `_OFFLINE_PRICES`, `_seed_prices`; tests/config_flow_steps.py `_G7B_FIXTURE`; tests/dst_checks.py `tracker`; tests/guard_pins.py `_owned_params`); none is a seam script under the freeze, so the guard's scope (seam scripts only) does not reach them and none is a moving statement. Carry: dismissed: outside the seam-script copy class (item dr2-nonseam)
