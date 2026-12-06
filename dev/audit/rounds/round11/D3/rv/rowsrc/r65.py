import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-65", probe="probe_0c3e91a6.py", status="fixed-at-main",
 v1_main="bias_baseline=3.638040 bias_mutant=4.689280 delta=1.051240 null_delta=0.0 K (identical to the finder's: the probe still separates; it does not consult the suite)",
 v1_outcome="probe reproduced; the survival half of the claim does not hold at main (see V2)",
 pert="FLOW_BIAS_ALPHA 0.1 -> 0.2 in memory", pert_got="bias 3.638040 -> 4.689280 K", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="KILLED D3-s1-65_0c3e91a6 at main: stage 1 (10 scripts) rc=0, full gate rc=1 (3065 s, load1 1.15), killed by tests/features.py:769-775 'the flow-curve bias is a plain mean for its first five samples, then an EWMA from the sixth (D3-wave-2aa0f17a216035ee)' [after 5 2.0, after 6 3.6; expects 2.8]. That check came in with 71d5f65e98 'tests: pin 44 plant-model survivors (#3755)', 2026-11-27, after the baseline; the baseline's tests/features.py has no such check (grep: 0). Own probe: moved=2/3 residual sequences (the all-equal 0.5 sequence cannot move under any alpha, as expected), null=0",
 v2_load=1.15, v2_diff="the finder's SURVIVED was taken at the baseline; at main the gate kills it -- fixed since the baseline, not never-reproduced (the probe still reproduces at both trees, and the pin's absence at the baseline is read from the tree)",
 attacks=attacks("KILLED", "KILLED there by tests/features.py (a production-line mutant failing a features check: the gap is closed)",
   "FlowCurveBias.observe is reached from the coordinator's flow-learning fold on every install with a supply sensor -- reachable",
   "at the baseline a doubled EWMA weight on the learned flow bias would have gone unseen (bias off by ~1 K in the finder's sequence): low is earned for the baseline; at main the consequence is nil because the gate catches it"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-65", "got": "null=0 (4-sample warm-up only); gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/flow_lift.py:47 `FLOW_BIAS_ALPHA = 0.1` -> `0.2`; at main tests/features.py:769-775 fails on it",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: learned bias_k after a fixed residual sequence")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
