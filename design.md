# design/r13-one-record: one record for each job (R13-ONE-RECORD)

Base: `main` at 33fe6194ce, `plan/r13` at c789cdac7b, ADR-R13-017. Owning seam: governance records, in one new module `jobs.py` in `tools/audit/seat/`, called by `bus.sh`, `cloud_dispatch.py`, `orchestrator_tick.py` and `roster_lib.py`. Prototype at 1774dd6f105a: `spike/jobs.py`, 340 lines, tried on a scratch origin (`spike/trials.txt`).

## In short

- **A job is one entry in one queue, and one record.** The branch `jobs` is the queue; only the lead writes it. The branch `job/<id>` is the record; only the seat that holds the job writes it. Its first commit is the claim, each later one a sign of life, its `RESULT.md` the result or the verdict.
- **One way out.** `jobs.py close` is one push that happens whole or not at all: the job leaves the queue, its record goes to the archive, a design review's verdict lands on `design-verdict/<group>`. It refuses a fix verdict that is not signed and posted. So no verdict is left behind unseen, as two approved designs were for three hours.
- **What was asked moves to origin.** Today that is the file `dispatched` on one machine, and a reviewer on another machine is refused when it hands in its verdict (run on the base, `spike/trials.txt`). The relay, `review/<pr>` and `probe/rev-*` exist to carry it past that.
- **About 1,950 lines of `main` go and about 770 come.** 453 more go in five files that live only on dispatch branches. Counted by line ranges, not yet cut.
- **No database, though the count is just over the limit** (21 %, under Refused): this shape refuses the same cases without one. **Three pull requests,** not one of size M.

| measured on 1 and 2 January | |
|---|---|
| from an approved design review to `design-verdict/<group>` | 32 to 265 min, 8 designs |
| places a fix verdict is written | 4: `probe/rev-*`, `review/<pr>`, `verdict/<pr>`, the comment |
| branches one job leaves | 3 to 4; of 2,780 claims, 464 have a result branch of the same name |
| review results whose first line no tool reads (`request_changes`) | 23 of 127 |
| roster writes of a stage that only repeat a claim | 52 of 193 |
| silence of a working seat | at most 10 min in 99.5 % of 11,545 gaps, over 30 min in 15 |

**Tried on 250 real jobs of this round** (`spike/replay.py`): their 796 branches became 1 branch and 250 archived records. No commit was lost and no result changed. The close delivered 13 design verdicts, and refused 4 reviews whose first line no tool reads until the lead called them void. It took 0.9 s in the middle. The objects of those branches that `main` lacks take 148 MB on disk, those of the queue with its whole log 0.8 MB. A whole new clone gains less: 769 MB after 801.

## Shape

```mermaid
sequenceDiagram
  Lead->>Queue: add (brief, Head, Rank), tell (message)
  Seat->>Record: take, creates the branch, which is the claim
  Seat->>Record: say, a sign of life
  Queue-->>Seat: the messages not yet read
  Seat->>Record: done, RESULT.md with its first line checked
  Lead->>Verdict: confirm, a fix review only, signs and posts
  Lead->>Queue: close, one push for queue, archive and design verdict
```

