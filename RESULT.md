# RESULT: pinfast-proof-known12

head=a0fcecb386756d1ebf08e13d0d79550722095b0c
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/1
state=partial
written=11
survivors=0

12 site(s): 11 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 26 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:993 CMP_BOUND -- killed by tests/features_model.py: ... an interval at exactly the space share limit is judged on the buffer, not on the tank
pinned   custom_components/heatpump_optimizer/coordinator.py:6718 GUARD_OFF -- killed by tests/features_inputs.py: R11-D12-no-indoor-house: the curve learner records the day's margin from the whole room list with no indoor sensor (17.25 less the 19.0 floo
pinned   custom_components/heatpump_optimizer/coordinator.py:8946 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:9053 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 2e4d4a89 aperture folds at the irradiance minimum
pinned   custom_components/heatpump_optimizer/coordinator.py:9183 CMP_BOUND -- killed by tests/features_model.py: D14-s3-11: the COP notice states no monthly cost under a day of settled hours or with no draw booked; null control, from a day on the month 
pinned   custom_components/heatpump_optimizer/coordinator.py:9298 GUARD_OFF -- killed by tests/typing_ruler.py: errors did not grow; by_code[name-defined] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF -- killed by tests/finite_boundary.py: the healthy rich seed round-trips unchanged through every loader and saver (null control)
pinned   custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF -- killed by tests/features_model.py: D17-s1-02: the house learner keeps running beside the backup heater, whose draw over the plan replays at a COP of 1, and beside the booster,
pinned   custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF -- killed by tests/features_inputs.py: Home Assistant's stop saves the closed rows the last save missed; no room list hooks nothing, an unread record saves nothing
pinned   custom_components/heatpump_optimizer/store.py:1313 GUARD_OFF -- killed by tests/finite_boundary.py: a save from another task waits for the store's read in flight, and lands after it
OPEN custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': 'ZeroDivisionError: division by zero', 'tests/features_model.py': 'ZeroDivisionError: division by zero', 'tests/features_surface.py': 'homeassistant.exceptions.ConfigEntryNotReady: Error updating data; technical detail: division by zero'}; time limit: none; cannot judge: none; not run: 25 

still running: null tests/features.py for 23 min; custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP tests/features.py for 8 min; custom_components/heatpump_optimizer/coordinator.py:5130 CLAMP_DROP tests/features_plan.py for 6 min; base tests/features_plan.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE
