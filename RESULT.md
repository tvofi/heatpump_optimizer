INCOMPLETE
# R13-SEAM-HOLD-LEDGER, second reader from the home's side
Stopped before the end. Read and run at 52a3883b39; the commits after it are not read. Compared with v12.0.0.

## Findings, by weight: none is judged yet, so none is called blocking
1 and 2 were put to a probe; its raw lines stand below and were unread when this was written. 3 to 7 are from reading alone.
1. An entity renamed while the optimizer holds it, the new name then picked in the options. `off_restore._captured` takes over the old hold's value before only where the captured baseline equals the value last written. That cannot match for the power switch and the curve offset (the neutral value returns first), the mode (baseline Heating + DHW), the tank (baseline the everyday value) or the space set-point (`pump_arbiter._arm_space` passes `_space_target` as the value before). Expected: the space set-point loses the person's own number and Off writes the arbiter's level; the others get the right value back. For all of them the old id stays in `left` and after 7 days raises `hold_not_returned` for an entity that no longer exists. v12.0.0 refused the write instead (rule R).
2. The tank set-point changed in the options, then Off before the next commanding pass: `hold.before` and `hold.written` are both still the old 50, so `same_stands` sends nothing and the tank keeps 50. Expected of v12.0.0: it wrote the new 55.
3. A crash while a slot's command is under way: `async_arm` sets `hold.written = None` in memory only, the disk still says written equals before, and an exit after the restart sends nothing. The later commit 3134eacbff is titled as a fix of this; not read.
4. The repair `hold_not_returned` for a hold in `left` is raised once, as the hold ends. `issues.set_issue` is not persistent by default, so unless `_owe` asks for it (checked below) a restart takes the notice away and nothing raises it again, while the entity still stands on the optimizer's value.
5. The repair shows `str(hold.before)`: °C with no unit, so the wrong number for a Fahrenheit entity; a `climate.` power switch shows 1.0.
6. `_supply_restored`, `_space_restored` and `_restore_recorded` ignore the entity id they are given (`_slot_restored` checks it): a hold given back on an old entity clears the record kept for the new one. What a home would notice is not settled.
7. `landed` saves the off-restore file on every landed write, up to once a minute under the power feedback; only `same_stands` and the rename rule need the value. Not measured. Also not settled: `hold_migration` tests the entity's domain by its own list, not `pump_mode.WRITABLE_DOMAINS`.

## Followed and found right
- s3-01: h1 leaves 0 of 30 cells live and 0 of 30 gone, null 0. s3-02 and s3-03: h2 leaves 0 over 24 cells, retry 0. s3-04: h4 strands 0 cycles, the register back at 70. Run by me at 52a3883b39; I did not run the base.
- s3-75, by reading: `watch_active` in `coordinator._observe_frequency` excludes `fault_hold.held`.
- s3-06, -71, -74, -76, by reading: the supply has the cooling exit; `_not_ours` runs every cycle; each slot names its entity; `_refusal` checks that the entity answers. The harness lines below decide.
- A house without hot water: mode and tank are given back without a look at `dhw_enabled`, as in v12.0.0 if the check below says same.
- The disinfection switch, outside the table: its own record per entity id, saved before the ON; a switch no longer configured is still turned off. By reading.

