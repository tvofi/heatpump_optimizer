Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# m1-times

Model: sonnet because it is a specified measurement with a fixed list and an oracle
Decision: the speed evidence the owner asked for before pull request #5029 merges.

tvofi/heatpump_optimizer, full history. Read-only except your result ref. Trees: head 897ad68493c99734f24491af63b52992f74ad281 (refs/heads/handoff/r12-g2-g1-joined), main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1, before 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205. Three worktrees, one box, OPENBLAS_CORETYPE=Haswell, one thread, nothing else running.
Scenarios of tests/stress.py: flat/2z/dhw, flat/2z/space, shoulder/2z/dhw, shoulder/2z/space, shoulder/pv, shoulder/tariff+cycle, winter/2z/dhw, winter/pv, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle, winter_extreme/2z/space, winter_mild/2z/space.
Solve each exactly as tests/stress.py does (import its scenario table and solve function, copy nothing), on each tree five times with the trees interleaved. Report per scenario and tree: median process CPU in milliseconds with min and max, solver evaluations, simulate steps, objective. Then the ratios head/main and head/before of the medians, and the worst of them.
Null control: main against itself, the same way, to show the noise.
Publish early to refs/heads/probe/pre-t-m1-times: RESULT.md, first line `done` or INCOMPLETE, one Markdown table, the script, the raw numbers. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `m1-times`