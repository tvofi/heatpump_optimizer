Design review: approve b756ba1997a464453c698fc67f64013774be2ba7

- **Group:** `R12-SEAM-actuation-release` (Round 2 of 3)
- **Design SHA:** `b756ba1997a464453c698fc67f64013774be2ba7` (`refs/heads/design/r12-seam-actuation-release-r2`, `design.md` only, 249 lines)
- **Previous draft / verdict:** `bf5b0ae44a6adf36bf74221dbfd349b3701cd2b2` / `74b8f7bf6256d64fbf0dc913242949b5865b2ba7` (`Design review: revise ... harness`)
- **Base SHA:** `89df4c1b29d87e25e92ff3b0a435cff51c461535` (`origin/main`)

## Round 1 revise points verified closed

1. `tests/entities.py:48268,48301-48304` (`harness`, step 4): resolved in §1 (`design.md:22,28`), §2 item 8 (`:104`), §4 (`:145`), §5 (`:161-169`), and §7 (`:225,229`). Verified directly against `origin/main` `89df4c1b29`: `_R10_LOG_ALLOWED_BY_REASON` has 4 groups, 65 keys, total `80`; removing the 6 keys / 8 sites (`("pump_mode.py", "write_mode"): 1` at `:48268`, `("heat_curve.py", "publish_ecl110_topics"): 2` at `:48301`, `("coordinator.py", "_command_frequency"): 1` at `:48302`, `("disinfection.py", "_write"): 2` at `:48302`, `("pump_arbiter.py", "_write"): 1` at `:48303`, `("pump_arbiter.py", "switch_supply"): 1` at `:48304`) leaves `72`, above the `>= 60` non-vacuity floor at `tests/entities.py:48495`. `("circulation.py", "command"): 1` (`:48301`, carried via `dr-9`) and `("disinfection.py", "release"): 1` (`:48303`) are retained. `_r10_log_verdict` (`:48314-48317`), `R10 N-log-flood barrier` (`:48488-48507`), and `dev/audit/config/bugclasses.json:6245` (`"status": "barriered"`) match.
2. Open sibling `design/*` overlap check (`harness`, step 5): resolved in §7 (`design.md:230-234`). Verified against every cited ref:
   - `design/design-r12-seam-entity-metadata` (`cdc0068ede`): `sensor.py:937-949` vs `:962`, `coordinator.py:4305`, `tests/entities.py:583,15258,30609-31068` — disjoint from `_R10_LOG_ALLOWED_BY_REASON` (`:48268,48301-48304`); adjacent in `HeatPumpActionSensor`.
   - `design/design-r12-seam-inputs-freshness` (`0930470b11`): `coordinator.py:6703-6715` vs `:6742` — disjoint inside `_update_current_state`.
   - `design/R12-NZONE-PHYSICS` (`bec77df6cb`): downstream `R12-NZONE-CYCLE-SURFACE` shares `sensor.py`, `pump_arbiter.py`, `off_restore.py`, and `coordinator.py` with no owning-seam conflict with Stage 0.
   - Additional open `design/*` refs checked: `design/r12-eval-regret-installs` (`5559d8414a`, `coordinator.py:6374` and `tests/entities.py:5228,30983-30989`, disjoint), `design/r12-seam-test-gates` (`fc1903ca90`, does not touch `_R10_LOG_ALLOWED_BY_REASON` or actuation-release seams), and `design/r12-seam-solver-objective` (`a89032dab0`, no actuation-release owning seam).

## Decisions noted (not revise points)

- `decision: orchestrator`: `design.md:5,25-28,229,237` records orchestrator authorization for `custom_components/heatpump_optimizer/sensor.py` (`#4589`), `custom_components/heatpump_optimizer/pump_mode.py` (`#4499`), and `tests/entities.py` (`#4499`). `origin/handoff/audit-r12-roster` (`c54792d325`) `dev/programme/rosters/wave-r12-groups.json:1584-1623` does not yet list those three paths; quote the ruling when dispatching the fixer and sync the roster (`design-review.md:44-48`).

