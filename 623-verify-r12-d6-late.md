Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `verify-r12-d6-late`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Verifier of dimension D6, round 12, late seats s4 to s11

Your contract is `dev/governance/roles/verifier.md` at origin/main; read it, `judge.md`, `COMMON.md` and `D6.md` (dimensions) in full first.
You wrote none of these findings. The input is each seat's `dev/audit/rounds/round12/D6/s<N>/REPORT.json` with its harnesses, at:
- s4: `refs/heads/handoff/audit-r12-find-d6-s4` at eb23ab5c372be7bda4d3f82e743648827ca485d1
- s5: `refs/heads/handoff/audit-r12-find-d6-s5` at ea9d5a4884a682a0896ce67a612c970228ecef01
- s6: `refs/heads/handoff/audit-r12-find-d6-s6` at dcba24530538f5faef67e741193199dbe0d9e8bf
- s7: `refs/heads/handoff/audit-r12-find-d6-s7` at 4f57f5763ea0c8b21ee2b76e5a562257fdace40b
- s8: `refs/heads/handoff/audit-r12-find-d6-s8` at 5199fbd7e800acfd2aa62351b9e41b1fcfd7e520
- s9: `refs/heads/handoff/audit-r12-find-d6-s9` at 3a0997aa7b4a96292b9a79374d61031fa30231d3
- s10: `refs/heads/handoff/audit-r12-find-d6-s10` at 0df41ea800a084646d1b4a31cb7420a075093cb8
- s11: `refs/heads/handoff/audit-r12-find-d6-s11` at 1d903ae03197a70cb84fb8bff22a15b406c84a16
99 findings in all. The baseline is 3b7bae2f984dbdc4b29666e326816db30af4c2ce: export it with `git archive` into a directory of its own and overlay
the seat directories there, as each harness header says.

You are the dimension's one verifier and sign every vote. You may split the work over sub-agents, one per seat directory and at most four at a
time, each given this contract and only its own findings; read back each executed number yourself and settle what differs.

For a false sentence, the independent measurement is: quote the sentence at the baseline, name the code or executed behaviour that decides it,
and run that. A finding that groups many sentences is verified on all of them; list the ones that do not hold.
Then, for every finding you do not refute, two more columns:
- **still true at origin/main**: re-check at the current head, since round 12 has merged work after the baseline;
- **kind**: `text` when only a sentence is wrong, `behaviour` when the code does something a user would not want, `both` when the text is wrong
  and the behaviour is doubtful. For `behaviour` and `both` name the owning module and give the severity by consequence.
List duplicates between seats, keeping the one with the best harness. s6-01 (the fuse guard lets a plan fall 5.33 C under the comfort floor and
nothing says so) and s6-02 (heat-curve outputs keep their last displacement when the plan goes stale) come first; push their votes as soon as you
have them.

Return: orphan commits on `refs/heads/handoff/audit-r12-verify-d6-late` holding `VERIFY.json` (one entry per finding: id, seat, vote, severity,
your number, your metric definition, your method, attacks with outcomes, still_at_main, kind, owner module, duplicate_of), `VERIFY.md` (the table
and what differed) and your harnesses. Checkpoint there every 45 minutes; if the ref exists when you start, continue from it. No pull request, no
comment, no issue, no host path. Anything about security or privacy goes only into your final message under `PRIVATE FOR THE OWNER`.


Comms topic `verify-r12-d6-late`