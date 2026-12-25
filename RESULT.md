# RESULT: pinfast-f-e666b8a2-s1

head=e666b8a2b716acb35d7f201c7a3edfc024487fcc
main=32ae616ba0b6417f140332b352d3b14cf1afbd12
shard=1/1
state=partial
written=7
survivors=0

8 site(s): 7 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 81 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:677 GUARD_OFF -- killed by tests/features.py: D1-s4-02: a returned plan whose status starts 'failed' is a failed solve -- refused, counted, and never published
pinned   custom_components/heatpump_optimizer/coordinator.py:5569 RETURN_DEL -- killed by tests/features_cycle.py: the life table: answer, plan, failures, cut step, gate and solves of nine solve lives
pinned   custom_components/heatpump_optimizer/coordinator.py:7813 GUARD_OFF -- killed by tests/features.py: UX-5 the price tile and the card's what-if both price the active setback
pinned   custom_components/heatpump_optimizer/coordinator.py:9423 CMP_BOUND -- killed by tests/features.py: the watchdog's two bounds: the floor is exclusive, the minimum inclusive
pinned   custom_components/heatpump_optimizer/dhw_start.py:91 GUARD_OFF -- killed by tests/features.py: D16-s1-02: a space step with no Heating option writes the tank set-point at tank 20 + hysteresis 5 = 25, below the gate value
pinned   custom_components/heatpump_optimizer/dhw_start.py:100 CMP_BOUND -- killed by tests/features_plan.py: a dropped run is zero from the step served to its end, and a later run stays
pinned   custom_components/heatpump_optimizer/freq_control.py:280 RETURN_DEL -- killed by tests/features.py: the recommendation is the LOWEST evidenced frequency that delivers
OPEN custom_components/heatpump_optimizer/coordinator.py:5708 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py', 'tests/doc_claims.py']; not run: 5 
UNCHANGED RUN RED tests/doc_claims.py: #4476, D10-s3-02: no entry parameter is typed Any or unannotated, nor object where its body reads ConfigEntry attrs  [untyped 4: ['currency.py:93 adopted_currency(entry: Any)', 'entry_tasks.py:117 set

still running: custom_components/heatpump_optimizer/coordinator.py:5708 BOOLOP tests/typing_ruler.py for 0 min; custom_components/heatpump_optimizer/coordinator.py:5708 BOOLOP tests/class_ratchet.py for 0 min; custom_components/heatpump_optimizer/coordinator.py:5708 BOOLOP tests/arch_score_head.py for 0 min; custom_components/heatpump_optimizer/coordinator.py:5708 BOOLOP tests/structure.py for 0 min
VERDICT: INCOMPLETE
