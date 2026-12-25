# RESULT: pinfast-d-86478969-p1

head=864789692a92710e1d7e80c06456803e7eb9661e
main=771c3df73733c612609bb6238f1ded5aebdfcc47
shard=1/5
state=partial
written=18
survivors=0

67 site(s): 19 killed, 48 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 9 min on 4 workers.

pinned   custom_components/heatpump_optimizer/dhw_charges.py:361 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/disinfection.py:243 GUARD_OFF -- killed by tests/guard_pins.py: R12-SEAM-kernel-time disinfection release boundary
pinned   custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer ac159d7b 0.1 kW floor blocks are not planned hours; R11-MUTPIN-optimizer 24899d07 0.1 kW floor blocks are not pre-heat 
pinned   custom_components/heatpump_optimizer/lockstep.py:86 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side share a batch and nothing else; R11-D3-PINS-solver the law holds from the first refused end on; R11-D3-
pinned   custom_components/heatpump_optimizer/lockstep.py:143 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver runs side by side leave no thread behind
pinned   custom_components/heatpump_optimizer/lockstep.py:193 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-solver 1e3d6835 GIL yield between starts
pinned   custom_components/heatpump_optimizer/lockstep.py:213 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver the law holds from the first refused end on
pinned   custom_components/heatpump_optimizer/optimizer.py:1842 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 92e6a72a all solves failed raises
pinned   custom_components/heatpump_optimizer/optimizer.py:2054 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver deb28126 0.1 kW steps not logged active; R11-D3-PINS-solver 4e5a67b9 0.1 kW steps not planned heating hours; R11-D3-PINS-
pinned   custom_components/heatpump_optimizer/optimizer.py:3683 RETURN_DEL -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/optimizer.py:3697 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-solver ce686724 forced-on step at floor releases nothing; R11-D3-PINS-solver 8fd14c24 forced-off step near floor released; R11-D
pinned   custom_components/heatpump_optimizer/optimizer.py:5044 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 68ef00f4 manual plan repaired at most three rounds; R11-D3-PINS-solver both solve paths commit every end; R11-D3-PINS-sol
pinned   custom_components/heatpump_optimizer/optimizer.py:5318 CMP_BOUND -- killed by tests/guard_pins.py: R11-D3-PINS-solver bbcded8a tightened-step count logged
pinned   custom_components/heatpump_optimizer/optimizer.py:5773 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 45535842 1e-6 kW surplus publishes no series
pinned   custom_components/heatpump_optimizer/published_plan.py:144 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/pump_schedule.py:100 RETURN_DEL -- killed by tests/guard_pins.py: R11-D3-PINS-fabric b2837799 900 s meter spacing is weighted; R11-D3-PINS-fabric 25fb4eaf factor-0 window never guards; R11-D3-PINS-actuation
pinned   custom_components/heatpump_optimizer/zone_solver.py:382 RETURN_DEL -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
pinned   custom_components/heatpump_optimizer/zone_solver.py:525 GUARD_OFF -- killed by tests/debug_collect.py: one committed solve records exactly one issued forecast with its source, step, staleness, length and the raw pre-transform weather; with no 
OPEN custom_components/heatpump_optimizer/arbiter_record.py:152 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/arbiter_record.py:266 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/batchmath.py:74 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/batchmath.py:76 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/comfort_floor.py:46 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:372 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:390 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_charges.py:422 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/dhw_planner.py:714 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/drift.py:108 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/entry_config.py:187 RETURN_DEL -- table's own verdict: killed by tests/wood_advisor.py; crash: {'tests/wood_advisor.py': 'TypeError: heatpump_optimizer.entry_config.EntryConfig() argument after ** must be a mapping, not NoneType', 'tests/block_duty.py': 'TypeError: heatpump_optimizer.entry_config.EntryConfig() argument after ** must be a mapping, not NoneType', 'tests/guard_pins.py': 'TypeError: heatpump_optimizer.entry_config.EntryConfig() argument after ** must be a mapping, not NoneType'}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/external_heat.py:186 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:182 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:609 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/heat_curve.py:275 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/inputs.py:1593 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/learner_progress.py:263 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/learner_progress.py:325 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 25 
OPEN custom_components/heatpump_optimizer/notifier.py:131 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 18 
OPEN custom_components/heatpump_optimizer/off_restore.py:275 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/optimizer.py:414 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:1772 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:1956 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:2197 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:2212 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:2898 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:5904 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/optimizer.py:6195 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/plan_rows.py:21 RETURN_DEL -- table's own verdict: killed by tests/debug_collect.py; crash: {'tests/debug_collect.py': "AttributeError: 'NoneType' object has no attribute 'get'", 'tests/assistant.py': "AttributeError: 'NoneType' object has no attribute 'get'", 'tests/plan_view.py': "AttributeError: 'NoneType' object has no attribute 'get'", 'tests/wood_advisor.py': "AttributeError: 'NoneType' object has no attribute 'get'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 19 
OPEN custom_components/heatpump_optimizer/published_plan.py:137 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:275 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/quiet_windows.py:408 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sensor.py:1037 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 18 
OPEN custom_components/heatpump_optimizer/store.py:1337 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sysid.py:412 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sysid.py:1971 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 
OPEN custom_components/heatpump_optimizer/thermal_model.py:651 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/thermal_model.py:695 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:956 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/thermal_model.py:1939 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
OPEN custom_components/heatpump_optimizer/thermal_model.py:2348 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:59 RETURN_DEL -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "AttributeError: 'NoneType' object has no attribute 'get'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:94 RETURN_DEL -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': 'TypeError: cannot unpack non-iterable NoneType object'}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:187 RETURN_DEL -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "TypeError: unsupported operand type(s) for -: 'NoneType' and 'float'"}; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/zone_solver.py:220 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/typing_ruler.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_solver.py:500 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 34 
UNCHANGED RUN RED tests/typing_ruler.py: errors did not grow  [recorded 0, measured 1 (+1)]; by_code[misc] did not grow  [recorded 0, measured 1 (+1)]; the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; 

still running: custom_components/heatpump_optimizer/quiet_windows.py:408 RETURN_DEL tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/sysid.py:412 RETURN_DEL tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/thermal_model.py:695 GUARD_OFF tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/thermal_model.py:956 GUARD_OFF tests/solar_alignment.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE (stopped 2026-12-25T05:21:04Z: The pass moves to a repaired head: claim the next job from the queue (pinfast-d-a1980d59-q1 takes your place). Publish what you have first.)
