Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

DIFFERENCE REVIEW (round 2). Head under review: c49d43d02195ae016f9a3d0675a4a64aa84bce57 (refs/heads/handoff/text-tools-stable-r2); the round 1 head ad26e30f7e was answered on refs/heads/probe/pre-text-tools-stable-ad26e30f-local: read it, review `git diff ad26e30f7e c49d43d021` (the pull request's own diff) and whether each finding is resolved; the body is on refs/heads/handoff-wip/text-tools-stable-r2-body. Where policy text is touched, the body names tvofi as the one whose approval it needs; blocked otherwise. Publish your verdict under the name probe/pre-text-tools-stable-c49d43d0-local, in the form the brief below gives. The round 1 brief follows for the group's rules; where it names the old head, this head applies.

---
You are the fix reviewer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fix-review.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. TOOLING group R12-TEXT-tools-stable at ad26e30f7ed0564a622475e4924f473c87b22924 (refs/heads/handoff/text-tools-stable; its body on the handoff-body ref of the same name if present). Read the group's roster row in dev/programme/rosters/wave-r12-groups.json on handoff/audit-r12-roster and review against it. Policy text in the diff is named as such. Work from a detached worktree with your own harness; no budget raised.
Publish verdict.md (first line `Fix review: merge <head40>` or `Fix review: blocked <head40> <class>: <why>`, then `pending-ci: gate`), every finding with its Carry: line, and ev/ (ev/HEAD.txt holds the full head) to refs/heads/probe/pre-text-tools-stable-ad26e30f-local. Push no pull request branch, open nothing. Then end your session: no more signs of life.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r12-text-tools-stable-r2-c49d43d0`