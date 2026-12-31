# D16-s3, round 13: hold and release (M5), restore (M6)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Exposure: none.

## Method

The repository's own plant (`tests/plants.py`) with every written entity configured, driven through the real setup, unload and removal (`rig.py`). Each claim is read from the state of the entity, not from a record of the calls. This report holds both parts of the seat: part 1 gave D16-s3-01 to -05, h1 to h7 and cells.py; part 2 gave D16-s3-06, h8 to h12, cells2.py and the merged ledger. Part 1's harnesses were not run again, except cells.py through the operation read.

## Findings

### D16-s3-01 (medium, D16.M6): Re-pointing or clearing a held mode, tank or silent-switch entity leaves the old one on the plan's value

When the user points the heat pump's mode select, hot-water set-point or silent switch at another entity, or clears it, while a plan step holds it, the old entity is never written back: 8 of 30 option-edit cells stay on the optimizer's value after the reload and an Off.

Mechanism: The row and the neutral consumers are armed as None, with no entity recorded. The unload defers the row, the setup's _retakes keeps it, and every later release resolves its entities from the new config (_slot_entity(inp.config, slot)), so the old one is out of reach. Rule R (off_restore docstring) protects only baseline entries. The same missing name strands the power switch and the heat-curve offset when they are unavailable at the unload and re-pointed: 14 of 30 cells, the switch left off among them.

