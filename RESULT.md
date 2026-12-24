# RESULT: pinfast-c-ff89bc11-money-s1

head=ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=1/7
state=partial
written=15
survivors=0

18 site(s): 17 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 18 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:3876 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[empty-body] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/coordinator.py:2827 GUARD_OFF -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/ledger.py:309 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ab918806 zero-energy interval books no ledger line
pinned   custom_components/heatpump_optimizer/ledger.py:870 GUARD_OFF -- killed by tests/features_surface.py: half cover: the analytical month equals the live one; half cover: the hourly month equals the live one
pinned   custom_components/heatpump_optimizer/ledger.py:911 BOOLOP -- killed by tests/features_surface.py: spot 1.0, surplus 0.0: cost, lines, contracts, reasons and savings take the cover, the score day does not; spot -1.0, surplus 0.0: cost, lin
pinned   custom_components/heatpump_optimizer/ledger.py:1047 GUARD_OFF -- killed by tests/features_surface.py: spot 1.0, surplus 1.0: cost, lines, contracts, reasons and savings take the cover, the score day does not; spot 1.0, surplus 0.0: cost, line
pinned   custom_components/heatpump_optimizer/narrative.py:235 CMP_BOUND -- killed by tests/features_surface.py: a bought remainder of exactly 1e-9 kWh is not narrated
pinned   custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/plan_slots.py:34 GUARD_OFF -- killed by tests/features_model.py: #4707 full cover: the plan views' totals and slots cost what the objective charges for the plan
pinned   custom_components/heatpump_optimizer/plan_slots.py:86 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/pv.py:180 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_savings.py:619 BOOLOP -- killed by tests/features_surface.py: no covered kWh leaves the SEK as priced; no pre-cutoff kWh spreads no cover
pinned   custom_components/heatpump_optimizer/scenario_savings.py:621 GUARD_OFF -- killed by tests/features_surface.py: R11-SCEN-9 (N17+N19): two-zone u_calm, °F->°C DHW fallback, zero-energy guard (no NaN), EntryConfig.heat_pump_energy_entity; R11-SCEN-COV-4:
pinned   custom_components/heatpump_optimizer/slot_drivers.py:61 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 2aff1f5c solar_surplus tie
pinned   custom_components/heatpump_optimizer/slot_drivers.py:100 CLAMP_DROP -- killed by tests/features_surface.py: harsher weather ahead is a rise over the larger of this step's need and the horizon's mean, warm steps needing 0
OPEN custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 

still running: base tests/features.py for 14 min; custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF tests/finite_boundary.py for 2 min; custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF tests/features_inputs.py for 0 min; custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF tests/config_flow_steps.py for 0 min
VERDICT: INCOMPLETE
