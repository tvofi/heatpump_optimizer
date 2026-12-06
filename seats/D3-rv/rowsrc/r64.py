import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-64", probe="probe_5cc84148.py", status="reproduced",
 v1_main="label_baseline=fixed label_mutant=rules label_changed=1 value_delta=0.0 rules_tie_label_delta=0 null_label_delta=0 reach_from_config_tie=1 (identical; line at main grid_fee.py:419)",
 v1_outcome="reproduced",
 pert="`            if rule.rate < lowest:` -> `<=` in memory", pert_got="label fixed -> rules on the -0.25/-0.25 tie, value unchanged", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="SURVIVED D3-s1-64_5cc84148 under a GREEN null: stage 1 all 10 rc=0, full gate rc=0 (3171 s, load1 1.15). The ledger's min_component GUARD_OFF f5134440 on the same line (features.py) is a different operator. Own probe: moved=3/3 tie configs, of which 1 negative tie (the only kind the coordinator's grid_fee_sign notice shows, coordinator.py:7383-7385), null=0",
 v2_load=1.15, v2_diff="none in verdict; my gate run settles the finder's RED-AS-NULL as SURVIVED",
 attacks=attacks("SURVIVED", "SURVIVED there with gate rc=0. RED-AS-NULL (finder's fullgate.py:155) means: the gate went red but no script failed more checks than the finder's own red null (closure.py selftest, entities.py, harness_headers.py were red unmutated on box D3-rem). It is not a kill, but it is not a clean survival either: a kill hiding inside the three null-red scripts could not be excluded, so on its own it supported the survivor claim only weakly. My null is green, so the weakness is removed -- holds",
   "min_component's label reaches a user only through the grid_fee_sign repair notice, raised only when the lowest component is negative, which the config flow now refuses for rules (a stored or hand-edited config still reaches it) -- reachable but narrow",
   "only the source word of a repair notice on an exact negative tie, both words true; low/hygiene as a test gap"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-64", "got": "null=0 (rule -0.4 strictly below fixed 0.1); gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/grid_fee.py:419 `            if rule.rate < lowest:` -> `<=` (main; baseline :383)",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: (value, source) of min_component on a fixed/rule tie")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
