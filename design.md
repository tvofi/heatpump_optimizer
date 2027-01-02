# design/r13-one-record: one record for each job (R13-ONE-RECORD)

Base: `main` at 33fe6194ce, `plan/r13` at c789cdac7b, ADR-R13-017. Owning seam: governance records, in one new module `jobs.py` in `tools/audit/seat/`, called by `bus.sh`, `cloud_dispatch.py`, `orchestrator_tick.py` and `roster_lib.py`. Prototype at 24ca12648e6e: `spike/jobs.py`, 283 lines, tried on a scratch origin (`spike/trials.txt`).

## In short

- **A job is one entry in one queue, and one record.** The branch `jobs` is the queue; only the lead writes it. The branch `job/<id>` is the record; only the seat that holds the job writes it. Its first commit is the claim, each later one a sign of life, its `RESULT.md` the result or the verdict.
- **One way out.** `jobs.py close` is one push that happens whole or not at all: the job leaves the queue, its record goes to the archive, a design review's verdict lands on `design-verdict/<group>`. It refuses a fix verdict that is not on `verdict/<pr>`. So no verdict is left behind unseen, as two approved designs were for three hours.
- **What was asked moves to origin.** Today that is the file `dispatched` on one machine, and a reviewer on another machine is refused when it hands in its verdict (run on the base, `spike/trials.txt`). The relay, `review/<pr>` and `probe/rev-*` exist to carry it past that.
- **About 1,950 lines of `main` go and about 720 come.** 453 more go in five files that live only on dispatch branches. Counted by line ranges, not yet cut.
- **No database;** the count is below. **Three pull requests,** not one of size M.

| measured on 1 and 2 January | |
|---|---|
| from an approved design review to `design-verdict/<group>` | 32 to 265 min, 8 designs |
| places a fix verdict is written | 4: `probe/rev-*`, `review/<pr>`, `verdict/<pr>`, the comment |
| branches one job leaves | 3 to 4; of 2,780 claims, 464 have a result branch of the same name |
| review results whose first line no tool reads (`request_changes`) | 23 of 127 |
| roster writes of a stage that only repeat a claim | 52 of 193 |
| silence of a working seat | at most 10 min in 99.5 % of 11,545 gaps, over 30 min in 15 |

**Tried on 250 real jobs of this round** (`spike/replay.py`): their 796 branches became 1 branch and 250 archived records. No commit was lost and no result changed. The close delivered 13 design verdicts, and refused 4 reviews whose first line no tool reads until the lead called them void. It took 0.9 s in the middle. Beside `main` a clone fetched 148 MB for those branches; for the queue with its whole log it fetches 0.8 MB.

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

1. **The queue.** `<id>.md` holds a header (Kind, Model, Subject, Head, Rank, Silent), a blank line and the brief; `<id>.say` the lead's numbered messages. A lead write that meets another is made again on the new tip: two at once kept 60 of 60 messages, in order.
2. **The claim.** `take <model>` creates `job/<id>` for the open job with the lowest Rank, so the critical path goes first. Origin refuses a branch that exists: one seat wins. A push whose answer is lost is read back, so a seat does not lose a job it holds. The commit carries `Seat:` as R13-GATE-writer-reviewer's `seat_name.sh` (4a46bc9b7c29) gives it. Claim and id take the place of the nonce, which stands in a public prompt today.
3. **Sign of life and messages are one call.** `say` pushes the result files and prints what this seat has not read. A commit of unfinished work can hang on it, as now. `wait <file>` does the same every few minutes until the file is there.
4. **The result.** `done` checks the first line while the seat is still there to mend it: the grammar, and that it names the head that was asked. For a fix review it also runs the other checks of `push_verdict`, such as carries and survivors. A job that cannot be done ends with `Stopped: <why>`, so nobody waits for the silence.
5. **A fix verdict.** `bus.sh confirm <id> [<pr>]` reads the record, runs the same checks again, signs onto `verdict/<pr>`, posts and closes. With the number given there, a review can be asked before its pull request exists, and `rekey` goes. The comment keeps its first line, its `Seat:` and its `bus:` line. It gains `Asked: <utc>` from the queue, so `stale_merge` in `merge_train.py` compares two comments. While CI runs the job stays RETURNED; the rule of six red hours moves here from the relay. Cut off after the post and run again, `confirm` posts nothing and closes.
6. **The board** is worked out from origin at each read: OPEN, RETURNED, SILENT (30 min) and STRAY, a claim that crossed a close: that seat's next sign of life tells it to stop. A line's key is the job and its commit. An origin that does not answer is exit 2, never an empty board. It replaces the script outside the tree that gave every line without a number the same key. The pass that calls the relay today then calls `confirm` for each returned fix review and `close` for each returned design review, so no verdict waits for somebody to notice it. With 100 live jobs the board takes 4 s.
7. **The archive** is `refs/jobs/done/<id>`: the same commits under a name no clone fetches unasked. The queue's log is its index. `close <id> <tip> "void: <why>"` is for a verdict that must not count, such as one on a design that has moved.
8. **A group's `in-progress`** is worked out from `job/<id>` when the roster is read, beside `derive_done` in `roster_lib.py`.