1. **The queue.** `<id>.md` holds a header (Kind, Model, Subject, Head, Rank, Silent), a blank line and the brief; `<id>.say` the lead's numbered messages. A lead write that meets another is made again on the new tip: two at once kept 60 of 60 messages, in order. `add` refuses a wrong header; a broken brief is a line on the board, and the others still go out.
2. **The claim.** `take <model>` creates `job/<id>` for the open job with the lowest Rank, so the critical path goes first. Origin refuses a branch that exists: one seat wins. A push whose answer is lost is read back, so a seat does not lose a job it holds. The commit carries `Seat:` as R13-GATE-writer-reviewer's `seat_name.sh` (4a46bc9b7c29) gives it. Claim and id take the place of the nonce, which stands in a public prompt today. `take` passes over a job whose `Not:` names this seat; for a review `add` puts there who wrote the commits under review, as `seats.py` of that group finds them. The claim's commit holds the brief, so the archive keeps the question with the answer. `say` and `done` refuse a seat that the claim does not name.
3. **Sign of life and messages are one call.** `say` pushes the result files and prints what this seat has not read. A commit of unfinished work can hang on it, as now. `wait <file>` does it once within 270 s and answers WAITING, so it means a living seat. A message counts as read by the call after the one that printed it, and `done` is refused while one is unread.
4. **The result.** Only `done` marks its commit as a result, and `board` and `close` count no other: a half-written verdict saved by `say` is still the seat's. The mark stands while `RESULT.md` stays as `done` pushed it, so a late sign of life does not take a verdict back. `done` checks the first line while the seat is there to mend it: the patterns of `bus.sh`, letter for letter, and the head that was asked. They stand once, in `jobs.py`; `ledger.py`, `cloud_dispatch.py` and `beat_jobs.py` read design verdicts by them. For a fix review `done` also runs the other checks of `push_verdict`, such as carries and survivors. A job that cannot be done ends with `Stopped: <why>`.
5. **A fix verdict.** `bus.sh confirm <id>` reads the record, runs the same checks again, signs onto `verdict/<pr>`, posts and closes. Whether it is posted is read from the pull request, by the comment's `bus: verdict/<pr> at <commit>` line, and `close` asks for that comment's id. So `confirm` may be cut off anywhere and run again, also with an empty state folder, and posts once. A review asked at the handoff has the topic as Subject: `confirm` finds the open pull request of `fix/<topic>` or `fix/<topic>-pr` and asks `review_carry.py`, as the relay does; until there is one the board says so, and `rekey` goes. The comment keeps its first line, its `Seat:` and its `bus:` line, and gains `Asked: <utc>` from the queue, so `stale_merge` in `merge_train.py` compares two comments. Only a verdict that says `pending-ci:` waits for green, as now; its six red hours count from the red check's own end, so nobody has to remember them.
6. **The board** is worked out from origin at each read: OPEN, RETURNED, SILENT (30 min) and STRAY, a claim that crossed a close: that seat's next sign of life tells it to stop. A line's key is the job and its commit. An origin that does not answer is exit 2, never an empty board. It replaces the script outside the tree that gave every line without a number the same key. The pass that calls the relay today then calls `confirm` for each returned fix review and `close` for each returned design review, so no verdict waits for somebody to notice it. With 100 live jobs the board took 4.1 and 4.6 s.
7. **The archive** is `refs/jobs/done/<id>`: the same commits under a name no clone fetches unasked. The queue's log is its index. `close <id> <tip> "void: <why>"` is for a verdict that must not count, such as one on a design that has moved. A second try after a silent seat is a new job with `After: <id>`, so its seat is given the old tip.
8. **A group's stage** is worked out when the roster is read, beside `derive_done` in `roster_lib.py`, from the Kind of its newest job, live or archived: `design`, `design-review`, `in-progress`, and `handoff` from a fix's `Done: <commit>` until that commit is on main. From then on the file and `derive_done` speak, so the next part of a group is called ready and `carries-open` stays. A job that ended `Stopped:` or silent gives the group back. A clone without the jobs keeps the word in the file and says so; a failed read is never `not-started`.

| fact | written in, today | owner then |
|---|---|---|
| what was asked, of which model, at which head | `dispatched`, `dispatch/*`, the claim queue | `jobs` |
| who holds it | `claim/*`, and the group's stage | first commit of `job/<id>` |
| messages | `inbox/*` | `jobs` |
| sign of life | `handoff-wip/*-comms` | commits of `job/<id>` |
| result | `probe/pre-t-*`, `probe/rev-*`, `probe/revt-*`, `review/<pr>` | `RESULT.md` in `job/<id>` |
| a verdict that counts | `verdict/<pr>` and the comment; `design-verdict/<group>` | the same; only `confirm` and `close` write them |
| a stop | the stop file on `handoff-wip/*` | `Stopped:` in `RESULT.md` |
| what is owed | the ledger, and four lists of lines dealt with | `board`, stored nowhere |
| finished work | nowhere | `refs/jobs/done/<id>` |

**Goes.** In `bus.sh`: `dispatch_binding`, `dispatched_to`, `review_status`, `rekey`, `dispatch_handoff`, `watch`, `push_design_verdict`, about 480 lines with tests. In `cloud_relay.sh`: the verdict path, about 950, and the no-return arm, about 215. Pages, and the kinds of `ledger.py` and `orchestrator_tick.py` about a verdict under way, about 320. The files `dispatched`, `rekeyed` and `cloud-relayed`.

**Its readers, by `git grep` on the base.** `dispatched`: `orchestrator_tick.py`, `merge_train.py`, `cloud_dispatch.py`. `review/<pr>`: `pulse.py`, `review_strength.py`, `agy_cloud_dispatch.py`. `probe/rev-*`: these two, `review_packet.py`, `cloud_dispatch.py`, `ledger.py`, `orchestrator_tick.py`, `batch_build.py`, `owed_watch.py`, `ref_privacy.py`. `dispatch/*`, for whether and when a seat was asked: `cloud_dispatch.py`, `orchestrator_tick.py`, `owed_watch.py`, `beat_jobs.py`, `ledger.py`, `review_packet.py`, `topic_grammar.py`. Each moves in the part that removes what it reads.

