# D16-s3, round 13: hold and release (M5), restore (M6)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Exposure: none.

## Method

The repository's own plant (`tests/plants.py`) with every written entity configured, driven through the real setup, unload and removal (`rig.py`). Each claim is read from the state of the entity, not from a record of the calls.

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

## Non-findings

- C1: the silent switch, the GCHV night registers and the space circulation pump are written back on Off, disable, removal, an expired unload, a change to Observe or duty off, and an Off after a restart; so is every other entity the plan moved: not_back=0, extra_writes=0 over 112 cells, 15 entities moved; with _return_own emptied not_back=168 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h6_restore_matrix.py`)
- Each of 15 holds releases without a person once its condition ends: a fault alarm, eight unavailable entities, an unread set-point, a cooling mode, the power switch off, a refused service, a not-held write: never_released=0, slowest 5 one-minute passes; with the fault latch pinned never_released=1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h7_hold_release.py`)
- A space set-point entity that shows no value is never written while the mode is; it releases as soon as the entity reads, the refusal is documented (off_restore) and a repair names it, so it is a hold with an automatic release. An entity that never reports a value stays unwritten: unread_space_writes=0, null_space_writes=1; declared write_unread it writes 1 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h3_unread_space_setpoint.py`)
- In every plan state the arbiter's pass leaves the device on the row D16.md asks for, healthy and after a refused service, a failed save, an unread set-point, a stamp ahead and an unreadable store, and the next pass repeats no write: 324 checks, 0 failed (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/cells.py`)
- Harness gap: the disinfection switch read on after a restart and an Off until the rig ran the store load the coordinator spawns, which the stub's async_create_task closes unrun; with it loaded the switch is turned off: not_back=0 (2 before the rig loaded the record) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h6_restore_matrix.py`)

## Coverage

- D16.M5: universe 1022, examined 86. 86 hold cells reached through cells.py. Each cell counts only on this seat's own run of product_reads.py operation (RESULT examined=102, exit 0). Not witnessable there: sites that run outside an arbiter pass (coordinator, heat_curve, disinfection, circulation, pump_mode, off_restore's restores, the price and forecast holds, the supply switch), states the read has no token for (upgrade, boost-partial, disinfection), and inputs.py/log_latch.py (D16-s3-05). Driven besides the ledger, not counted: h7_hold_release.py closes 15 holds with no person; the stood-down frequency control (h4) is the one that needs a person. The price, solar, weather, solve and worker holds gate no actuator write by themselves; their cells are left not reached because no run here witnessed them. C2: no archived list came with the item, so it was answered by re-driving the step from its enumerator.
- D16.M6: universe 1022, examined 16. 16 write cells moved (pump_arbiter._write and inputs.write_setpoint). Each cell counts only on this seat's own run of product_reads.py operation (RESULT examined=102, exit 0). Not witnessable there: sites that run outside an arbiter pass (coordinator, heat_curve, disinfection, circulation, pump_mode, off_restore's restores, the price and forecast holds, the supply switch), states the read has no token for (upgrade, boost-partial, disinfection), and inputs.py/log_latch.py (D16-s3-05). Driven besides the ledger, not counted: h6_restore_matrix.py returns all 15 moved entities over 112 cells. C1: the silent switch, night registers and space pump driven through every trigger. C3 answered as C2. The known open D16-s1-02, D16-s1-03 and D16-s1-04 were neither met nor re-measured in these steps.

The cells not reached are listed by site in `REPORT.json`.

## Unfinished

- D16.M5: 936 cells the operation read did not witness, listed in not_reached: chiefly sites outside an arbiter pass, the upgrade, boost-partial and disinfection states, and inputs.py/log_latch.py until D16-s3-05 is fixed. No transition table was closed for the boost block or the early cut-off.
- D16.M6: 1006 cells the operation read did not witness, listed in not_reached. The upgrade state (a store written by the previous tag) was not driven.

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
- `operation.tsv`: the ledger, 102 rows
