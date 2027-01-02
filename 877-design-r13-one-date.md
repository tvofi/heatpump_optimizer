Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-one-date

Model: opus because a wrong forecast rule gave wrong closing dates in the last round, and the rule must be judged against two rounds.
Decision: the design and the tested rule of the one closing date, so that group R13-PLAN-one-date can be built when round 13's fix phase opens.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation: nothing here merges before v12.0.0 is tagged. No pull request; push to your own result ref only. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. Follow dev/governance/roles/designer.md at main; the note goes on refs/heads/design/r13-one-date. Never production code; a prototype script beside the note is allowed.

One date from one tool (tools/plan/replan.py), read by the plan page and the stamp tool. Two parts, the later counts:
1. By the roster: open groups, raised for the new work of the last 72 hours, divided by the measured closing rate, plus the closing work.
2. By the list: every open batch in order with measured time from first commit to merge, the repair rate, new work SCHEDULED (today it is only reported), and the final run's real success rate.
If they differ by more than a third, the span covers both. Shown as "most likely D1, 80 % by D2, N days later than yesterday because ...": never a clock time more than a day ahead, never the first without the second.
No date, with the reason and the next attempt, when: a closed group has an unmarked carry; unfinished groups are not checked; more work came in than went out over 72 hours; a closure audit is open; fewer than five batches in the present way of working; the first date was passed twice in a row; the roster is older than 6 hours.
A changed program runs beside the old on the same roster; a move of more than 12 hours with nothing done shows both until a session outside the lead has reviewed it.
Test: at every 6-hour point of rounds 10 and 11, middle and last five days apart, from the rosters' history (dev/programme/rosters/, the refs handoff/audit-r<N>-roster and their archive tags) and the merge dates on main. The 80 % date must hold in at least 70 % of the points, else widen the span until it does. State the number of rounds beside every figure: two rounds are two, however many points. Constants chosen with these rounds in view are named as such; test a rule fitted on one round against the other. If no rule does better than "remaining groups divided by the rate of the last 72 hours", say so and propose that.
Tables: per round and part, the typical miss in hours, the share held, the points without a date and why. Facts about dates and tools only, nothing about who made them.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-one-date`