| fact | written in, today | owner then |
|---|---|---|
| what was asked, of which model, at which head | `dispatched`, `dispatch/*`, the claim queue | `jobs` |
| who holds it | `claim/*`, and the group's stage | first commit of `job/<id>` |
| messages | `inbox/*` | `jobs` |
| sign of life | `handoff-wip/*-comms` | commits of `job/<id>` |
| result | `probe/pre-t-*`, `probe/rev-*`, `probe/revt-*`, `review/<pr>` | `RESULT.md` in `job/<id>` |
| a verdict that counts | `verdict/<pr>` and the comment; `design-verdict/<group>` | the same; only `confirm` and `close` write them |
| what is owed | the ledger, and four lists of lines dealt with | `board`, stored nowhere |
| finished work | nowhere | `refs/jobs/done/<id>` |

**Goes.** In `bus.sh`: `dispatch_binding`, `dispatched_to`, `review_status`, `rekey`, `dispatch_handoff`, `watch`, `push_design_verdict`, about 480 lines with tests. In `cloud_relay.sh`: the verdict path, about 950, and the no-return arm, about 215. Pages, and the kinds of `ledger.py` and `orchestrator_tick.py` about a verdict under way, about 320. The files `dispatched`, `rekeyed` and `cloud-relayed`.

**Its readers, by `git grep` on the base.** `dispatched`: `orchestrator_tick.py`, `merge_train.py`, `cloud_dispatch.py`. `review/<pr>`: `pulse.py`, `review_strength.py`, `agy_cloud_dispatch.py`. `probe/rev-*`: these two, `review_packet.py`, `cloud_dispatch.py`, `ledger.py`, `orchestrator_tick.py`, `batch_build.py`, `owed_watch.py`, `ref_privacy.py`. `dispatch/*`, for whether and when a seat was asked: `cloud_dispatch.py`, `orchestrator_tick.py`, `owed_watch.py`, `beat_jobs.py`, `ledger.py`, `review_packet.py`, `topic_grammar.py`. Each moves in the part that removes what it reads.

**Stays.** `handoff/*`, `handoff-body/*` and `design/*` are code, texts and notes, not records. `verdict/<pr>` is signed, and 16 code files read it. `roster_queue.py` holds edits of the plan, not jobs, and has one writer already.

## Refused

- **One more relay arm, for design reviews:** the round's proposal. It adds a fifth copy, and what was asked stays on one machine.
- **The archive inside the queue's history:** every clone would fetch those 148 MB again.
- **One archive ref that merges all jobs:** tried first. It costs a merge at each close and gains nothing: listing all 30,195 refs takes as long as one (0.95 s).
- **A tag per finished job:** there are 22,531 tags, and a clone brings them.
- **A database.** 19 cases of this round with known texts, classed by me alone:

