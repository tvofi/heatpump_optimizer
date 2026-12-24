Fix review: merge 5f298b3f2dbd50efe0baae95f06e044ea5a18a7f

R12-NZONE-CYCLE-SURFACE part 1. Delta review from 0339d2253b5a914cba7cd4d3d9b01b2c43db0a04 (blocked, probe/pre-nzone-cycle-surface-p1-0339d225-local) over bf78908dee48b7dc834f574ae516b2cab6504046.

Resolved:
- The early cut-off listens to the first group's own thermometer, else to the indoor one. When that name changes, the next cycle drops the old listener before it adds the new one.
- The room lift's section stands in tests/features_cycle.py. features_freeze.py --check: 0 refusals.
- Raised at bf78908d and resolved here: a first group on a thermostat was never cut, because the event's state is the thermostat's mode. read_room and the cut-off now share one rule, room_temperature_c. Measured through arm() and the registered listener, at 23.0 with target 21: cut from a climate and from a sensor alike. An event without a state, or with one that does not read, gives no reading.

Repeated at this head with the first review's rows: 400 houses without groups equal the base to the bit; 600 houses with groups, no wrong floor, guard, pin or pump.
Run at this head: tests/features_cycle.py, 31 checks, all pass.

Not run at this head: tests/features_actuation.py whole, entities, dst_checks, layout, closures, the whole-solve comparison and the architecture score. The cloud order decides those, and this verdict does not stand in for them.
Note: the ledger record of on_room_event's first guard quotes the old line; its pin is made again before the pull request.
Note: the body and its figures are not handed over yet and were not read.
