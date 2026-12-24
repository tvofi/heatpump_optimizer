Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `fix-4854-rebuild-r1`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fixer: rebuild #4854 (R12-SEAM-actuation-release) on the batch tree

Contract: `dev/governance/roles/fixer.md`; read `fix-review.md` and `ci-autofix.md` too.

Base: `refs/heads/batch/r12-w1b` = `da7d20be5edd0dacec41f8c16ef4565ab7d79b22` (`git fetch origin refs/heads/batch/r12-w1b`; if the ref moved, still use that sha). It is the batch tree
that lands next; do not wait for it to reach main. Use it wherever a command wants a base. Push nothing to the pull request's branch or to batch/, and
open or edit no pull request. Commits as above.

Tests: union-merge every test script both sides added to; keep both sides' checks and drop none. Re-record structure budgets and closures from the tool,
never by hand; a raise in any `*_budgets.json` stops and is reported. Run the finders' harnesses from the pull request body (`gh pr view <n> --json body`),
unmodified, at BOTH ends (BASE and your head), with each harness's null arm, and report the numbers. Run `tests/structure.py`, `tests/entities.py`, the
drivers of the files you touch and `python3 tools/audit/classes/ratchet.py`. Pin with `mutation_table.py --pin-killed` the sites you add or edit.

Pull request #4854, live head bd5117ce666415f8c24a7d0e7f935cf86ccf7a31. Its head carries #4859's old code and #4871 (merged into it as a test batch);
neither may be in your tree. Take BASE and replay only #4854's own commits:

- 996bbb31a866 9ae3c34692cf 5dc17b452496 (the fix, the budgets, the stale pins; written on 89df4c1b29d8)
- the merge e60f575179ff is where they were first resolved against main: read its resolution before redoing it
- 7c803c888eb3 f31ab2786851 ec31d3bccf7c e895e445a175 1b9748852f9a 97a3b842d28a eb351f6d7147
- 72cb01766e06 47bb92ef4e4d acc4c581d3f2 62ce248df5cc 54c5532a2042 03e292a7b772 dc5608aab3a6 (the review repair; written on top of the stack, so a
  hunk or a mutation-ledger row may belong to #4859's or #4871's line: drop those and say which)

Skip the delivery row, the `ci:` commits and the merges themselves. A trial cherry-pick on main conflicted in `heat_curve.py`, `coordinator.py`,
`pump_arbiter.py`, `tests/entities.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_cycle.py`, `tests/features_actuation.py`.
Re-add the delivery row for #4854 last. The review verdict was merge at dc5608aab3a6 (same tree as the live head), so keep behaviour identical and list,
for the delta reviewer, every production hunk that differs from `git diff <its old parent> dc5608aab3a6` of the same file, with the reason.

Return: `refs/heads/handoff/r12-fix-4854-rebuild` and the full replacement body as `BODY.md` on `refs/heads/handoff-body/r12-fix-4854-rebuild`, with a `## Red checks` section
that still names every check the old body names. Make the handoff head a fast-forward of the pull request's live head: one merge commit whose parents are
that head and your rebuilt commit and whose tree is exactly your rebuilt tree, so the later push needs no force. Report both shas.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-4854-rebuild-r1`