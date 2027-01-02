# Findings on design/r13-one-record, read at 24ca12648e6e

Each: who meets it, what happens, the smallest change, the test. "Run" means on the note's own spike/jobs.py or on the base's own code.
B = blocks the part named: 1 to 8 and 18. Numbers of the first version: 1 and 2 stay, 3 is now 9 (the gate only counts), 4 is 5, 5 is 6, 6 is 11. All others are new.

## Blocks

1. **B, part 1. Nothing in a record tells `say` from `done`.** `board` and `close` read only RESULT.md's first line, and `say` pushes the folder unread. A reviewer that saves a half-written `Design review: approve <sha>` with `say` shows as RETURNED, step 6's pass closes it by itself, the draft lands on `design-verdict/<group>`, and its next word gets "closed: stop". Its later `revise` is lost. Run: take, say, no done: board = RETURNED, close = verdict written.
   Change: `done` puts a trailer in its commit (`Result: done`); `board` and `close` count only a tip that carries it, so a later `say` takes it back. Test: `say` with a verdict-shaped RESULT.md leaves the job held; mutation: the trailer's check.

2. **B, part 2. A fix verdict counts as delivered when it is on `verdict/<pr>`, but the gate and the train read the comment.** Cut off after signing and before the post: `close` accepts and the board is empty (run). `confirm` run again cannot tell: bus.sh:703-707 writes `posted` BEFORE the post ("a kill now leaves already posted on a verdict that may not have landed"), and with an empty state folder it posts twice. Your test covers only the cut after the post.
   Change: "is it posted" is read from the pull request (the `bus: verdict/<pr> at <commit>` line, as `posted_verdict` in merge_train.py does; today that answers for merge only). `close` of a fix review takes that comment's id, or `void:`. Say who owns this read: R13-RECORDS-ONE-READER's brief has "a verdict is posted once". Test: cut between signing and post, state folder emptied, run again: one comment, then closed.

3. **B, part 1. "Only the seat that holds the job writes it" is checked nowhere.** `say` and `done` never compare their `Seat:` with the claim's. Run: one seat holds `fix-x`; another calls `done fix-x`: accepted, the board says RETURNED, and the lead's message "STOP" is shown to the other seat and counts as read. The holder's next `say` prints nothing. One wrong id typed by a seat is enough.
   Change: `say` and `done` refuse when the first commit's `Seat:` is another; `unknown` passes and is said on the line. Test: the second seat is refused and the message is still unread for the first.