**Stays.** `handoff/*`, `handoff-body/*` and `design/*` are code, texts and notes, not records. `verdict/<pr>` is signed, and 16 code files read it. `roster_queue.py` holds edits of the plan, not jobs, and has one writer already.

## Refused

- **One more relay arm, for design reviews:** the round's proposal. It adds a fifth copy, and what was asked stays on one machine.
- **The archive inside the queue's history:** every clone would fetch all of it again.
- **One archive ref that merges all jobs:** tried first; a merge at each close, and nothing gained: listing all 30,195 refs takes as long as one (0.95 s).
- **A tag per finished job:** there are 22,531 tags, and a clone brings them.
- **A database.** 19 cases of this round with known texts, classed by me alone: 3 needed one place for the record, 4 one writer or a key that cannot repeat, 6 one reader or a source that tells its age, 6 a check or the gate. A database refuses the 4, which is 21 % and just over the limit of 20 %. The names that can be created only once refuse the same 4, so beside this shape it adds none. The ruling counts new cases: count again after part 3, from the next findings of D11 and D13.

## Every kind

| kind of job | what it gets |
|---|---|
| fix, tool, design, finder, triage | one record; the code or note goes where it goes now, `RESULT.md` names its commit |
| fix review | `confirm` from the record; the gate reads the same comment |
| design review | `close` writes the verdict |
| outside contributor (`bus.sh adopt`) | main's copy adds the job and writes its record, after the same checks of the fork's commit |
| Antigravity | `Model: agy` in the same queue |
| a seat without a session id | `Seat: unknown`; the gate answers `missing`, as it does now |
| a pull request reviewed the old way | merges as today: `verdict/<pr>` and the comment keep their form |

**Null control for homes.** `git rev-parse HEAD:custom_components` is c6a200f3daa1 on the base and must be at all three heads. So every house is byte for byte the same: one or more zones, one, two or joined tanks, every valve mode, with and without hot water, no switch, no room sensor, Off. A home sees nothing on updating. The architecture score reads `custom_components/` only: dS 0.

## Tests that fail first

| test | mutation that must turn it red |
|---|---|
| `jobs.py --self-test`: two seats at once, each job held once | the empty lease in `take` |
| two design reviews returned, one closed: its verdict is on `design-verdict/`, the other is still owed | the line's key; the verdict's move in `close` |
| `close` is refused when the record moved, the design moved, or the fix verdict is not on `verdict/<pr>` | each comparison |
| `done` is refused for another head than asked, for `approve <sha> with notes` and for `revise <sha>` without a class | the Head comparison; the patterns |
| a verdict in `RESULT.md` saved by `say` leaves the job held | the mark of `done` |
| the seat that wrote the head gets `NO-JOB`, another seat gets the review | `Not:` |
| a seat the claim does not name is refused, and the message is still unread for the holder | the `Seat:` comparison |
| `done`, then a bare `say`: still RETURNED; then a `say` with another `RESULT.md`: held | the mark carried on |
| `say` cut off after its push: the next one shows the message again; `done` is refused while one is unread | the order of print and mark |
| `add` refuses each wrong header; a broken brief put in by hand stops neither `take` nor `board` | each check |
| origin gone, or taking no push: exit 2; a push whose answer is lost counts as made | 2 to 0; the read-back in `push` |
| null control: closing a job that is no review moves no verdict branch | the test for `Design review:` |
| `bus.sh --self-test`: `confirm <id>` cut off between signing and posting, or after the post, its state folder emptied, run again: one comment, then closed | the read of the comment |
| the same record before and after its pull request opens: a line on the board, then posted | the lookup |
| a verdict with `pending-ci:` is not posted before green | the hold |
| `merge_train.py --self-test`: a later block at the same head stands, by `Asked:` alone | the comparison of the times |
| `ledger.py --self-test`: a design whose review stands in the queue is not called owed | the lookup |
| `prune_refs.py --self-test`: `jobs` and every `job/*` in it are kept; today both are tagged and deleted once 6 h old | the guard |
| `roster_lib.py --self-test`: a fix closed with `Done:` reads `handoff` until its commit is on main, then the word in the file, `carries-open` too; `Stopped:` reads `not-started`, no jobs in the clone keeps the word in the file | the lookup |

## Order

