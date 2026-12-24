VERDICT: INCOMPLETE
head=3e7dd8f4b75ec05e0268e110c4086301e9201ec2
target=3e7dd8f4b75ec05e0268e110c4086301e9201ec2
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=e3f2d727a36f6c4ac926ae591c01c0ec5e6d1639
merged=f3785cd57eaf20167aecfe5b05c537bb80e43f5e

Planned commands (rc, in run order):
python3 tests/structure.py rc=0
python3 tests/class_ratchet.py rc=0
python3 tests/features_model.py rc=0
python3 tests/features_cycle.py rc=0
python3 tests/features_inputs.py rc=0
python3 tests/features_plan.py rc=0
python3 tests/features.py rc=1
python3 tests/entities.py rc=0
python3 tests/guard_pins.py rc=0
python3 -I tools/audit/fold_ledger.py check (merged tree as is) rc=0
node tools/policy/policy_lint.mjs rc=0
python tests/closure.py no-copies rc=0
derive_closures.sh (full, record-only) rc=0
closure.py check (full) rc=0
GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh rc=1

FAIL python3 tests/features.py rc=1
--- last 40 lines of python3 tests/features.py log ---
Pump duty: the pump does not hold a write, select.pump_mode: Heating (set by the optimizer: DHW); retrying
Pump duty: the pump does not hold a write, number.dhw_set: 40.0 (set by the optimizer: 48.0); retrying
Pump duty: the pump does not hold a write, number.water_set: 53.0 (set by the optimizer: 25.0); retrying
Pump duty: writing DHW to select.pump_mode failed: pump offline
Pump duty: writing 48.0 to number.dhw_set failed: pump offline
Pump duty: writing 25.0 to number.water_set failed: pump offline
Could not persist the pump duty record: disk full
Traceback (most recent call last):
  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1077, in save_held
    await save()
  File "<repo>/tests/features.py", line 68854, in async_save
    raise RuntimeError("disk full")
RuntimeError: disk full
Pump duty: the pump does not hold a write, select.pump_mode: DHW (Hot Water) (set by the optimizer: heat); retrying
Pump duty: the pump does not hold a write, number.water_set: 25.0 (set by the optimizer: 55.0); retrying
Pump duty: number.water_set is declared an indoor set-point but its minimum is 25.0 degC; set its unit to Flow temperature. Not writing it.
Pump duty: number.water_set is declared an indoor set-point but its minimum is 25.0 degC; set its unit to Flow temperature. Not writing it.
Pump duty: the pump does not hold a write, switch.pump_night_mode: False (set by the optimizer: True); retrying
Could not persist learned thermal parameters: '_T1DictStore' object has no attribute 'async_wait_for_read'
Traceback (most recent call last):
  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1077, in save_held
    await save()
  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 4840, in save
    await self._thermal_learning_store.async_wait_for_read()
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: '_T1DictStore' object has no attribute 'async_wait_for_read'
No electricity price data available; skipping optimization until prices can be fetched
heatpump_optimizer_pa261_pump_duty: 1 stored field(s) unreadable, read as absent: ['/written/dhw_setpoint/0']
heatpump_optimizer_pa267_pump_duty: stored instant 2027-07-06T12:00:00+00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00+00:00
heatpump_optimizer_test_entry_pump_duty: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_test_entry_dhw_legionella: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_test_entry_pump_duty: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_test_entry_dhw_legionella: stored instant 2026-06-01T18:00:00 is ahead of the clock; bounded to 2026-06-01T12:00:00
heatpump_optimizer_f32_lead: stored instant 2027-07-06T14:00:00+02:00 is ahead of the clock; bounded to 2026-06-01T16:00:00+02:00
heatpump_optimizer_f32_lead: stored instant 2027-07-06T12:00:00 is ahead of the clock; bounded to 2026-06-01T14:00:00
/opt/hpo/venv-ci/lib/python3.14/site-packages/numpy/_core/fromnumeric.py:3862: RuntimeWarning: Mean of empty slice
  return _methods._mean(a, axis=axis, dtype=dtype,
<repo>/tests/features.py:94884: RuntimeWarning: coroutine 'HeatPumpOptimizerCoordinator.async_shutdown' was never awaited
  _ap_unload()
RuntimeWarning: Enable tracemalloc to get the object allocation traceback
FAIL GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh rc=1
--- last 40 lines of GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh log ---
      91s  python3 tests/arch_score_head.py
       1s  python3 tests/plan_view.py
     235s  node tests/card.mjs
     270s  python3 tests/harness_headers.py
    5228s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 53 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 164 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 138 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 154 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 148 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 140 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 55 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 63 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 51 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 142 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

stage=C-suite
