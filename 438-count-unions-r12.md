Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

CLOUD CI-PROXY seat. Never send push notifications. Write no Claude Code footer, no Co-Authored-By or Claude-Session trailer and no claude.ai session link in any commit you produce; check with `git log --format=%B` before pushing.
Setup: `git fetch --unshallow --tags origin`. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. The session-start `toolchain:` line says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. Then run `bash tools/audit/seat/cloud-setup.sh --check`; on REFUSE push the result ref below with VERDICT: SETUP-REFUSED and the refusal text, and stop.
Never wait in one tool call longer than 240 s; run long commands in the background with output to a log and poll. Never end your turn before the result ref is pushed.
Discovery reads go through Agent subagents if the frugal routing guard refuses inline work; never set FRUGAL_ALLOW_INLINE and never edit .claude/settings.json. Never work around a hook.

ROLE: you count test checks for three unions and report. You change nothing: push nothing to any fix/ or handoff branch, open and comment on no pull request.

main = d61fb33c08 for all three.

| PR | union (ref, sha) | head | base | test files |
|---|---|---|---|---|
| 4857 | handoff-wip/r12-seam-modes-union 3646cd391b | 07d9785d | c2f41ca8ac | tests/features_model.py |
| 4845 | handoff-wip/r12-seam-learners-dhw-union a8daaa5694 | 9a8f8189 | 7aaeca63f4 | tests/features_inputs.py, tests/features_model.py |
| 4809 | handoff-wip/r12-seam-money-tariff-union 7de96fa1d2 | 097cb2df | a8912b4682 | tests/features_inputs.py |

Do 4857 first and push its part as soon as it is done.

1. Fetch every sha (`git fetch origin <ref or sha>`, `git fetch origin pull/<PR>/head`). Check that each union ref resolves to the sha given; if it moved, say so.
2. For each PR and each of its test files, run the file at base, main, head and merged (the union), each in its own worktree at that commit: `PYTHONPATH=tests/hastub python3 tests/<file>` (python 3.12+ with numpy; if missing, `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`). One run at a time.
3. For each run report: rc, the number of lines matching `^ +ok `, the number matching `^ +FAIL `, and the final CHECKS line. Every FAIL line verbatim, and whether main shows it too.
4. The rule: merged must run to the end, and merged total = main total + head total - base total (total = ok + FAIL). State for each PR and file: the four totals, the expected merged total, and OK or MISMATCH.
5. Report: an orphan commit containing only RESULT.md, pushed to refs/heads/probe/r12-union-counts. First line `VERDICT: ALL-OK` or `VERDICT: MISMATCH <PRs>`. No host paths. After 4857 is done, push a first version to refs/heads/probe/r12-union-counts-4857 so it can be used at once.


Comms topic `count-unions-r12`