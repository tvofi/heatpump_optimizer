# RESULT: pinfast-c-2566b9b8-money-s1

head=2566b9b875c265c57adfe1d76c4a1964a90e7d49
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/7
state=partial
written=6
survivors=0

18 site(s): 6 killed, 12 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 10 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:3876 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:2827 GUARD_OFF -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/ledger.py:309 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ab918806 zero-energy interval books no ledger line
pinned   custom_components/heatpump_optimizer/ledger.py:870 GUARD_OFF -- killed by tests/features_surface.py: half cover: the analytical month equals the live one; half cover: the hourly month equals the live one
pinned   custom_components/heatpump_optimizer/plan_slots.py:86 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pv.py:180 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/ledger.py:911 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/ledger.py:1047 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/narrative.py:235 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 32 
OPEN custom_components/heatpump_optimizer/plan_slots.py:34 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 31 
OPEN custom_components/heatpump_optimizer/scenario_savings.py:619 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/scenario_savings.py:621 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:61 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 33 
OPEN custom_components/heatpump_optimizer/slot_drivers.py:100 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 33 

still running: base tests/features.py for 6 min; custom_components/heatpump_optimizer/ledger.py:911 BOOLOP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/ledger.py:1047 GUARD_OFF tests/features_surface.py for 0 min; custom_components/heatpump_optimizer/narrative.py:235 CMP_BOUND tests/features_surface.py for 0 min

ENDED: the script was ended from outside
VERDICT: INCOMPLETE
