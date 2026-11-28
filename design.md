# Design note: R11-CI-CASE-SELECT-P2 (plan, selection, fail-safe, run.sh wiring), revision 4: the minimal re-cut

- Base, and the code read: `origin/main` b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba. No predecessor handoff
  (R11-OUTSIDE-CI-3885 is done). P1 merged as #3896 (658fcae30b).
- This re-cut answers `design-verdict/R11-CI-CASE-SELECT-P2` b10d61321e (third revise, at ec124bc293) by its
  "minimal re-cut", under design-review.md. It replaces ec124bc293's section 1 merge bullets, section 2 (stop rule
  and diagram) and section 3. Kept from ec124bc293 unchanged: section 1's counter-example, item 2 (blob equality),
  the PR-side recorder's termination, self-selection and grading bullets, and sections 4-5 and the figures G12-G13.
  Sections 1, 4-6 and G1-G11 of d2a98ca118, and the approved `design/R11-CI-CASE-SELECT` 25fa1f76 (verdict
  b7e7f57f), stand except where this note says otherwise.
- **No finder harness: owner report** (tvofi, 2026-11-25, quoted in the approved note).

## 1. Soundness at main, re-stated (replaces ec124bc293 section 1's merge bullets and "What stays stale")

The train merges on the server (tools/audit/seat/merge_pr.sh "--merge --match-head-commit"). GitHub's server merge
runs no custom driver, so `merge_tables` (.gitattributes `tests/case_closures.json merge=ledgermerge`) never runs
when a pull request lands on main. Soundness at main comes from the table's line 2 instead:

- Every `record` rewrites line 2, `"recorded_at"`, to the head it ran at (tests/case_select.py `save` calls
  `dumps(..., _head())`; `dumps` writes `version` on line 1 and `recorded_at` on line 2). So two pull requests that
  both recorded since one merge base conflict textually on line 2, whichever script each recorded.
- **Only one side recorded since the merge base** (main's table equals the merge base's): the server merge is clean
  and takes that side's table. Its entry `blob` is that side's head text; it equals the merged main's text unless
  main edited the script without recording (a fork pull request, where the recorder does not run). Then blob
  equality fails, and the script runs FULL until the next recording. That is fail-safe, not wrong.
- **Both sides recorded**: GitHub reports the pull request DIRTY; merge_pr.sh refuses anything not `CLEAN`
  (its "not clean" line), and GitHub's own update-branch refuses a conflict. The only way on is a **local update
  with the driver installed**. `merge_tables` then takes ours `blob` for a script both sides moved, which matches
  neither text, so the recorder fires at the updated head and re-records that script on exactly the text that will
  land. A script only one side moved keeps that side's entry, whose text is the merged text.
- After that update the pull request's table descends from main's, so the server merge is clean and carries a
  table recorded on the merged text. No stale main forms from concurrency. The residue is ec124bc293's single
  stale case only through a fork edit, and blob equality makes it FULL.

## 2. The stop rule, re-priced (replaces ec124bc293 section 2)

For each of tests/entities.py and tests/features.py, over the replayed window (the approved evidence 5,
658fcae30b to the merge base):

    saved = Σ over PRs that select the script and do not edit it:  full − scoped
    cost  = Σ over PRs that edit it:  full × overhead  +  one CI-1 retrigger run of the PR
    dirty = Σ over editing PRs with a concurrent recording merge on either script:
              one local update with the driver  +  one CI-1 umbrella rerun
              +  (same script also edited on main)  one recorder run of the script  +  one fix-review delta

Items 1-4 ship together only if `saved > cost + dirty` for at least one script, `dirty` taken at the window's
measured rate (figure G14). Otherwise the figures go to the orchestrator and nothing ships. CI-1 reruns are priced
at that PR's measured umbrella seconds. The fix-review term exists because the recorder commit changes the pull
request's own diff, so `review_carry.py` (tools/audit/seat/review_carry.py) prints no `CARRY` and the next round is
its delta (fix-review.md step 12). A cross-script driver merge leaves the pull request's own table entry unchanged,
so its verdict may carry; the fixer measures which on the replay, never assumes it.

