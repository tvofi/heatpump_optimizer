# State of R13-SEAM-ENTITIES

Branch: handoff-wip/r13-seam-entities-wip, from main 49896741.
Done: entity.py `Gate` with availability, registry default and `waiting_for`; five gate mixins gone; `PLAN_IN_FORCE` on the plan sensors; plan sensors drop a plan that is too old; Observed COP, DHW schedule and heat-curve read-back; card reads the published verdict, valve row; card tests.
Next: entities.py green, new checks in features_surface.py, cheap-price mask, one valve reason (coordinator.py last, in its own commit), README and docs, harnesses at the head, gate, pins, archscore.
Ruled out: a climate entity that is available without a thermometer. tests/entities.py records the opposite as a decision (A3(e)), so it keeps its gate and now names the reason.
