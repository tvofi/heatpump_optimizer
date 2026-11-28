# Design note: R11-CI-CASE-SELECT-P2 (plan, selection, fail-safe, run.sh wiring), revision 3

- Base, and the code read: `origin/main` b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba. There is no predecessor handoff
  (R11-OUTSIDE-CI-3885 is done). P1 merged as #3896 (658fcae30b).
- This revision answers `design-verdict/R11-CI-CASE-SELECT-P2` 0ee46752b3 (revise at d2a98ca118). It replaces that
  note's section 3 items 2 and 4, the diagram, the stop rule and section 7's first decision. Sections 1, 4-6 and the
  figures G1-G11 of d2a98ca118 stand, and so does the approved `design/R11-CI-CASE-SELECT` 25fa1f76 (verdict
  b7e7f57f), except where this note says otherwise.
- **No finder harness: owner report** (tvofi, 2026-11-25, quoted in the approved note).

## 1. Point 1: freshness moves to the pull request, and the validity rule is re-cut for it

**The main-side writer is withdrawn.** The verdict is right: no job at the base pushes to main, and
`closures-autofix` (.github/workflows/tests.yml "closures-autofix:") commits to `github.head_ref` on same-repo
pull requests only. The `closures-autofix` analogy now holds, because the new job is that job's shape.

**Round 2's validity rule does not survive PR-side recording. This is a finding of this revision.** Two pull
requests A and B branch from one main. A edits span Y so that it reads a name n. B edits span X so that it binds n.
Neither moves the header, and the script merges as text with no conflict. Each re-records at its own head, so
neither recording sees the edge Y needs X. `merge_tables` unites both sides' `needs`, so the union lacks it too. At
the merged main every round-2 arm passes: `recorded_at` is an ancestor, the header equals `header_hash`, and every
span hash matches (Y is A's text, X is B's). The next pull request that edits only X selects fwd(X) without Y:
it runs SCOPED and wrong. A concurrent header move fails safe (the header arm fires), but a concurrent span edit
does not.

**The re-cut rule (item 2):** the table is valid for a script at the merge base only if the entry's `blob` equals
`git rev-parse <merge-base>:<script>`. Otherwise the script runs FULL with `CASES: FULL <script> -- table stale:
blob since <recorded_at>`. The `recorded_at` ancestor arm stays, for the production-file side the approved note
gave it. The header and span-hash arms become implied by blob equality. They stay only as self-test rows.
- Blob equality means the table was recorded from exactly the merge base's text, so every `needs` edge was observed
  on that text. That is the only property selection relies on.
- `merge_tables` already keeps this sound. When both sides moved `blob` it takes ours (tests/case_select.py
  `merge_tables`, the "for key in" loop), which matches neither side's text when both edited the script, so a
  concurrent edit always reads stale. When only one side moved it, the merged text is that side's, because main did
  not touch the script, and the entry is fresh.
- The `recorded_at` that `merge_tables` writes is the lexicographic max of the two SHAs. Both sides are ancestors
  of the merged main, because the train merges with `--merge` (tools/audit/seat/merge_pr.sh "--merge
  --match-head-commit"), so the arm holds whichever one is picked. Under a squash merge the arm would fire forever.
  The fixer adds a self-test row that reads this.

**The recorder (item 4), PR-side.** A new step on `closures-autofix`'s pattern (same-repo `pull_request` only,
committing to the head branch, retriggering under CI-1) runs only for a script whose blob differs between the merge
base and the head **and** whose table entry's `blob` differs from the head's. It records that script with
`--single`, without `--union`, at the head, and commits tests/case_closures.json alone.
- **Termination.** At the retriggered head the entry's blob equals the head's, so the step does nothing.
- **Self-selection.** tests/case_closures.json is excluded from the plan's changed set, because it is the plan's
  input and not a script dependency. The fixer confirms with `stats` that no span of tests/entities.py or
  tests/features.py lists it. If one does, that span runs on the retriggered head.
- **Its own grading.** The recording run is a full run of the script. On that head it replaces the gate's run of
  the script and grades by its exit code, so the editing PR pays the recorder overhead and nothing twice.
- **A PR that merges main in** after a concurrent edit has a head table whose blob is ours. The step fires again
  and re-records at the up-to-date head, so the PR merges fresh.
- **What stays stale.** A PR that is not up to date with a concurrent edit to the same script when it merges leaves
  main stale for that script. Branch protection does not require up-to-date
  (tools/ci/fixtures/ruleset/ruleset_23698884.json "strict_required_status_checks_policy"). Main then runs FULL for
  that script on every PR until the next editing PR merges fresh. In the window, G13 of the G12 editing merges were
  concurrent (enumerator in the figures).

## 2. The stop rule, priced per pull request

