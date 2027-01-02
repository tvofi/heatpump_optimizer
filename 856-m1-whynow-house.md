Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# m1-whynow-house

Model: opus because it must judge whether a red check is a test on a knife edge or a worse plan, and choose the repair
Decision: what pull request #5030 needs before it can merge: a sturdier house in one check, or a product repair.

tvofi/heatpump_optimizer, full history. Head 897ad68493c99734f24491af63b52992f74ad281 (refs/heads/fix/r12-main-repair), main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1, tree before #5026: 8d240c4ff5c.
GitHub run 52753276721, job "tests / fast (3.14, 2/4)", is red in one check of tests/features_surface.py (about line 14351): "the reported house heats at the dearest price for a floor it is above now: the reason is the later floor ...". There the reason was idle_coasting: the plan did not heat in the first step. On a Haswell kernel the same commit passes all 1460 checks. The comment above the check says the house was moved to (-6.0, 18.6) because it "sits inside the optimal plateau". The head reverts #5026's doubling of start candidates.
First: does this box have AVX-512 (`grep -c avx512f /proc/cpuinfo`)? Publish the answer at once. If not, use the other kernels it can run (Haswell, Zen, Sandybridge, Prescott) and tiny input changes as the stand-in, and say so. Show with threadpoolctl which kernel really ran.
1. Reproduce: the check on the three trees, per kernel. Null: the same tree twice.
2. How flat is it? For the reported house: objective of the shipped plan against the best plan forced the other way (first step on / off), per tree. Move prices by one millionth and the room by 0.01 K, at least 12 draws, and count how often the check holds, per tree.
3. Verdict: TEST (a tie) or PRODUCT (the head ships a plan worse by more than the draws' own spread).
4. If TEST: find a house where heating now is right with a margin clearly above the spread, that is still the reported kind (two zones, no valve, 500 L, setback, dear now, above the floor now, heated for a later floor in the upper zone). It must hold on every kernel you can run, on all draws, on the head AND on main. Do not loosen the check: every clause stays. Look at the checks after it that use the same house (_why_far, _why_opt) and keep them true; run the whole script. Correct the comment. Prove by a mutant in slot_drivers.judge_runs that the check still turns red.
   If PRODUCT: the smallest repair, with the reason. Do not push it anywhere but your result ref.
5. Look through the rest of tests/features_surface.py's R12-OUTSIDE-REPORT-LEARN-WHY section for other checks resting on the same tie, with the same draws, and cure them in the same patch.
Publish early and often to refs/heads/probe/pre-t-m1-whynow-house: RESULT.md (first line `done: TEST`, `done: PRODUCT` or INCOMPLETE), patch.diff against the head that applies with `git apply`, touching tests/features_surface.py only if TEST, every command with return code, logs. No other ref, no pull request, no comment. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-t-m1-whynow-house`