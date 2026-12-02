Fix review: merge 00abfa84e7c7dc850bce9a5506684c120a37ee41

bus-nonce: rev4006-1796230862

Round 1 of this reviewer seat at this head.

## Evidence

- RESULT head: measured 00abfa84e7c7dc850bce9a5506684c120a37ee41; `gh api .../pulls/4006` still reports it as head at verdict time.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 (clean merge).
- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT CI: `merge_train.py classify 00abfa84e7 --pr 4006` exits 4: `APPROVAL-OWED 00abfa84e7c7dc850bce9a5506684c120a37ee41 2 budget raise(s), first tests/ci_budgets.json: script_runs_full_case_pr: 74 -> 76 (a cap went up): a raise is the owner's (0013): no decisive review by tvofi (id 70032254) on this pull request`. Judged as GREEN, as the brief directs. `gate` and `budget-raise-gate` are red only on the raise's approval. `tests / nightly-status` is red but is not in the `owed-reds` set, so no answer is owed.
- RESULT mutation proof (step 1): `dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py HEAD` was re-run here: `BASELINE 0 failing`, `RESULT mutants=23`, `RESULT survived=0` (ev/fixer_mutant_harness_rerun.log). This is the fixer's harness, not the finder's. The packet names no finder's harness, because this is an owner feature whose judge is design 726e84d230.
- RESULT reviewer mutants (ev/reviewer_mutants.py, ev/reviewer_mutants.log): 8 targeted mutants of `supply_hold.py` outside the fixer's list, of which 5 were killed: `_end_return` call deleted, the `cooling_returned` stamp deleted, `_end_return` not clearing ISSUE_RETURN, `cycle_pass` dropping `note_cooling`, and the released guard deleted. 3 survived; they are listed under Findings.
- RESULT failing first: HEAD's `tests/features_actuation.py` run against the merge base 95e30c6d40's `custom_components/` gives `19 of 26 FEATURE CHECKS (ACTUATION SEAM) FAILED`, which reproduces the body's figure. At the head: `ALL 26 FEATURE CHECKS (ACTUATION SEAM) PASSED`.
- RESULT design trace (step 9): design 726e84d230's evidence plan E1 to E5 is each driven by a check in `tests/features_actuation.py`. This includes E4's fault case (11 minutes on, then the clear, then a null control that reads off) and the primitive's False. The design's mutation targets are in the fixer's 23. The design put the tests in `tests/features.py`; the body discloses the move to a new seam script, forced by the features freeze.
- RESULT version (step 5): `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- RESULT claims (step 4): `claimed_drift.txt` adds only `config_flow`, and the golden diff moves only `tests/golden/config_flow.json`. `env_drift.py --all` was not finished here (stopped at the tool timeout). CI's golden-bearing lanes are cited instead: `tests / fast` 1/4 to 4/4 and `gate` are green apart from the raise approval.
- RESULT step 14: `structure_budgets.json` `module_excess_loc` 21808 -> 21803 at this head, -5. This is earned by moving `_option_for` and `_MODE_DOMAINS` from `pump_arbiter.py` to `pump_mode.py`. The raise in `ci_budgets.json` (62 -> 64, 74 -> 76) is the features-freeze's priced cost of one new seam script. I checked the body's three payments: the freeze refuses the span in `features.py` and refuses it in another seam's script, and no script run can be netted out without deleting coverage. I found no further payment. The raise is under mandate 6893738184, with `Architecture score: dS +0.0000 NULL`.
- RESULT step 16: the diff adds one new actuator write (the mode return), not a refusal of a plan-demanded write. Its own cadence refusal releases after `RETRY_MINUTES`, and the fault refusal releases at the fault clear, which a check drives. The switch-on still refused while cooling is the existing behaviour, and the tick retries it through `cooling_asked`.
- RESULT step 10: the body's own-group `Carry:` (carry-0) names an orchestrator ruling of 2026-12-02 under mandate 6893738184. It is present in roster branch handoff/audit-r11-roster a025e3e3d0 at R11-OWNER-COOLING-AUTORETURN `carry`, and states its control (`features_freeze.py --seam` at that stage's merge base) as a precondition.
- Note: figure: the body quotes `module_excess_loc` 21428 -> 21423; at this head the budget file reads 21808 -> 21803. The delta is the same -5, so the base figure is stale after main merges. Carry: dismissed: paperwork, delta unchanged
- Note: docstring: `pump_arbiter.cooling_mode`'s "Nothing writes Heating back over it" is no longer true with the option on. Carry: dismissed: comment-only, the module docstrings of `pump_mode` and `supply_hold` state the exception

## Findings

- Residual: surviving mutant: `_end_return` not resetting `return_unheld` (`held.cooling_returned, held.return_unheld = None, False` -> `held.cooling_returned = None`) passes all 26 checks. In that case a second cooling episode on one entry never raises ISSUE_RETURN again. No check drives two episodes with the repair raised in the first. Carry: R11-OWNER-COOLING-AUTORETURN
- Residual: an equivalent surviving mutant: `return_heating` returning True whatever `write_mode` answers survives, because neither `supply_write` nor `cycle_pass` reads the return value. Carry: dismissed: no reader of the value, so this behaviour is unobservable
- Residual: surviving mutant: the ISSUE_RETURN placeholder `live.label` -> `live.key` survives; no check reads the repair's placeholders. Carry: dismissed: repair text only, no actuation effect
