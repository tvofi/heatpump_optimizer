# hotfix v11.1.1 model-lane: RESULT
head=be5aa4437ae31386e44875b48d9158d59637fa10
target=ciproxy/hf1111-be5aa443-model-lane
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=22aeca949ab31979b77069f7132d545ebb93a3d9

features_model rc=0 seconds=115
cycle_lane rc=0 seconds=190
doc_claims rc=1 seconds=283
class_ratchet rc=1 seconds=72

class_ratchet:     | 317:FAIL P11: flagged=20 above its recorded 19 (#3800): a new seam of the class; close it, or name why it is not one
class_ratchet:     | 318-SEAM P2 F01_unbounded_reap custom_components/heatpump_optimizer/coordinator.py:1968 _shutdown_process_pool -- wait() with no timeout
class_ratchet:     | 319-SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/coordinator.py:713 _valve_write_problem -- value written as handed in; no entity range in the writer
class_ratchet:     | 320-SEAM P2 F06_setpoint_range custom_components/heatpump_optimizer/heat_curve.py:475 _send -- value written as handed in; no entity range in the writer

VERDICT: FAIL
