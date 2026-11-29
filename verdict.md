Fix review: merge 884e9da7628da715b91c535540b981a18b926edb

bus-nonce: 28341e804458cc328cedb0ce9a755107
pending-ci: gate

## Scope

This is the sixth review of #3845, a delta round. The previous verdicts were merge at 868e00db0b, blocked at 625cc2c2ae, then merge at 3da1655391, 36417ab5fa and b3762bb01f; the last carried to 564e9dd1cf. All earlier findings are settled. Delta: `git diff 564e9dd1cf 884e9da762`. `review_carry.py 564e9dd1cf 884e9da762` prints `FRESH-REVIEW` because 884e9da762 is not the automatic merge of its parents (ev/review_carry.txt).

The delta has two parts:

- **Branch-side commits.** ccee1e05d4 moves the 445-line cycle-reporting span from tests/features.py to the new seam script tests/features_surface.py. 6b7a84d7f3 records its closures and raises two ci_budgets rows. 5f00289712 adds a closure. e943277354 is the closures autofix. Every other commit is a merge.
- **Hand resolution at 884e9da762 over origin/main 456613c0cf.** To isolate it, I compared the head against git's automatic merge of 456613c0cf and 564e9dd1cf (tree 248026ef15). The difference is: the conflict in coordinator.py's `early_cutoff.arm` call, the conflict in early_cutoff.py's `CutoffInputs` and `arm`, dev/audit/harnesses/early_cutoff_closed_loop.py, the moved span, and ledger files (ev/resolution_vs_automerge.diff).

The resolution is a production delta, so I widened the review to exactly that code: `early_cutoff.CutoffInputs`, `early_cutoff.arm` and the coordinator's arm call. The risk I checked was the resolution dropping main's new `frost_off` hold from the cut-off wiring, or leaving an `opt_config` read that has no source.

## Evidence

- RESULT resolution:
  - Main 456613c0cf had added `frost_off` and still passed `opt_config` into `arm`/`CutoffInputs`. This branch had removed `opt_config` (ADR-003: `threshold` reads `ArbiterInputs.opt_config` at each reading).
  - The resolution keeps the union. `CutoffInputs(inputs, boosts, frost_off=lambda: False)`, `arm(held, inputs, boosts, on_unload, now=None, *, frost_off=...)` and `held.wiring = CutoffInputs(inputs, boosts, frost_off)`. The coordinator passes `frost_off=lambda: frost_hold.take_off(...)`.
  - `git grep` at the head finds no caller that still passes `opt_config` to `arm` or `CutoffInputs`. The callers are coordinator.py:7695, the closed-loop harness, and features.py:91167/91287/91290, whose positional `None` main had added and the resolution dropped.
  - `pump_arbiter.ArbiterInputs.opt_config` defaults to `None` (pump_arbiter.py:433), and `arbiter_inputs` sets it to `ctx._opt_config`.
  - The harness now hands `opt_config=cfg` on its inputs, matching the production read.
- RESULT the move:
  - Every non-blank line removed from features.py at the head (vs the automatic merge) occurs in features_surface.py, except: the conflict markers, the span's header comment, the 5-line dead `_g8_call` (no reader at the head: `git grep _g8_call` empty), and main's three frost-hold fixture lines rewritten without the `None` `opt_config` positional.
  - `features_surface.py` at the head prints `ALL 12 SURFACE SEAM CHECKS PASSED`, rc=0 (ev/features_surface_head.log). That is the 12 the round-1 verdict counted in features.py.
- RESULT mutation proof, re-run on the moved checks (ev/mutants_surface.txt). My driver ev/mut.py is a disclosed own instrument: each mutant is one string replacement, features_surface.py is run, and `git checkout` restores the file; the worktree is clean after.
  - M1 (save_held failure logged as not-failing): `3 of 12` FAILED, the three D1-s3-05 checks.
  - M2b (update latch keyed on the coordinator): `1 of 12`, D1-s3-06.
  - M4 (set_away refusal predicate `if False:`): `1 of 12`, D10-s1-01.
  - M5 (publish_config edits in place): `2 of 12`, D7-s2-03 and the ADR-003 stale holder.
  - M6 was skipped because its anchor occurs twice; M5 covers the stale holder.
  - No survivor.
