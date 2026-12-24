Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it and CLAUDE.md. PR #4871 (git fetch origin refs/pull/4871/head; reviewed head 8e179510, refs/heads/handoff/r12-fix-4871 or the pull ref).
tests / fast 4/4 (job 158450438173, run 51290133871, at 574dcc80): tests/optimality.py 1 of 112 failed, "DHW-enabled batched-FD jac matches scipy's gradient path (two_zone=True) [DHW schedules differ ...]". Nothing in 8e179510 repairs it and the body does not name it.
Establish first: does that check fail at 8e179510, and on plain origin/main (9e8d9ab5 or newer), each under OPENBLAS_CORETYPE=Haswell, SkylakeX and Nehalem? Report the box's CPU (a kernel it cannot execute is no evidence). If it is this PR's solver change: a real repair, never a wider tolerance without the numbers that carry it. If both sides fail on one kernel: name it with the figures. Then run the whole tests/optimality.py, answer it under `## Red checks` in the body (the other reds of that PR: ask nothing, keep the body's existing text), merge current origin/main (never rebase).
Push to refs/heads/handoff/r12-fix-4871-dhw-grad and the body with tools/audit/seat/body_push.sh (naming the head). Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE with the head40 and the kernel table, and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-4871-dhw-grad`