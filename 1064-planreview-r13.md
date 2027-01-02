Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# planreview-r13

Model: opus because it judges the whole round's plan, and the contract asks for one opus seat.
Decision: whether the plan goes to the owner.

You are the architecture-plan reviewer: dev/governance/roles/plan-review.md at main is your contract, all six steps, with architect-planner.md, decisions 0015 and 0018 and objective.json beside it. tvofi/heatpump_optimizer, full history, detached worktree.
- The plan: refs/heads/plan/r13 at b34cfb8d19a3aa0ba2f784a4bafdfff5a2d4ab6c, dev/audit/rounds/round13/PLAN/. PLAN.md first, STATE.md names the commands, ATTACK.md holds the 44 points of its first attack: do not repeat those, test whether they were met.
- Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Beside the contract's steps:
7. Two findings the architect doubts, D2-s2-01 and D5-s3-01: run each one's harness with its perturbation at the baseline (issue and register name them) and say whether the verdict stands.
8. The gain of +26.2 comes to 68 % from one measure, and prototypes ran without the suite. Re-derive the five largest moves; say which you could not confirm.
9. Order: may any group start before the speed group that now waits for it, and does every group that changes text users read come after the one that changes the behaviour?
10. The closing date: re-run closing_mc.py; attack its token and hour assumptions, and name the one that moves the date most.
Rule of the round: nothing is deferred; a feature never makes any kind of house worse. A point that only asks for more words is a note, not a `revise`.
Long runs in the background, in waits of at most five minutes; PROGRESS.log on your comms ref as the seat kit says. RESULT.md on refs/heads/probe/pre-t-planreview-r13, first line INCOMPLETE until done, then `Plan review: approve <40-hex>` or `Plan review: revise <40-hex>`, one line per point, each with what would settle it; then a section of at most ten lines a house owner can read. Facts about code, tools and the plan only. No comment on GitHub, no push to plan/r13.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `planreview-r13`