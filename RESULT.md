# RESULT: pinfast-c-ff89bc11-money-s4

head=ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=4/7
state=partial
written=15
survivors=0

18 site(s): 17 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 131 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:9363 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ab918806 zero-energy interval books no ledger line
pinned   custom_components/heatpump_optimizer/grid_fee.py:424 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:234 GUARD_OFF -- killed by tests/features_surface.py: without a surplus a part is priced as one stretch at its own mean, plus its mean fee
pinned   custom_components/heatpump_optimizer/ledger.py:351 CMP_BOUND -- killed by tests/features_surface.py: a price step inside the interval weighs each price by its own minutes; quarter prices and a fee step each fold at their own minutes; the DST
pinned   custom_components/heatpump_optimizer/ledger.py:913 GUARD_OFF -- killed by tests/features_cycle.py: an interval still unpriced takes its kWh and no cost
pinned   custom_components/heatpump_optimizer/ledger.py:1052 CMP_BOUND -- killed by tests/features_surface.py: a solar step covered 0.0 narrates one reason, with no empty share
pinned   custom_components/heatpump_optimizer/narrative.py:232 GUARD_OFF -- killed by tests/features_surface.py: a step past the covered list is narrated as bought
pinned   custom_components/heatpump_optimizer/optimizer.py:2487 CMP_BOUND -- killed by tests/features_surface.py: a step priced exactly at the cheap cut, under a dearer one, is cheap, not pre-heating
pinned   custom_components/heatpump_optimizer/optimizer.py:2487 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 000221f3 preheat_weather tie
pinned   custom_components/heatpump_optimizer/plan_slots.py:70 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pv.py:130 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP -- killed by tests/features_cycle.py: one hour over surpluses 0, 1, 2, 3 kW books what its four quarters book
pinned   custom_components/heatpump_optimizer/scenario_savings.py:619 CMP_BOUND -- killed by tests/features_surface.py: no covered kWh leaves the SEK as priced
pinned   custom_components/heatpump_optimizer/scenario_savings.py:619 CMP_BOUND -- killed by tests/features_surface.py: no pre-cutoff kWh spreads no cover
pinned   custom_components/heatpump_optimizer/scenario_savings.py:634 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/slot_drivers.py:55 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/slot_drivers.py:100 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver 000221f3 preheat_weather tie
OPEN custom_components/heatpump_optimizer/ledger.py:301 BOOLOP -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "AttributeError: 'str' object has no attribute '_ledger'", 'tests/features_cycle.py': "UnboundLocalError: cannot access local variable 'known' where it is not associated with a value", 'tests/features_dhw.py': "UnboundLocalError: cannot access local variable 'known' where it is not associated with a value", 'tests/boost_drift_replay.py': "UnboundLocalError: cannot access local variable 'known' where it is not associated with a value", 'tests/features.py': "UnboundLocalError: cannot access local variable 'known' where it is not associated with a value", 'tests/features_plan.py': "UnboundLocalError: cannot access local variable 'known' where it is not associated with a value"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/stress.py']; not run: 4 
UNCHANGED RUN RED tests/entities.py: a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pu
UNCHANGED RUN RED tests/stress.py: no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 266.0x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 243.9x over 3 re-solves 

still running: custom_components/heatpump_optimizer/ledger.py:301 BOOLOP tests/structure.py for 1 min; custom_components/heatpump_optimizer/ledger.py:301 BOOLOP tests/class_ratchet.py for 1 min; custom_components/heatpump_optimizer/ledger.py:301 BOOLOP tests/arch_score_head.py for 0 min
VERDICT: INCOMPLETE
