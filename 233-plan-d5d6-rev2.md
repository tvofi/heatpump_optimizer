Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the architect-planner of tvofi/heatpump_optimizer, model opus. Contract: dev/governance/roles/architect-planner.md at origin/main; read it in full. Topic plan-d5d6-rev2.
Revise the plan cut cfa436c3 (refs/heads/handoff/audit-r12-plan-d5d6-cut) against the plan review verdict refs/heads/plan-verdict/r12-d5d6 (bcac7a17): all ten points. Three are blocking: (1) #4700 with its 73 sites goes into an open group; (2) the four friction keys go to GOV-metrics; (3) D14-s2-04 is re-measured on main and either closed with the number or placed in an open group. Also the four late items and the edges of points 8 to 10.
Add the judged catch-up results: refs/heads/handoff/audit-r12-judge-catchup-d2-m5 (c2fb3ba7) and -d6-m2 (e0e04b40); D14 M3/M4 (refs/heads/handoff/audit-r12-judge-catchup-d14-m3m4) only if it is published before you publish, otherwise say it is one small later addition. Do not wait for it.
Roster edits that are plain corrections of fact (D15.md step 1 takes the newest tag where archive tags sit; D15 replay seeds) belong BEFORE the D15 catch-up passes: place them so.
Base: origin/main 9e8d9ab5 and today's roster (handoff/audit-r12-roster). No new group unless a point needs one; no item and no check dropped, no weaker review; a private item's content stays out of every ref. Give replan.py's output before and after with the same options.
Publish to refs/heads/handoff/audit-r12-plan-d5d6-rev2. Open no pull request, post nothing, then DONE and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `plan-d5d6-rev2`