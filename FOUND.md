# Findings on design/r13-one-record (read at 633491665801; probe run on its own spike/jobs.py)

Each: who meets it, what happens, the smallest change, the test. 1, 2, 4 and 5 block.

1. **BLOCKS. Nothing in a record tells `say` from `done`.** `board` and `close` read only RESULT.md's first line; `say` pushes the folder unread. A reviewer that saves a half-written `Design review: approve <sha>` with `say` shows as RETURNED, step 6's pass closes it by itself, the draft lands on `design-verdict/<group>`, and its next word gets "closed: stop". Its later `revise` is lost. Run: take, say (no done), board = RETURNED, close = verdict written.
   Change: `done` puts a trailer in its commit (`Result: done`); `board` and `close` count only a tip that carries it, so a later `say` takes it back. Test: `say` with a verdict-shaped RESULT.md leaves the job held; mutation: the trailer's check.

2. **BLOCKS. A fix verdict counts as delivered when it is on `verdict/<pr>`, but the gate and the train read the comment.** Cut off after signing and before the post: `close` accepts and the board is empty (run; your own trial "close after confirm" has no comment either). `confirm` run again cannot tell: bus.sh:703-707 writes `posted` BEFORE the post ("a kill now leaves already posted on a verdict that may not have landed"), and with an empty state folder it would post twice. Your test covers only the cut after the post.
   Change: whether it is posted is read from the pull request (the `bus: verdict/<pr> at <commit>` line, as `posted_verdict` in merge_train.py does; today that answers for merge only). `close` of a fix review takes that comment's id, or `void:`. Say who owns this read: R13-RECORDS-ONE-READER's brief has "a verdict is posted once". Test: cut between signing and post, state folder emptied, run again: one comment, then closed.

3. **`take` gives a seat the review of its own fix.** Run: one seat id takes `fix-x`, then `review-x`; both records carry the same `Seat:`. The gate of R13-GATE-writer-reviewer refuses that at the merge, after the whole review is spent.
   Change: `take` passes over a review when the record of the job that wrote its Head has this seat; or one seat, one job, written down. Test: the same seat twice: the second gets NO-JOB, another seat gets it.

4. **BLOCKS. The record has a grammar of its own, wider than its readers.** RESULT in jobs.py takes `Design review: approve <sha> with two notes` and `Design review: revise <sha>` without a class. bus.sh:3194-3195 refuses both; ledger.py:124 and cloud_dispatch.py:898 do not read the first as an approval, while ledger.py:680 reads it as reviewed. So `close` delivers an approval that owes no review and starts no build: the silent stall this group is to end.
   Change: one pattern, letter for letter bus.sh's, in jobs.py, and the readers that move onto it named (ledger.py, cloud_dispatch.py, beat_jobs.py:947). Test: both lines refused at `done`.

5. **BLOCKS part 1. `dispatch/*` is not in your list of readers.** `design_reviews_owed` (ledger.py:683-703, fed by orchestrator_tick.py:1844) prints `DESIGN-REVIEW OWED ... no dispatch/design-reviewer-<t> since the tip` for every review asked with `add`, so a second reviewer is sent. `designer-owed` (beat_jobs.py:1003-1086) reads `dispatch/designer-*` the same way, and part 3 stops writing those.
   Change: 1b moves `design_reviews_owed` to the queue (Kind, Subject, Head); 3a the other. Test: a review in the queue at the tip prints no OWED line.

6. **The pass cannot confirm a review asked at the handoff.** standing-dispatch.md makes that the usual route; the pull request's number comes from `rekeyed`, written by open_pr.sh, which goes. A pass has nobody to type `<pr>`, so these verdicts wait to be noticed.
   Change: the pass finds the open pull request whose branch is `fix/<topic>-pr` or `fix/<topic>`, asks review_carry.py as `topic_verdict` does now, and says "no pull request yet" on the line otherwise. Test: the same record before and after the pull request opens.

Still being checked: what a group reads between its fix job's close and its merge; the six red hours without a memory; holding every merge verdict on CI; a second try after a silent seat; a seat's question to the lead.
