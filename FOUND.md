# Findings on design/r13-one-record, written at 75aa7124c92b

**At e680d237d2af, where the note is frozen now, two are open:** 24 as written below, and what is left of 7 (the word is `handoff` there, with the same effect). All others are answered in the text, in the prototype or on the builder's list. Two more for the builder, from a run on that prototype: `holder` reads the claim before it is fetched, so a stranger, and a holder in a new clone, get `bad object` and exit 2: `have` belongs before it. And a broken brief is listed twice, as BROKEN and as OPEN.

Each: who meets it, what happens, the smallest change, the test. "Run" means on the note's own spike/jobs.py at that commit or on the base's own code.
Your section answers the first version's six; here they are 1, 2, 9, 5, 6 and 11. The numbers below are those of the later versions.

**Closed at 75aa7124c92b:** 1 and 5 (both run again: a draft leaves the job held, both lines are refused), 2, 8, 9, 11, and most of 13 (the log names kind and subject) and 17 (the successor's brief, `ASKED`).

## Open, blocks

The changes of 24, 3, 4 and 18 were tried together on a copy of your prototype: part1-changes.patch beside this file, 48 lines come and 8 go in `spike/jobs.py`. part1-probe.py runs their tests through the command line, all pass; your trials design, deliver, closerace, race and tell pass on it too. One difference to know: a message counts as read only when the command has printed it, so code that calls `say()` as a function gets it again.

24. **NEW, from the answer to 1. Part 1. A sign of life after `done` takes the verdict back.** Run: `done`: RETURNED. Then `say "one more word"`, no folder: the board is empty, the pass never closes it, and the verdict is unseen again. Today's wait_for.sh knows the case and sends no sign of life once `done` is posted; `say` and `wait` of the note have no such stop.
    Change: the result stands while RESULT.md at the tip is the one `done` pushed; only a `say` that changes RESULT.md takes it back. Test: `done`, then a bare `say`: still RETURNED; `done`, then `say` with another RESULT.md: held.

3. **Part 1. "Only the seat that holds the job writes it" is checked nowhere.** Run, still so: one seat holds `fix-x`; another calls `done fix-x`: accepted, RETURNED, and the lead's message "STOP" is shown to the other seat and counts as read. The holder's next `say` prints nothing. One wrong id typed is enough.
   Change: `say` and `done` refuse when the first commit's `Seat:` is another; `unknown` passes. Test: the second seat is refused and the message is still unread for the first.

4. **Part 1. A message counts as read before the seat has seen it.** Run, still so: `say` writes `Read: <n>` and pushes, then prints. Cut in between, by a tool's time limit for instance, the next `say` prints nothing, and the lead sees it as read. `done` has the same order: a STOP that arrives meanwhile is printed after the result is final.
   Change: after printing, the call notes in the seat's own box how many it has shown, and the next call carries that number as `Read:`. A cut call shows a message again, never not at all; `done` refuses while one is unread. Test: the cut; mutation: the order.

18. **Part 1. One wrong header stops everybody.** `add` checks the id and nothing else. Run, still so: a brief with `Rank: CP`: `take` ends in a traceback for every seat of that model, though a good job is open. `Silent: 1h` on a held job: `board` ends in a traceback, prints nothing and exits 1, the code for "something owed". A wrong Subject or a short Head shows only at `done`, when the review is spent. And the words of Kind are fixed nowhere: the note writes `fix review` and `design review`, the trials `review` and `design-review`, while 1b and step 8 will ask by that word.
    Change: `add` refuses a Kind it does not know, a Rank or Silent that is no number, a Head that is not 40 hex, and a design review whose `design/<Subject>` is not at that Head. Whatever else goes wrong in `board` is exit 2. Test: each refused at `add`; one broken brief in the queue is a line on the board, and the others still go out.

6. **What is left, part 1.** cloud_dispatch.py:448-452 tells each design reviewer to run `bus.sh push-design-verdict`, which 1b removes, while prompts change in part 3. Move that prompt to 1b. And part 3: replan.py:1023-1056 takes `dispatch/<topic>` as its sign that a group is being worked on; it is not in the list.

7. **What is left, part 3. "In-progress from the claim until `derive_done` says done" is too long.** A group of several pull requests, this one for instance, reads `in-progress` after its first merge, with nobody at work and its next part never called ready (run on ledger.py: `design_builds` prints nothing at `in-progress`). And `derive_done` gives a merged group with an open carry the word `carries-open`, which is not done (7 groups of the plan stand there now): `in-progress` in its place hides the carry, and the planner draws the group as work under way when a branch of it is left (replan.py:1209-1229). An earlier version of this point spoke of the cap; that was wrong, a group already at work stands outside it.
   Change: `in-progress` while its newest fix job is live, or ended `Done: <commit>` and that commit is not on main yet; after that the file and `derive_done` speak. A reader that cannot see the queue keeps the word in the file and says so. Test: two parts, the first merged: owed again; `carries-open` stays.

## Open, should change

10. **The freeze loses its source.** `review_freeze` (cloud_relay.sh:588-611) keeps a head still while it is under review, by reading `dispatched`. That file goes, this arm stays, and it is not in the list. The next handoff then moves the head under the reviewer. Change: it asks the queue for a fix review with this Head. Test: held while the job lives, free after the close.

12. **Who runs today's refusals before a review is asked?** `bus.sh dispatch` refuses a red head, an owed carry, a standing merge verdict, an autofix under way and a fourth round; `dispatch_handoff` refuses a tip that is not the head, a missing body and a second reviewer at one head. The second goes, `add` has none of them. Change, one line: `bus.sh dispatch <pr or topic>` keeps them for both and ends in `add`; `add` by hand refuses a fix review. Test: a second review of one head is refused.

14. **The nonce does more than bind a reviewer.** It keeps two rounds' signed trees apart (bus.sh:656-660: each tree posts once), and its line is read from the verdict by proof_watch.py:143 (for cloud_dispatch.py and `stale_merge`) and review_strength.py:135, and from the prompt by agy_cloud_dispatch.py:300. Change: VERDICT.md carries `job: <id>` in that place and these read it. Test: two rounds with the same words at one head both post.

15. **A stop gets a second owner.** Today it is `BLOCKED.md` on `handoff-wip/<topic>`, read by the carry-fold arm (cloud_relay.sh:991-1100) and by `--design-requested` (cloud_dispatch.py:940-952, the line `Design departure:`). `Stopped:` is the same fact. Change: a row in the table, and the two readers in part 3.

16. **The pass has no end to its tries.** Today three tries, and a closed pull request is passed over (`confirm_arm`). Change: a closed or merged pull request closes its review as `void: <state>`; the board names a refusal. Test: a merged one leaves the board in one pass.

17. **For the builder.** A job nobody takes prints `OPEN <id> -` without an age, and the no-return arm that would have said so goes: print model and minutes. The claim's text must hold something unique, as the prototype's does: two seats without a session id in the same second else write the same commit, and both win (run without that line; today's claim.sh says the same in a comment).

19. **`wait` keeps a record alive without its seat.** Today wait_for.sh returns after at most 270 s and the seat must call it again, so its commit means a living seat. The note's goes on "until the file is there": in the background it goes on when the seat has stopped, and SILENT never comes. Change: the same limit, and the answer WAITING. Test: one `wait` writes one sign of life and returns.

20. **A seat behind the courier cannot claim.** `take` must hear from origin at once whether it won. The courier pushes later, tonight more than ten minutes. Two such seats both begin the work, and the delay alone comes near the 30 minutes of SILENT. Change: the lead names the holder in `add`, or the courier makes that one push with its lease and the seat waits for the answer. Test: two of them and one job.

21. **Edges.** The group stands after R13-LOOPS-end and R13-ROSTER-derived-done; the note names neither. Part 1 "waits for nobody" yet takes `Seat:` from seat_name.sh and `Not:` from seats.py, both of R13-GATE-writer-reviewer and not on main yet: an edge, or `Seat: unknown` until they are. "The pass that calls the relay today" is tick_loop.sh: name it, and standing-dispatch.md:19, which changes with it.

22. **The first promise is measured before and never after.** 32 to 265 minutes from an approval to `design-verdict/` is the reason for part 1. Change: one line in the order: two days after part 1, every design review since, from return to close, with a limit, read from the queue's log.

23. **CLAIM.md and claim.sh do more than claim.** Part 3 removes them. CLAIM.md holds rules every seat reads there: a job carries a `Decision:` line or is refused, the next short job, the wait loop, the scan before a push. claim.sh adds the seat comms of that moment and the last step to every brief. Change: say which page carries the rules, let `add` refuse a job without `Decision:`, let `take` print the comms of that moment. Test: a brief without `Decision:` is refused.
