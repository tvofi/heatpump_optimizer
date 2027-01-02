What the optimizer holds is now one ledger. A hold is an entity, the value it had before, and the value last written to it. One table says which exit gives which hold back (ADR-R13-001). Before, eight tables in `off_restore.py`, the arbiter's `night_before` and a set in `fault_hold.py` shared that answer, and each finding below is a case where two of them disagreed.

Closes #5238

Closes #5239

Closes #5240

Closes #5241

Closes #5242

Closes #5243

Closes #5244

Closes #5245

Closes #5246

## What changes for a house

- **An entity you replace or clear in the options gets its own value back** as the new options take effect. It no longer stays at the plan's value, and its value no longer goes to the entity that took its place (#5238, #5244). Two entities that trade slots each keep their own. One that was renamed is followed to its new name, by the id the entity registry keeps for it. Where the registry keeps none, by the value it shows. That holds for what v12.0.0 held before the update too.
- **One entity that does not answer holds back no other.** The mode, the hot-water set-point, the silent switch and each night register are holds of their own. The one that is away is tried again each cycle in Off, and every five minutes while the integration is disabled (#5239, #5240, #5246).
- **A hold that a pump fault kept back is given back once the fault clears**, also after a reload into another duty mode and at a removal (#5243).
- **When the watchdog stands frequency control down, the register gets its value from before control back** (#5241). The watchdog rests while a pump fault holds the optimizer (#5245).
- **A pump switched off for an idle step is switched on when its mode is turned to cooling** (#5242). With both channels blocked it stays off.
- **An entity that is gone for good ends with a repair notice** after seven days. It names the entity and the value to set by hand. The notice clears when the entity is commanded again or given back.
- **A set-point that arrived by a call that raised is not taken for a person's edit**, so Off gives the person's own value back.
- **A hot-water set-point changed in the options is what Off gives the tank**, also before the next pass.
- **A replaced valve, frequency or circulation pump entity is commanded at once.** Before, the new one waited for the old one to take its value back, which a deleted one never does.
- **A disinfection switch whose ON raised, or read back late, is switched off again when the cycle ends.** Before, where the call had arrived all the same, it stayed on.
- **An Off behind a device call that never returns gives the others back at once.** Only the entity whose call hangs waits for it. Before, they waited for the next minute's check.
- **An update from v12.0.0 keeps what was held.** The old record is read once, as one hold per entity.
- **Release note: turn the optimizer Off, and let one update pass, before you go back to v12.0.0 or an earlier release.** Those releases cannot read the new record. Without it, the pump stays as the last plan set it: 228 entities in 120 exits, against 0 in 60 with Off first. `docs/configuration.md` says so.

## Head

`9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb`

## Figures

The branch stands on the write door at `3e772162f00f`. The finders' harnesses, before at `9ee7ed67e6` and after on the joined tree:

| finding | measured | before | after |
|---|---|---|---|
| D16-s3-01 | cells of 30 where a replaced entity keeps the plan's value, the old one there or gone | 8 and 14 | 0 and 0 |
| D16-s3-02 | sibling entities left while one is away, 24 cells | 27 | 0 |
| D16-s3-03 | entities left while a write waits for its retry | 2 | 0 |
| D16-s3-04 | cycles the frequency stays at the command after the stand-down | 24 | 0 |
| D16-s3-06 | cycles the pump stays off in cooling | 24 | 0 |
| D16-s3-71 | slots left after a fault clears, by reload and by removal | 2 and 2 | 0 and 0 |
| D16-s3-74 | writes of the old entity's value to its replacement | 1 | 0 |
| D16-s3-75 | the watchdog trips under a fault hold | 1 | 0 |
| D16-s3-76 | the mode given back after it was away at Off | 0 | 1 |

- The finders' matrix of every exit, 112 cells: 0 entities left and 0 extra writes, at both ends. Fifteen holds, each released.
- An update from v12.0.0 with a hold of each kind, 24 cells: 0 left. The same harness with its perturbation reads above 0.
- The reviewer's harnesses on the joined tree: an update from v12.0.0 and then new names for every entity, 720 exits, leaves 0 (888 before this repair, 0 on v12.0.0). An update alone, 4590 runs: 0 left of 2694 held.
- Off while the heat curve's topic never answers: frequency 70, valve 22 and circulation pump on at once. Before this repair 45, 18 and off after two ticks; on the write door alone 70, 22 and on after one.
- D16-s3-74 prints `old_entity_restored` 0 at the head. It stops before the setup that gives the old entity back; the check for #5244 covers that step.
- D16-s3-75 prints `restored_on_trip` 0 at the head. It never runs the cycle's hand-back; the D16-s3-04 harness does.
- D16-s3-76 prints `unload_final_restored` 0 at the head. It never fires the five-minute timer; the check for #5239 does.
- D16-s3-71 and -76 import two names this change removes. Those two, -74 and -75 were run through a wrapper that gives the mode's own hold under the old name.

- the checks of this change: `python3 tests/features_actuation.py`
- the null control: `python3 dev/audit/harnesses/r13_hold_ledger.py --compare <record of the base>`
- the class counts: `python3 tests/class_ratchet.py`

## Null control

1296 houses, each set up for real and driven through a heating, a hot-water, a split and an idle step, a plan gone stale, a reload, Off, On again and a disable, with devices that take every write: 0 of 1296 differ from the write door in any call. The matrix is one floor or two; radiators or floor heating; no buffer tank, a tank, or no hot water; the valve unread or written; a pump mode entity, none, or no set-points; the heat curve as an offset and a topic, a stored level, or none; no silent switch, a switch, or night registers; the pump's duty controlled or observed. With one restore lost, all 1296 differ, so the comparison does see one. The reviewer's 60 other houses: 0 moved in 3420 calls, 36 of them with the same calls in another order on a stale plan.

## Known limits

1. **The set-points are not given back when the pump's mode is turned to cooling**, as before. Cooling gives back the space circuit's entities and the power switch.
2. **An entity now in the hot-water slot goes back to the configured everyday set-point**, not to what it read, as before (D16-s3-03).
3. **Where the device still refuses at a removal**, the log names the entity and its value, as before. A disable tries again every five minutes.
4. **The first exit after an update may send one write more than it needs.** The old record could be older than the pump, so its last value is not trusted.
5. **An on/off entity without a registry entry cannot be told from a new one in its place.** With the old name gone and the new one showing the value last written, it is taken for the same. A new circulation pump put there while it is off is then switched on at Off. Where the last value written is not known either, as after an update from v12.0.0, the new name is taken for the same entity, as v12.0.0 did.
6. **A pump in cooling still gets the compressor frequency and its night hours from the plan**, as before. That is no hold, so it is not this group's. Carry: R13-SEAM-STEP-PASS
7. **The disinfection switch keeps a record of its own**, saved before its ON, and is not in the table. It is a lease of one cycle that only ever goes off, and its module also bounds its tries.
8. **The arbiter's slots have no bound on their retry.** A mode or set-point whose call raises is tried once a minute, as before. The release no longer waits for that retry, so a bound here would only leave the pump longer on the wrong duty once it answers again. Carry: dismissed: as main
9. **The notice of an entity that was not set back goes at a restart** of Home Assistant, as its text says. One that stayed would keep asking for a device that is gone for good.
10. **The value last told is kept by the writer and by the hold.** The writer's ends with its control and answers whether to send. The hold's outlives an unload and answers what to give back. One store is saved per landed write for it. Carry: dismissed: two questions, two lifetimes

The edits of `coordinator.py` are one last commit of their own. The commit before it still calls a function that it removes, so the two belong together.

## Instruments

- `dev/audit/harnesses/r13_hold_ledger.py` is new: the null control above.
- `tools/audit/operation_runner.py` and `tools/audit/classes/n_unreleased_hold.py` read the new table. The runner's self-test has new planted arms for it.
- The recorded reads `round11/product-reads/operation.tsv` and `round12/product-reads/operation-symbols.json` are keyed by the new names.
- `tests/closures.json`: 33 scripts gained `hold_migration.py`. They are derived from the scripts that import `off_restore.py`, not recorded by a run.

## Mutation proof

The new section of `tests/features_actuation.py` on the package of the base: 19 of its 25 checks go red, among them

- `#5238: an entity taken out of its slot while the plan holds it is given back as the new configuration starts`
- `#5239, #5246: with one entity unavailable every other is given back at Off and at a disable`
- `#5243: what a fault kept an unload from giving back is given back once the alarm clears`
- `a hold of each kind stored by v12.0.0 before the update is given back after it`
- `the device put in the place of one that is gone is commanded at once, and gets its own value back at Off`

Six stay green: one null control, and five that hold what the base did right (a renamed entity, also after the update, a hot-water set-point changed in the options, Off in a fault, Off in a disinfection cycle). Three breaks at the head:

- `_follow` no longer says that a hold moved: `the ledger's rules one at a time` reads the old name after a restart.
- a command that raised leaves the value last written as it was: `a mode is given back from the one the pump holds` reads Heating in place of Heating + DHW.
- `_slot_holds` keeps a mode read from a sensor: `the ledger's rules one at a time` names `sensor.pump_mode`.

Each mutation site the change adds over the write door is killed by a named script, or judged equivalent with its reason: `python3 tests/mutation_table.py --scope changed --max 0 --base 3e772162f00f`. Against main the same command names 17 more, all of them the write door's own.

## Unpinned sites

All are lines of the write door (`3e772162f00f`), none of this change. Each is pinned by `mutation-autofix` after the push, or by that group before.

- `custom_components/heatpump_optimizer/arbiter_record.py:258 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/circulation.py:128 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:885 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:885 CLAMP_DROP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:886 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:319 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/early_cutoff.py:319 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/mixing_valve.py:256 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/off_restore.py:816 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/off_restore.py:827 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/write_door.py:56 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/write_door.py:56 CMP_BOUND`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/write_door.py:56 RETURN_DEL`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/write_door.py:75 BOOLOP`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/write_door.py:75 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/write_record.py:96 GUARD_OFF`: pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/write_record.py:153 GUARD_OFF`: pinned by `mutation-autofix`

## Architecture score

Architecture score: dS +0.0056 IMPROVES

The gain is `coord_footprint`, 2068 to 2060. The wider gain is not in the score: eight tables and two side records are one table and one record.

No budget is raised. Two fall: `max_class_loc` and `module_excess_loc`.

## Root cause

Process state (a): the process did not exist. Each exit got its own table as it was added, in rounds 10 to 12, and no check asked that every exit answer for every entity. Countermeasure: one table that the release reads, and the matrix of every entity against every exit in `tests/features_actuation.py`, which an entity added later joins by its row.

## Red checks

- `tests / mutation` at 9e4fa3f13fad: red by construction on the 17 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. No cheaper detector exists: `ci_predict.py` already names them before the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
