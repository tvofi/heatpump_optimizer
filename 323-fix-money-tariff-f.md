Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-money-tariff-F (size M).
BASE AND STACK: batch C's head, refs/heads/handoff/r12-batch-c at 18316ac139aae34ba22847e37cf577de8c60dd02 (a merge verdict; it contains batch B ae0c5f19). Say `stacked on 18316ac139aae34ba22847e37cf577de8c60dd02` in the body. Do not wait for main. #4809's content is in batch B and so in your base. CONFLICTS with open work: fix-nzone-config-flow edits config_flow.py beside you (the zone-group editor); keep your config_flow.py lines to the fee rules and name what meets. coordinator.py is not yours: stop and say so if a finding needs it.
Carry the D12 combination matrix (the supported setups, with a null control). Re-verify every finding at your base; one that does not reproduce is closed with the number.
Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. No budget is raised without stopping and saying so. Publish refs/heads/handoff/r12-fix-money-tariff-f and the body with tools/audit/seat/body_push.sh. Open and edit no pull request. Post DONE with the head40 and end.

## Roster brief
R12-SEAM-money-tariff-F (plan/r12 revision 11). Seam: money. Findings: D17-s1-01, D1-s3-06, D1-s3-74 (round-12 register, cited by id). Shape: see the group's architect_note and dev/audit/rounds/round12/plan/PLAN.md at 7f2d990df5 revision 11. Files the fix is expected to touch: custom_components/heatpump_optimizer/price_model.py, custom_components/heatpump_optimizer/config_flow.py, custom_components/heatpump_optimizer/grid_fee.py. Re-measure every figure at your merge base. Finding text: the round-12 finding texts are at design-input/r12-finding-texts f6b271e8, findings/D<n>.md (claim, seam, metric with reading, perturbation per id). Read yours before you hand off and build them. An id without a section there stays an open carry: name it as unbuilt, nothing more.
architect_note: Follow-on to R12-SEAM-money-tariff (open PR): DSO-product overwrite of edited fee rules and the Tibber payload/token parsing.

## Files
["custom_components/heatpump_optimizer/price_model.py", "custom_components/heatpump_optimizer/config_flow.py", "custom_components/heatpump_optimizer/grid_fee.py"]

## Carries
[
 "Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-12, D5-s4-14, D5-s9-01, D6-s5-14, D6-s6-13, D6-s6-14, D6-s9-01, D6-s10-01, D6-s11-08, D6-s11-14, #4531, #4423, #4521, #4367, #4368, #4369, #4370, #4388, #4393, #4527. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5."
]

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-money-tariff-f`