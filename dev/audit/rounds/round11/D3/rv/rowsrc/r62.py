import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-62", probe="probe_121362d4.py", status="reproduced",
 v1_main="rules_baseline=-1 rules_mutant=1 rules_delta=2 verdict_baseline=invalid_grid_fee_rules verdict_mutant=None null_delta=0 reach_calls_without_eq=2 (identical to the finder's; the guard sits at main grid_fee.py:209)",
 v1_outcome="reproduced: the probe moves exactly as stated at main",
 pert="the GUARD_OFF edit `    if not sep:` -> `    if False:` in memory (probe's mutant arm)", pert_got="rules -1 -> 1; spec_problem 'invalid_grid_fee_rules' -> None", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="SURVIVED D3-s1-62_121362d4: stage 1 all 10 scripts rc=0, full gate tests/run.sh rc=0 (3110 s, load1 1.11). Own probe: moved=1/4 malformed rule texts (only the bare '0.5'; 'Mon-Fri 0.5', '06:00-22:00 0,3', 'Jan-Mar Mon-Fri 06-22 0.4' still refused since float() of the whole token fails), null=0",
 v2_load=1.11, v2_diff="none: both say the guard's removal is visible at spec_problem and nothing in the gate fails",
 attacks=attacks("SURVIVED", "SURVIVED there -- holds",
   "spec_problem is the config-flow validator (config_flow.py) and GridFeeSchedule.from_config the runtime reader; a user typing a bare rate is a real UI input, no stub path involved -- holds",
   "under the mutant a bare '0.5' is accepted as an always-on 0.5 rule instead of being refused; the price used is the one the user typed, so the money effect is benign-to-arguable; a validation test gap, low is earned"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-62", "got": "null=0 (well-formed 'Mon-Fri 06:00-22:00 = 0.5'); gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/grid_fee.py:209 `    if not sep:` -> `    if False:` (main; baseline :173); a features check feeding spec_problem a rule with no '=' should fail",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: rules parsed / spec_problem verdict for '0.5'")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
