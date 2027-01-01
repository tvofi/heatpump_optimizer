Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-one-date

Model: opus because a rule fitted on two rounds is judged, and the same kind of rule misled in the last round.
Decision: whether the design may be handed to builders (`Design review: approve <sha>` or `revise`).

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). You wrote none of it. Follow dev/governance/roles/design-review.md at main, on design.md at ed4b7e498a (refs/heads/design/r13-one-date) with one_date.py, points.json and tables.txt. No production code, no pull request. Your result ref is exactly refs/heads/probe/pre-t-review-r13-one-date; RESULT.md at its root, first line INCOMPLETE until done, then the verdict line.
1. Run one_date.py --self-test and --test yourself. Take ten points of each round and check them against the rosters and merges by hand or by your own script.
2. Is it better than the simple rule where it matters? By its own tables it is better in the middle and worse in the last five days (34 against 166 hours, 22 against 37). Should the end use the simple rule, the list of batches, or no date?
3. What is fitted on what: is any figure presented as a test although its constant saw the same round? Two rounds are two.
4. The refusals: a date at only 15 of 110 points in round 10. Which refusals cost most dates and what did they save? A tool that hardly ever answers will be bypassed by hand: propose the smallest set that would still have refused the wrong dates of 28 to 30 December 2026.
5. On 30 December it refuses round 12 because of one unmarked carry. Name the group and the carry.
6. Simplicity: which part could go without the tables getting worse?
State facts about dates and tools only, nothing about who made them.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-one-date`