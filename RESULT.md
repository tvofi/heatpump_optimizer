COMPLETE
Fix review: blocked cbb8ba20643d44a5ae7fc987263977e7d053bbcd class-open: replan.dependency_graph through roster_lib.discharged, closeout.main, orchestrator_tick._roster, beat_jobs._closed_topics

# Review of r13-derived-done, round 1

Base dfbf802919, roster handoff/audit-r12-roster at 073e388475. The brief gave no bus nonce. All harnesses here are the reviewer's own, except `ev/test_real.py` of the handoff.
`done_why` itself judges as written. What blocks is around it: the planner and the closeout still call the same groups finished, the documented repair is refused, and a load gets slow as the round finishes.

## Blocking

### B1. The planner counts the groups the rule reopens as done
`derive_done` writes `carries-open`. `tools/plan/replan.py` `dependency_graph` then takes `is_done(g) or roster_lib.discharged(g, legacy)`, and `discharged` is true for `carries-open` with a recorded merge commit and no *unmarked* carry. One r13 roster, every group marked done:

| group | rule reads | planner reads |
|---|---|---|
| no carry | carries-open | **done** |
| carry dismissed | carries-open | **done** |
| carry moved | carries-open | **done** |
| carry implemented, sha not on main | carries-open | **done** |
| carry unmarked | carries-open | open |
| carry proven on main | done | done |

So the case this change exists for is still planned as finished, and what is `after` it is released. `build_plan` feeds the plan pages and the state docs.
Way out: `discharged` must not outvote `done_why`; one predicate for both, with a test that drives `dependency_graph` on a derived roster.
Carry: dismissed: to be fixed in this change before merge

### B2. Readers that never pass the rule
They parse the file themselves, so a `done` written straight into it is believed:
- `closeout.py` `main` (`json.load` of `--roster-file`). On the roster above it names 1 blocker (the live group); on the derived roster it names 6. This is the check that closes a round.
- `orchestrator_tick.py` `_roster` at a ref (`git show` and `json.loads`; its `--roster-file` path does derive).
- `beat_jobs.py` `_closed_topics` (`json.loads`, then `open_groups`).
- `load_roster_file` on a copy not named `wave-r<N>-groups.json`: round unknown, read as written.

The tick and beat_jobs were read, not driven. `roster_edit.write_roster` corrects a false done at its next write, which limits this to the time in between.
History counters (`flow_metrics.roster_events`, `merge_throughput`) read old commits raw. That is a record of what was written, and I do not ask for a change there. `roster_queue show` prints the stored word. `loop_ledger` MERGED counts `carries-open` as merged on purpose.
No overlay under `tools/` calls these: no tracked path there has the word.
Carry: dismissed: to be fixed in this change before merge

### B3. The documented way out is refused
`roster_lib.py.md` says of a re-cut sha: drop the carry, append it again, mark it. After the drop, `append-carry` refuses: "is carries-open; a carry goes to the live group owning the seam" (`carry_receivable`). A group with no carry is refused the same way, and that was 102 of the 152 in the handoff's table. A drop followed by the refusal also loses the carry's text.
What works is undocumented: `set-stage in-progress`, `append-carry`, `mark-carry implemented`, `set-stage done`. I ran those operations; the result reads done.
Way out: let `mark-carry` replace an `implemented` mark whose sha is not on main, and give a group without carries one operation that records its own commit.
Carry: dismissed: to be fixed in this change before merge

### B4. Speed: about 47 s per load once a round is finished
`_touched` runs up to five git commands per carry, one of them the whole first-parent list. Box of 4 cores, page cache dropped for cold:

| roster | clone | cold | warm | git calls |
|---|---|---|---|---|
| live, read as r12 | full | 0.02 s | 0.01 s | 0 |
| live, read as r13 | full | 3.43 s | 3.34 s | 105 |
| finished (156 done, 317 carries on main) | full | 48.36 s | 47.44 s | 1585 |
| live, read as r13 | shallow | 0.05 s | 0.03 s | 10 |
| finished | shallow | 0.48 s | 0.38 s | 164 |

The finished roster is synthetic: the live one with every carry marked with a real first-parent sha. The live roster is quick only because the first unproven carry ends each group. Every tool that loads the roster pays this on each call.
Asking git once for all marks (`rev-list`, `rev-list --first-parent`, `cat-file --batch-check`, `diff-tree --stdin`) took 0.65 s for the 23 distinct shas of the live roster. That is a cost sketch, not a tested replacement.
Carry: dismissed: to be fixed in this change before merge

### B5. Conditions no self-test holds
26 removals, one at a time, each against its file's self-test at this head (postmerge with `--no-mutants`): 15 killed, 11 survived.

| survivor | what is unguarded |
|---|---|
| `show_roster` does not derive | **the main reader**; only the file reader is tested |
| stage test in `derive_done` dropped | an in-progress group would be rewritten to carries-open |
| shallow refusal in `write_roster` | a shallow clone would write every done as open |
| directory clause (`f + "/"`) | the check named "a directory in files covers what is under it" tests only `files=("a",)` against `a.py`, a non-match |
| `full in line`, first-parent test | a main-into-branch merge would count all it brought |
| `-c` to `-m` | the same, for the other merges |
| `rca-done` left out | half of DONE_STAGES |
| git cannot read the diff | reported as "touches none"; reads open either way |
| `kind != "implemented"` to `kind is None` | the sha test behind it catches most; a dismissal reason that looks like a sha would pass |
| sha shape | mostly equivalent: the ancestor test behind it fails; a ref name would pass |
| close-group, unreadable issue state | it would close an issue it could not read |

