# RESULT: pinfast-cs1-5f298b3f-s1

head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
main=e418c45ad1fb3ca828f1c48f082181d10790b838
shard=1/2
state=partial
written=0
survivors=0

18 site(s): 0 killed, 18 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 8 min on 4 workers.

OPEN custom_components/heatpump_optimizer/away.py:404 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:979 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:4737 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:6872 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:7884 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:192 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:288 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:299 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:323 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:325 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:325 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:356 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/inputs.py:1508 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/manual_plan.py:299 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:95 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:98 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:132 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
UNCHANGED RUN RED tests/backtest.py: storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]

still running: custom_components/heatpump_optimizer/coordinator.py:979 GUARD_OFF tests/features_actuation.py for 1 min; custom_components/heatpump_optimizer/coordinator.py:4737 RETURN_DEL tests/features_actuation.py for 1 min; null tests/features_actuation.py for 1 min; null tests/features_inputs.py for 0 min
VERDICT: INCOMPLETE
