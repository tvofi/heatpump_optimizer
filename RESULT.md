# RESULT: pinfast-c-ff89bc11-money-s3

head=ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=3/7
state=partial
written=14
survivors=0

16 site(s): 14 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 160 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:9363 CMP_BOUND -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ab918806 zero-energy interval books no ledger line
pinned   custom_components/heatpump_optimizer/currency.py:95 RETURN_DEL -- killed by tests/features_surface.py: SEK instance, EUR feed unavailable: options page units stays EUR; SEK instance, EUR feed unavailable: fee page placeholder stays EUR; SEK in
pinned   custom_components/heatpump_optimizer/ledger.py:319 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:371 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:644 GUARD_OFF -- killed by tests/features_surface.py: the fuel basis and the fuel-account stamp are one fold on the month's first booking, as the reference basis is; a month whose wood was confi
pinned   custom_components/heatpump_optimizer/ledger.py:905 CMP_BOUND -- killed by tests/features_plan.py: matrix: 16 pairwise cells keep kWh, cost, bill, reason, month-share and savings laws
pinned   custom_components/heatpump_optimizer/narrative.py:235 GUARD_OFF -- killed by tests/features_model.py: #4707 part cover: the narrative's spend and energy add up to the plan's
pinned   custom_components/heatpump_optimizer/optimizer.py:2487 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 8171db17 comfort_floor tie; R11-D3-PINS-solver 2aff1f5c solar_surplus tie; R11-D3-PINS-solver 000221f3 preheat_weather ti
pinned   custom_components/heatpump_optimizer/plan_slots.py:43 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/plan_slots.py:75 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_savings.py:598 CMP_BOUND -- killed by tests/features_plan.py: no covered hour and nothing to spread books zero energy without dividing
pinned   custom_components/heatpump_optimizer/scenario_savings.py:631 CMP_BOUND -- killed by tests/features_surface.py: with no live hours the covered memo is all pre-cutoff
pinned   custom_components/heatpump_optimizer/slot_drivers.py:54 CMP_BOUND -- killed by tests/features_surface.py: a step stores heat only above 0.01 K of rise
pinned   custom_components/heatpump_optimizer/slot_drivers.py:95 CLAMP_DROP -- killed by tests/features_surface.py: harsher weather ahead is a rise over the larger of this step's need and the horizon's mean, warm steps needing 0
OPEN custom_components/heatpump_optimizer/ledger.py:1047 BOOLOP -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "TypeError: '<' not supported between instances of 'NoneType' and 'float'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 7 
OPEN custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_surface.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_model.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_dhw.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/features_plan.py': "TypeError: 'NoneType' object is not subscriptable", 'tests/boost_drift_replay.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 7 
UNCHANGED RUN RED tests/entities.py: a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pu
UNCHANGED RUN RED tests/stress.py: every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 11683 ms of CPU = 421x the 27.8 ms reference measured beside it (budget 387x)]; no scenario exceed

still running: null tests/stress.py for 16 min

ENDED: --minutes 150 are over; each open site lists the drivers not run
VERDICT: INCOMPLETE
