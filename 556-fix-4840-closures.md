Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `r12-owner-ci-graders-timeout`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fixer: #4840 round 2, the closures job has the same fault

Your contract is `dev/governance/roles/fixer.md`; read `ci-autofix.md` and `defect-root-cause.md` too. Pull request #4840 (group
R12-OWNER-CI-GRADERS-TIMEOUT, branch `fix/r12-owner-ci-graders-timeout`) at c5a8801ae565233a86f25244cf84690123a0d684 raises two CI job limits
from 10 to 20 minutes. Its review (`refs/heads/probe/rev-4840-3c2939e9`, `verdict.md`) found no defect and blocked on one thing: the required
`gate` is red because `tests / closures` was cancelled at its own 100-minute limit. That is the fault class this pull request repairs, and in the
same night the limit also cut that job on #4834, #4839 and #4845.

Do, on top of that head:
1. `.github/workflows/tests.yml`, job `closures`: raise `timeout-minutes: 100`. Choose the value from measurement, not by feel: read the job's
   concluded durations on main and on pull requests through the Actions API (the reviewer's `ev/closures-history.txt` and
   `ev/stress-history.txt` are a start; successful runs reach 95 to 98 minutes and one script alone varies between 16 and 49), and state the
   slowest run, the spread and the margin in the body. Say what the raise costs when a job hangs. Check whether another limit then cuts it first:
   a step limit, a dependent job, or the time `gate` waits.
2. The pins that restate a job (`_PT_JOB_CANON` and its neighbours in `tests/entities.py`, and any canon of `closures`): find them by a command
   and keep them true. If nothing reads the closures value, say so; add a check only if it fails on 100 and passes on the new value and costs
   under a second.
3. Body: `## Red checks` names `gate` and `tests / closures` at c5a8801a with the cause and the cheaper detector or its absence; fix the stale
   line number the reviewer names (governance.yml, 75) and the words "on base" for job 158028547696; name R12-OWNER-CI-GRADERS-TIMEOUT as the
   owner of the closures finding. `field_coverage.mjs` past five minutes: `Carry: R12-GOV-metrics` if that group's brief covers it at
   `plan/r12`, otherwise the group there that owns it.

Change nothing else. Run the checks that read these files, scoped.

Return: `refs/heads/handoff/r12-owner-ci-graders-timeout` (fast-forward from the pull request's head) and the full body as `BODY.md` on
`refs/heads/handoff-body/r12-owner-ci-graders-timeout`. Open and edit no pull request. Aim for under 45 minutes.


Comms topic `r12-owner-ci-graders-timeout`