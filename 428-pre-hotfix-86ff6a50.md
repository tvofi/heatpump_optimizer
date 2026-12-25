Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Review of a hotfix for a red on main (class ratchet, swallowed failure)

You are the Fix Reviewer. Read `CLAUDE.md`, `dev/governance/roles/fix-review.md` and `dev/governance/rules/` and follow them.
Repository tvofi/heatpump_optimizer. Call the owner tvofi. Change nothing in any pull request and post no comment.

Code: `git fetch --unshallow origin; git fetch origin refs/heads/handoff/r12-hotfix-swallowed-raising-call` at 86ff6a50447dbb8c330605a4a15ddd5b3cded4e2.
Body: refs/heads/handoff-body/r12-hotfix-swallowed-raising-call. The pull request is being opened; its head may be this commit.

What it claims: `tools/audit/classes/n_swallowed_failure.py` no longer counts an except handler that can only end by raising, decided from
the body of the called function; main reads 54 at the recorded 54 instead of 56.
Attack: find a handler that can end without raising and is still dropped (a called function that can return although the rule says it
cannot; a name that resolves to the wrong function). Counting one too many is safe; missing one is not.

Return an orphan commit holding verdict.md and ev/ (no host paths) on refs/heads/probe/pre-hotfix-86ff6a50. verdict.md's first line is
exactly `Fix review: merge 86ff6a50447dbb8c330605a4a15ddd5b3cded4e2` or `Fix review: blocked 86ff6a50447dbb8c330605a4a15ddd5b3cded4e2 <class>: <why>`; every finding item carries its `Carry:` line.
Then sign: check your inbox (topic pre-hotfix) every 5 minutes for up to 2 hours. On `NONCE <pr> <32 hex>`: add `bus-nonce: <hex>` as the
third line of verdict.md, change nothing else, and push it with ev/ as an orphan commit to refs/heads/probe/rev-<pr>-<first 8 of the hex>.


End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `pre-hotfix`