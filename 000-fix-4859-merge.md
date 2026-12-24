Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md. CRITICAL PATH. PR #4859. The reviewed repair e540d13d5d9fa5a1593565dce98add951037d180 (refs/heads/handoff/r12-fix-4859-r3, verdict merge: probe/pre-4859-r3-e540d13d) cannot be pushed: it is a rebuild lacking 37 commits of the PR's live head 654748c7c7 (refs/pull/4859/head; merge base e24da1b7f0), and they conflict in heat_price.py, optimizer.py, thermal_model.py, valve_store.py, docs/how-it-works.md, tests/features_model.py.
Make a head that has the live head 654748c7c7 as an ancestor by merging it into e540d13d, keeping the r3 content (as #4855's rebuild did), then merge current origin/main (never rebase). Resolve each conflict in favour of the reviewed r3 behaviour and name every place where the live head had something r3 lacks; keep it unless r3 replaced it on purpose. Prove by command: the reviewer's harness result equals e540d13d's, and `git diff e540d13d <your head>` is listed and explained. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Post DONE with the head40 and end.
Push to refs/heads/handoff/r12-fix-4859-merge and the body (from the r3 handoff body, naming your head) with tools/audit/seat/body_push.sh.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-4859-merge`