- RESULT resolution pin (read, not run): dropping `frost_off` from `held.wiring` falls back to the default `lambda: False`. features.py's frost-hold coordinator check asserts `cutoff_holds is True` through `state_for(coord).wiring.frost_off()` after a real `_apply_action`, so that mutant is detectable in the tree. I did not run the full features.py; CI's `tests / fast (3.14)` 1/4 to 4/4 are green at this head.
- RESULT entities.py at the head: `ALL 2821 ENTITY CHECKS PASSED`, rc=0, including "one script run past the every-script-once budget turns the CI ratchet red, and the budget is that count" (ev/entities.log, tail).
- RESULT budgets (step 14):
  - ci_budgets `script_runs_per_push` 58 -> 60 and `script_runs_full_case_pr` 70 -> 72 are a raise. I re-derived the count at the head with entities.py's own enumeration (ev/script_runs_derive.txt): closures plan 37 + coverage fast 23 = 60, with features_surface.py in both.
  - Removing the mechanism (the new script) takes the sum back to 58, so the movement is earned by the script, not the instrument.
  - Payment hunt: features_freeze.py names `surface` as the seam for this span (MOD2SEAM default), so the freeze rules out keeping it in features.py or features_plan.py. Folding it into a non-seam script still adds a run. The body's dead `_g8_call` deletion is taken. I found no missed payment.
  - Whether the raise merges is `budget-raise-gate`'s decision (owner approval or a mandate), not this verdict's.
  - structure_budgets rows only fall: class_excess_loc 17187 -> 17183, max_class_loc 7754 -> 7746, module_excess_loc 21598 -> 21586. `tests/structure.py` prints `STRUCTURE RATCHET PASSED` (ev/structure.txt).
  - features_frozen_budgets `lines` 105810 -> 105809, and `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/features_freeze.txt).
  - Body figures re-derived: features.py at 5f00289712 is 105272 lines, the manifest records 105272, and the counts are 37+23=60.
- RESULT version and claims: the three-dot diff touches no VERSION, RELEASE_NOTES.md or claim file (ev/claims_version.txt). The manifest's only change is `quality_scale` platinum -> gold, D10-s3-01, reviewed in round 1. Its `version` is main's.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 884e9da762` (origin/main recorded in ev/HEAD.txt) exits 0 (ev/merge_tree.txt).
- RESULT self-audit: `carry_audit.py check` over the body and this verdict exits 0, `CARRY-AUDIT: 0 finding item(s)` (ev/carry_audit.txt); the packet's run over the body read 7 routed, 0 unrouted.
- RESULT head: `refs/pull/3845/head` reads 884e9da7628da715b91c535540b981a18b926edb at the end of the review, and the body's `## Head` names it.
- RESULT CI:
  - `merge_train.py classify 884e9da762 --pr 3845` printed `WAIT ... pending: gate red: none` (rc=3) at every poll from 15:26Z to about 15:57Z (ev/classify.txt), hence `pending-ci: gate`.
  - Live check-runs at about 15:57Z:
    - Owed-reds lanes that are success: fast (3.14) 1/4 to 4/4, typing, validate-hacs, closure-scope, briefs, browser, policy-docs, env-matrix, wave-script, hassfest, codeql x3 and arch-score. instrument-self-tests is also success.
    - Still in progress: mutation, coverage, closures, arch-instrument.
    - Red: `budget-raise-gate / budget-raise-gate`, owed-reds, answered in the body's `## Red checks` as the approval the ci_budgets raise owes. `gate` aggregates the pending lanes. `tests / nightly-status` is not owed.

## Findings

- Note: round-count: this is the sixth review of #3845. fix-review.md says a re-cut is owed from the fourth round. I did not apply that, because every round after the second returned `merge` and the head has since moved only by main merges, one hand resolution and a test-file move. The orchestrator decides whether the clause binds. Carry: dismissed: the orchestrator's dispatch decision, recorded here for it
- Note: harness-disclosure: the mutant driver and the line-move comparison are my own instruments, built for this round and disclosed as such. The finder's harnesses were last run at both ends in round 1. The delta moves no production code they read, except the early-cutoff resolution, which ADR-003's stale-holder check (M5) pins. Carry: dismissed: corroboration of a delta round; each finding is pinned by a committed check its mutant fails

## Friction

none