```
PR edits S: plan(mb, head, table) -> entry.blob == blob(mb:S) ? SCOPED(ii...) : FULL stale
            recorder: blob(mb:S) != blob(head:S) and entry.blob != blob(head:S)
              -> record S at head (Linux) -> commit table to head_ref -> CI-1 rerun -> no-op
PR not editing S: plan -> entry.blob == blob(mb:S) ? back*(i ∪ fwd(i) ∪ pick) : FULL stale
merge to main (server, no driver):
  main's table == mb's table -> clean, PR's table lands (fresh unless main edited S unrecorded -> FULL)
  main recorded since mb     -> line-2 conflict, DIRTY, merge_pr.sh refuses
                             -> local update with ledgermerge -> recorder re-records S both moved
                             -> CI-1 rerun -> CLEAN -> server merge
```

## 3. Alternatives, and why they lost (replaces ec124bc293 section 3)

- **The main-side writer** (round 2): a new writer and identity on a protected branch (0011) and a push that
  triggers itself. It would remove `dirty`'s local update and delta review, since only main records. Kept as
  **decision: owner**. Refused or unanswered, P2 ships the PR-side shape above under section 2's stop rule.
  Carry: #3885
- **Record at `merge_group`:** a commit there never reaches main without a main writer, so it collapses into the
  first alternative.
- **Keep round 2's per-span arms with `--union` recording:** unsound by ec124bc293 section 1's example: a union of
  edges recorded on two texts is not a recording of the merged text.
- The "require up-to-date before merge" alternative of ec124bc293 is dropped: the line-2 conflict already forces
  an update for every recording pull request with a concurrent recording merge.

## 4. Decisions, now ruled by the orchestrator

- This group, P2, owns the case-select table plan. `design/r11-ci-3885-rest` f139601cee does not.
  `handoff-wip/r11-ci-case-select-p2` 395ab196f5 compares the table with the head, so it is unsound by
  ec124bc293 section 1; it is superseded and the fixer does not build on it.
- Item 4 (the recorder) rides in P2, sharing item 2's arm.

## Figures

Measured at b0a4ae22de over `git rev-list --first-parent --merges 658fcae30b..b0a4ae22de`. For each merge m with a
second parent, mb is `git merge-base m^1 m^2`. Editing: `git diff --name-only mb m^2 -- tests/entities.py
tests/features.py` is non-empty. Concurrent: `git diff --name-only mb m^1` on the same pathspec is also non-empty.
Same-script: some path is in both lists.

- G14: 36 merges; 22 editing either script; 16 of them concurrent (the `dirty` rate, 16/22); of those 16,
  13 same-script (pay the recorder run and the delta review) and 3 cross-script.

## Notes for the fixer

- Carry: R11-CI-CASE-SELECT-P2 (item recorded-at-line) -- add a self-test row: two fixture tables recorded at
  different heads conflict in a plain `git merge-file`. Mutant: `save` keeps the old `recorded_at`, and the two
  tables merge textually with no conflict. Section 1's soundness rests on this row.
- Carry: R11-CI-CASE-SELECT-P2 (item single-flag) -- the recorder step runs `python3 tests/case_select.py record
  tests/<script>.py`, without `--union` and with the default table. It is not `--single`, which is a
  tests/derive_closures.sh flag (tests/README.md). Confirm on a fixture that `record` without `--union` replaces
  the script's entry whole, so no span from an older text survives.
- Carry: R11-CI-CASE-SELECT-P2 (item driver-installed) -- the driver is installed in every seat session by
  .claude/hooks/session-start.sh (it runs `tools/merge/ledger_merge.py --install` when
  `merge.ledgermerge.driver` is unset); a human clone or any other merger has no such guarantee. So the plan does
  not trust the merge: `save` writes a digest over the entry's `blob` and spans, `merge_tables` never recomputes
  it but carries it as it carries `blob` (the side that moved, ours when both did), and the plan reads an entry whose digest does not match as FULL `stale: entry digest`, which also makes the
  recorder fire. Mutant: the plan skips the digest check, and a hand-resolved table with ours `blob` and mixed
  spans selects SCOPED.
- Carry: R11-CI-CASE-SELECT-P2 (item stale-since) -- unchanged from ec124bc293.
- Carry: R11-CI-CASE-SELECT-P2 (item mergebase-text) -- unchanged from ec124bc293.
- Carry: #3885 (item gate-mods) -- unchanged from round 2.
