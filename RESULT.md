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
python3 tests/mutation_table.py --base origin/main --max 0 rc=0
python3 tests/stress.py rc=1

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
FAIL python3 tests/stress.py rc=1
--- last 40 lines of python3 tests/stress.py log ---
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 164.8 s of solver CPU against 2.5 s of reference CPU = 66.96x; same-host sweep CPU: 164.8 s vs baseline 151.5 s = 1.0882x over 54 scenario(s); factor is 1.414x (reference ratio 66.96x vs fallback 68.54x)
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.69x (352x x 1.1 wobble), sweep budget 1.02x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

1 of 136 STRESS CHECKS FAILED

stage=C-mutation-stress
