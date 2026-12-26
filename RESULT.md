# RESULT: pinfast-lf-72f45c77-s2b

head=e27af03c614afeafd98aec02fe38c9a745801e41
main=659aa761a9d82437857193287e2270798c9fe431
shard=1/1
state=partial
written=11
survivors=0

12 site(s): 11 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 31 min on 4 workers.

pinned   custom_components/heatpump_optimizer/drift.py:109 CMP_BOUND -- killed by tests/features_model.py: early_cutoff: a sample opened two hours before or at its last instant, or at an unknown time, is frozen, one a minute after not
pinned   custom_components/heatpump_optimizer/drift.py:109 RETURN_DEL -- killed by tests/features_model.py: tank sensor unreadable for one cycle, a write held in the first interval: 0 folded
pinned   custom_components/heatpump_optimizer/early_cutoff.py:123 RETURN_DEL -- killed by tests/features_model.py: early_cutoff: a sample opened two hours before or at its last instant, or at an unknown time, is frozen, one a minute after not
pinned   custom_components/heatpump_optimizer/early_cutoff.py:179 GUARD_OFF -- killed by tests/features.py: the next cycle resumes: its arm clears the cut and a warm room may cut again
pinned   custom_components/heatpump_optimizer/early_cutoff.py:210 CMP_BOUND -- killed by tests/features_actuation.py: a clock set back 60 minutes after a cut keeps the pump off for MIN_OFF from then, not for 70 minutes (D1-s2-10's sibling); null: on a steady
pinned   custom_components/heatpump_optimizer/early_cutoff.py:210 GUARD_OFF -- killed by tests/features_actuation.py: a clock set back 60 minutes after a cut keeps the pump off for MIN_OFF from then, not for 70 minutes (D1-s2-10's sibling); null: on a steady
pinned   custom_components/heatpump_optimizer/early_cutoff.py:213 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/frost_hold.py:173 GUARD_OFF -- killed by tests/features_surface.py: frost hold: a hold still running keeps a later sample frozen
pinned   custom_components/heatpump_optimizer/frost_hold.py:175 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pump_arbiter.py:2368 BOOLOP -- killed by tests/features_cycle.py: #4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the supply switch to on and the freque
pinned   custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND -- killed by tests/features_inputs.py: shared return sensor: a buffer store of exactly the smallest volume that counts -> warned
OPEN custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 

still running: custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF tests/features.py for 4 min; custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF tests/features_plan.py for 0 min
VERDICT: INCOMPLETE
