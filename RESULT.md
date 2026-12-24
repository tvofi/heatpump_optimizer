# RESULT: pinfast-b-ae0c5f19-s1

head=ae0c5f19093cd65c19e4887262a3099140c87f99
main=4230235afbe0edc4e69dd97d00a50e8d09b10683
shard=1/6
state=partial
written=13
survivors=0

31 site(s): 13 killed, 18 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 15 min on 4 workers.

pinned   custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL -- killed by tests/assistant.py: a refused integer is shown up to 64 bits signed, by its type past that
pinned   custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF -- killed by tests/assistant.py: brief scalar/enum/source/size-cap guards raise ValueError
pinned   custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:2927 RETURN_DEL -- killed by tests/debug_collect.py: a16:debug_inline; a16:debug_capped; a16:debug_inline
pinned   custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
OPEN custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 33 
OPEN custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 32 
OPEN custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 33 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 29 
OPEN custom_components/heatpump_optimizer/services.py:984 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 
OPEN custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 34 
OPEN custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
OPEN custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 

still running: base tests/features.py for 10 min; null tests/features.py for 10 min; custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF tests/typing_ruler.py for 1 min; custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF tests/typing_ruler.py for 0 min
VERDICT: INCOMPLETE
