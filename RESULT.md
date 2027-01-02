INCOMPLETE

Review of D16-s2-01 (#5209) at 98087544f159dd2c67c1c4a111988d847ce74039. Blocking so far:

1. `FrequencyWatchdog.due` sends a pump in the other duty the frequency last due for that duty, however old, past the step's power cap (silent window, fuse guard). `c.py`, `d.py`: 90 of 90 minutes above the cap at the head, 0 at v12.0.0, main 463533c559 and 38e8ece3d670.
   Carry: R13-FIX-FREQ-SPLIT