For each script, over the replayed window (the approved evidence 5, 658fcae30b to the merge base):

    saved  = Σ over PRs that select the script, do not edit it, and see a fresh main:  full − scoped
    cost   = Σ over PRs that edit it:  full × overhead  +  one CI-1 retrigger run of the PR
    stale  = the PRs that fall in a stale-main interval after a concurrent merge (they pay full, saving 0)

Item 4 and items 1-3 ship together only if `saved > cost` for tests/entities.py or tests/features.py, counting
`stale` at the window's measured rate. Otherwise the figures go to the orchestrator and nothing ships. The CI-1
retrigger is priced at that PR's measured umbrella seconds, not the script's.

```
PR edits S: plan(mb, head, table) -> blob(mb:S) == entry.blob ? SCOPED(ii...) : FULL stale
            recorder step: blob(mb:S) != blob(head:S) and entry.blob != blob(head:S)
              -> record S at head (Linux) -> commit table to head_ref -> CI-1 rerun -> no-op
PR not editing S: plan -> entry.blob == blob(mb:S) ? back*(i ∪ fwd(i) ∪ pick) : FULL stale
merge (--merge): merge_tables -> blob fresh iff main did not touch S since the PR's merge base
```

## 3. Alternatives for point 1, and why they lost

- **The main-side writer** (round 2): a new writer and identity on a protected branch (0011), and a push that
  triggers itself. Kept only as **decision: owner**. If the owner allows it, it removes `stale`. If the owner
  refuses, P2 ships the PR-side shape above, under section 2's stop rule. Carry: #3885
- **Require up-to-date before merge, for PRs that edit a selected script** (in `merge_pr.sh`): this removes `stale`
  at one update-and-rerun per concurrent PR (G13 in the window). It changes the merge procedure, which is
  `standing-merge.md`'s, so it is **decision: orchestrator**, priced in the same replay. Carry: #3885
- **Record at `merge_group`:** the queue's head is exactly the merged text, but a commit there never reaches main
  without a main writer, so it collapses into the first alternative.
- **Keep round 2's per-span arms with `--union` recording:** unsound by section 1's example, because a union of
  edges recorded on two texts is not a recording of the merged text.

## 4. Self-test rows added (tests/case_select.py `--self-test`), failing first

- The section 1 scenario as fixture tables merged through `merge_tables`: the result is FULL `stale: blob`.
  Mutant: the validity check reads the header and span hashes instead of `blob`.
- One-sided edit merged: fresh, SCOPED. Mutant: `merge_tables` takes theirs `blob` when both moved.
- `recorded_at` after the merge is an ancestor on a `--merge` fixture repo.
- The recorder step's predicate: the head with a fresh entry does nothing. Mutant: drop the entry-blob conjunct,
  and the step loops (it re-records on every head).
- Null: a fixture table recorded at the merge base's text gives SCOPED, with no FAIL.

## 5. Hot files, routing

- Hot files as in round 2, plus .github/workflows/tests.yml, which is the `closures-autofix` job's file, so the
  merge push goes FULL.
- **Decision: orchestrator**, still open from rounds 1 and 2: plan ownership against `design/r11-ci-3885-rest`
  f139601cee, and the stepping fixer's `handoff-wip/r11-ci-case-select-p2` 395ab196f5, which compares the table
  with the head and is unsound by section 1. Carry: #3885
- **Decision: orchestrator:** whether item 4 rides in P2 or as its own part. It now shares item 2's arm, so this
  note recommends P2. Carry: #3885

## Figures

These are measured at b0a4ae22de over `git rev-list --first-parent --merges 658fcae30b..b0a4ae22de`. For each merge
m with a second parent, mb is `git merge-base m^1 m^2`. A merge is editing if `git diff mb m^2` touches the script,
and concurrent if `git diff mb m^1` also touches it.

- G12: editing merges, tests/entities.py 16 and tests/features.py 13, of 36 merges
- G13: concurrent among them, tests/entities.py 9 and tests/features.py 5

## Notes for the fixer

- Carry: R11-CI-CASE-SELECT-P2 (item stale-since) -- print the stale arm on every FULL and the stale-main
  interval's start, so that a script left stale by a concurrent merge shows on every pull request.
- Carry: R11-CI-CASE-SELECT-P2 (item mergebase-text) -- `blob` at the merge base is read through
  `git rev-parse <mb>:<script>`. A shallow checkout lacks it, so it is FULL, never SCOPED.
- Carry: #3885 (item gate-mods) -- unchanged from round 2.
- The verdict's item digest-baseline. Carry: dismissed: the gate it constrains is cut (round 2, R1)
- The verdict's item logging-ids. Carry: dismissed: the gate it constrains is cut (round 2, R1)
- The verdict's item carry-grammar. Carry: dismissed: respelled in the two lines above
