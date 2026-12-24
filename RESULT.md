# RESULT: pinfast-c-ff89bc11-money-s5

head=ff89bc1165cafd48c54dc1a6c671b9c6b1c30ed0
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
shard=5/7
state=partial
written=14
survivors=0

15 site(s): 14 killed, 1 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 16 min on 4 workers.

pinned   custom_components/heatpump_optimizer/coordinator.py:9394 GUARD_OFF -- killed by tests/guard_pins.py: R11-SEAM-cycle-reporting-p2 ab918806 zero-energy interval books no ledger line
pinned   custom_components/heatpump_optimizer/ledger.py:236 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/ledger.py:301 GUARD_OFF -- killed by tests/features_cycle.py: a price unpublished at capture is read at settlement
pinned   custom_components/heatpump_optimizer/ledger.py:357 GUARD_OFF -- killed by tests/features_surface.py: an interval left whole carries the elapsed hours exactly
pinned   custom_components/heatpump_optimizer/ledger.py:691 CLAMP_DROP -- killed by tests/features_surface.py: a settlement of no time books without dividing by it
pinned   custom_components/heatpump_optimizer/ledger.py:909 GUARD_OFF -- killed by tests/features_surface.py: the resistive carve-out is booked on its own line, at spot
pinned   custom_components/heatpump_optimizer/ledger.py:1049 CMP_BOUND -- killed by tests/features_surface.py: a solar step covered 1.0 narrates one reason, with no empty share
pinned   custom_components/heatpump_optimizer/optimizer.py:2487 GUARD_OFF -- killed by tests/guard_pins.py: R11-D3-PINS-solver 000221f3 preheat_weather tie
pinned   custom_components/heatpump_optimizer/optimizer.py:6533 CLAMP_DROP -- killed by tests/features_model.py: flat-price 2z unvalved: a warmer start still held at the end is not debited
pinned   custom_components/heatpump_optimizer/plan_slots.py:54 GUARD_OFF -- killed by tests/features_model.py: #4707 the space plan carries the solve's export price only under surplus (None)
pinned   custom_components/heatpump_optimizer/pv.py:156 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/scenario_offer.py:500 BOOLOP -- killed by tests/features_surface.py: a series with no or unreadable metadata has no unit
pinned   custom_components/heatpump_optimizer/scenario_savings.py:621 CMP_BOUND -- killed by tests/features_surface.py: R12-SCEN-PIN-2 (#4700): scenario_savings analytical, weights, backfill clamps, coverage, and merge pins; no covered kWh leaves the SEK as pr
pinned   custom_components/heatpump_optimizer/slot_drivers.py:88 GUARD_OFF -- killed by tests/guard_pins.py: R11-MUTPIN-optimizer 43242c56 space step at the threshold is idle; R11-MUTPIN-optimizer ac6d90d7 short room series read at its end
OPEN custom_components/heatpump_optimizer/slot_drivers.py:45 CONST -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 21 

still running: base tests/features.py for 12 min; custom_components/heatpump_optimizer/slot_drivers.py:45 CONST tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/slot_drivers.py:45 CONST tests/features_model.py for 1 min; custom_components/heatpump_optimizer/slot_drivers.py:45 CONST tests/finite_boundary.py for 0 min
VERDICT: INCOMPLETE
