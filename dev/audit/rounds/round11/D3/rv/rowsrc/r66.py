import json, sys; sys.path.insert(0, '.'); from common import *
d = dict(id="D3-s1-66", probe="probe_a0b3b288.py", status="fixed-at-main",
 v1_main="bias_baseline=3.000000 bias_mutant=3.666667 delta=0.666667 null_delta=0.0 reach_samples_eq_min=1 (identical; line at main flow_lift.py:180)",
 v1_outcome="probe reproduced; the survival half does not hold at main (see V2)",
 pert="`        if self.samples < FLOW_BIAS_MIN_SAMPLES:` -> `<=` in memory", pert_got="bias 3.0 -> 3.666667 K", pert_got_base="same",
 v1_base="identical to main and to the finder",
 v2_got="KILLED D3-s1-66_a0b3b288 at main: stage 1 rc=0, full gate rc=1 (3000 s, load1 1.28), killed by tests/features.py:769-775 (the same #3755 pin, 71d5f65e98, 2026-11-27, after the baseline) [after 5 2.0, after 6 3.3333; expects 2.8]. The ledger's observe GUARD_OFF 718210d3 on this line is a different operator; this CMP_BOUND is killed by the new pin, which folds exactly one sample past FLOW_BIAS_MIN_SAMPLES. Own probe: moved=2/3 sequences (an all-equal sequence cannot separate mean from EWMA), null=0",
 v2_load=1.28, v2_diff="fixed since the baseline: the baseline's features.py lacks the pin (grep 0); the probe reproduces at both trees",
 attacks=attacks("KILLED", "KILLED there by tests/features.py: the gap is closed",
   "every install passes samples == FLOW_BIAS_MIN_SAMPLES once through the coordinator's fold -- reachable",
   "at the baseline the warm-up boundary moved by one sample unseen (bias off by 0.67 K once, decaying); low for the baseline, nil at main"),
 null={"command": "PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py D3-s1-66", "got": "null=0 (4 samples, inside warm-up); gate NULL SURVIVED"},
 tgm="custom_components/heatpump_optimizer/flow_lift.py:180 (main; baseline :188) `<` -> `<=`; at main tests/features.py:769-775 fails on it",
 sev="low", seam=SEAM, cls="hygiene", vote="verify", vsev="low",
 mdef="mutant_run verdict for the exact line edit through the full CI gate at main; probe: bias_k after five residuals then a sixth")
sys.path.insert(0, ".."); import mkrow; mkrow.row(d)
