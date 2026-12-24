# RESULT: pinfast-cs1-5f298b3f-s2

head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
main=e418c45ad1fb3ca828f1c48f082181d10790b838
shard=2/2
state=partial
written=1
survivors=0

18 site(s): 1 killed, 17 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 10 min on 4 workers.

pinned   custom_components/heatpump_optimizer/inputs.py:1510 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/away.py:407 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:979 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:2516 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:4737 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/coordinator.py:7884 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:211 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:288 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:326 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:328 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:328 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:341 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:356 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/manual_plan.py:299 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:93 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:100 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/pump_schedule.py:132 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
UNCHANGED RUN RED tests/backtest.py: storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]

still running: custom_components/heatpump_optimizer/coordinator.py:4737 CLAMP_DROP tests/features_actuation.py for 0 min; null tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/coordinator.py:7884 CMP_BOUND tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/early_cutoff.py:211 RETURN_DEL tests/features_actuation.py for 0 min
VERDICT: INCOMPLETE
