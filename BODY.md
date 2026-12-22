Seat: R12V-D17-2
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Counts: STILL_OPEN=15 FIXED=0 HARNESS_BROKEN=1 (total=16)

All 15 runnable harnesses reproduced their r12pre findings and responded to perturbation controls.
One harness (#4449, D17-k2-4) is HARNESS_BROKEN on the unmodified script (AttributeError: topology.FLAG_DOMAINS moved to setup_slots.py in 14f4442c4e); with an in-memory shim it reports kept_not_shown=1 (heat_pump_fault_text_entities still missing; 2 of 3 slots now present).
