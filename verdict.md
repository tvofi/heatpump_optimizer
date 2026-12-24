Fix review: merge fc4124b0e7dc37838b9ccd157b661994821e228b
pending-ci: gate

Round 3 of the group seam-test-barriers. Handoff review with no pull request, measured at the handoff tip, which is the head the body names.

Scope: the group's own change, which is the head against main `0ad00ad3c490ca5b405179bdf6f703acc335f069` merged with `b1ba6677b1800414aff5631b3a290cc61d698e2b`, the #4854 replacement it is stacked on. That is 11 files. The #4854 change itself is not reviewed here.

## Merge with main

Main merges cleanly. It moved during this review, to `29be5a78490e575a46c17cc2798f3d868a6f12c8`, and `git merge-tree --write-tree` exits 0 against it. The ledger driver resolves `tests/closures.json` and `tests/structure_budgets.json`; no claim file is in conflict.

On that merged tree, `tests/features_cycle.py` (18), `tests/finite_boundary.py` (154), `tests/structure.py`, the features freeze and `tests/class_ratchet.py` pass. The checks of #4561, #4566, #4568, #4572 and #4578 in `tests/entities.py` pass there too, run through the slicer. That slice also printed four Block DHW failures. They are the slicer's: they appear the same on main alone and on the head alone, and the whole run at the head passes those checks. `tests/entities.py` was not run whole on the merged tree.

## The earlier blocking points

1. **class-open on #4562: resolved.** The alias fixpoint is replaced by one rule: `store.py` alone may name `Store` or its module. The round-1 route probe lists 16 of 16 routes, against 3 of 16 at `ca3d7afb`. The unplanted package reads 0 raw and 23 quarantined sites. The remaining residue, reflection that names neither the class nor its module, is stated in the docstring. I broke 16 parts of the rule, one at a time: all killed.
2. **mutation-vacuous, four arms: resolved.** The `sum(1 for ...) - 1` arm and `cycle_fns=None` are each killed. The two constant-on-the-left conditional arms are now one ordering test: reversing it, or dropping any of its four comparisons, is killed.
3. **Merge conflict: resolved.** The `lines` cap is 105977, which is the line count of `tests/features.py` at the head. The removed census checks and helpers all reappear in `tests/features_cycle.py`.

## The round-3 delta

It is the fenced-step rule of #4566, re-anchored on the lines #4854 leaves.

- Of 12 mutants, 11 are killed. The survivor, `async_follow_missed` taken off `_P2_FENCED`, is the one the body discloses.
- The `_P2_ANSWERED` exemption covers one pair, and only where the answer is kept. Emptying it, dropping its kept-answer test and dropping its pair test are each killed. The source agrees with the stated reason: `_apply_action` uses the answer to stop on a stale plan, and `_async_update_data` calls the same step fenced in its `finally`.

## Finders' harnesses, main `0ad00ad3` against the head

A2 and B4 are the round-1 reviewer's ports; the others are the finders' own text, matched by sha1 prefix to the body.

| issue | main | head |
|---|---|---|
| #4550 | instances=1 | instances=0 |
| #4561 (port) | escaped_plants=4, control_flagged=1 | escaped_plants=0, control_flagged=1 |
| #4562 | escaped_spellings=3, null_raw=0 | escaped_spellings=0, null_raw=0 |
| #4566 | valve 0, follow 0, unlisted 3, unplanted 0 | valve 1, follow 1, unlisted 0, unplanted 0 |
| #4567 (port) | keyed=2 of 8 | keyed=7 of 8 |
| #4568 | gutted=0, base=0 | gutted=1, base=0 |
| #4572 | 81 sites, 81 with the plant | 77 sites, 78 with the plant |
| #4578 | in-function faults 0, null 0 | in-function faults 1, null 0 |

## Other checks at the head

- `tests/entities.py` whole: `ALL 3296 ENTITY CHECKS PASSED`, exit 0.
- `tests/features_cycle.py` 18, `tests/finite_boundary.py` 154, `tests/features_actuation.py` 227, `tests/doc_claims.py` 478: all pass. `tests/validate.py` reports no issues. The structure ratchet, the features freeze and the class ratchet hold.
- My mutants: 53 in all, 52 killed, one disclosed survivor. The `tests/entities.py` ones ran through the round-1 reviewer's slicer, which executes only the named checks and what they depend on. These instruments are the reviewers', not the finders'.
- `thermal_model.py` has the same syntax tree on both sides, so no fixture can move. `env_drift.py --all` was not run for that reason. No golden or claim file, `VERSION`, manifest or release-notes line is in the group's change.
- No actuator write, card view or diagram is in the group's change, so steps 16 and 17 do not apply.
- Not re-derived: the body's acorn comparison, its closure recording, its architecture score and its larger mutant sweeps.

## Notes

Note: stale-figure: the body gives #4572 as 77 and 77 on main, 81 and 82 at the head, taken on earlier trees, and says what the harnesses read in this branch is unchanged since. On current main and this head they read 81 and 81, 77 and 78. The effect claimed, that the plant is counted only at the head, holds.
Carry: dismissed: a body figure only, the measured effect is unchanged

Note: landing-order: this must land after `b1ba6677b1800414aff5631b3a290cc61d698e2b`. No verdict ref on origin names that head among `probe/pre-4854-*`. If it is rebuilt again, the plants of #4566 are the part to re-check, since they anchor on lines it writes.
Carry: R12-SEAM-actuation-release
