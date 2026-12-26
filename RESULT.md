# RESULT: pinfast-lf-72f45c77-s1

head=e27af03c614afeafd98aec02fe38c9a745801e41
main=659aa761a9d82437857193287e2270798c9fe431
shard=1/1
state=partial
written=5
survivors=0

6 site(s): 5 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 22 min on 4 workers.

pinned   custom_components/heatpump_optimizer/arbiter_record.py:156 RETURN_DEL -- killed by tests/features_actuation.py: held write: held 14:17, landed 14:25: the 14:47 replan is frozen, the 15:17 one not; held write: a switch that never follows the landed writ
pinned   custom_components/heatpump_optimizer/coordinator.py:1221 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:6089 RETURN_DEL -- killed by tests/features_inputs.py: an unavailable, stale or missing COP sensor read through the input reader freezes the COP fold on its own key (learners_frozen, the reason n
pinned   custom_components/heatpump_optimizer/dhw_learning.py:712 GUARD_OFF -- killed by tests/features_inputs.py: a charge the plan never flagged books no draw for its start dip when the counter's hot-water heat over it is the tank's net rise, with or wi
pinned   custom_components/heatpump_optimizer/drift.py:109 BOOLOP -- killed by tests/guard_pins.py: R11-D3-PINS-fabric 1a24365a aperture scale waits for samples and variance; R11-D3-PINS-fabric 355c3d7d heat loss learned at exactly 6 K; R11
OPEN custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 29 

still running: base tests/features.py for 17 min; null tests/features.py for 17 min; custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF tests/block_duty.py for 0 min
VERDICT: INCOMPLETE
