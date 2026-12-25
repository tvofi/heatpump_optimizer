Fix review: blocked ab74c9769146569775889830a8326953e2caa528 stall-after-a-draw: with the slab fed straight from a combi store, a store that is climbing again after a draw is given up for a whole interval, with a cause that is not true

Round 2, R12-OWNER-DISINFECTION-CYCLE, a delta review: `git diff a2db412a06f6 ab74c97691`, without what main 638ef80f brought in. The finder's harness is held by the reviewer. The three blockers of round 1 are resolved. One new defect blocks, in the rule this head adds; the repair is a few lines in `running_cycle.py`.

## Blocking

1. `stall-after-a-draw`. `RunningCycle.flat` measures the time since the last NEW PEAK, and `given_up` ends the cycle after 60 minutes of it when the slab is unvalved. After a draw the store starts below its old peak. If it needs more than an hour to pass that peak it counts as stalled while it climbs all the time. The attempt then spaces the next try by the whole interval, and the notice says the floor takes the heat as fast as the pump adds it.

   The group's own closed loop (`run_slab`, real coordinator), slab at 0.15 kW/K, limit 52, one draw at minute 60:

   | draw | a2db412a | ab74c976 |
   |---|---|---|
   | none | credited at 164 min | credited at 164 min |
   | 5 K | credited at 209 min | credited at 209 min |
   | 9 K | credited at 239 min | given up, peak 52.8, next try after 7 days |

   The guard alone, 6 K/h climb, a draw at minute 100: 6, 8 and 10 K are each given up at minute 159 at this head; the same draws with a valve are credited at 225, 245 and 265 minutes. Home Assistant stopped for 3 hours in the climb gives the same result, since the restored peak is the old one.

   A 9 K drop is one long shower on a 300 L store. This is a house that can disinfect and now waits a week more, so it is worse than the head before.

   Wanted: a store that climbs is not stalled, for example by counting the stall from the lowest reading after a drop as well as from the last peak. A failing check for a draw and for a stop in the climb, and the slab rows with one draw. The rows that cannot reach the temperature must keep their 1 try and 48.5 kWh.

## The three blockers of round 1

| finding at a2db412a | now | measured here |
|---|---|---|
| 1. a stored hold credited after a stop | resolved | held 6 min, stopped 3 min, 1, 3 and 72 h, one hot reading: no credit in any; 30 and 300 silent minutes without a restart: no credit |
| 2. the pump's programme switched on again | resolved while the entry runs | writes `turn_on` at 0 and nothing more, notice "programme off". A remainder is note A |
| 3. slab straight from a combi store absent | present, with the defect above | the four rows of the body reproduce: 3 houses 1 try and 48.5 kWh each, the null credited at 84 min with 8.1 kWh |

## Shown again on this head

- The finder's harness: all nine rows credited after 1.1 h (66 to 69 heated minutes), the restart row and both rows with space heating as rival included.
- The head merges with main 638ef80f without a conflict.

## Notes, none blocks

- Note A: programme-over-a-stop: if the pump ends its own programme while Home Assistant is stopped, the new process never saw it go off and writes `turn_on` once more (minute 30 in my run), and the notice then says "stopped". The stored owned switch would show it. The documentation says "has read as on during a cycle, and then goes off by itself, is not turned on again in that cycle".
- Note B: disk-writes: the held minutes are saved at each reading. A tank another source keeps hot all day costs 499 writes of the record a day; main writes 24. A few minutes between saves would do, since a gap over 5 minutes starts the hold over anyway.
- Note C: a pump that tops out below the target in any other piping is held to the 12 h bound each day, as the body states (1295 minutes of duty in 34 h in my capped row, hot water and heating together after the first flat hour).

## Not shown

- The D12 cycle table for this head: not seen by me. Red checks, stress and `harness_headers.py` are left to CI, as the body says.
- The mutation ledger was not re-run.
- The text of the new notice was read in English and Swedish only.