## Raw lines, written by a script, not judged
- h8_cooling_supply: stranded_off_cycles=0 cycles; notices=0 notices; null_running_step=0 cycles; null_space_circuit_left=0 entities; setpoints_left=10 of 16
- f71_deferred_row_fault_hold: ERROR AttributeError: module 'heatpump_optimizer.pump_arbiter' has no attribute 'ROW'
- f74_night_before_no_entity_id: wrong_entity_writes=0 count; old_entity_restored=0 count; perturbed_wrong_entity_writes=0 count; perturbed_old_entity_restored=1 count
- f75_freq_fallback_no_auto_release: writes_after_recovery=0 count; fallback_tripped=1 flag; fallback_persisted=1 flag; restored_on_trip=0 flag; perturbed_writes_after_recovery=1 count; perturbed_fallback_tripped=0 flag; fault_hold_trips_fallback=0 flag; fault_hold_writes_after_recovery=0 count
- f76_mode_unavail_disarms_row: ERROR AttributeError: module 'heatpump_optimizer.pump_arbiter' has no attribute 'ROW'
- h7_hold_release: holds=15 holds; never_released=0 holds; slowest_release=5 passes
- h10_upgrade: ERROR     raise CalledProcessError(retcode, process.args,; ERROR subprocess.CalledProcessError: Command '['git', 'archive', 'v12.0.0', 'custom_components', 'tests']' returned non-zero e
- h11_refused_writes: targets=13 entities; refused_seen=13 entities; never_resumed=0 entities; not_returned=0 entities; disinfection_stuck=0 states []
- same code as v12.0.0: _mode_for, _dhw_write (of _mode_for, _dhw_write). `persistent` named in `_owe`: {'52a3883b39': False, 'the newest head': False}
- rename probe at 52a3883b39: 10 rows differ from the same run without the rename or failed, 9 do not. Order: own, ours, after the reload, after the next pass, after Off.
  DIFF space_setpoint_entity s renamed ('45', '38', '38', '38', '38') | same id ('45', '38', '45', '38', '45')
  DIFF dhw_setpoint_entity - renamed ('50', '40', '40', '40', '40') | same id ('50', '40', '40', '40', '50')
  DIFF heat_pump_mode_entity s renamed ('Heating + DHW', 'Heating', 'Heating', 'Heating', 'Heating') | same id ('Heating + DHW', 'Heating', 'Heating', 'Heating', 'Heating + DHW')
  DIFF heat_curve_displace_entity s renamed ('0', '2', '2', '2', '2') | same id ('0', '2', '0', '2', '0')
  DIFF heat_pump_switch_entity - renamed ('on', 'off', 'off', 'off', 'off') | same id ('on', 'off', 'on', 'off', 'on')
  DIFF space_setpoint_entity d renamed ('45', '25', '25', '25', '25') | same id ('45', '25', '45', '25', '45')
  DIFF space_setpoint_entity - renamed ('45', '25', '25', '25', '25') | same id ('45', '25', '45', '25', '45')
  DIFF heat_pump_mode_entity d renamed ('Heating + DHW', 'DHW (Hot Water)', 'DHW (Hot Water)', 'DHW (Hot Water)', 'DHW (Hot Water)') | same id ('Heating + DHW', 'DHW (Hot Water)', 'DHW (Hot Water)', 'DHW (Hot Water)', 'Heating + DHW')
  DIFF heat_curve_displace_entity d renamed ('0', '2', '2', '2', '2') | same id ('0', '2', '0', '2', '0')
  tank 50 to 55 (held, before Off, after Off): d then no pass: 50, 50, 50; d then -: 50, 40, 55; s then no pass: 50, 50, 50; s then s: 50, 55, 55; d then d: 50, 55, 55
- rename probe at v12.0.0: 12 rows differ from the same run without the rename or failed, 7 do not. Order: own, ours, after the reload, after the next pass, after Off.
  DIFF mixing_valve_write_entity s renamed ('22', '20', '20', '20', '20') | same id ('22', '20', '22', '20', '22')
  DIFF compressor_freq_entity s renamed ('70', '45', '45', '45', '45') | same id ('70', '45', '70', '45', '70')
  DIFF space_setpoint_entity s renamed ('45', '38', '38', '38', '38') | same id ('45', '38', '45', '38', '45')
  DIFF vvc_pump_entity s renamed ('on', 'off', 'off', 'off', 'off') | same id ('on', 'off', 'on', 'off', 'on')
  DIFF mixing_valve_write_entity d renamed ('22', '20', '20', '20', '20') | same id ('22', '20', '22', '20', '22')
  DIFF mixing_valve_write_entity - renamed ('22', '20', '20', '20', '20') | same id ('22', '20', '22', '20', '22')
  DIFF compressor_freq_entity d renamed ('70', '45', '45', '45', '45') | same id ('70', '45', '70', '45', '70')
  tank 50 to 55 (held, before Off, after Off): d then no pass: 50, 50, 55; d then -: 50, 40, 55; s then no pass: 50, 50, 55; s then s: 50, 55, 55; d then d: 50, 55, 55
Left: judge the raw lines; repeat them at the newest head; find the test that pins each finding and see it fail without the fix; walk the eight homes with a restart, a missing sensor, a person's own change and the first day after v12.0.0; prove or drop 3 to 7; the sibling places other than the disinfection switch.
