Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-solver-dhw-legs (size M).
Push to refs/heads/handoff/r12-fix-solver-dhw-legs and the body with tools/audit/seat/body_push.sh. No budget is raised without stopping and saying so.
Start from origin/main, EXCEPT where your files overlap an open pull request or a job in flight in the same functions: then stack on that handoff, not on main, and say `stacked on <head>` in the body. Carry the D12 combination matrix (the supported setups, with a null control). Merge main only at a real conflict. Re-verify every finding at your base first; one that no longer reproduces is reported with the number, not fixed. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE and end.

Jobs in flight that touch the same areas: coord-stack-r12 (coordinator.py; handoffs r12-fix-4855-m1, r12-fix-4854-rebuild3, r12-merge3-4809, merge order in that sequence); fix-config-validation (config_flow.py, strings, translations; handoff r12-fix-config-validation); R12-NZONE-SCHEMA (option keys and schema; handoff r12-fix-nzone-schema).

Open pull requests touching your files:
- #4880 (fix/r12-seam-climate-state): tests/features.py
- #4879 (fix/r12-seam-plan-breach-surface): tests/features_plan.py
- #4871 (fix/r12-seam-solver-objective): tests/features.py, tests/features_plan.py, tests/guard_pins.py
- #4859 (fix/r12-seam-plant-laws): dhw_planner.py, tests/features.py, tests/guard_pins.py
- #4855 (fix/r12-seam-inputs-freshness): tests/features.py, tests/guard_pins.py
- #4854 (fix/r12-seam-actuation-release): away.py, dhw_planner.py, pump_arbiter.py, tests/features.py, tests/features_plan.py, tests/guard_pins.py
- #4845 (fix/r12-seam-learners-dhw): tests/features.py
- #4843 (fix/r12-seam-learners-admission): tests/features.py
- #4809 (fix/r12-seam-money-tariff): tests/features.py, tests/features_plan.py, tests/guard_pins.py

Stack on the reviewed head a1a4c839f4973e08d2d76f3a9fd27e2b52d7080f (git fetch origin refs/heads/handoff/r12-fix-4871-m1), not on main; say `stacked on a1a4c839` in the body.
Finding texts: design-input/r12-finding-texts 50a5698172, findings/D<n>.md; read yours before you hand off; an id without a section there stays an open carry, named as unbuilt, nothing more. If check scopes refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c; no other scope edits. tests/features.py has about 30 text units left in its scope: new checks and comments go into the features_* files.

## Roster brief
duty_legs owns a both step's legs: a step collapsed to hot water prices no space draw, the hot-water leg is not decided by float noise or a leg measured from now, the planner's shortcuts are pinned, and away charges the tank for the away draw profile. Prework: prework/r12/4401 (no STATUS line) is re-verified before use. 4 issues (0 merged in), 10 finding ids, size M; class tags I1, P2. Plan: ADR-R12-007 is this group's approved shape. Every finding is conditional on its re-verification at the R12 baseline (REVERIFY.tsv seat): NOT-REPRODUCED closes it with the number. The plan of record is dev/audit/rounds/round12/plan/PLAN.md at 7f2d990df5 (pre-finder draft) with its ADRs; each finding's harness is in INTAKE.json and REVERIFY.tsv on handoff/r12-finder-cut. Prework branches: prework/r12/4401 (no STATUS line); a READY branch is the fixer's starting point (ADR-R12-020), re-based and re-verified at the R12 baseline; a branch with no STATUS line is read as an unreviewed delta. Finding text (revision 14): the round-12 claim, evidence and harness of D9-s1-01, D12-s3-04, D2-s2-05, D9-s1-02 are not on origin, which holds only id, class, severity and verdict. The round-11 files on main under the same ids (D9-s1-01, D9-s1-02) are different findings: never build from them. An id without readable text stays an open carry of round 12: name it as unbuilt in the body, and do not guess it, close it or call it dismissed.

## Carries
- From #4857's review verdict (probe/rev-4857-bd646d54 at 40511b89b1, verdict.md, Findings), re-routed because the round-11 group it named is closed. Follow-up: the local-time conversion of the return instant in `away.comfort_lookup` (`local = dt_util.as_local(when) ...`) is unpinned. My mutant `local = when` survives `features_model`, `features_inputs`, `guard_pins` and `features` at this head (`features` reddens only its `recorded_at` check, which fails in any archive copy), because the stub home runs in UTC. The production code is correct. With the home in Europe/Stockholm and a return at 06:30Z it gives 21.0 C, and without the conversion 19.5 C; null: with the home in UTC both give 19.5 C (`ev/tz_probe.py`). A check with a non-UTC home would pin it. Harness: ev/tz_probe.py on that ref. Re-measure at your own base.
- tests/stress.py whole-sweep ratio read 70.89x to 72.77x against budget 68.54x on the cloud at #4853 27de281a; work-count-w1b found the same work, 54/54; re-measure at your merge base and bring it back under the budget without a raise.
- Mutation survivors in this group's files, each read at main 0bd38e01 (site = function, mutation, site hash). This entry replaces the bare list from ed93672c. TEST OWED:  away.py:interpret_presence GUARD_OFF f7c55656 -- a person or device_tracker with no state reads None (unknown), never away; the mutant answers away (driven). The existing None probe uses an input_boolean, which reads None either way. away.py:resolve GUARD_OFF d01e8e0a -- the first parseable of end_time, end, next_event_end is the return time; an unparseable one falls through to the next, and a later key does not override an earlier one.
- From the fix review of #4859 at e540d13d (refs/heads/probe/pre-4859-r3-e540d13d, read the note there), owed by that merge. ranking-sibling: optimizer._hot_water_better still prices the shortfall on the walk at both legs' level while _better_objective prices it as planned; its docstring says it ranks on _better_objective's sum, which no longer holds at a derate (reached in 100 of 144 solves, decides otherwise in 22).
- From the fix review of #4859 at e540d13d (refs/heads/probe/pre-4859-r3-e540d13d, read the note there), owed by that merge. published-shortfall: with a modulating pump and a derate the published tank falls further under its requirement than the base's did (for example 3.4 against 0.8 K at 2 to 3 kW and -8 C); the base ignored the shared level.
- From the fix review of #4859 at e540d13d (refs/heads/probe/pre-4859-r3-e540d13d, read the note there), owed by that merge. the planner's hot-water draw at both legs' level.
- round12 register D9-s1-01
- round12 register D12-s3-04
- round12 register D2-s2-05
- round12 register D9-s1-02
- Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-04, D5-s4-06, D5-s4-15, D5-s4-18, D5-s5-14, D5-s7-01, D5-s8-06, D5-s9-03, D5-s10-05, D5-s10-08, D6-s5-14, D6-s6-08, D6-s6-13, D6-s6-14, D6-s8-01, D6-s10-01, D6-s11-14, #4376, #4370, #4371, #4372, #4526, #4379, #4387, #4388, #4389, #4393, #4394. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5.
- Unjudged lead: (handoff/audit-r12-judge-catchup-d6-m2 e0e04b40) dhw_planner.py `_apply_dhw_min_run`: a local search found cheaper hot-water plans, median 1.7 % and at most 9.8 %, in a tank-only simulation with synthetic prices. Reproduce it first; one that does not reproduce is closed with the number, and it is no defect until then.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-solver-dhw-legs`