- Number: 8 cells, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h1_restore_names_entity.py`
- Perturbation: in memory: off_restore._KEEPS emptied, so the unload hands the row back at once on the config it was armed under (--perturb): 0
- Null control: 0 (null_same_entity: a reload that keeps the entity leaves 0; space_rule_r_left=0: the space set-point, whose record names its entity, is restored in every cell)
- Property: Every armed restore writes the entity it was armed on, whatever the config names when it runs.
- Seams: `grep -nE 'neutral=|register_release\(' custom_components/heatpump_optimizer/*.py`
- Fix scope: off_restore/pump_arbiter: record the entity with each armed entry (row slots and neutral kinds) and restore it before the slot moves

### D16-s3-02 (medium, D16.M6): One unavailable row entity stops the hand-back of the pump's silent switch and night registers

While one entity of the arbiter's row is unavailable, Off, disable and removal leave the row's other, answering entities on the optimizer's values: 27 entities over 24 cells.

Mechanism: _release_row returns before _return_own when any row write is owed, and _return_own returns at its first owed slot, so everything behind it is never tried. Under Off that lasts as long as the outage (12 further cycles driven); after a disable or removal nothing tries again.

- Number: 27 entities, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h2_row_release.py`
- Perturbation: in memory: _return_own runs for every slot whatever failed before it (--perturb-order): 0
- Null control: 0 (null_sibling_left: all entities available, same 12 drives)
- Property: A release tries every entity it owes on each pass; one that cannot be written delays no other.
- Seams: `grep -nE 'register_release\(|_return_own\(|_release_row' custom_components/heatpump_optimizer/*.py`
- Fix scope: pump_arbiter._release_row and _return_own: try each slot, then report what is still owed

### D16-s3-03 (medium, D16.M6): Disabling while a mode write waits for its 5-minute retry leaves the pump in a single-duty mode

A disable that falls inside the five-minute retry wait of a not-held mode write sends no restore for it: the mode select stays on Heating and the silent switch behind it stays on (2 entities), though both answer.

Mechanism: _held_back applies the step's retry timer to a release write too, so _write returns False without sending. A final unload has no next cycle, so the owed row is never written.

- Number: 2 entities, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h2_row_release.py`
- Perturbation: in memory: a release ignores a step's pending retry (--perturb-retry): 0
- Null control: 0 (null_retry_left: the same disable with no retry pending. Under Off the next due cycle restores it, so only a final unload strands it)
- Property: No timer of the step's own writes holds back a release write.
- Seams: `grep -n '_held_back(' custom_components/heatpump_optimizer/pump_arbiter.py`
- Fix scope: pump_arbiter._held_back: skip the retry test when release is true

### D16-s3-04 (medium, D16.M5): Frequency control that stands down leaves the register on its last command until a person acts

After the frequency watchdog trips, the register keeps the stood-down command in all 24 following cycles, although the reported frequency follows it again; it is neither handed back to its reading before the first write nor written.

Mechanism: The trip sets _freq_fallback and the mode reads observe, so _command_frequency writes nothing; no restore runs on the trip. The latch clears only on an option change. The repair text and the docs state the manual re-arm, so the latch itself is documented; the unrestored register is not.

- Number: 24 cycles, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h4_frequency_standdown.py`
- Perturbation: in memory: a tripped watchdog hands the register back through off_restore on the cycle's hand-back (--perturb): 0
- Null control: 0 (null_stranded_cycles: no divergence, control goes on writing)
- Property: A writer that stops commanding an entity while the optimizer runs hands it back as Off does.
- Seams: `grep -nE '_freq_fallback = True|_let_go\(|async_cycle\(' custom_components/heatpump_optimizer/*.py`
- Fix scope: coordinator._observe_frequency / number_restore: restore FREQUENCY_RESTORE when the watchdog trips

### D16-s3-05 (low, D16.M5): The operation read cannot record any hold in inputs.py or log_latch.py: 42 cells are never witnessable

product_reads.py operation records 0 events at InputReader._age_gate's hold while the site runs 2294 times in the same run, so its 14 cells and log_latch.py's 28 print not witnessed whatever check is cited.

Mechanism: launch imports tests/harness.py before it installs its import hook. The harness has by then loaded inputs and log_latch, and the hook patches a module only as it is first executed.

- Number: 0 events, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h5_ledger_blind_holds.py`
- Perturbation: in memory: launch also patches the listed modules that were already loaded when its hook went in (--perturb): 2294
- Null control: 1353 (null_recorded_arbiter: the same run records the arbiter's hold sites)
- Property: Every module in HOLD_MODULES is patched whenever it was imported.
- Seams: `PYTHONPATH=tests/hastub:tests:tools/audit python3 -c "import sys, harness, product_reads as p; print([m for m in p.HOLD_MODULES if 'heatpump_optimizer.'+m in sys.modules])"`
- Fix scope: tools/audit/product_reads.py launch: patch already loaded modules when the hook is installed, with a self-test arm

### D16-s3-06 (medium, D16.M5): Turning the pump to cooling after an idle step leaves its power switch off for the whole season

When a person turns the pump's mode to Cooling or Cooling + DHW while the optimizer has the power switch off for an idle step, the switch stays off in all 24 following cycles and no notice is raised: the pump does not cool until the mode leaves cooling, a person switches it on, or the optimizer is turned off or unloaded.

Mechanism: While the mode reads cooling supply_write returns None in both directions, and cycle_pass restores only the keys registered cooling=True. SUPPLY is registered stale=True, stop=True, so the optimizer's own OFF stays armed and unreturned. The docs say the switch is written neither on nor off in cooling; they do not say that an OFF written before stays. ISSUE_COOLING is raised only when the plan asks for heat, which an idle plan never does. Resembles D16-s1-04 (a stale plan), through another gate.

- Number: 24 cycles, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h8_cooling_supply.py`
- Perturbation: in memory: the power switch's restore key also runs on cooling, off_restore._COOLING_RESTORES (--perturb): 0
- Null control: 0 (null_running_step: the mode turned to cooling on a step that runs the pump, six drives; null_space_circuit_left=0: the valve, the displace and the space pump are handed back)
- Property: A gate that stops the optimizer writing an entity hands back what the optimizer wrote to it, as Off does.
- Seams: `grep -nE 'register_(consumer|release)\(|cooling=' custom_components/heatpump_optimizer/{off_restore,pump_arbiter,number_restore,circulation,heat_curve,supply_hold}.py`
- Fix scope: pump_arbiter/off_restore: hand the armed SUPPLY OFF back once when the mode turns to cooling, not over a full block

## Non-findings

- C1: the silent switch, the GCHV night registers and the space circulation pump are written back on Off, disable, removal, an expired unload, a change to Observe or duty off, and an Off after a restart; so is every other entity the plan moved: not_back=0, extra_writes=0 over 112 cells, 15 entities moved; with _return_own emptied not_back=168 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h6_restore_matrix.py`)
- Each of 15 holds releases without a person once its condition ends: a fault alarm, eight unavailable entities, an unread set-point, a cooling mode, the power switch off, a refused service, a not-held write: never_released=0, slowest 5 one-minute passes; with the fault latch pinned never_released=1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h7_hold_release.py`)
- A space set-point entity that shows no value is never written while the mode is; it releases as soon as the entity reads, the refusal is documented (off_restore) and a repair names it, so it is a hold with an automatic release. An entity that never reports a value stays unwritten: unread_space_writes=0, null_space_writes=1; declared write_unread it writes 1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h3_unread_space_setpoint.py`)
- In every plan state the arbiter's pass leaves the device on the row D16.md asks for, healthy and after a refused service, a failed save, an unread set-point, a stamp ahead and an unreadable store, and the next pass repeats no write: 324 checks, 0 failed (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/cells.py`)
- Harness gap: the disinfection switch read on after a restart and an Off until the rig ran the store load the coordinator spawns, which the stub's async_create_task closes unrun; with it loaded the switch is turned off: not_back=0 (2 before the rig loaded the record) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h6_restore_matrix.py`)
- The boost block (expiry, cancel, a room at its floor, a cold tank in its window, a clock set back a day), a block or boost on one channel, the early cut-off and the minimum run and pause each hold the switch and release it with no person: never_released=0, not_held=0 over 12 holds, slowest 120 min; with blocks that never expire never_released=2 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h9_transition_table.py`)
- The upgrade state: stores written by v12.0.0 let this release hand every entity back on Off and on disable, and the running plan's row is kept: not_back=0, off_plan=0 over 24 cells, at least 9 entities moved in each; with the old off-restore store lost not_back=218 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h10_upgrade.py`)
- Each of 13 written entities whose service refuses is written again once it answers, by the plan and by Off; the disinfection switch recovers from a refused on, a refused off and a lost record: never_resumed=0, not_returned=0, disinfection_stuck=0; with the cycle's restore retry removed not_returned=13 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h11_refused_writes.py`)
- With an unusable stored baseline, a record saved by a newer release, a restart into another step, and Observe with a failing, unreadable or newer store, the device reads the plan's row, and Observe writes nothing: 31 checks, 0 failed (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/cells2.py`)
- Every site the enumerator prints was driven through the whole write half in each state, with every service refused, every written entity unavailable and the sources gone, then healthy: no hold on a write stays latched, and Off gives every entity back: cells_run=1003 of 1022, sites_run=73 of 73, latched_after=0, not_back=0 over 42 drives; with the restore retry removed not_back=349. The 19 cells that did not run: 14 at arbiter sites under observe and off, which command no write; two first-arm captures after a restart or an upgrade, where the arm is already on record; two sends to an unavailable entity, which are not made; one refused arbiter write on idle (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h12_site_census.py`)
- Two holds need a person by design: an indoor set-point that cannot hold a room temperature waits for its unit to be corrected, as its warning says, and the malformed solar location's log latch is never cleared but gates no write: designed=53 holds over 42 drives (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h12_site_census.py`)
- Harness gap: a hot-water set-point refused on an idle step read as never resumed, because the idle step had switched the pump off and a pump that reads off is documented as not written; from a hot-water step it resumes after 1 pass: never_resumed=0 (1 before the drive was corrected) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h11_refused_writes.py`)

## Coverage

- D16.M5: universe 1022, examined 107. Both parts together. 107 hold cells reached through cells.py and cells2.py on this seat's own run (RESULT examined=123 moved=16 reached=107, exit 0). Obstacle, tried on all 899 remaining cells with a cited check each (product_reads.py operation, exit 0): the read gives a state only to an event inside pump_arbiter.apply, so sites that run outside a pass (coordinator, heat_curve, disinfection, circulation, pump_mode, off_restore's restores, price, solar and worker holds, the supply switch) print 'site never reached' or 'state differs'; it records no upgrade, boost-partial or disinfection state, and no unavailable one for a hold; under duty off apply returns before any site, under observe before any write; _space_limit_c is not called on a step with hot water or on idle; inputs.py and log_latch.py are D16-s3-05. Driven besides the ledger, not counted as examined because the ruling counts only that read: h12 runs 1003 of the 1022 cells, all 73 sites, with its own recorder (latched_after=0); h7 (15 holds), h9 (the boost block, a boost, the early cut-off, the minimum run and pause: 12 holds, all released with no person), h11 (13 writers outside a pass and the disinfection switch). Holds that need a person: the stood-down frequency control (h4) and the switch left off in cooling (h8). The price, solar, weather, solve, worker and AI Task holds gate no write of their own: they reach the pump only through a stale plan, whose idle-step case is known open D16-s1-04. C2: no archived list came with the item; answered by re-driving the step from its enumerator.
- D16.M6: universe 1022, examined 16. Both parts together. 16 write cells moved (pump_arbiter._write, inputs.write_setpoint) on this seat's own run (RESULT examined=123 moved=16 reached=107, exit 0). Obstacle, tried on all 899 remaining cells with a cited check each (product_reads.py operation, exit 0): the read gives a state only to an event inside pump_arbiter.apply, so sites that run outside a pass (coordinator, heat_curve, disinfection, circulation, pump_mode, off_restore's restores, price, solar and worker holds, the supply switch) print 'site never reached' or 'state differs'; it records no upgrade, boost-partial or disinfection state, and no unavailable one for a hold; under duty off apply returns before any site, under observe before any write; _space_limit_c is not called on a step with hot water or on idle; inputs.py and log_latch.py are D16-s3-05. No write is sent to an unavailable entity, so that state's write cells hold no event. Driven besides the ledger, not counted as examined because the ruling counts only that read: h12 runs 1003 of the 1022 cells, 138 of the 140 write cells among them, then Off with every restore refused first (not_back=0); h6 (15 entities over 112 cells), h10 (the upgrade state, stores written by v12.0.0), h11 (each restore refused, then given back). C1: silent switch, night registers and space pump driven through every trigger. C3 answered as C2. Known open D16-s1-02 and D16-s1-03 were neither met nor re-measured in these steps.

The cells not reached are listed by site in `REPORT.json`.

## Leads

- D16-s1, custom_components/heatpump_optimizer/pump_arbiter.py _idle_row: With no power switch configured, an idle step on a pump reading Heating + DHW writes the configured 50 C to the hot-water set-point with the tank at 44 C, where D16.md's idle row asks that no circuit be asked to start; the module's table says 'configured' for idle, so check whether the pump then charges on a step booked 0 kW.

## Unfinished

- D16.M5: 915 cells the operation read does not witness, listed in not_reached with the obstacle in evidence (h12 ran 1003 of the 1022 beside it): a read that states events outside an arbiter pass, and the upgrade, boost-partial, disinfection and unavailable states, is what they wait for.
- D16.M6: 1006 cells the operation read does not witness, listed in not_reached with the obstacle in evidence (h12 ran 1003 of the 1022 beside it); the same limit of the read.

## Harnesses

- `dev/audit/rounds/round13/D16/s3/rig.py`
- `dev/audit/rounds/round13/D16/s3/h1_restore_names_entity.py`
- `dev/audit/rounds/round13/D16/s3/h2_row_release.py`
- `dev/audit/rounds/round13/D16/s3/h3_unread_space_setpoint.py`
- `dev/audit/rounds/round13/D16/s3/h4_frequency_standdown.py`
- `dev/audit/rounds/round13/D16/s3/h5_ledger_blind_holds.py`
- `dev/audit/rounds/round13/D16/s3/h6_restore_matrix.py`
- `dev/audit/rounds/round13/D16/s3/h7_hold_release.py`
- `dev/audit/rounds/round13/D16/s3/cells.py`
- `dev/audit/rounds/round13/D16/s3/h8_cooling_supply.py`
- `dev/audit/rounds/round13/D16/s3/h9_transition_table.py`
- `dev/audit/rounds/round13/D16/s3/h10_upgrade.py`
- `dev/audit/rounds/round13/D16/s3/h11_refused_writes.py`
- `dev/audit/rounds/round13/D16/s3/cells2.py`
- `dev/audit/rounds/round13/D16/s3/h12_site_census.py`
- `operation.tsv`: the ledger, 123 rows
