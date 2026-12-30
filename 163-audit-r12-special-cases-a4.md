Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# R12-OWNER-SPECIAL-CASE-AUDIT: special case handling added in round 12

Owner order, 2026-12-25: "Audit any prior work landed in this round for special case handling complexity, such functions have to significantly improve some aspect and have a solid rationale against the objective function to be allowed."
And: "be sure that the solutions is simple, general and doesn't create unnecessary complexity by special case handling, aligned with the audit generality dimension, the objective function and the architecture dimension".

Read-only audit seat, opus, cloud. You change no product file and open nothing. Read first: decision 0018 (the objective function), dev/governance/dimensions/D12.md and D7.md, dev/governance/roles/COMMON.md (what a finding is).

## Range
Landed: v11.0.0 (8178ae9f363ace2c6a66a59ee2322d0c08012cb7) to v11.1.0 (638ef80fdb1f990188cb8d0341f410251e81b5bf), product code only (custom_components). Your part is one row:

| part | files or range |
|---|---|
| A1 solver and price | optimizer, dhw_planner, duty_legs, price_model, tariff, grid_fee, fd_gradient, published_plan, plan_breach, whatif, manual_plan, scenario_offer, scenario_savings, solve worker files |
| A2 plant model | thermal_model, valve_store, zone_physics, zone_groups, zone_learning, heat_energy, heat_curve, topology, process_plant, wood_fuel, away |
| A3 learners | sysid, issued_forecasts, fabric_learning, quiet_windows, ledger, dhw_charges, dhw_draws, draw_range, accuracy, pv |
| A4 control and lifecycle | coordinator, pump_arbiter, off_restore, freq_control, duty_switch, entry_tasks, worker_pipe, store, solve_gate, inputs |
| A5 setup, services, card | config_flow, entry_config, services, issues, entity, debugger, translations' logic, www card, and every product file no other part names |
| A6 waiting batches | main 638ef80f to handoff-wip/r12-batch-d1 (2a8916addd914e0c37f925dba6213fc30d3e0ad0), then to handoff-wip/r12-batch-f (86975fcd409dd740cd2ca64374e1768177767f4f) |
| A7 batch D | handoff-wip/r12-batch-d1 to batch D at 4a44a6f34277cbe03b5208247b718418bf136c6e; the combi store follow-up after it is being rebuilt and is not yours |

## What to look for
Every function, branch, constant, threshold, gate, exemption, retry or parallel path ADDED OR WIDENED in the range that serves only some installations, states, rows or tests; also one question answered in several places, and a rule added beside an old one instead of replacing it.
1. Census first, by syntax tree over the diff, not by eye: every added def, class, module constant, and every added condition on layout, tank kind, zone count, mode, language, fixture or learned state. Publish the command and the count. Examined must equal the census.
2. One table row per item: file and line; what it serves; its reason, exactly one of: physics / user setting / actuator or data safety / Home Assistant's contract / measured budget / one failing row / none found; which term of decision 0018 it improves and by how much (from the pull request's own measurement, or yours); what happens without it; its cost (lines, branches, archscore term); the simplest general rule that would replace it.
3. The bar. KEEP needs both: (a) a general reason, and (b) a significant improvement: it prevents a wrong or unsafe actuation, lost data, missed hot water, a crash or a broken Home Assistant contract that can really occur, or it moves cost, comfort or solve time on the rows it serves by more than twice the null spread and at least one percent. Otherwise MERGE (name the general rule), REMOVE, or UNPROVEN.
4. UNPROVEN is measured, not argued: take the item out on a scratch branch, run its own tests and the rows it serves, both arms on one machine with the null beside. Do the ten heaviest yourself; list the rest with the exact command.
5. A test that goes red without the item proves only that the test pins it. Say what a user loses.
Null control: apply the same bar to five items you believe are sound and show that they pass; and to one planted needless branch on your scratch branch, which must come out as REMOVE.

Not special cases by themselves: input guards at the edge of the system, migrations of stored data, translations, a user's explicit choice. They still need reason and effect in the table.
If you see an ordinary defect, note it with evidence under "Also seen"; security or privacy matters go to nobody in writing here: write only "private item, one" in PROGRESS.log.

## Return
Ref audit/r12-special-cases-<part>: table.tsv, SUMMARY.md (counts per verdict, the ten heaviest with numbers, proposed removals grouped so that one fixer can take a group, lines and branches saved), logs. Progress as CLAIM.md says. Do not read another part's return.

Your part is A4, only that row. Return ref: audit/r12-special-cases-a4.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `audit-r12-special-cases-a4`