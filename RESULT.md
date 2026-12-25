# RESULT: pinfast-d-553583e7-r8

head=553583e71d003bddf1037d011f6f9ae34596063e
main=4c8394524d74a8aa1228baface554ea3921ca99e
shard=8/8
state=partial
written=14
survivors=0

17 site(s): 14 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 12 min on 4 workers.

pinned   custom_components/heatpump_optimizer/away.py:451 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/batchmath.py:73 GUARD_OFF -- killed by tests/features_actuation.py: recovery with the return in the plan buys less at the 10x price than one band for the whole plan, and the room is at the configured floor at
pinned   custom_components/heatpump_optimizer/disinfection.py:273 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/external_heat.py:417 GUARD_OFF -- killed by tests/features_inputs.py: row 9: an inferred fire held active and then fading carries one no-mix line per update, never a pile; an unknown pump is no evidence against
pinned   custom_components/heatpump_optimizer/fabric_learning.py:182 GUARD_OFF -- killed by tests/features_surface.py: rooms that call apart: every ratio within 0.05 and the level within 0.04 after four days, on radiators, slabs and both; eight groups: every 
pinned   custom_components/heatpump_optimizer/heat_curve.py:684 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely
pinned   custom_components/heatpump_optimizer/inputs.py:1575 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/manual_plan.py:299 CMP_BOUND -- killed by tests/manual_plan.py: fixed_mode_manual_pins: comfort serves each setup's pinned step 0 (14 cells); fixed_mode_manual_pins: boost serves each setup's pinned step 
pinned   custom_components/heatpump_optimizer/off_restore.py:462 GUARD_OFF -- killed by tests/features_actuation.py: D16-s3-03: a circulation pump whose entity was cleared from the settings is returned to its prior state, and commanded afresh once configure
pinned   custom_components/heatpump_optimizer/price_tiles.py:239 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/published_plan.py:142 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 3304e65b zero-step result publishes empty plans
pinned   custom_components/heatpump_optimizer/quiet_windows.py:340 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:216 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/drift.py:108 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/learner_progress.py:263 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 22 
OPEN custom_components/heatpump_optimizer/room_history.py:312 GUARD_OFF -- table's own verdict: killed by tests/features_inputs.py; crash: {'tests/features_inputs.py': 'ValueError: cannot reshape array of size 0 into shape (0,newaxis)'}; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: custom_components/heatpump_optimizer/drift.py:108 CMP_BOUND tests/features_model.py for 2 min; custom_components/heatpump_optimizer/learner_progress.py:263 RETURN_DEL tests/features_inputs.py for 1 min; custom_components/heatpump_optimizer/room_history.py:312 GUARD_OFF tests/features_model.py for 1 min; custom_components/heatpump_optimizer/learner_progress.py:263 RETURN_DEL tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
