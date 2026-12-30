done

Draft of the v12.0.0 release notes: NOTES-v12.md beside this file. VERSION, the manifest and RELEASE_NOTES.md are untouched.

## Before the tag
1. Fill [FIGURE]. Publish the "v12.0.0 takes that back" sentence only if the frozen-head measurement shows it. The code shows the cause removed (row 9), not the effect.
2. Fill [PR-BATCH] and [PR-LATE] with the two pull request numbers. Neither is open yet.
3. Stamp rule 4 (`rule4_problem`, run on v11.3.5..origin/main at dfbf802919 with this draft) returns no refusal. It asks for #5023 #5024 #5025 #5026 #5027 #5028 #5030, plus the two coming. Any record pull request merged before the tag is asked for too.
4. The batch head d3371c25c8 is a preview that predates #5030 on main; rows citing it need a re-read on the merged tree.

## Left out, because the code does not show it
- "Hours in which the pump was held off can be released earlier": not found. boost.py (block release and hold-off) is unchanged from the merge base to d3371c25c8. The nearest changes are in rows 8 and 14 (the learned hot-water approach now applies to combi; pump control reads live sensors). Neither was shown to release a held-off hour earlier. Someone who knows the intended change should name it.
- "Follow the rules of a separate tank" as a general statement: only the two shared behaviours in rows 7 and 8 are stated.
- "A store maximum of 55 C gives a warning" is stated with its conditions (rows 11, 12): the settings save check compares against what the hot water needs, which with default hot-water settings is not above 55.
- A saving: none claimed. The 12 to 16 % of probe/pre-t-combi-without-batch (4a862437c7, simulated -10 C day, at a5b4956) is not in the notes.

## Evidence
B = d3371c25c8 (batch), L = 3321d46ddb (late repairs). Paths are under custom_components/heatpump_optimizer/.

| # | Sentence | Commit | File and line |
|---|---|---|---|
| 1 | Install month shows no savings figure; cost columns stay | B | ledger.py:93 REFERENCE_BASIS = 7 (6 on main, ledger.py:92); ledger.py:74-76, :974 |
| 2 | Combi notice; planned layered until answered | B | strings.json:3135; thermal_model.py:1218; issues.py:209 |
| 3 | Existing combi split in two halves | B | thermal_model.py:1222-1242; const.py COMBI_UPPER_SHARE = 0.5 (under :1095) |
| 4 | dhw_split gone | B | entity.py has no dhw_split (v11.3.5 entity.py:529-537) |
| 5 | Two layers | B | thermal_model.py:1205-1219 |
| 6 | Requirements, settings refused | B | strings.json options.error.combi_needs_store; thermal_model.py:1210-1212 |
| 7 | No separate exchange step | B | no _combi_flux_exchange / combi_shortfall_steps in optimizer.py (v11.3.5 optimizer.py:1920, :5944) |
| 8 | Learned hot-water approach applies to combi | B | duty_switch.py:611 (v11.3.5 duty_switch.py:605 excluded combi); duty_legs.py:118-130 |
| 9 | Combi paid more since v11.3.4; taken back [FIGURE] | e693d46722 (v11.3.4), B | RESULT.md of probe/pre-t-combi-without-batch names that commit as the cause; its exchange is absent at B (row 7). Effect unmeasured |
| 10 | Combi set-point cap | B, L | pump_arbiter.py:810 (L); thermal_model.py:959 (B) |
| 11 | 55 C maximum with 60 C disinfection gives a notice | B | legionella.py:284-288; const.py DEFAULT_DHW_LEGIONELLA_TEMP = 60 (:1771); strings.json:2881 |
| 12 | Settings refuse a maximum further below the need | B | comfort_band.py:161-178; strings.json:2429 |
| 13 | Set-up check, nine checks, ten days, weekly, suggested figures | 2ac50c3b08 (#5023) | strings.json:2325; setup_history.py:341-347; commit 6d7f331eac (nine rules, ten days), 64ba89528f |
| 14 | Pump control reads sensors when it acts | L | coordinator.py:3228-3240 |
| 15 | Zone group pages | #5023 | strings.json:442, :2289 |
| 16 | Zone groups computed exactly | 78d4d388f6 (#5026) | zone_physics.py:4 |
| 17 | Debug button enabled by default | #5026 | button.py has no entity_registry_enabled_default (v11.3.5 button.py:276) |
| 18 | Stopped-loop rule; pump off needs meter or signal; unmetered data dropped (#5016) | L | emitters.py:735; emitter_learning.py:492, :554, :605-607; commit 054b8b7a3c |
| 19 | Series valve sub-steps (#4967) | L | valve_store.py:885, :906 |
| 20 | Buffer heat loss reset on size change | L | thermal_learning.py:89; commit 382a0517a3 |
| 21 | Wood text translated, names heating circuits | L | topology.py:146, :307, :412; card wood_caption strings |
| 22 | Killed planning process message | L | worker_pipe.py:46, :92; strings.json:731 |
| 23 | Diagnostics button for non-administrators | L | www/heatpump-optimizer-card.js:15328-15334 |
| 24 | Two empty notices retired and cleared | L | setup_history.py:330; commit 2e7b837081 |
| 25 | Wood fuel by overlap; implausible statistics ignored | L | wood_fuel.py:404-405; scenario_offer.py:514, :568 |
| 26 | #5030 takes back the slow search | dfbf802919 | PR #5030 body; commit a5b4956115 |

Red history of commits was not read here (no pull request). The heartbeat loop ran; no orchestrator command arrived.