## Notes for the fixer

Carried from Round 1 verdict `74b8f7bf6256` (all 10 verified preserved in `design.md:207-216` with valid `Carry:` grammar and cross-referenced in §1, §2, §4, §5, §6, and §7): `dr-1` through `dr-10` remain in force (not repeated verbatim here).

Additional Round 2 observations:

- `Carry: R12-SEAM-actuation-release (item dr-11)` `tests/entities.py:48241,48282`: `origin/handoff/r12-seam-test-barriers` (`390acbc438`) adds 4 entries (`("coordinator.py", "_observe_frequency"): 1`, `("fault_hold.py", "_move"): 1`, `("room_source.py", "observe_cycle"): 1`, `("config_flow.py", "_warn_legionella_ceiling"): 1`) to `_R10_LOG_ALLOWED_BY_REASON` on keys disjoint from `#4499`; if it merges first, those lines shift by ~+269 and the total moves `80 -> 84 -> 76` (still above the `>= 60` floor at `:48495`).
- `Carry: R12-SEAM-actuation-release (item dr-12)` `design/r12-seam-inputs-freshness-r2` (`cdbd256069664b3b68c373aae27713d44ae7678c`): supersedes `0930470b11`; diff checked with zero new overlap on `coordinator.py:6742` or any `actuation-release` owning seam (`_update_external_heat_detection(reader)` remains at `:6703-6715`).
- `Carry: R12-SEAM-actuation-release (item dr-13)` `design.md:234`: `design/r12-seam-test-gates` (`fc1903ca90`) declares no production edits (`:6`) and `sensor.py` read-only (`:110`), so it creates no rebase overlap on `sensor.py`, `pump_arbiter.py`, or `coordinator.py`.

## Checks verified at `89df4c1b29`

- **Design stability & scope hygiene:** `refs/heads/design/r12-seam-actuation-release-r2` remained at `b756ba1997a464453c698fc67f64013774be2ba7` throughout review; diff contains only `A design.md` (zero production edits, zero `VERSION` / `manifest.json` / `RELEASE_NOTES.md` edits, zero `*_budgets.json` edits or requested raises, zero host-path, trailer, or opinion hits).
- **Carried notes & line citations:** `dr-1` through `dr-10` match Round 1 verdict `74b8f7bf6256` (10/10 valid `Carry:` grammar); all 16 `tests/mutation_ledger/killed_by/` counts in `design.md:193` match the tree (`off_restore.py`: `_land` 3, `_restore_key` 6; `pump_arbiter.py`: `_write` 5, `switch_supply` 2; `pump_mode.py`: `write_mode` 3; `heat_curve.py`: `publish` 4, `publish_ecl110_topics` 3, `_decide` 11, `_write_persistent_target` 13; `coordinator.py`: `_async_update_data` 11, `_command_frequency` 4, `_command_valve_target` 6, `_update_current_state` 26; `disinfection.py`: `_write` 5, `release` 6; `climate.py`: `extra_state_attributes` 3).
- **Structure budgets:** `tests/structure_budgets.json` (`recorded_at: 346ae68de9`) matches `design.md:242` (`module_excess_loc: 21584`, `class_excess_loc: 16437`, `max_class_loc: 7443`, `max_method_loc: 361`, `const_modules_over_50: 4`, `coordinator_attrs: 132`); zero raises requested.
- **Line & contract checks:** `sensor.py:70-75,936-965,1447-1481`, `coordinator.py:3545-3552,4305,4578,6052-6068,6524,6703-6715,6742,7517-7523,7556-7559,7597,7634,7936-7941,10582,10607`, `disinfection.py:205,214-215,264`, `pump_arbiter.py:1635,2019`, `off_restore.py:414-420`, `heat_curve.py:233`, `log_latch.py:62-65`, `entry_config.py:411-412`, `docs/heat-curve.md:212-214,227-228`, and `dev/audit/rounds/round12/plan/PLAN.md:844` (on `origin/plan/r12`) all match.
