Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Verifier of dimension D11, round 12, late seats s2 to s3

Your contract is `dev/governance/roles/verifier.md` at origin/main; read it, `judge.md`, `COMMON.md` and `D11.md` (dimensions) in full first.
You wrote none of these findings. The input is each seat's `dev/audit/rounds/round12/D11/s<N>/REPORT.json` with its harnesses, at:
- s2: `refs/heads/handoff/audit-r12-find-d11-s2` at 38d01b36abbf18aeb911a38a768314dc9587faff
- s3: `refs/heads/handoff/audit-r12-find-d11-s3` at 032db8c4711c7ca9aa164964ce53597b9530a545
10 findings in all. The baseline is 3b7bae2f984dbdc4b29666e326816db30af4c2ce: export it with `git archive` into a directory of its own and overlay
the seat directories there, as each harness header says.

You are the dimension's one verifier and sign every vote. This dimension's findings are about the rules, gates and instruments themselves. The independent measurement is: build the smallest input the rule or gate should refuse or admit, run the gate at the baseline on it, and run a null input beside it that differs only in the claimed cause. Reading the code is not a measurement. For a count over history, recompute it from the raw record with your own query. Never act on a live pull request, ruleset or mandate; use a throwaway repository or the gate's own test entry.

Then, for every finding you do not refute, two more columns:
- **still true at origin/main**: re-check at the current head, since round 12 has merged work after the baseline;
- **kind**: `production` when a user of the integration is affected, `gate` when a check admits or refuses wrongly, `process` when it is about cost
  or flow. Name the owning file and give the severity by consequence, and say whether a policy file would have to change.
List duplicates between seats, keeping the one with the best harness. Push each vote as soon as you have it.

Return: orphan commits on `refs/heads/handoff/audit-r12-verify-d11-late` holding `VERIFY.json` (one entry per finding: id, seat, vote, severity,
your number, your metric definition, your method, attacks with outcomes, still_at_main, kind, owner module, duplicate_of), `VERIFY.md` (the table
and what differed) and your harnesses. Checkpoint there every 45 minutes; if the ref exists when you start, continue from it. No pull request, no
comment, no issue, no host path. Anything about security or privacy goes only into your final message under `PRIVATE FOR THE OWNER`.


Comms topic `verify-r12-d11-late`