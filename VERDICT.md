Fix review: merge b5e14439dc5c94554a4669368ea11f182a53967a

bus-nonce: 96ad4732552d5b092eeece9d244280d5

Round 1 (first round, full scope). Head reviewed b5e14439dc5c94554a4669368ea11f182a53967a, measured from detached worktrees at the head, at d81251b243 (the body's base) and at db1bf0b2f5 (the merge base now).

## Evidence

- RESULT: CI: `merge_train.py classify b5e14439dc5c94554a4669368ea11f182a53967a --pr 4087` exited 0: `GREEN b5e14439dc5c94554a4669368ea11f182a53967a pending: none red: none` (ev/classify.txt).
- RESULT: merge: `git merge-tree --write-tree origin/main b5e14439dc5c94554a4669368ea11f182a53967a` exits 0, no conflict (ev/merge-tree.txt).
- RESULT: VERSION, manifest.json and RELEASE_NOTES.md untouched: `git diff --stat db1bf0b2f5 b5e14439dc5c94554a4669368ea11f182a53967a` over them is empty.
- RESULT: harness: no finder harness exists (outside report on #3805 by Bankaifan); the committed `dev/audit/harnesses/dhw_entry_from_stop.py` (sha1 62d2263f09) is the fixer's, built from the design's spike p2, and is disclosed as such. Run at the head with `--base` at d81251b243 (ev/harness_head_vs_d81.txt): `plans per arm: 104976, arms: 144`, `TOTAL space_moved=0 moved_elsewhere=0`. My parse of the 144 rows: over the 48 rule-"dhw" arms with dhw_min > 0, entry_short base 361276, head 0, every base arm nonzero, every head arm 0, moved 361276; every other arm reads 0/0/0. The body's figures re-derive exactly.
- RESULT: mutation proof: nine hand mutants on `git archive` copies of the head, each run against `tests/features_plan.py` (ev/mutants.txt), all killed: R1 reading today's run (duty_legs.py:213, 3 checks), no entry cut `cut = s_idx` (:183, 2), join ignoring the stop (:185, 2), `entry_rule` dropping the flag (:113, 1), R2 reading the cut run (:213, 1), arbiter caller passing False (duty_switch.py:571, 1), producer `stopped = False` (:701, 1), flag not kept on the record (:703, 1), planner caller passing False (optimizer.py:279, 1). No survivor. Unmutated head: `ALL 100 FEATURE CHECKS (PLAN SEAM) PASSED`.
- RESULT: null controls: the harness's moved_elsewhere=0 and space_moved=0 hold; the continuing-charge, step-0-running and unknown/pending-class nulls are checks in `tests/features_plan.py` that the mutants above turn red, so they are not vacuous.
- RESULT: class: the body's `git grep` enumeration run at the head returns 32 sites (ev/class_grep.txt); each is dispositioned in the body's Figures list, none missing. The code matches the approved design note 4e70edba68 section 3 changes 1 and 2 (cut at entry only, exit side and R2 on today's run, flag through `_fields` to both `entry_rule` callers).
- RESULT: structure: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (ev/structure_head.txt); restoring the deleted cycling-comment sentence makes it exit 1 (ev/structure_sentence_restored.txt), so the deleted sentence is what pays the +1 on module_excess_loc. Deleting any comment would pay the same way; the deleted sentence was past-tense history ("used to"), so I count it a real cleanup and not metric-gaming.
- RESULT: claims: no golden or claim file in the diff; CI's `tests / replay` and gate are green at the head, cited, not re-run.
- RESULT: red checks: `tests / mutation` (owed) was red at 9112690fe8 and is answered in the body's `## Red checks` (UNDER-SCOPED-style killed-unpinned pins, repaired by mutation-autofix); `tests / nightly-status` is outside the owed-reds set.

## Notes

- Note: carry-missing: the body says that three forward-carries (Carry 0 / item 33de40d6, design notes d2 and d3/d6) land in the briefs of R11-OUTSIDE-DUTY-LEDGER-KEPT and R11-OUTSIDE-START-APPROACH. At origin/handoff/audit-r11-roster 493bc8b0a9, neither brief contains any of them, and the body names no roster SHA (ev/roster_carry_check.txt). They still have to be written there before the merge. Carry: R11-OUTSIDE-DUTY-LEDGER-KEPT

## Findings

- Follow-up: the start-approach part of the carry (design notes d3/d6: a learned approach and a hot-water share entered from running heating need a 1-min supply/tank/power series through a charge from a stop) is not in R11-OUTSIDE-START-APPROACH's brief at roster 493bc8b0a9. Carry: R11-OUTSIDE-START-APPROACH

## Friction

none
