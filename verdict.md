Design review: revise ec124bc2939247bc1db50a483f3bf427a114c01a cost-unpriced

Reviewed design/R11-CI-CASE-SELECT-P2 at ec124bc293 (round 3) against base b0a4ae22de, in a detached worktree, with the diff d2a98ca118..ec124bc293. Sibling refs re-listed: design/R11-CI-CASE-SELECT 25fa1f76, design/r11-ci-3885-rest f139601cee (still no design-verdict ref), design/r11-ci-3885-queue 43ff5ae6c1. None moved since round 2.

This is the third note. Under design-review.md, the designer now re-cuts to the minimal shape below. The points that remain after that become carries, not a fourth round.

## Round-2 point 1: answered

- The main-side writer is withdrawn. The PR-side recorder has the shape of `closures-autofix`: tests.yml:2525-2540 runs on same-repo `pull_request` only, with `ref: ${{ github.head_ref }}`.
- The section 1 counter-example is correct. An edge in a union of two recordings on two texts is not an edge recorded on the merged text. Blob equality at the merge base is the right validity arm.
- Figures reproduce at b0a4ae22de over the note's enumerator. G12: entities 16 and features 13 editing merges, of 36. G13: entities 9 and features 5 concurrent.
- ruleset_23698884.json:22 has `"strict_required_status_checks_policy": false`. merge_pr.sh:547 is `gh pr merge $PR --merge --match-head-commit $S`.

## Revise point

1. design.md:32-39 and 53-57, diagram line 76, and the stop rule at 63-69. **The note gives the wrong mechanism for the merge to main. As a result the stop rule counts a cost that does not occur and leaves out one that does.**
   - merge_pr.sh:547 merges on the server. GitHub's merge does not run custom merge drivers, so `merge_tables` (`ledgermerge`, .gitattributes:33) never runs when a PR lands on main. It runs only in a local merge on a machine where the driver is installed.
   - Every `record` rewrites the table's line-2 `recorded_at` (tests/case_select.py:761 `dumps(..., _head())`). So any two PRs that both record the table conflict on that line, whichever script each edited. The PR that merges second cannot merge until it is updated locally with the driver. The recorder then fires again, because `merge_tables` takes ours `blob`, and the PR gets a CI-1 rerun.
   - Consequences:
     - (a) The `stale` term at :65, the "What stays stale" bullet and the G13 stale-main interval do not arise while every record rewrites line 2. The server refuses the textual merge, so no stale main forms.
     - (b) The stop rule leaves out the real cost: one local update with the driver installed, plus a recorder commit and CI-1 rerun, for each editing PR that has a concurrent recording merge on either script. Its diff then changes after review, so verdict carry under fix-review.md is affected.
   - Enumerator, the note's own loop with both scripts as the pathspec: `git diff mb m^2 -- tests/entities.py tests/features.py` non-empty for 22 merges. Of those, `git diff mb m^1` on the same pathspec is non-empty for 16. So 16 of 22 editing PRs would go DIRTY, not 9+5 going stale.
   - Fix wanted (the minimal re-cut):
     - Keep item 2 (blob equality) and the PR-side recorder.
     - Rewrite section 1's merge bullets: soundness at main comes from the line-2 conflict forcing a local driver merge before the server merge, not from `merge_tables` at the merge.
     - Re-price section 2. Replace `stale` with a `dirty` term: per editing PR with a concurrent recording merge on either script, one local update, one recorder run of the script, and one CI-1 umbrella rerun, at the window's measured rate (16/22).
     - Drop section 3's "require up-to-date" alternative and its `decision: orchestrator`. The conflict already requires it for every recording PR.
     - Section 3's main-side alternative and its `decision: owner` stay.

## Decisions routed (not revise points)

- decision: orchestrator, still open from rounds 1-2: plan ownership against design/r11-ci-3885-rest f139601cee, and handoff-wip/r11-ci-case-select-p2 395ab196f5, which compares the table with the head and is unsound by section 1.
- decision: orchestrator: whether item 4 rides in P2 (design.md:109). The note recommends P2, and item 4 now shares item 2's arm.

## Notes for the fixer (carried)

- Carry: R11-CI-CASE-SELECT-P2 (item recorded-at-line). The soundness of blob equality at main rests on every `record` changing line 2. Add a self-test row: two fixture tables recorded at different heads conflict in a plain `git merge-file`. Mutant: `save` keeps the old `recorded_at`, and the two tables merge textually with no conflict.
- Carry: R11-CI-CASE-SELECT-P2 (item single-flag). design.md:43 says "records that script with `--single`". At the base, `--single` is a tests/derive_closures.sh flag (tests/README.md:75). tests/case_select.py:6 `record` takes only `[--union] [--table T]`. Name the command the recorder step actually runs.
- Carry: R11-CI-CASE-SELECT-P2 (item driver-installed). The local update in the `dirty` path is sound only with `ledger_merge.py --install` done. A plain text merge resolved by hand can keep a fresh-looking `blob` with mixed spans. State where the driver is guaranteed, or have the plan re-check `blob` against `git hash-object` at the head.

Seat token count: not reported by this harness.