Killed: no carry, unmarked, on main, touch, directory slash, merge against first parent, only the first carry, round, file reader derives, write derives, close-group why, stage, other owner, dry run, already closed.
The first six rows need a test. The `sha shape` and `git cannot read` rows need none.
Carry: dismissed: to be fixed in this change before merge

## 1. The rule attacked

Reads done with work missing:

| case | rule | how likely here |
|---|---|---|
| a commit that touches a listed file for another reason | done | likely by mistake: a hand mark names a nearby commit |
| one batch merge named for every carry | done | the usual shape: r12 has 56 implemented marks on 23 shas, one sha 15 times; 7 of the 23 are first-parent merges, touching a median of 211 files |
| the commit is reverted later | done | rare |
| the revert itself named | done | very rare |
| `done` written straight into the file | open by the two loaders, done by B2's readers | rare, by hand |
| old copy of the roster under another name | done | rare |

Reads open though finished:

| case | rule | way out |
|---|---|---|
| squash, branch sha named | open | name the squash commit (reads done); the edit is B3 |
| batch re-cut | open | same, B3 |
| batch merge that keeps the commits | done | none needed |
| carry that needs no code, dismissed with a reason | open for ever | only by dropping the carry, which drops the reason |
| carry moved | open for ever | the same |
| no carry | open | B3 |
| group with no `files` | open for ever | set-files; 51 of 234 r12 groups list none |
| `./a.py` in files | open | none in r12 |
| shallow clone, or a roster file outside a repository | open, without a word | the writer refuses in a shallow clone; the readers give no hint |

Note: harness: the touch test proves that a commit is near the work, not that it is the work. For a batch merge it proves almost nothing. Requiring the PR's own commit, or refusing a first-parent merge when a narrower commit exists, would be stronger. The document should say which of the two it proves.
Carry: dismissed: a stated limit of the rule, for the author to write down
Note: harness: readers in a shallow clone should print one line saying that done could not be checked.
Carry: dismissed: small addition to this same change

## 2. Readers and writers
- Through the rule: everything that uses `show_roster` or `load_roster_file`, `roster_edit` (at the write), `roster_queue` and `roster_sync` (both write through `write_roster`), `postmerge close-group` (asks `done_why` directly).
- Second rule: `replan.dependency_graph` (B1).
- No rule: B2's list.

The reader list comes from a text search plus my reading of the code named in B1 to B3; a few minor file readers (`sweep_gantt`, `group_costs --roster`, `brief_lint.mjs`, `round_metrics`) were found and not followed to a consumer.

## 3. "To settle before merge"
1. Round 12 read as written: **accept**. Closed rounds never had the marks.
2. No carry is added automatically: **not settled, blocks through B3**. `roster_sync` knows the merge commit when it closes a group; adding the group's own carry there would remove the hand work.
3. Dismissed and moved carries: **my advice is to count them**, dismissed with its reason, moved if the destination exists and holds the text, and always beside at least one implemented carry. In r12 there are 30 dismissed and 103 moved marks. As written, such a group can close only by deleting the record. This changes the rule's wording ("every carry proved on main"), so it is **the owner's decision**; I did not block on it.
4. `close-group` as a new command: **accept**. It asks the rule itself and keeps an issue another open group lists. A pull request's closing keyword still closes issues past it; the document should say so.
5. Budgets: **accept**. `tests/structure.py` and `policy_lint.mjs` exit 0 at base and head.

## 5. Self-tests at head
rc 0: roster_lib (150), roster_edit (337), postmerge (100, with its mutants), roster_sync, roster_queue, closeout, record_beat, plan_table, plan_page, gantt_drift, sweep_gantt, flow_metrics, handover_prompt, pr_cap, loop_ledger, carry_audit, cloud_dispatch, replan, orchestrator_tick, merge_train, review_packet, state_docs, record_row, batch_build, merge_throughput, bottleneck_check, ci_pause, ci_priority, owed_watch, churn_guard, open_driver, resume_doc, outside_intake, gate_priority, cancel_superseded, group_costs, size_durations, beat_jobs, round_metrics, check_scopes (passed at base too).
Not run: `tests/entities.py` stops at base and head alike, homeassistant is not installed in this box. The gate and prepr.sh were not run. The lint ran without `--pr-body`, so no red history was read.
The handoff's `ev/test_real.py`: PASS at head, AttributeError on `done_why` at base, as it claims. It now lists 4 fully implemented groups, not 3; the roster has moved since.

## 6. Rosters up to round 12
Identical at base and head: all 11 `wave*-groups.json` files in the tree, by `show_roster` and `load_roster_file`, and the same 11 at the live roster branch by `show_roster`.
No version, notes, test or production file is in the diff. The base is the head of main.

## Harness for B1, B2, B3
In a scratch repository with one commit `sha` touching `a.py`, commit `dev/programme/rosters/wave-r13-groups.json` with the six groups of B1's table (`files: ["a.py"]`, `resume: {stage: done, commit: sha, pr: 1}`) and one in-progress group, and point `origin/main` at it. Then:

```python
r, _, _ = replan.load_roster(repo, "main")
replan.dependency_graph(roster_lib.groups_of(r), {})[2]              # B1: the planner's done set
closeout.roster_blockers(json.load(open(path)), "R13-CLOSEOUT-CLEANUP")            # B2: 1 name
closeout.roster_blockers(roster_lib.show_roster(repo, "main"), "R13-CLOSEOUT-CLEANUP")  # B2: 6 names
roster_edit.op_append_carry(roster_lib.show_roster(repo, "main"), "R13-NOCARRY", "x")   # B3: Refuse
```