4. **B, part 1. A message counts as read before the seat has seen it.** `say` writes `Read: <n>` and pushes, then prints. A call cut in between (a tool's time limit is enough) loses the message for good. Run: cut after the push: the next `say` prints nothing, and the lead sees it as read. A STOP is the one that must not be lost. `done` has the same order: a message that arrives meanwhile is printed after the result is final.
   Change: `say` writes as read what the call BEFORE it printed, so a cut call shows the message twice, never not at all; `done` refuses while one is unread. Test: the cut; mutation: the order.

5. **B, part 1. The record has a grammar of its own, wider than its readers.** RESULT in jobs.py takes `Design review: approve <sha> with two notes` and `Design review: revise <sha>` without a class. bus.sh:3194-3195 refuses both; ledger.py:124 and cloud_dispatch.py:898 do not read the first as an approval, while ledger.py:680 reads it as reviewed. So `close` delivers an approval that owes no review and starts no build: the silent stall this group is to end.
   Change: one pattern, letter for letter bus.sh's, and the readers that move onto it named (ledger.py, cloud_dispatch.py, beat_jobs.py:947). Test: both lines refused at `done`.

6. **B, part 1. `dispatch/*` is missing from the list of readers, and so is the design reviewer's prompt.** `design_reviews_owed` (ledger.py:683-703, fed by orchestrator_tick.py:1844) prints `DESIGN-REVIEW OWED ... no dispatch/design-reviewer-<t> since the tip` for every review asked with `add`, so a second reviewer is sent. cloud_dispatch.py:448-452 tells each design reviewer to run `bus.sh push-design-verdict`, which 1b removes, while prompts change in part 3. `designer-owed` (beat_jobs.py:1003-1086) reads `dispatch/designer-*`, which part 3 stops writing.
   Change: 1b moves `design_reviews_owed` to the queue (Kind, Subject, Head) and changes that prompt; 3a the third. Test: a review in the queue at the tip prints no OWED line.

7. **B, part 3. A group reads `not-started` again once its fix job is closed, and gets a second build.** Step 8 knows two words. Between the close and the merge, often hours, no `job/<id>` is live. Run on the base: `design_builds` prints nothing at `in-progress` or `handoff`, and at `not-started` prints `DESIGN-BUILD: ... approved, no build dispatched`. A live design review would read `in-progress` too, though roster_lib.py:55-75 has `design`, `design-review` and `handoff` as words that are worked out.
   Change: the word follows the Kind of the group's newest job, live or archived: design, design-review, in-progress, and handoff after a fix closed with `Done:`; `not-started` only when no job ever named the group. As drawn the archive cannot answer that: the record does not hold its own Subject (see 13). Test: the closed fix job with its pull request open prints no DESIGN-BUILD.

8. **B, part 2. Every merge verdict would wait for GitHub's runners.** Today bus.sh:675 posts it on READY, on WAIT and on APPROVAL-OWED, and refuses only a red; the relay holds only a draft with a `pending-ci:` line (cloud_relay.sh:229-379). The note holds all ("While CI runs the job stays RETURNED"). No finding asks for it, and RULINGS.md:271 says cloud tests stand in for GitHub at every step. A reviewer at the handoff never waited on CI, so these are the ones that slow down.
   Change: hold `pending-ci:` only, and show it as waiting for CI, not as owed. The six red hours have no memory in the new shape (today `cloud-pending-red` keeps the first red read): take the time from the finished check run, which origin keeps. Test: a merge verdict without the line, CI running: posted. With it: held; red for six hours by the check's own time, state folder empty: refused.

## Should change

9. **`take` gives a seat the review of its own fix.** Run: one seat id takes `fix-x`, then `review-x`; both records carry the same `Seat:`. R13-GATE-writer-reviewer only counts this as `same` in its first step ("nothing calls it to refuse"), so the verdict stands.
   Change: `take` passes over a review whose Head was written by this seat, or one seat takes one job, written down. Test: the same seat twice gets NO-JOB, another seat gets it.

10. **The freeze loses its source.** `review_freeze` (cloud_relay.sh:588-611) keeps a head still while it is under review, by reading `dispatched`. That file goes, this arm stays, and it is not in the list. The next handoff then moves the head under the reviewer, and the verdict names an old one.
    Change: it reads the queue: a fix review, open or held, with this Head. Test: held while the job lives, free after the close.

11. **The pass cannot confirm a review asked at the handoff.** The number comes from `rekeyed`, written by open_pr.sh, which goes; a pass has nobody to type `<pr>`. Few today, and a documented way (standing-dispatch.md).
    Change: the pass finds the open pull request with the branch `fix/<topic>-pr` or `fix/<topic>`, asks review_carry.py as `topic_verdict` does now, and otherwise says "no pull request yet". Test: the same record before and after it opens.

12. **Who runs today's refusals before a review is asked?** `bus.sh dispatch` refuses a red head, an owed carry, a standing merge verdict, an autofix under way and a fourth round; `dispatch_handoff` refuses a tip that is not the head, a missing body and a second reviewer at the same head. The second goes, `add` has none of them, and the note does not say how the first ends.
    Change, one line: `bus.sh dispatch <pr or topic>` keeps them for both and ends in `add`; `add` by hand refuses a fix review. Test: a second review of one head is refused.

13. **The archive holds the answer without the question.** `take` writes an empty tree and `close` keeps only the record; the brief stays in the history of `jobs`. So `show`, a successor and step 8 cannot know what was asked, of whom, for which group. Simpler: `take` puts the brief into its first commit as BRIEF.md. Test: `show` of a closed job prints both.

14. **The nonce does more than bind a reviewer.** It keeps two rounds' signed trees apart (bus.sh:656-660: each tree posts once), and its line is read from the verdict by proof_watch.py:143 (`verdict_nonce`, which cloud_dispatch.py and `stale_merge` call) and review_strength.py:135, and from the prompt by agy_cloud_dispatch.py:300. None is listed. Change: VERDICT.md carries `job: <id>` in that place and these read it. Test: two rounds with the same words at one head both post.

15. **A stop gets a second owner.** Today it is `BLOCKED.md` on `handoff-wip/<topic>`, read by the carry-fold arm (cloud_relay.sh:991-1100) and by `--design-requested` (cloud_dispatch.py:940-952, the line `Design departure:`). `Stopped:` in RESULT.md is the same fact. The table does not have it, nor a question that waits for an answer while the seat works on. Change: a row in the table, and the two readers in part 3; a question is a line the board shows until the next `tell`.

16. **The pass has no end to its tries.** Today three tries, and a closed pull request is passed over (`confirm_arm`). In the note a refused `confirm` is made again at each pass for ever, and a review of a merged pull request stays RETURNED. Change: a closed or merged pull request closes its review as `void: <state>`; the board names the refusal. Test: a merged one leaves the board in one pass.

17. **For the builder.** A job nobody takes prints `OPEN <id> -` without an age, and the no-return arm that would have said so goes: print model and minutes. A silent seat's successor needs a new id: let `add` take `After: <id>`, so the new seat is given the old tip. The claim's text must hold something unique, as the prototype's does: two seats without a session id in the same second else write the same commit, and both win.

18. **B, part 1. One wrong header stops everybody.** `add` checks the id and nothing else. Run: a brief with `Rank: CP` in the queue: `take` ends in a traceback for every seat of that model, though a good job is open. `Silent: 1h` on a held job: `board` ends in a traceback, prints nothing and exits 1, the code for "lines owed". A wrong Subject or a short Head shows only at `done`, when the review is spent.
    Change: `add` refuses a Kind or Model it does not know, a Rank or Silent that is no number, a Head that is not 40 hex, and a design review whose `design/<Subject>` is not at that Head. Whatever else goes wrong in `board` is exit 2. Test: each refused at `add`; one broken brief in the queue is a line on the board, and the others still go out.

19. **`wait` keeps a record alive without its seat.** It is not in the prototype; by the text it writes a sign of life every few minutes until a file is there. Left running in the background it goes on when the seat has stopped thinking, and SILENT never comes. Change: `wait` takes a limit and ends in `say`, or its commits say `wait` and the board counts silence from the last other one. Test: an hour of `wait` alone gives a line.

20. **A seat behind the courier cannot claim.** `take` must hear from origin at once whether it won. The courier pushes later, tonight more than ten minutes, and the list is the only thing the note changes there. Two such seats both begin the work, and the delay alone comes near the 30 minutes of SILENT. Change: say how they claim: the lead names the holder in `add`, or the courier makes that one push with its lease and the seat waits for the answer. Test: two of them and one job.

21. **Two edges of the roster are dropped without a word.** The group stands after R13-LOOPS-end and R13-ROSTER-derived-done; the note says "waits for nobody" and names neither. Part 3 builds on `derive_done`, which the second still changes. And "the pass that calls the relay today" is tick_loop.sh: name it, and the line in standing-dispatch.md:19 that changes with it. One line for each.

22. **The first promise is measured before and never after.** 32 to 265 minutes from an approval to `design-verdict/` is the reason for part 1; nothing reads that number again. The queue's log and the record's last commit give it for nothing. Change: one line in the order: two days after part 1, every design review since, from return to close, with a limit; above it the pass is not running, whatever the self-test says.
