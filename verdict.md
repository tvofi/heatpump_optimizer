Fix review: blocked bc7a794f6e0d47b29be54d0de6f8d6f1a351cb35 class-open: supply_hold._held_for drops the minimum-run hold for a climate supply switch (cool, auto, heat_cool, dry, fan_only); thermal_model wood_tank_volume and the other raw reads the #4710 rule returns are neither in the diff nor dispositioned in the body

First review of #4853, full scope. Merge base and origin/main 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0.

## Blocking

1. **`supply_hold._held_for` loses the 10 min minimum run on an accepted supply switch.** `setup_slots.py:130` accepts `switch`, `input_boolean` and `climate` in `heat_pump_switch_entity`, and `pump_arbiter.on_off_service` routes the write by domain (`climate.turn_off`). Main read any readable state other than `off` as on. The head reads it through `parse_bool`, whose vocabulary holds `heat` but not `cool`, `auto`, `heat_cool`, `dry` or `fan_only`; those become None, and None means "no hold". So a plan OFF two minutes into a run is written at once where main held it. This is a regression on an actuator path.
   - Harness: `ev/climate_switch.py` (the reviewer's, not the finder's), run from the tree root at both ends. It calls `hold_supply(value=False)` with the switch two minutes in its state.
   - main: `RESULT min_run_lost=0 states`; head: `RESULT min_run_lost=5 states`. Null control: `switch` on and off, and `climate` heat and off, read the same `hold_supply` answer at both ends.
   - `switch_reads_on` moves too: `climate` heat goes False to True, which is right; the five others go False to None, still not on, so a block over a cooling pump never records the ON it owes (`boost.supply_link`). That half was wrong on main as well.
   - No check covers it: putting main's rule back in `_held_for` leaves `tests/block_duty.py` green (`SURVIVED`, `ev/mutants.txt`). The new check there drives `switch_reads_on`, `_observed` and `_pump_off`, not `_held_for`, and only `switch.*` ids.
   - What would close it: one reading of the supply switch that knows a climate's running modes are on, used by `_held_for` and `switch_reads_on`, with a check over the three accepted domains. `frost_hold.gate` (`frost_hold.py:134`, `== "off"`) and `early_cutoff._cycle_guard` (`early_cutoff.py:283`, `!= "on"`) read the same switch with their own comparison and belong to the same class; the body names neither.
2. **#4710's class is open.** The issue's property is that a key `EntryConfig` parses is read by exactly one parser, its seams are `M8-D_config_reads.py --enumerate`, and the body says stored options are parsed in one place. The rule returns 48 reads on main and 33 at the head. The body dispositions none of the 33.
   - One of them still disagrees with `EntryConfig`: a stored `wood_tank_volume` of 0 reads 500 in `thermal_model.py:1114` and 0.0 in `EntryConfig` (`ev/residual_reads.py`: 2 disagreeing probes over 8 reads, main and head alike). `topology.py:1168` uses the same `or DEFAULT` form (read, not driven). The options selector starts at 50, so this needs a value stored some other way.
   - The other seven reads driven agree with `EntryConfig` on all nine probes, so a disposition may be enough for them.
   - `scenario_offer.py:239-240` reads `scenario_source` and `scenario_template` by `str(x or default)`, not by the choice parse this diff adds (read, not driven).
   - The full list: assistant.py:253; away.py:329, 332; flow_meter.py:220; modbus_prefill.py:239; presets.py:317; process_plant.py:79, 197; quick_setup.py:143; quiet_windows.py:580, 582; repairs.py:104; scenario_offer.py:236, 239, 240, 774; thermal_model.py:194, 1084, 1088, 1091, 1114, 1138, 1140, 1476, 1493, 1495, 1500, 1668; topology.py:755, 1168, 1379, 1433; wood_fuel.py:175.

## Finders' harnesses, main then head

RESULT 4710 M8-D disagreements 23 -> 0, null 0 -> 0
RESULT 4505 B_data_options required_in_options 3 -> 0
RESULT 4443 factory_reset_e2e wiring_lost 3 -> 0, null_wiring_lost 0 -> 0
RESULT 4484 entry_choice failed_setups 120 -> 0, unhashable_fields 10 -> 0
RESULT 4704 M8-B disagreements_flag 14 -> 0, hybrid_cost 2 -> 0 (companion at the head)
RESULT 4689 inline entry_reader calls in the coordinator 10 -> 2 (the helper and the module-level reader)

- On #4484 the unchanged finder's harness drives nothing at the head: it picks fields by the parse name `_one_of`, which the diff renamed, so `migrated_true` reads 0 there and `failed_setups=0` is empty. Its `unhashable_fields` arm walks every field and is sound. `ev/entry_choice_companion.py` also accepts `_OneOf`: 11 choice fields, 132 migrated runs at both ends, failed setups 120 -> 0, control 0 -> 0.
- On #4704 the finder's script stops at the head on the deleted `hybrid_source._finite`, as the body says. `ev/m8b_companion.py` aliases that one name; on main it gives the finder's own 14 and 2.
- #4689's `m7_prototype.py` was not run: its patch does not apply to main. The count above is of source lines.

## Other steps

- Mutation proof, by hand at the head (`ev/mutants.txt`): the five `_WIRING` rows, the design-spread parse, the clock argument, `switch_reads_on` and the `_OneOf` type test are each killed by the script the body names. The one survivor is under item 1.
- Tests run at the head, all passing: `features_inputs`, `features_model`, `block_duty`, `config_flow_steps`, `wood_advisor`, `manual_plan`, `structure`. CI's `fast` shards 1 to 3, `mutation`, `closures`, `coverage`, `replay` and `browser` had not finished when read; `gate` was red only because those runs were still being judged.
- Claims: `env_drift.py --all origin/main` reports no unclaimed drift and no stale fixture over 57 scenarios.
- `VERSION`, the manifest version and the notes heading are untouched. `git merge-tree` against origin/main is clean. The role contracts are current.
- Architecture score re-derived: `dS +1.5177`, of which +1.5171 is `duplication_copies` 8 to 7, the clone `_live_reader` removes. No budget is raised.
- Upgrade path: setup, reconfigure, reauth and migration write both sides through `placed`. The options, service and repair writers write options only; I did not check each for the moved keys, and every reader merges the two sides with options winning.

## Notes

- Note: stale-doc: `docs/configuration.md:403` still lists price source and weather on the Sensors and entities page, which this diff takes off it. Carry: dismissed: one table row to correct in this pull request
