Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# resolve-seam-store-w1b: merge the store group onto wave 1b

A resolution job in tvofi/heatpump_optimizer, under `dev/governance/roles/fixer.md`; read it, `CLAUDE.md` and `dev/governance/rules/`. Never open or edit a pull request;
push no pull request branch and no batch/ ref. NOTE from the start: the store pull request's head does not move until the five production heads are on main.
`git fetch --unshallow origin; git fetch origin refs/heads/batch/r12-w1b refs/heads/handoff/r12-seam-store`. Pin identity: hpo-fixer /
70032254+tvofi@users.noreply.github.com. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push.

1. Merge handoff/r12-seam-store caae4689662dfa20871d07952f6189991513ec95 onto batch/r12-w1b da7d20be5edd0dacec41f8c16ef4565ab7d79b22.
2. Keep BOTH sides' content in store.py, tests/features_inputs.py, tests/features_model.py, tests/features_surface.py and tests/finite_boundary.py: every
   migration and every load of each side. tests/structure_budgets.json is re-measured, not chosen (if a number would rise, stop and report it).
3. Read each merged file back against both parents and say what each parent contributed.
4. Green on the result: the store finders' own harnesses, and the tests that #4851, #4857, #4842, #4853 and #4852 add or change.
5. Publish: the merge commit to refs/heads/handoff-wip/r12-seam-store-on-w1b, its first-line message naming both parents, with a RESULT note (RESULT.md on
   refs/heads/handoff-wip/r12-seam-store-on-w1b-note) listing each conflict, how it was resolved and every command with its rc. Then post DONE and end.
If the review of caae4689 (refs/heads/probe/pre-seam-store-caae4689) is `blocked` when you start, say so and stop: the fix goes in first.
If the orchestrator's inbox says one of the five dropped out, rebuild without it.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `resolve-seam-store-w1b`