1. **The record, and design reviews through it.** (a) `jobs.py`, self-test, page, its `INERT` line in `tests/closure.py`, its step in `governance.yml`, the guard in `prune_refs.py`; (b) design reviews by `add` and `close`, `push_design_verdict` goes, and `design_reviews_owed` in `ledger.py` asks the queue (Kind, Subject, Head) where it asks `dispatch/design-reviewer-*` now. 1a waits for nobody; the line in `tick_loop.sh`, the pass, follows R13-LOOPS-end. Three neighbours edit `closure.py` and `governance.yml` too: one line each, a merge and not an edge. Its line in `orchestrator.md` follows R13-POLICY-standin.
2. **Fix verdicts.** (a) `confirm <id>` and `Asked:`; (b) the relay's verdict path, `review/<pr>` and the registry go with their readers. After R13-GATE-writer-reviewer, R13-DOCS-CHANGE-FIRST, R13-CHECKS-SAY-RED and the trial baseline, which edit the same files, and after R13-RECORDS-ONE-READER.
3. **Prompts, claims, roster.** (a) `publish_seat` in `cloud_dispatch.py` adds to the queue, and every seat starts with the same short text, `take <model>`; `designer-owed` in `beat_jobs.py` asks the queue; (b) `in-progress` is derived; (c) the no-return arm and the five files go; (d) Antigravity's queue joins. After R13-POLICY-standin, R12-OWNER-BUG-CAUSE and R13-ROSTER-derived-done.

No code for the change-over: jobs already asked finish with the tools at the commit before, in a checkout the lead keeps until they are in. An old and a new verdict at one head read "undecidable", as a missing time does today, and one new review settles it.

## The live reviewer's 24 objections (its file at a6f938d3c344, and 24 from the next one)

All are taken, 7 with one part refused. 1 to 8, 18 and 24 block a part.

- **Tried in the prototype:** 1, a draft is no result. 2, no close before the post. 3, only the seat in the claim writes. 4, a message cut off is shown again. 5, the grammar of `bus.sh`. 9, no review of one's own fix. 13, the brief lies in the record. 18, a wrong header stops nobody. 24, a sign of life after `done` leaves the verdict standing.
- **In the shape above, not built:** 2, `confirm`. 7, the group's stage; refused is that only a group no job ever named reads `not-started`, since a stopped build is owed again. 8, only `pending-ci:` waits. 11, the number. 19, the end of `wait`.
- **For the builder, not built.** 6: 1b also changes the design reviewer's prompt in `cloud_dispatch.py`, and 3a moves `replan.py` too. 10: `review_freeze` in `cloud_relay.sh` reads the queue, in 2b. 12: `bus.sh dispatch` and the handoff keep today's refusals and end in `add`; by hand `add` refuses a fix review. 14: the verdict carries `job: <id>` in the nonce's place, for `proof_watch.py`, `review_strength.py` and `agy_cloud_dispatch.py`. 15: the two readers of a stop move in part 3. 16: a closed or merged pull request closes its review as `void: <state>`. 17: an OPEN line says model and age. 20: a job for a seat that pushes through the courier is in a pool of its own, and its start text names the id, so nobody races it. 21: under Order. 22: two days after part 1 the time from return to close is read for every design review since; over 30 min means the pass does not run. 23: the rules in the claim page of the dispatch branches move to the page of `jobs.py`, `add` refuses a brief without `Decision:`, `take` prints the comms of that moment, and `Model` is called `Pool`.

## Needs

- **The plan:** three parts for the group, and an edge from R13-RECORDS-ONE-READER to part 2. Its one read of a posted verdict must answer for `blocked` as well as `merge`.
- **The owner's approving review** for all three: they change `design-review.md`, `designer.md`, `fix-review.md`, `standing-dispatch.md` and `orchestrator.md`.
- **The courier's list** gains `job/r13-*`.
- **R13-CLOSEOUT-CLEANUP:** `jobs` is one of the 4 branches. New jobs leave no branch and need no tag. The round's present branches are neither converted nor deleted here.
- `ref_privacy.py guard` runs in the one push function. Nothing of a home and nothing of DX0 goes into a job.

## Open

- `confirm <id>`, the lookup of the pull request the derived stage and the builder's list above are designed, not built or measured. The 250 jobs ran on the prototype of 769347bf799c, before the objections. On a later one 60 real jobs ran, none of them a review: again no commit lost and no result changed. The change for 24 came after that and is tried on the scratch origin alone.
- A seat's question to the lead has no line on the board yet. Part 1 adds `ASKED`, for a sign of life that starts with `ASK`, until the lead's next message.
- Pushing `job/*` and `refs/jobs/*` to the real origin is not tried. Origin takes the parts today: create-only claims, 1,709 refs under `refs/prepr-receipts/`, atomic pushes by `prune_refs.py`. No workflow runs on a push to such a name.
- A record written without a pause is hard to close: 25 such jobs took 15 more tries in one run and 113 in another. Real seats write every 166 s in the middle.
- D14-s1-74, D14-s2-71 and D14-s2-73 are not in the count: their texts were not found.
