import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-63", probe="probe_95779f9d.py", status="reproduced",
 v1_main="label_baseline=fixed label_mutant=rules label_changed=1 value_delta=0.0 rules_tie_label_delta=0 null_label_delta=0 reach_from_config_tie=1 (identical; line at main grid_fee.py:391)",
 v1_outcome="reproduced",
 pert="`            if abs(rule.rate) > worst:` -> `>=` in memory", pert_got="label fixed -> rules on the fixed/rule tie, value unchanged", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="SURVIVED D3-s1-63_95779f9d: stage 1 all 10 rc=0, full gate rc=0 (3166 s, load1 1.15). The ledger's max_abs_component GUARD_OFF 4a974762 on the same line (killed by tests/features.py) is a different operator; this CMP_BOUND >= is not killed by features.py or anything else. Own probe: moved=3/3 tie configs built through GridFeeSchedule.from_config (0.40 vs rule 0.40; 0.10 vs a 0.1/0.05 pair; 1.0 vs rule -1.0 by |rate|), null=0",
 v2_load=1.15, v2_diff="none in verdict",
 attacks=attacks("SURVIVED", "SURVIVED there -- holds",
   "max_abs_component feeds coordinator._audit_grid_fee's grid_fee_magnitude notice placeholder 'source' (coordinator.py:7378-7381), reached from a real config; the notice only fires when worst > fee_bound(currency), so the label is user-visible only on an implausibly large tied fee -- reachable but narrow",
   "only the source word in a repair notice moves, on an exact tie, and both words name a component that does hold the maximum; no number moves. Low/hygiene is the floor of the scale and is earned only as a test gap with nil consequence"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-63", "got": "null=0 (rule 0.4 strictly above fixed 0.1); gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/grid_fee.py:391 `            if abs(rule.rate) > worst:` -> `>=` (main; baseline :355); a features check on a fixed/rule tie should pin source='fixed'",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: (value, source) of max_abs_component on a fixed/rule |rate| tie")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
