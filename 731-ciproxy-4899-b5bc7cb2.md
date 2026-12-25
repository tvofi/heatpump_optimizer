Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# ciproxy-4899-b5bc7cb2: CI stand-in for #4899's repair

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref.
`git fetch --unshallow --tags origin; git fetch origin main refs/heads/handoff/r12-owner-home-path-r2`; detached checkout of b5bc7cb2fd69127e6143941a6455c8f58ff97e3f. Set up as `.github/workflows/ci.yml` does; `python3 tests/env_drift.py --install-merge-driver`;
`git merge --no-edit origin/main` (a conflict: report it and stop). Record main's SHA and the tree.
1. The gate as CI runs it (`GATE_SCOPE=auto ./tests/run.sh` against origin/main), plus structure.py, policy_lint, brief_lint, closure.py no-copies.
2. The self-test of bus.sh (`git ls-files "*bus.sh"`) with --self-test, PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES unset; record rc and every FAIL line. Publish a child commit with `VERDICT: RUNNING <stage>` and each rc as it lands. Wait with `sleep` plus `test -f <marker>`, one call at most 240 s.
3. Publish RESULT.md to refs/heads/ciproxy/pre-4899-b5bc7cb2: `head=b5bc7cb2fd69127e6143941a6455c8f58ff97e3f`, `main=<sha>`, `tree=<sha>`, every command with its rc, every FAIL line, then a line beginning exactly `VERDICT: PASS` or `VERDICT: FAIL`. Then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-4899-b5bc7cb2`