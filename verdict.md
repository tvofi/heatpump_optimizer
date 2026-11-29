Fix review: merge bdbb266c61a5d3fcc814830bd01df6030ad43a0f

bus-nonce: b84d2e6279ff69a8ea72e486060b75a8
pending-ci: gate

## Summary

Round 7 of #3869. It is a delta review (fix-review.md step 12) against verdict `probe/rev-3869-33841751` (78d148d9) at cd137bdc44, which blocked only `ci-red` on `tests / closures` UNDER-SCOPED and found nothing in the code, tests or harness. `review_carry.py cd137bdc44 bdbb266c61` prints FRESH-REVIEW. Its reason is 7cedb02783's hand resolution of `tests/golden/claimed_drift.txt`. The delta has four parts:
- bd28b10a80: the bot's closures re-record. This is the repair of the earlier block.
- 7cedb02783 and d093d91f19: two merges of main, the first carrying #3882's frost hold.
- bdbb266c61: check T2f in `tests/features_plan.py`, R11-OWNER-FROST-HOLD's carry 8bcbefe1, built here.

No production line moves: the three-dot `custom_components/` diff is the same at both heads apart from hunk offsets. So nothing widens the review.

## Evidence

- Head: `bdbb266c61a5d3fcc814830bd01df6030ad43a0f` (ev/HEAD.txt). It matches the body's `## Head`. `git merge-tree --write-tree origin/main <head>` against origin/main dc6e593d50 gives rc=0, no conflict (ev/merge-tree.txt).
- Production delta: 0 added or removed content lines differ between the three-dot `custom_components` diffs at cd137bdc44 and at the head (ev/prod-delta.txt, ev/prod_*.diff).
- Merge resolutions: d093d91f19's tree is byte-identical to `git merge-tree --write-tree` of its parents with the repository's drivers installed (`LEDGER-MERGE: resolved tests/closures.json`). In 7cedb02783 the driver printed `MERGE-CLAIM: refused tests/golden/claimed_drift.txt`, because both sides rewrote the `config_flow` claim. The hand resolution is the only difference from the automatic merge. It keeps this branch's `config_flow` claim and paragraph and drops main's R11-OWNER-FROST-HOLD `config_flow` line, as the body states. `claims-for: 10.1.8` equals `VERSION`.
- Claims (step 4): `python3 tests/env_drift.py --all` at the head prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0 (ev/env_drift.log). The branch claims `config_flow` and nothing else, and `config_flow` moves (two option rows).
- Versions (step 5): the three-dot diff touches none of `VERSION`, the manifest and `RELEASE_NOTES.md`.
- Seam script: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head prints `ALL 28 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0. That is the previous round's 27 checks plus T2f (ev/fp_head.log).
- T2f mutation proof (steps 1 and 3; ev/mutants.txt):
  - The body's perturbation reproduces. With `pump_arbiter._served` ignoring `frost_holding` (line 1930, `if False`), T2f fails: the frost arm keeps DHW to 600 s. 1 of 28 fails, rc 1. The file passes again once restored.
  - The null arm separates. With this PR's `duty_switch._kept_leg` hold test turned off (`if False:`), T2f's "no frost" arm reads `[(0, DHW), (60, heat)]` instead of `(600, heat)`. 9 of 28 fail.
  - A mutant on main's `desired(..., frost=held.frost_holding)` (line 1916, `frost=False`) survives the seam script. That line is main's, outside this diff, and T2f claims only the mode written. So this is a reading, not a finding of this PR.
- Freeze and ratchet: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, and `tests/structure.py` prints `STRUCTURE RATCHET PASSED` (ev/freeze-structure.txt).
- Carries (step 10): the four body items are routed, and the packet's `carry_audit` prints `4 routed, 0 unrouted`. Carry 1 is built here, and the T2f run above verifies it. Carry 0 (R11-OWNER-FAULT-HOLD) is routed to that group's roster `carry` through the relay.
- Red checks (step 11): `tests / closures` at cd137bdc44 is now named in the body's `## Red checks` with the bot repair. That settles the previous round's `root-cause-unanswered` note. `budget-raise-gate` is red by design until the mandate's approval, as in the previous round; the raise judgement there is unchanged, and this delta adds no budget row.
- CI at this head: the classify loop ran from 06:02Z to about 06:39Z, 90 s apart. Every run printed `WAIT bdbb266c61a5d3fcc814830bd01df6030ad43a0f pending: gate red: none`, rc 3 (ev/classify.txt, ev/classify.log). No red has been read at this head, so `pending-ci: gate` is set above for the relay.
- Not re-derived: the earlier rounds' heavy figures (mutation-table job time, archscore dS, harness counts). They come from CI and from the earlier verdicts, and the production code under them is unchanged.

## Findings

none
