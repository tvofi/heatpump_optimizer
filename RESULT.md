INCOMPLETE
Blocking, as it stands (b868bcf9760e):
1. `room_alloc.Day._bounds`: with the house set back (away, no return in the plan) a room on the house's own comfort figures may get a ceiling down to 16.5, not 21.5. C3 and the docstring say away is left out. `zone_bands=()` drops only the rooms' own set-back figures; the house's stay lowered. A room with its own figures gets 21.5.
2. `inputs.read_setpoints`: a thermostat whose room temperature is missing, implausible or three days old still "answers": it is ours and counts for the least flow. C7 wants such a room neither planned a ceiling nor counted.
3. `room_alloc.review`: a run that fails each time (a worker that cannot start) takes every cycle's background turn: the price tile behind it ran in 0 of 48 cycles, and diagnostics give no reason.
