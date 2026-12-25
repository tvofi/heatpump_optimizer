Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fixer: rebuild #4859's repair on the approved plant-laws design

You are the fixer under `dev/governance/roles/fixer.md`; read it, `CLAUDE.md` and `dev/governance/rules/` first.
Repository tvofi/heatpump_optimizer. Topic: `r12-fix-4859-rebuild`. Call the owner tvofi. Push no pull request branch.
Base: `batch/r12-w1b` (`git fetch origin refs/heads/batch/r12-w1b pull/4859/head refs/heads/handoff/r12-fix-4859`); carry #4859's own commits onto it.
The design: branch design/R12-SEAM-plant-laws at 394865fc34a43a893d557910af67f0d437c3e8f5, approved (design-verdict/R12-SEAM-plant-laws-start-trim). Build what it says.

## Also owed, from the review of a585cd63 (probe/pre-4859-a585cd63), whatever the design says about the start

1. `combi_dhw_net_series` is derated at the hot-water draw alone (optimizer.py:6086 and :1992).
2. `dhw_cap_per_cop_kw` lacks the COP floor (thermal_model.py:2678).
3. `tests/wood_advisor.py` conflicts with the base; resolve it and say how.
Failing test first for 1 and 2, mutation proof.

## Constraints

No structure budget is raised. `VERSION`, the manifest version, the release
notes and both claim files stay byte-identical to main. Do not merge main. Scoped only: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`
before prepr, and `unset` both before any self-test (exported, they make the app-push self-test fail an arm).

## Return

Push the head to `refs/heads/handoff/r12-fix-4859-rebuild` (fast-forward or merge the existing handoff ref,
never force) and the body with `tools/audit/seat/body_push.sh`, starting from the live PR body, naming the new head under
`## Head` and updating `## Mutation proof`, `## Null control` and `## Red checks`. Never open or edit a pull request. No
absolute home path in any commit, body or evidence file. If you must stop, push `BLOCKED.md` on the handoff-body ref with
one `Question:` line.


Quota: the shared GitHub API budget is tight. Make as few API calls as you can; use `git ls-remote` and `git fetch`, not `gh`, to read refs.


End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-4859-rebuild`

A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-4859-rebuild`