| what would have stopped the case | cases |
|---|---|
| one place for the record | 3 |
| one writer, or a key that cannot repeat | 4 |
| one reader, or a source that tells its age | 6 |
| a check, or the gate | 6 |

A database refuses the second row: 4 of 19, 21 %, just over the limit of 20 %. The names that can be created only once refuse the same 4, so beside this shape it adds none. The ruling counts new cases: count again after part 3, from the next findings of D11 and D13.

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
| `done` is refused for another head than asked, and for a line outside the grammar | the Head comparison; the grammar |
| origin gone, or taking no push: exit 2; a push whose answer is lost counts as made | 2 to 0; the read-back in `push` |
| null control: closing a job that is no review moves no verdict branch | the test for `Design review:` |
| `bus.sh --self-test`: `confirm <id>` with an empty state folder posts once; cut off after the post and run again, it only closes | the order of post and close |
| a merge verdict whose CI still runs is not posted and stays RETURNED | the hold |
| `merge_train.py --self-test`: a later block at the same head stands, by `Asked:` alone | the comparison of the times |
| `ledger.py --self-test`: a design whose review stands in the queue is not called owed | the lookup |
| `prune_refs.py --self-test`: `jobs` and every `job/*` in it are kept; today both are tagged and deleted once 6 h old | the guard |
| `roster_lib.py --self-test`: a group with a live `job/<id>` reads `in-progress`, without one `not-started` | the lookup |

## Order

1. **The record, and design reviews through it.** (a) `jobs.py`, self-test, page, its `INERT` line in `tests/closure.py`, its step in `governance.yml`, the guard in `prune_refs.py`; (b) design reviews by `add` and `close`, `push_design_verdict` goes, and `design_reviews_owed` in `ledger.py` asks the queue where it asks `dispatch/design-reviewer-*` now. Waits for nobody. Three neighbours edit `closure.py` and `governance.yml` too: one line each, a merge and not an edge. Its line in `orchestrator.md` follows R13-POLICY-standin.
2. **Fix verdicts.** (a) `confirm <id>` and `Asked:`; (b) the relay's verdict path, `review/<pr>` and the registry go with their readers. After R13-GATE-writer-reviewer, R13-DOCS-CHANGE-FIRST, R13-CHECKS-SAY-RED and the trial baseline, which edit the same files, and after R13-RECORDS-ONE-READER.
3. **Prompts, claims, roster.** (a) `publish_seat` in `cloud_dispatch.py` adds to the queue, and every seat starts with the same short text, `take <model>`; (b) `in-progress` is derived; (c) the no-return arm and the five files go; (d) Antigravity's queue joins. After R13-POLICY-standin and R12-OWNER-BUG-CAUSE.

No code for the change-over: jobs already asked finish with the tools at the commit before, in a checkout the lead keeps until they are in. An old and a new verdict at one head read "undecidable", as a missing time does today, and one new review settles it.

## Needs

- **The plan:** three parts for the group, and an edge from R13-RECORDS-ONE-READER to part 2, since both decide where a verdict is read.
- **The owner's approving review** for all three: they change `design-review.md`, `designer.md`, `fix-review.md`, `standing-dispatch.md` and `orchestrator.md`.
- **The courier's list** gains `job/r13-*`.
- **R13-CLOSEOUT-CLEANUP:** `jobs` is one of the 4 branches. New jobs leave no branch and need no tag. The round's present branches are neither converted nor deleted here.
- `ref_privacy.py guard` runs in the one push function. Nothing of a home and nothing of DX0 goes into a job.

## Open

- Pushing `job/*` and `refs/jobs/*` to the real origin is not tried. Origin takes the parts today: create-only claims, 1,709 refs under `refs/prepr-receipts/`, atomic pushes by `prune_refs.py`. No workflow runs on a push to such a name.
- A record written without a pause is hard to close: 25 such jobs took 113 more tries. Real seats write every 166 s in the middle.
- D14-s1-74, D14-s2-71 and D14-s2-73 are not in the count: their texts were not found.
