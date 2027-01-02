INCOMPLETE

# R13-MESSAGE-PATH, review e, delta 6b587fdfbd2d to 04b1515cfc18

## Blocking so far
1. **With zone groups the plan's warning is held to the wrong floor, and a cold house is no longer told.** `notifier._held_floor` takes `floors_at(...)[0]`, the first group's minimum; the plan's `room` is the mean of all groups by area (`zone_groups.house_temperatures`). Real coordinator, `dead.py`: garage without emitter first (minimum 10), living room 19, pump dies: 6b587fdf tells it at 17.4, this head says nothing at 15.4. Carry: R13-MESSAGE-PATH

Still running: the rest.
