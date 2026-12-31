Fix done: bbe40a7bbfb51c5a591c9e15e721a1dcadf531db

# r13-derived-done, round 2: repairs of B1 to B5

Built on cbb8ba2064 (base: main at dfbf802919). Branch `handoff-wip/r13-derived-done-2`, three commits. Roster read at 073e388475. No pull request; nothing here merges before v12.0.0.

## Decision needed: pending owner confirmation

Dismissed and moved carries now count (`done_why`, one place). Dismissed counts by its reason. Moved counts where the destination exists and one of its carries holds the text. Both count only beside at least one implemented carry. This changes the ruled wording "every carry proved on main".

What it changes if the rule is applied to the real rosters (`ev/marks_change.py`):

| roster | marked done | proven before | proven now |
|---|---|---|---|
| df66eba7823 | 158 | 1 | 4 |
| 959f9dc24d8 | 166 | 1 | 4 |
| 370822a417 | 152 | 1 | 4 |
| roster branch, 073e388475 | 156 | 4 | 7 |

The same three groups change on each: R12-SEAM-actuation-release-F, R12-SEAM-config-flow-input, R12-SEAM-config-validation. The groups `ev/test_real.py` names as wrongly done still read open, 37 of 37 (14, 19 and 4). That script now passes the roster along, so moved carries are judged there too.

## Repairs

| item | what changed |
|---|---|
| B1 | The loader notes on each merged group why it does not read done, and `discharged` refuses a group with that note. So `replan.dependency_graph` cannot outvote `done_why`. The note lives in memory only; the writer strips it. |
| B2 | closeout, the tick at a ref and beat_jobs (`_closed_topics`, `carry_base_recheck`) go through the loader. A copy under another name is judged by the round most of its group ids name. |
| B2, readers the review had not followed | sweep_gantt, group_costs `--roster`, round_metrics and brief_lint.mjs each read the stage raw, and now go through the loader. So do three more found here: replan `--roster-file`, loop_ledger at a ref, and prune_refs, which decides from it which branches to delete. |
| B3 | `mark-carry ... implemented <sha>` may follow an `implemented` mark whose sha is not on main. The old mark stays in the text. New operation `record-commit <group> <sha>` for a group with no implemented carry. Page corrected. |
| B4 | Git is asked once for all marks: 8 calls for the finished roster, before 1585. |
| B5 | All six rows have a test, and so has `rca-done`. |
| 6 | In a shallow clone, or one without origin/main, merged groups read open and one line on stderr says so. The page says the touch test proves a commit is near the work, not that it is the work. |

In a shallow clone every mark now reads unproven. Before, a commit at the edge of the clone looked like a root commit that touched every file, and could read done.

plan_audit's reduced roster drops a done group's carry that moved to a group left out of it; otherwise that group would read open there only.

## Speed (B4)

Finished roster, 156 done groups and 317 carries, 4 cores, full clone, a fresh process each time, three runs each:

| | before (the review) | now |
|---|---|---|
| cold (page cache dropped) | 48.36 s | 0.86, 0.86, 0.86 s |
| warm | 47.44 s | 0.76, 0.74, 0.74 s |

The roster is synthetic, as the review's was: the live one with every carry of a done group marked by a random first-parent commit. Same answers as one git call per commit (`ev/speed.py`): 388 commits, among them inner merges, short shas and shas not on main, 0 differ; 468 group answers on the live and the finished roster, 0 differ.

## Tests

- Red before: each repair undone one at a time, against its file's self-test. 30 of 30 killed (`ev/mutants.txt`, named by B item). A first run left three survivors, all on the stage tests; the tests were made stricter.
- One derived roster drives 13 reader entries: show_roster, a copy, replan at a ref and on a file, closeout, the tick, beat_jobs, round_metrics, loop_ledger, group_costs, prune_refs, sweep_gantt, brief_lint. `carry_base_recheck` was changed but is not driven by that test; its own self-test passes.
- Self-tests of the changed files and their callers at base and head: 47 programs, exit 0 on both sides. brief_lint.mjs has no self-test flag; its no-argument run and its run on the r12 roster print the same at both and exit 0. Checks: roster_lib 172, roster_edit 344, plan_audit 116.
- The self-tests ran at 0622b3f5. The two later commits change only roster_lib's tests (rerun: 172, 0 failed) and two anchors of an older mutant harness (both plants run: killed).
- Rosters up to round 12 read as written, under their own name and as a copy (tested).
- tests/structure.py and policy_lint.mjs exit 0 at base and head. No budget file changed.
- Scripts the scoped gate selects, run singly at base and head: class_ratchet, doc_claims (494 checks), entities (3498), plan_view and card.mjs all exit 0.
- Not run: the gate itself (`tests/run.sh`), prepr.sh, and the body lint, so no red history was read.

## Limits, by choice

- Nothing appends a group's own commit when roster_sync closes it. Someone runs `record-commit`, or the group stays open.
- A moved carry is not followed further: two groups that each mark the same text as moved to the other would both count it.
- flow_metrics and merge_throughput read old commits raw, as the review accepted. `roster_queue show` prints the stored word. review_strength reads only branch names.
- brief_lint.mjs starts python once for each roster that has a done group. If that fails, the roster is reported as unreadable.
