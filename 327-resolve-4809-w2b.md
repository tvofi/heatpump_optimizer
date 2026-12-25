Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# resolve-4809-w2b: merge #4809's handoff onto wave 2b (production)

A resolution job in tvofi/heatpump_optimizer, under `dev/governance/roles/fixer.md`; read it, `CLAUDE.md` and `dev/governance/rules/`. Never open or edit a pull request;
push no pull request branch and no batch/ ref.
`git fetch --unshallow origin; git fetch origin refs/heads/batch/r12-w2b refs/heads/handoff/r12-fix-4809`. Pin identity: hpo-fixer /
70032254+tvofi@users.noreply.github.com. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push.

1. Merge handoff/r12-fix-4809 2ac6510a6fa4ad7638102fa55eebd1ab5d1e1192 (merge verdict) with batch/r12-w2b a19c1343a92f5416c3eb996dfde7bcd195866e54.
2. Conflicts: coordinator.py and price_model.py (one hunk each: the entry-config group's EntryConfig.from_mapping and live reader against #4809's currency/owner
   arguments), tests/entities.py, tests/features_frozen_budgets.json, tests/features_surface.py (142 lines).
3. Keep BOTH sides' behaviour. #4809's currency and owner values are read THROUGH EntryConfig; add no second reader. Each side's tests stay and pass.
4. For every conflict, name what each side wanted, and prove both with one mutant each (the test of that side goes red).
5. Budgets are MEASURED on the merged tree, never summed or picked. If a number in a *_budgets.json would rise above both parents, stop and report it.
6. Publish: the merge commit to refs/heads/handoff/r12-fix-4809-w2b, its message naming both parents, with a RESULT note listing each conflict, what each side
   wanted, its mutant, and every command with its rc (RESULT.md on refs/heads/handoff-wip/r12-fix-4809-w2b-note). Then post DONE with the new head40 and end.
The delta is reviewed by the reviewer that gave the verdict at 2ac6510a. #4809 lands after wave 2b.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `merge #4809 handoff onto batch/r12-w2b`