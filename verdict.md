Fix review: merge edbd6ac42c976bee30adda8039ad4ff4f0c6cfdd

bus-nonce: a65caf03e93f1a72d6f28f44521f6579

Round 2 on #4067: a delta review from 103751f5df (the head of the merge verdict, comment 7406124519). `review_carry.py 103751f5df edbd6ac42c` prints `FRESH-REVIEW`, because a853c72bfa is a hand-resolved merge. Scope follows fix-review.md step 12: the delta, each prior finding, the live required checks, and the production code that main's merge moved under the reviewed functionality.

## Notes

- Note: figure-stale: the body's `## Head` names a853c72bfa2a as the latest code head and does not name edbd6ac42c, the bot's automatic merge of main measured here. Its Structure figures (17080/7631/21833) are a853c72's. At edbd6ac42c, `tests/structure.py` prints `class_excess_loc 17079`, `max_class_loc 7631` and `module_excess_loc 21830`, each equal to its budget. Carry: dismissed: paperwork on this PR's body; the budget file carries the measured figures and the train re-proves the head

## Evidence

- Contract currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Delta: the PR's own three-dot diff at 103751f5df (base 6c57eb2ee620) and at edbd6ac42c (base 53923146b889) have the same +/- lines in every file but `tests/structure_budgets.json`. No file is dropped or added.
- The budget raise sizes are unchanged:
  - `class_excess_loc` was 17045 -> 17090 and is now 17034 -> 17079 (+45).
  - `module_excess_loc` was 21797 -> 21835 and is now 21792 -> 21830 (+38).
  - `max_class_loc` stays 7630 -> 7631 (+1).
  - The bases moved because main paid lines down.
- Merge resolutions:
  - edbd6ac42c is the automatic merge. `git merge-tree --write-tree a853c72bfa 53923146b8` gives tree 5e70ff4939c7, which equals edbd6ac42c's tree, with the ledger driver resolving `structure_budgets.json` and `closures.json` (ev/auto_merge.txt).
  - a853c72bfa's hand resolution of `tests/features_plan.py` deletes 0 lines against either parent (85222b2a69 and fa702d9568), as the body states.
- Production delta: main's #4037 (solver-coopt) rewrote optimizer.py, which the PR touches.
  - Path: `custom_components/heatpump_optimizer/optimizer.py`. Risk: an arm-ranking or result-building path that bypasses the fuel subtraction.
  - At the head there are exactly two `savings =` sites (lines 5779 and 6042). Both subtract `sum(fuel_cost.values())` after the solve.
  - The one `OptimizationResult(` constructor (line 4041) takes `fuel_cost`.
  - `_lowest_arm` and `arm_through` rank on the objective. The fuel is a function of the forecast `external_heat_kw` alone, so it is the same for every arm. Carry 0's concern (rank on one value, publish another) therefore does not arise.
- Reviewer mutants at edbd6ac42c (ev/mutants.sh, ev/mutants.txt): each is one optimizer.py edit, run against `tests/features_plan.py`, then restored; the tree is clean after.
  - SURVIVED NULL.
  - KILLED space_site_no_fuel and dhw_site_no_fuel: the saving drops the fuel sum at either site.
  - KILLED space_result_no_fuel and dhw_result_no_fuel: the result carries `{}`.
  - KILLED horizon_no_price: the `_Horizon` gets `fuel_sek_per_kwh=None`.
- Kernels: `cloud-setup.sh --kernels sh -c 'python3 tests/features_plan.py && python3 tests/features_surface.py'` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, with 114 plan and 520 surface checks passing under each (ev/kernels.txt). A first attempt passed the command as one quoted string and exited 127 on every kernel; it ran nothing and is superseded.
- Seam scripts at the head (rc 0 each):
  - features_plan prints `ALL 114 FEATURE CHECKS (PLAN SEAM) PASSED` (103 at the previous round, plus main's solver-coopt section).
  - features_surface prints `ALL 520 FEATURE CHECKS (surface) PASSED`.
- Harness: `dev/audit/harnesses/r11_owner_wood_cost_saving.py` at the head exits 0 with `RESULT summary: 0 failed []`. Its plan and ledger RESULT lines equal the body's: drop 3.552632, doubled 7.105263, ledger 18.75 kWh / 7.40 SEK (ev/harness_head.txt). This is the group's own harness; no separate finder's harness exists for this owner-ruling group, as round 1 recorded.
- Claims: `tests/env_drift.py --all 53923146b889` prints `CLAIMED coord_all_features: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE`, rc 0 (ev/env_drift.txt).
- Structure: `STRUCTURE RATCHET PASSED`, rc 0 (ev/structure.txt).
- Comment ratchet: `tests/doc_claims.py` prints `ALL 449 checks PASSED` (ev/doc_claims.txt).
- VERSION, the manifest version and RELEASE_NOTES.md are untouched (ev/version.txt).
- Mergeability: `git merge-tree --write-tree origin/main edbd6ac42c` exits 0 (ev/merge_tree.txt).
- Prior finding: round 1's only note (figure-stale) is paperwork; its successor is above.
- CI: `merge_train.py classify edbd6ac42c --pr 4067` exited 4: `APPROVAL-OWED edbd6ac42c976bee30adda8039ad4ff4f0c6cfdd 3 budget raise(s), first tests/structure_budgets.json: class_excess_loc: 17034 -> 17079 (a cap went up): a raise is the owner's (0013): tvofi's approval is on a853c72bfa2a, not this head edbd6ac42c97: an approval covers only the commit it was given on`. The head is judged GREEN (ev/classify.txt).
- Reds: `tests / nightly-status` is red and is not in the `owed-reds` set (ev/owed_reds.txt), so no answer is owed. `gate` and `budget-raise-gate` are red only on the owed raise approval.
- Head: the live PR head is edbd6ac42c976bee30adda8039ad4ff4f0c6cfdd, the head measured.

## Friction

- The `frugal` PreToolUse guard refused inline reads of this seat's own evidence files after five operations in one prompt. The reads went through scout subagents, as the brief requires. Carry: dismissed: recorded for the orchestrator's round-end friction count
- The session's stop hook asked to commit and push untracked files. The only one is a stray path named `.git` followed by a newline in the main checkout, not this seat's. The brief limits this seat to its probe ref, so nothing was committed. Carry: dismissed: recorded for the orchestrator's round-end friction count
- Head moved after the measurement. When this verdict was pushed, the live PR head was 1646741c6d49bfc28bceb7978761c457324eb5cb, a bot `ci: merge main` on top of edbd6ac42c.
  - `review_carry.py edbd6ac42c 1646741c6d` prints `CARRY`: 0 of 1 branch-only commits are non-merge (ev/review_carry_moved.txt).
  - This verdict names edbd6ac42c, the head measured. It carries to 1646741c6d by `app_approve.sh --carry`.
  - No number here was re-taken at 1646741c6d.
