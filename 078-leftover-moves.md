Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# leftover-moves

Model: sonnet because it is tracing lines from one tree into another, with the tests as a check.
Decision: did any wanted work stay behind on four old branches?

tvofi/heatpump_optimizer, full history. Target: 3e4d4b4b1b2f222f6c3cce260c90cb484cb778e8 (pull request 5033, v12.0.0 in all but the last repairs). Branches: handoff/r12-move-m6-solve-frame (161aeadf), handoff/r12-move-m8 (4193d937), handoff/r12-l1-phys-act-ledger (599a73b0), handoff/r12-safety-s0 and the handoff-wip one of the same name. The first two were once answered with "historical" without a check. An audit of leftovers is at refs/heads/probe/pre-t-audit-lost-work; do not repeat what it settled.
For each branch: every behaviour, check and text it adds over its merge base that is neither in the target nor replaced there by a later form. Name the later form by file and line. A check that is gone while its behaviour is still there counts as lost.
RESULT.md on refs/heads/probe/pre-t-leftover-moves, first line INCOMPLETE until done: one table (branch, item, IN TARGET / REPLACED BY / LOST, proof), then for each LOST item one carry text ready for the round 13 roster. Nothing is built, no pull request, no comment, no branch deleted.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `leftover-moves`