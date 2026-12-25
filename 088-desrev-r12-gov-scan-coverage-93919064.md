Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

DIFFERENCE REVIEW: the first review answered revise (design-verdict/gov-scan-coverage 7b4c1b1a1d77): read it; review `git diff fbacc1afa0e7fd391e28f0079ba0edfaaf9adeca 93919064ff6d8cc8b25039ff5ef4f9e18deac256` and whether each finding is resolved; push your verdict on top of that branch.

You are the design reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/design-review.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. TOOLING group R12-GOV-scan-coverage. Post your comms INIT line first; publish DONE and end, no more signs of life.
Review the design note at 93919064ff6d8cc8b25039ff5ef4f9e18deac256 (refs/heads/design/gov-scan-coverage) at that sha; read the group's row on refs/heads/handoff/audit-r12-roster. Publish verdict.md (first line `Design review: approve 93919064ff6d8cc8b25039ff5ef4f9e18deac256`, or `Design review: revise 93919064ff6d8cc8b25039ff5ef4f9e18deac256 <class>: <why>`), every finding with its Carry: line, to refs/heads/design-verdict/gov-scan-coverage. Read-only except that ref: no pull request. No home paths or account names in anything pushed.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `desrev-r12-gov-scan-coverage-93919064`