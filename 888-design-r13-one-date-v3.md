Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-one-date-v3

Model: opus because it cuts a design to its sound part and must not carry a refuted figure over.
Decision: the third and last version of the design for R13-PLAN-one-date.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation, nothing merges before v12.0.0. Follow dev/governance/roles/designer.md at main. Never production code, no pull request.
Start from 471e94ebb5d on refs/heads/design/r13-one-date-v2 and its review 9690d57c46 on refs/heads/probe/pre-t-review-r13-one-date-v2 (read all of it). Your result ref is exactly refs/heads/design/r13-one-date-v3; RESULT.md first line INCOMPLETE until done.
Decided by the dispatcher, on the review's question 2: build the list, no date and no range. It shows the open batches by name with their stage, the longest chain, the net flow of 72 hours, the moves out of the round, the count of unmarked carries and of unchecked batches, the age of the roster, and the sentence that no date is given. No refusal is left: every fact is shown with its age or as "not known".
- All parts the review's question 5 lists as removable go, with the change to decision 0018. `closure_slip` keeps its source.
- Every place that prints a closing date today (header, stamp line, next-round pane, the tiles of plan_page.py, replan.py) says "the schedule ends", names what the schedule counts, and never "closes". List them all by line.
- A date that a leading session states by hand is its own estimate: the page may show it only with who, when, on which facts and the word estimate; no program computes from it. Say in two sentences where it is stored.
- The range stays as a back-test script outside the page, scored at the tags of v12.0.0 and v13.0.0 under the roster reading then in use.
- Production reads the roster through `show_roster`; a fixture holds a round-13 roster with a `done` that has no commit.
One page and a half at most. Answer the four revise points and the two notes, one line each.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-one-date-v3`