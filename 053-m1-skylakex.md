Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# m1-skylakex

Model: sonnet because it is a specified measurement with a fixed list and an oracle
Decision: whether one reference case of pull request #5030 is jitter of a processor type or a worse plan.

tvofi/heatpump_optimizer, full history. Read-only except your result ref. Head 897ad68493c99734f24491af63b52992f74ad281 (refs/heads/fix/r12-main-repair), main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. GitHub run 52753276721, job "fast (3.14, 3/4)", printed on a SkylakeX runner: DRIFT valve_storage_low_target, 547 leaves moved. On Haswell it does not move.
First: does this box have AVX-512 (`grep -c avx512f /proc/cpuinfo`)? If 0, publish that as the result at once and end. Check that the kernel really is used (threadpoolctl shows the architecture).
1. With OPENBLAS_CORETYPE=SkylakeX and again with =Haswell, run whole: `python3 tests/env_drift.py --all 5f85c2f1743fcf3e5db7ce83e10010721040c5d1` at the head, both sides captured under the same kernel, no baseline cache shared between the kernels. List per kernel every fixture that moves (CLAIMED, MAY-DRIFT, DRIFT) with the number of leaves.
2. For valve_storage_low_target and every other fixture that moves on one kernel only: predicted_cost, deferred_energy_cost, predicted_savings, savings_percentage, baseline_cost, compressor_starts, the lowest room temperature and the degree hours under the minimum, for main and head under both kernels. Is the head's plan on SkylakeX dearer than main's, counted as predicted_cost plus deferred_energy_cost plus any comfort shortfall? By how many per cent?
3. Null control: the same tree against itself under each kernel.
Publish early and often to refs/heads/probe/pre-t-m1-skylakex: RESULT.md, first line `done` or INCOMPLETE, the tables, every command with return code, the logs. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `m1-skylakex`