Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# ciproxy-4897-pins: CI stand-in for #4897's next head (critical path)

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref.
`git fetch --unshallow --tags origin; git fetch origin main refs/pull/4897/head refs/heads/handoff/r12-fix-4897-pins`. Detached checkout of 6d8afe23f78859e89011e4e11da8613870478373, then `git merge --no-edit 158caf4b40e7469e52db6f72a826b28ad74af7d2`
(the opener is pushing this same merge to the PR). Record `head-tree=` (git rev-parse HEAD^{tree}). Set up as `.github/workflows/ci.yml` does; `python3 tests/env_drift.py --install-merge-driver`; `git merge --no-edit origin/main`
(a conflict: report it and stop). Record main's SHA and the tree.
1. The gate as CI runs it (`GATE_SCOPE=auto ./tests/run.sh` against origin/main), plus structure.py, policy_lint, brief_lint, closure.py no-copies, and tests/mutation_table.py --base <main> --max 0. Independent static checks may run
   side by side; publish a child commit on the result ref with `VERDICT: RUNNING <stage>` and each rc as it lands. Wait with `sleep` plus `test -f <marker>`, one call at most 240 s. A FAIL: say whether it fails on origin/main alone.
2. Publish RESULT.md to refs/heads/ciproxy/pre-4897-pins: `head=6d8afe23+158caf4b`, `head-tree=<sha>`, `main=<sha>`, `tree=<merged tree>`, every command with its rc, every FAIL line, then `VERDICT: PASS` only if everything returned 0, else `VERDICT: FAIL`. Then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-4897-pins`