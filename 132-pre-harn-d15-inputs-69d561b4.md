Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fix review at the handoff (no pull request yet): r12-harn-d15-inputs at 69d561b4f4270b7181dc5a446749ea82dfa682ca

You are the Fix Reviewer. Read `CLAUDE.md`, `dev/governance/roles/fix-review.md` and `dev/governance/rules/` and follow them.
Repository tvofi/heatpump_optimizer. Call the owner tvofi. Change nothing in any pull request and post no comment.
A gate that is red or absent because its run was cancelled in the drain is not a block: state `pending-ci: gate`.
`git fetch --unshallow origin; git fetch origin refs/heads/handoff/r12-harn-d15-inputs`; the body is refs/heads/handoff-body/r12-harn-d15-inputs. First review, full scope.
Publish an orphan commit holding verdict.md and ev/ (no host paths; one ev file holds the full SHA) to refs/heads/probe/pre-harn-d15-inputs-69d561b4.
verdict.md's first line is exactly `Fix review: merge 69d561b4f4270b7181dc5a446749ea82dfa682ca` or `Fix review: blocked 69d561b4f4270b7181dc5a446749ea82dfa682ca <class>: <why>`; every finding item carries its `Carry:` line.
Then sign: check your inbox (topic pre-harn-d15-inputs) every 10 minutes for up to 2 hours. On `NONCE [<pr>] <32 hex>`: add `bus-nonce: <hex>` as the third
line, change nothing else, and push to refs/heads/probe/rev-<pr>-<first 8 of the hex>.


A review's ev/ holds at least one file naming the full head SHA its verdict names (the bus refuses it otherwise).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-harn-d15-inputs`