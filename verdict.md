Fix review: merge 28efef15b8fd225df4040403250534761c21a28f

bus-nonce: 012ed35097bd35bd03f3e352aff481aa
pending-ci: gate

Round 1 (full review, no earlier verdict).

## Notes

Note: stale-head: the body's `## Head` names a8edf79de6, not 28efef15b8; `review_carry.py a8edf79de6 28efef15b8` prints CARRY (the one commit between them is github-actions' `ci: re-record closures`, tests/closures.json only).
Note: budget-raise: tests/ci_budgets.json script_runs_per_push 72 -> 74 and script_runs_full_case_pr 84 -> 86 under mandate 7761231887 (scope all). `## Raise justification` lists three payments and `Architecture score: dS +0.0000 NULL`. I found no other payment: tests/features.py is at its freeze cap and features_freeze.py homes the checks to the dhw seam, which had no script. budget-raise-gate stays red until that approval.

## Findings

- Residual: the BOOLOP mutant that drops `switch.controlling` from `LegionellaGuard._program_held` (legionella.py:594) survives tests/features_dhw.py. It is equivalent in practice. `DisinfectionSwitch.memo` becomes True only through `turn_on`, which returns early unless the mode is control with a switch set. An options change reloads the entry, which resets memo. The diff-scoped vacuous probe prints rule A/B/C 0. Carry: dismissed: equivalent, memo True implies controlling

## Evidence

- Head and merge: the PR head over REST is 28efef15b8fd225df4040403250534761c21a28f. `git merge-tree --write-tree origin/main <head>` exits 0 at origin/main 7aa72eeb80 (ev/merge_tree.txt). The three-dot diff leaves VERSION, manifest.json and RELEASE_NOTES.md untouched. The fix-review.md diff since the merge base is empty.
- CI: GitHub CI is starved. Cloud CI ref ciproxy/4343-28efef15 RESULT.md reads `VERDICT: PASS` at this exact head (merged with main edecd2c82e): run.sh rc=0, selftests rc=0, structure rc=0, policy_lint rc=0, brief_lint rc=0, closure-no-copies rc=0. `merge_train.py classify` printed `WAIT 28efef15b8... pending: gate red: none` (rc 3) from my first poll and was still WAIT after about 30 minutes (ev/classify.txt). Hence the `pending-ci: gate` line.
- Owed red: `tests / mutation` is in the `owed-reds` set and red on GitHub. The body's `## Red checks` answers it: unpinned sites, mutation-autofix pins them, and the cheaper detector `mutant_run.py --report-only` ran. budget-raise-gate is outside the owed set; it is the approval above.
- Step 1, mutation proof (ev/mutation_line_revert.txt): I reverted each of the four lines the body names to its base text. Each turns tests/features_dhw.py red for the reason the fix states:
  - optimizer.py:2578 fails the whole-run labelling check.
  - legionella.py:387 fails the held-boost and bound checks.
  - legionella.py:527 fails the honoured-refusal null control.
  - coordinator.py:3890 fails the owned-Heating coordinator gate check.
- Step 1, targeted mutants (ev/mutation_targeted.txt): nine more, eight killed:
  - disinfection.py:162 bound GUARD_OFF, :164 attempts increment, :294 reverted flag and :295 memo drop on revert.
  - legionella.py:425 unhonoured, :486 elif GUARD_OFF, :547 refused, and :594 dropping `memo is True`.
  - The one survivor is under Findings.
- Round-note vacuous probe: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- Figures re-derived at the head: tests/features_dhw.py prints `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED`. The 29 names are listed by the run and match the body's matrix rows.
- Step 2: the body names no finder's harness. The defect is owner-reported, with no roster group, and tests/features_dhw.py stands as the committed harness, which is the builder's.
- Step 3, null controls: the body names six, and each passes at the head. Each line revert turns at least one check red. The body states the base raises AttributeError on `ON_ATTEMPTS_PER_BOOST`; that follows from the diff.
- Step 4, claims (ev/golden_drift.txt, ev/env_drift.txt): `GOLDEN_MODE=drift tests/golden.py` against origin/main moves only `legionella_due` and `legionella_due_low_setpoint`, `dhw_reasons[0]` 'dhw_preheat' -> 'legionella'. Both are claimed in claimed_drift.txt. It prints NO UNCLAIMED DRIFT over 57 scenarios and NO STALE FIXTURE over 57.
- Step 6, D12: the matrix covers the axes the diff reaches: DHW, the switch and its mode, the mode entity and its ownership, and the tank probe. Each row has a named passing check. Buffer, secondary heat, mixing valve, emitters and zones are not reached, and their goldens do not move.
- Step 6, seam enumeration: the body's git grep over `.dhw_blocked|.space_blocked|makes_no_dhw` and its dispositions match the diff. Only the guard's ON gate is a live-mode reader.
- Step 16, refusals and their releases:
  - The ON-attempt bound ends at the boost's close (`end_boost`). The check "a boost closed by the idle plan starts the next one clean, so its ON is written again" drives it there.
  - The `makes_no_dhw` refusal under an arbiter-owned Heating mode ends when the arbiter writes a hot-water mode: pump_arbiter `_mode_for` writes MODE_DHW on a dhw duty and MODE_HEAT_DHW on both. The plan's legionella block is a powered dhw run, so it draws that duty. The coordinator-path null control ("owned Heating + DHW lets the boost turn ON") drives it.
  - During `_program_held`, pump_arbiter `_disinfecting` (reading `disinfecting=disinfect.memo is True`, coordinator.py:4223) turns a space duty into both. The hot-water mode therefore stays while the switch holds, and an idle duty writes no mode.
  - No release needs a person at the pump.
- Step 14: structure_budgets moves down only (class_excess_loc -1, methods_over_150 -1, module_excess_loc -2), paid by cut history prose in legionella.py and optimizer.py. The mutation-ledger deletions are rows at sites the diff changed. The one survivor_triage row added (`_legionella_block` CMP_BOUND) is equivalent: `powered[step]` is True, so `step` is not in `off`.
- Step 15: the hold sits in LegionellaGuard, which owns the cycle's state. The gate reads a new PumpSignals property rather than overloading the planner's limit. I found no layer breach in the added lines.
- Step 10: the body's Forward-carry is `none`, and nothing in this review needs one.
