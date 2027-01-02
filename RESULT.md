INCOMPLETE: live review of design/r13-one-record at 24ca12648e6e; the note is not frozen yet

Job e-one-record. Base `main` 33fe6194ce. The change and the test for every point stand in FOUND.md beside this file, under the same numbers.
"Run" means on the note's own `spike/jobs.py` with a scratch origin, or on the base's own code. "Read" means by the text and the code.
As it stands the answer is `revise`, class `class-open`. No point asks for another shape: each is a check, a sentence or a reader that was missed.

## Blocks

Part 1, the record and design reviews:
- 1. A reviewer that saves a half-written verdict with `say`: the board says RETURNED, the pass closes by itself, the draft lands on `design-verdict/<group>` and the later `revise` is lost. `done` must mark its commit, and only that counts. Run.
- 3. A seat that types another's id: `say` and `done` never compare the seat with the claim. Its `done` is accepted, and the holder's STOP is shown to it and counts as read. Both must refuse. Run.
- 4. A seat whose call is cut after the push: a message counts as read before it is printed, and never comes again. Mark what the call before printed. Run.
- 5. The lead, waiting for a build: the record takes `approve <sha> with two notes` and `revise <sha>` without a class. Its readers see the first as reviewed but not as approved, so nothing is owed and nothing starts. One pattern, that of bus.sh:3194-3195. Run.
- 6. The lead, who is told `DESIGN-REVIEW OWED` about a review under way and sends a second: `dispatch/design-reviewer-*` (ledger.py:683-703) is not in the list of readers, and cloud_dispatch.py:448-452 still names the command 1b removes. Part 3 has two more, beat_jobs.py:1003 and replan.py:1023. Read.
- 18. Every seat of a model, when one brief says `Rank: CP`: `take` ends in a traceback. `Silent: 1h` does it to `board`, which prints nothing and exits 1, the code for "lines owed". `add` must refuse a wrong header. Run.

Part 2, fix verdicts:
- 2. A pull request whose verdict was signed and never posted, cut between the two: `close` accepts, the board is empty, the train waits for a comment that never comes. bus.sh:703-707 writes `posted` before the post. Read it from the pull request. Run.
- 8. Every merge verdict waits for GitHub's runners. Today it is posted while they run (bus.sh:675) and only a `pending-ci:` draft is held. No finding asks for it, and RULINGS.md:271 lets cloud tests stand in. The six red hours have no memory left. Read.

Part 3, the roster:
- 7. A group whose fix job is closed and whose pull request is still open reads `not-started`, and `design_builds` asks for a second build. The word must follow the Kind of the newest job, live or archived, and a failed read must never say `not-started`. Run on the base's ledger.py.

## Should change

- 9. One seat is given the review of its own fix, and the gate only counts that. Seats take up to four short jobs today. Run.
- 10. A reviewer whose head moves under him: `review_freeze` (cloud_relay.sh:588-611) reads `dispatched`, which goes, and is not in the list. Read.
- 11. A review asked at the handoff: the pass has no pull request number once `rekeyed` goes. Read.
- 12. The refusals of `dispatch` and `dispatch_handoff` have no place before `add`. Read.
- 13. The archive keeps the answer without the question: `take` writes an empty tree. The brief belongs in the first commit. Read.
- 14. The nonce also keeps two rounds' signed trees apart, and three programs read its line; none is listed. Read.
- 15. A stop gets a second owner beside `BLOCKED.md`, which two programs read. Read.
- 16. A refused `confirm` is tried for ever, on a merged pull request too. Read.
- 17. An open job has no age; a silent seat's successor is not given its work; the claim needs a unique line, else two seats without a session id both win. The last one run.
- 19. `wait` has no limit, so a loop left in the background keeps a stopped seat alive and SILENT never comes; today's wait_for.sh ends after 270 s. Read.
- 20. A seat behind the courier cannot claim: origin's answer comes minutes later, tonight more than ten. Read.
- 21, 22. Two roster edges are dropped without a word; the first promise (32 to 265 minutes) is never measured again. Read.
- 23. The rules in CLAIM.md and what claim.sh adds to each brief lose their home in part 3. Read.

## Followed and found right

- Close moves queue, archive and design verdict in one push or not at all, each against its old commit; a record that moved is refused.
- Two seats and one job: one wins, and a lost answer is read back. An origin that does not answer is exit 2.
- The branch and file name of a delivered design verdict are those its readers use.
- No workflow runs on the new names: every push trigger names `main` or tags `v*`, and none listens to `create`.
- prune_refs.py would delete `jobs` and `job/*`; its guard is in part 1, where it belongs.
- No house changes: nothing under `custom_components/` (c6a200f3daa1 at the base) is in any part.

## Unread

- Read but not run again: the replay of 250 jobs, the race, the clone sizes. Not checked: the line counts under "Goes" (the functions it names are about 430 lines, so the other 1,500 must be tests, comments and pages), the 19 cases about a database, the new words of the policy pages, which do not exist yet.

Left: the designer's answers to 1 to 23, the frozen commit, and the verdict on it.
