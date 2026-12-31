Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-one-date-v2

Model: opus because the rule is fitted on two rounds and judged against them.
Decision: the second version of the design for R13-PLAN-one-date.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation, nothing merges before v12.0.0. Follow dev/governance/roles/designer.md at main. Never production code, no pull request.
Start from ed4b7e498a on refs/heads/design/r13-one-date and its review, e5ee314163a4 on refs/heads/probe/pre-t-review-r13-one-date. Your result ref is exactly refs/heads/design/r13-one-date-v2; RESULT.md first line INCOMPLETE until done.
Answer all seven revise points, one line each: what changed and where, or why not, with a measurement.
Decided by the dispatcher:
- One part, not two: the rule the review calls part 2, written as the fall of the open count over 72 hours. It is as good or better in every cell.
- The end of a round shows the list of open batches and a range from the simple rule's date to D2, not one date. Say how the tool knows that it is at the end; the review shows that the hours alone cannot tell. If nothing can tell, show the range always.
- Drop the refusals that fired at none of the 217 points ("fewer than five batches", "passed twice") and the run term of main's success; keep the three hours.
- The carry refusal must be able to lift: a carry open at the round's start of the count, or one named as moved to the next round, does not refuse; show the table for what you choose on both rounds.
- A move out of the round shrinks the list and does not raise the closing rate.
- The change to decision 0018's closure_slip is policy: write the exact new wording as a proposal in the note, change nothing.
Tables per round, forward in time and in sample named as such. Facts about dates and tools only.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-one-date-v2`