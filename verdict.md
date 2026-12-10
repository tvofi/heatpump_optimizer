Fix review: merge 59319d80f6c2b058768e0797a8f10dddb01f702e

bus-nonce: 476b117351a09c65c4cdf6cb8e4dfe6f
pending-ci: gate

## Findings

- Follow-up: carried from the round-1 verdict at 70d74875 unchanged: the base `comfort_band_contradiction` issue texts (sv/de still splice English through `{problem}`) have no producer left, since `comfort_band.variant_key` returns a variant key whenever a finding exists. Dead catalogue text that is kept for issues persisted before the upgrade. Carry: dismissed: unreachable text, no user sees it after the first cycle; removal is a cleanup, not a defect.

## Notes

- Note: stale-line-refs: the main merges moved the body's `## Mutation proof` coordinator.py line numbers again. 6743/6751/6754/7435/7436 at d32efffdd are 6741/6749/6752/7433/7434 at this head. Because of that, round-note `vacuous_probe.py` prints 5 rule-C `LINE-REVERT UNMEASURED` lines. I ran all five at this head: each is killed by `tests/features_plan.py` for the reason the fix states (Evidence). They are not vacuous. Carry: dismissed: line drift from main merges, measured killed here.

## Evidence

- Round 2 (a delta round over the reviewed head 70d74875d22fd1da25b7465f2f8214cbe2ee8385). Head measured: 59319d80f6c2b058768e0797a8f10dddb01f702e, which equals the PR head via REST. Merge base is 3fe682eb28 (= origin/main). `git merge-tree --write-tree origin/main <head>` exits 0. Roles are current: the three-dot diff over `dev/governance/roles/` is empty.
- `review_carry.py 70d74875 59319d80` prints FRESH-REVIEW. Its 4 branch-only commits make up the delta:
  - (a) 77d568caf, a main merge. Its only departure from the automatic merge is the `tests/features_plan.py` end-of-file conflict, where both sections are kept whole. `git diff <auto-merge-tree> 77d568caf` removes only the 4 conflict-marker lines and no code. Its LEDGER-MERGE moved `tests/structure_budgets.json` and `tests/closures.json`.
  - (b) d32efffdd adds `tools/audit/seat/verify_eight.py` to `INERT_EXCEPT` and to `tests/entities.py`'s closure. This is the repair for the 70d74875 `tests / closures` UNDER-SCOPED red. The body answers it as caused by main's 0cd09e404c.
  - (c) d8043b1c7 and 59319d80f are automatic merges: `git diff <merge-tree of parents> <commit>` is empty for each.
- Production: `git diff $(mb)...H -- custom_components` has added/removed lines identical to the same diff at 70d74875 (PROD-DIFF-IDENTICAL). So no branch-side production delta exists, and nothing widens the review.
  - Main's merged-in `coordinator.py` hunks (#4167/#4201 heat price) add no placeholder, translation key or issue line.
  - No caller passes the old str shape to `_tibber_fetch_failed`, `_raise_price_failed`, `_not_held` or `_surface_version` (git grep at head).
- Tests at head (`git archive` copy, `PYTHONPATH=tests/hastub`):
  - `tests/features_plan.py`: `ALL 210 FEATURE CHECKS (PLAN SEAM) PASSED`. This includes both this PR's section and main's heat-price section after the resolution.
  - `tests/features_surface.py`: `ALL 640 FEATURE CHECKS (surface) PASSED`. Log: ev/head_plan_surface.tail.
- Step 1 mutation proof, re-run at this head. Each mutant is a `git archive` copy with the line restored to its base text (ev/*.edit, ev/mutants.txt, ev/mut_*.tail):
  - RESULT coordinator.py:6741 (`str(payload)`): rc 1. FAIL "a timeout or a client error ... reaches the latch with its class": the fail and reauth rows hit `'str' object has no attribute 'price_suffix'`.
  - RESULT coordinator.py:6749 (ClientError arm, bare f-string): rc 1, the same check, with the client row raising `AttributeError`.
  - RESULT coordinator.py:6752 (generic arm, bare f-string): rc 1, the same check, with the timeout and other rows raising `AttributeError`.
  - RESULT coordinator.py:7433-7434 (contradiction repair, both lines reverted together to base): rc 1. FAIL "a stored contradiction raises its variant's repair under the one issue id, digits and the count", which got `{'problem': ...}`.
- Round-note `vacuous_probe.py` at head: rule A 0, B 0, C 5 (out of 25 line reverts). The five C lines are the four mutants above (7433 and 7434 run as one hunk), all killed (ev/vacuous_probe.out).
- Kernels: `cloud-setup.sh --kernels python3 tests/features_plan.py` at head printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- Step 14: `structure_budgets.json` 70d74875 -> head moves only down: class_excess_loc 16992->16973, max_class_loc 7577->7572, module_excess_loc 21568->21557. There is no raise. The closures.json change is the one measured read in (b) (ev/delta_tests.diff).
- Steps 4/5: the three-dot diff over VERSION, manifest.json, RELEASE_NOTES.md and `tests/golden/` is empty. The two-dot movement is main's v10.3.0 stamp.
- Step 11: owed-reds set in ev/owed_reds.txt. The body's `## Red checks` answers the 70d74875 reds: `tests / closures` (main's 0cd09e404c census; repaired by d32efffdd), `gate`/`pr-contract` (DIRTY; resolved by the merge) and `tests / mutation` (autofix pins).
- CI: `merge_train.py classify 59319d80f6c2b058768e0797a8f10dddb01f702e --pr 4222` was polled from about 21:05 UTC at 60 s intervals. Every run printed `WAIT 59319d80f6c2b058768e0797a8f10dddb01f702e pending: gate red: none` (ev/classify.log).; still pending at return (~21:42 UTC): gate. Returned with `pending-ci` per the brief.
- Previous verdict's findings: the one follow-up is carried above. The stale-line note recurs with new numbers and is re-measured above.
