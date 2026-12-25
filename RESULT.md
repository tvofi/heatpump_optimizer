# RESULT: pinfast-c-ff89bc11-money-s2

head=ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=2/7
state=partial
written=15
survivors=0

18 site(s): 17 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 150 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:3388 BOOLOP -- killed by tests/typing_ruler.py: errors did not grow; by_code[arg-type] did not grow; by_code[misc] did not grow
pinned   custom_components/heatpump_optimizer/coordinator.py:2830 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:271 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:311 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:368 GUARD_OFF -- killed by tests/features_surface.py: an interval with no spot has no paid price
pinned   custom_components/heatpump_optimizer/ledger.py:785 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:907 BOOLOP -- killed by tests/features_surface.py: a covered interval with no spot still charges the fee on what was bought; with nothing covered the fee line is the bought kWh at the fee, to
pinned   custom_components/heatpump_optimizer/narrative.py:233 CMP_BOUND -- killed by tests/features_surface.py: a step past the covered list is narrated as bought
pinned   custom_components/heatpump_optimizer/optimizer.py:6535 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/plan_slots.py:36 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/plan_slots.py:49 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- killed by tests/features_plan.py: matrix: 16 pairwise cells keep kWh, cost, bill, reason, month-share and savings laws
pinned   custom_components/heatpump_optimizer/scenario_savings.py:620 CLAMP_DROP -- killed by tests/features_surface.py: half cover: the hourly month equals the live one; covered SEK is shared by the kWh spread
pinned   custom_components/heatpump_optimizer/scenario_savings.py:620 CLAMP_DROP -- killed by tests/features_surface.py: a line that spreads no kWh takes none of the covered SEK
pinned   custom_components/heatpump_optimizer/scenario_savings.py:632 CLAMP_DROP -- killed by tests/features_surface.py: half cover: the hourly month equals the live one; with no live hours the covered memo is all pre-cutoff
pinned   custom_components/heatpump_optimizer/slot_drivers.py:64 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/slot_drivers.py:91 CLAMP_DROP -- killed by tests/features.py: classify_space_steps reads a short surplus and heat-loss series inside them and classifies past them as if absent
OPEN custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- table's own verdict: killed by tests/features_plan.py; crash: {'tests/features_plan.py': 'IndexError AT THE MUTATED LINE, to be read: IndexError: index 2 is out of bounds for axis 0 with size 2'}; time limit: none; cannot judge: ['tests/entities.py', 'tests/stress.py']; not run: 5 
UNCHANGED RUN RED tests/entities.py: a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pu
UNCHANGED RUN RED tests/stress.py: every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 9895 ms of CPU = 428x the 23.1 ms reference measured beside it (budget 387x)]; no scenario exceeds

still running: custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/structure.py for 0 min; custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/class_ratchet.py for 0 min; custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND tests/arch_score_head.py for 0 min
VERDICT: INCOMPLETE
