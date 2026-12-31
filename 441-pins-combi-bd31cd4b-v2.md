Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD MUTATION PINNING (Plan v21 Workload #3 — 105 own sites on Batch R + Combi-Layered).
Target ref: origin/handoff/r12-batch-r-plus-combi-layered @ bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182
Parent ratchet base: d0c21d0327ed460805fced878aa555c2fac2186d (origin/handoff/r12-batch-r-r5-over-r9g)
Return ref: refs/heads/handoff/r12-batch-r-combi-pins-bd31cd4b

1. Fetch origin/handoff/r12-batch-r-plus-combi-layered and origin/handoff/r12-batch-r-r5-over-r9g; create a detached worktree at bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182.
2. Run ONLY pure ledger pinning (change NO production or test code, ONLY tests/mutation_ledger/killed_by/*):
   `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base d0c21d0327ed460805fced878aa555c2fac2186d --pin-killed --jobs 4 --timeout 240 --scripts tests/guard_pins.py,tests/block_duty.py,tests/features_dhw.py,tests/features_surface.py`
3. Verify `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base d0c21d0327ed460805fced878aa555c2fac2186d --max 0` and capture summary lines.
4. Stage ONLY tests/mutation_ledger/killed_by, commit as tvofi <70032254+tvofi@users.noreply.github.com>, and push HEAD to refs/heads/handoff/r12-batch-r-combi-pins-bd31cd4b.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pins-combi-bd31cd4b-v2`