Fix review: blocked 190613f13790103c17a1e381d8a72182d31d7c07 history-drops-code: the head has pull request #4871's live head as an ancestor and none of its code, so landing it removes #4871 (and #4859's older commits) from main without a conflict
pending-ci: gate

Fifth review round of this pull request: the delta since `dc5608aab3`, which is the rebuild on `batch/r12-w1b` (`da7d20be5e`) and the merge that publishes it. The code holds. The one block is the shape of the merge commit, and the rebuilt commit `ae205e4972` alone does not have it.

## Block

1. **The merge commit `190613f137` keeps the history of code its tree removes.** Its parents are `bd5117ce66` and `ae205e4972`, and its tree is exactly `ae205e4972`'s (`13aa61deaa`). `bd5117ce66` contains `bf91b888b9`, the live head of the open #4871, and `8eddad6c23`, an earlier state of the open #4859. The rebuild rightly leaves both out of its tree, but git now reads them as merged and then deleted. `ev/ancestry_sim2.sh` merges the live heads with `git merge-tree` over main `d92805c868` and counts the distinct production lines each pull request adds that are gone afterwards:

   | other pull request | order | #4854 at `190613f137` | #4854 at `ae205e4972` |
   |---|---|---|---|
   | #4871 | lands after #4854 | 105 of 109 gone, no conflict | 0 gone, conflict shown |
   | #4871 | landed before #4854 | 105 of 109 gone, no conflict | 0 gone, conflict shown |
   | #4859 | lands after #4854 | 456 of 488 gone, no conflict | 0 gone, conflict shown |
   | #4859 | landed before #4854 | 456 of 488 gone, conflict shown | 0 gone, conflict shown |

   After #4854 lands by a merge commit, merging #4871 is a no-op, because `bf91b888b9` is already an ancestor of main. I also expect GitHub to mark #4871 merged at that moment, since its head becomes reachable from main; I did not test that. The body says no code of #4859 or #4871 is in the diff, and does not mention the ancestry.

   What settles it: the pull request's branch must not descend from `bd5117ce66`. Either the branch is reset to `ae205e4972`, or that commit goes on a new branch and pull request. The tree is the same, so nothing measured here needs taking again. A reset needs a force push, which the rebuild's brief avoided on purpose by asking for this merge, so the choice is the orchestrator's or tvofi's and not the fixer's. A squash merge of #4854 would also keep the ancestry off main. The same shape is due for #4859, whose rebuild brief also allows merging the existing handoff ref.
   Carry: R12-SEAM-actuation-release

## Prior items

- The verdict at `dc5608aab3` had no block. The blocks of the rounds before it were resolved there, and the production code that resolved them is unchanged (below).
- Its open notes (the `P11` counter's blind spot, the unpinned `held.step_cut` stamp, dS -0.0057) stand as they were: the same lines are in this head.
  Carry: dismissed: already dispositioned at the previous round
- Its red `tests / mutation`: `ci_predict.py --base da7d20be5edd --only mutation` now predicts none (`ev/ci_predict.log`).

## The delta

- It is not merges of main only. `da7d20be5e` is main at `ab2570b5d1` plus ten unmerged-at-the-time wave merges, and `ae205e4972` is eight commits on top. Those wave pull requests were not reviewed here.
- The pull request's own diff, `8eddad6c23..dc5608aab3` against `da7d20be5e..ae205e4972`, compared per file by added and removed lines (`ev/owndiff_compare.txt`): 75 files the same, 7 differ, none of them production. They are four recorded run times, `tests/dst_checks.py` (the batch already has that line), one ledger row whose line is live here, and `tests/structure_budgets.json`, where the same four metrics fall by the same amounts from other starting values. This matches the body's account.
- Merging the head with main `d92805c868` gives the head's own tree, so no change of main is lost.
- `VERSION`, the manifest, the notes, the golden files and both claim files are untouched by the pull request's own diff.

## Evidence

- `tests/stress.py` at this head, whole script (`ev/stress_head.log`): 133 of 133 pass, rc 0, and the required line reads `ok   shoulder: cheaper than holding the setpoint`.
- The same three cases run alone (`ev/shoulder_probe.py`, reviewer-built, `ev/shoulder_probe.txt`): shoulder reads 3.717 against 3.958 at this head, 4.762 against 3.958 at `bd5117ce66`, which reproduces the reported red, and 3.717 against 3.958 at the merge base `d5d04e266d`. Winter and winter_extreme are equal on all three trees.
- At this head: `features_actuation.py` 225, `features_cycle.py` 9 and `features_model.py` 363 pass; `structure.py`, `entities.py`, the freeze check and the `product_reads.py` self-test (634 arms) pass; `features_plan.py`: 365 pass.
- `tools/audit/classes/ratchet.py`: every class at its record but `P1`, 38 against 39, which is below it.
- Not run here: the mutation proofs, the finders' harnesses, the golden drift run and the architecture score. The production diff they measure is unchanged since `dc5608aab3`. Other work ran beside the stress script, so its timing rows are not a clean-machine reading.
