Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-NZONE-CONFIG-FLOW (size M, feature). No design round: the approved shape is ADR-R12-032.
BASE AND STACK: a trial merge of config-flow-input (refs/heads/handoff/r12-fix-config-flow-input at ea9f52cb1c7e313eb499221595ceb0de757918df) with batch C's head (refs/heads/handoff-wip/r12-batch-c-close at 18316ac139aae34ba22847e37cf577de8c60dd02), made as your first commit; it conflicts in docs/configuration.md (keep both sides' sentences). Run `python3 tests/env_drift.py --install-merge-driver` before merging. Say `stacked on <both heads>` in the body. Do not wait for main. This group lands after batch D.
Carry the D12 combination matrix (the supported setups, with a null control). A room without an emitter must be asked for a target (see the carry below).
Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. No budget is raised without stopping and saying so. Push to refs/heads/handoff/r12-fix-nzone-config-flow and the body with tools/audit/seat/body_push.sh. Open and edit no pull request. Post DONE with the head40 and end.

Carry (added before claim): the assistant reply that only refuses is reported as a bad format (D6-s8-01, custom_components/heatpump_optimizer/assistant_flow.py lines 638 and 676 at 18316ac1). Fix it here and name the finding in the body.

## Roster brief
Owner ruling (2026-12-21), Stage A (Zone groups, ADR-R12-032 approved shape; Stage-B-ready for Round 13 One zone per room). Add the options-flow and setup-wizard zone-group editor in config_flow.py (assigning rooms from CONF_ROOM_TEMPERATURE_ENTITIES to indexed zone groups with emitter kind and floor-area or heat-loss shares while keeping the single-zone and two-zone quick toggle seamless), extend the hpo-suggest/1 schema in assistant.py and assistant_flow.py, update strings.json and translations/da.json, translations/de.json, translations/en.json, translations/fi.json, translations/nb.json, and translations/sv.json, and re-record tests/golden/config_flow.json. Keep the Stage B actuation binding slot in ADR-R12-032 schema-reserved and hidden from the Stage A wizard forms unless zero UX noise, so Round 13 Stage B exposes per-room climate and valve bindings without migrating stored entries (zero tests/structure_budgets.json raises). Do not touch coordinator.py. Owner ruling 2026-12-21: keep `actuation_slot` hidden from Stage A wizard and options forms (preserved losslessly in schema/store for Round 13).

## Files
["custom_components/heatpump_optimizer/config_flow.py", "custom_components/heatpump_optimizer/assistant.py", "custom_components/heatpump_optimizer/assistant_flow.py", "custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/da.json", "custom_components/heatpump_optimizer/translations/de.json", "custom_components/heatpump_optimizer/translations/en.json", "custom_components/heatpump_optimizer/translations/fi.json", "custom_components/heatpump_optimizer/translations/nb.json", "custom_components/heatpump_optimizer/translations/sv.json", "tests/golden/config_flow.json"]

## Carries
[
 "Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-12, D5-s4-14, D5-s8-09, D5-s9-01, D6-s5-14, D6-s6-04, D6-s6-08, D6-s6-10, D6-s6-12, D6-s6-13, D6-s6-14, D6-s8-01, D6-s9-01, D6-s10-01, D6-s11-08, D6-s11-14, #4423, #4432, #4521, #4367, #4368, #4369, #4370, #4388, #4393, #4527. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5.",
 "From the nzone-solver fix review (merge at 8c4cc058, probe/pre-nzone-solver-8c4cc058-local2): the form should ask for a target for a room without an emitter, or the plan heats the rest of the house to 24.7 C to keep that room at 21."
]

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-nzone-config-flow`