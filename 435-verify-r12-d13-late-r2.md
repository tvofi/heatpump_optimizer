Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Verifier of dimension D13, round 12, late seats s1 to s3

Your contract is `dev/governance/roles/verifier.md` at origin/main; read it, `judge.md`, `COMMON.md` and `D13.md` (dimensions) in full first.
You wrote none of these findings. The input is each seat's `dev/audit/rounds/round12/D13/s<N>/REPORT.json` with its harnesses, at:
- s1: `refs/heads/handoff/audit-r12-find-d13-s1` at 2b6bc9edf6179a16f399f91b9437bf2f40808977
- s2: `refs/heads/handoff/audit-r12-find-d13-s2` at 1c24cdd62fc34d1548990ffe6032f3cb29b60ef9
- s3: `refs/heads/handoff/audit-r12-find-d13-s3` at dce878ca1cc83552195510870e029650dc989dd5
14 findings in all. The baseline is 3b7bae2f984dbdc4b29666e326816db30af4c2ce: export it with `git archive` into a directory of its own and overlay
the seat directories there, as each harness header says.

You are the dimension's one verifier and sign every vote. This dimension's findings are rates and costs over the programme's history. The independent measurement is: define the population yourself first, with its window, inclusions and exclusions, then recompute the number from the raw record. State how your population differs from the finder's. A rate over fewer than 30 cases is given with its interval. Where a finding says X causes delay or rework, look for the case that refutes it: the same delay without X. Use the finders' committed raw captures wherever they exist and check them against a sample of at least 20 live reads: the account's API quota is 5000 calls an hour and is shared, so stay below 800 calls in all, and stop reading when fewer than 2000 remain.

Then, for every finding you do not refute, two more columns:
- **still true at origin/main**: re-check at the current head, since round 12 has merged work after the baseline;
- **kind**: `production` when a user of the integration is affected, `gate` when a check admits or refuses wrongly, `process` when it is about cost
  or flow. Name the owning file and give the severity by consequence, and say whether a policy file would have to change.
List duplicates between seats, keeping the one with the best harness. Push each vote as soon as you have it.

Return: orphan commits on `refs/heads/handoff/audit-r12-verify-d13-late-r2` holding `VERIFY.json` (one entry per finding: id, seat, vote, severity,
your number, your metric definition, your method, attacks with outcomes, still_at_main, kind, owner module, duplicate_of), `VERIFY.md` (the table
and what differed) and your harnesses. Checkpoint there every 45 minutes; if the ref exists when you start, continue from it. No pull request, no
comment, no issue, no host path. Anything about security or privacy goes only into your final message under `PRIVATE FOR THE OWNER`.

A first seat claimed this job and stopped before its votes. Read its handoff and probe refs and continue from any vote it published; take the rest anew.


A review's ev/ holds at least one file naming the full head SHA its verdict names (the bus refuses it otherwise).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-verify-d13-late-r2`