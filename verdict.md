Fix review: merge 3a502952b83f7215fb96ee33d5c8cb6eb4febf8e

pending-ci: gate

Round 3, R12-OWNER-DISINFECTION-CYCLE, a delta review: `git diff ab74c97691 3a502952b8`. The block of round 2 is resolved and I found nothing new that blocks. The finder's harness is held by the reviewer.

## The findings of round 2

| finding at ab74c976 | now | measured here |
|---|---|---|
| block: a store climbing after a draw is given up for a week, with a false cause | resolved | closed loop, slab 0.15 kW/K, my 9 K draw at minute 60: credited at 239 min, 23.9 kWh (given up there). The guard alone, 6 K/h: draws of 6, 8 and 10 K credited at 225, 245 and 265 min, the same minutes as with a valve. Home Assistant stopped 3 h in the climb: credited at 425 min, as with a valve |
| a store that truly stalls must still end | holds | slab row "limit 50": 1 try, 15.2 kWh, no credit. The guard alone: a store that tops at 55 ends at minute 116, one that tops at 55 after a 9 K draw at minute 209; both wait the interval |
| note A: the pump ends its program while Home Assistant is stopped | resolved | writes `turn_on` at 0 and nothing more; the notice names the program. Our own OFF at a reload is not taken for the pump's: the switch comes on again |
| note B: disk writes | resolved | a tank hot all day: 24 writes, as on main (499 there). The held minutes are not stored; a stop starts the 20 minutes over, which the document says |

The three blockers of round 1 stay resolved: no credit on one hot reading after stops of 3 min, 1, 3 and 72 h or after 30 and 300 silent minutes.

## Is the stall rule general

Yes. One rule, "no climb of more than 1 K above the lowest reading within an hour", now serves the shared duty, the end of an unvalved cycle and the notice's cause, for every piping. It replaces the new-peak rule.

- The 1 K has a reason outside the rows: one step of a sensor that shows whole degrees. It was not fitted to a row: the first draw row failed by the old rule's reference, not by its number.
- The hour is a chosen number and was there before this round. Together they say that a store gaining less than about 1 K an hour is not getting there; over the 12 h bound that is under 12 K.
- One condition on the piping is left (`combi_slab_unvalved`): only there a stalled cycle ends early and waits the whole interval. Its reason is physical and applies to every such house: nothing the optimizer controls sits on that circuit. It is not a condition on a row.

The body lists each added rule with its reason and what happens without it, and the architecture score (+0.0006 against main). I read that list; I did not run the score again.

## Notes, none blocks

- Note: slow-top-whole-degrees: with a sensor that shows whole degrees a climb needs two steps, so the limit is about 2 K an hour, not 1. An unvalved store going from 56 to 60.4 °C at 1.1 or 1.3 K/h is credited with decimals (211 and 182 min) and given up at minute 60 with whole degrees, then waits the interval. The body states the limit as less than a degree an hour. A store nears its balance point slowly, so such a house can exist, in a narrow band. The overdue notice still speaks for it.
- Note: hysteresis: an unvalved store whose pump cycles over more than 1 K reads as climbing and is held to the 12 h bound each day. The body states it.

## Merges

`git merge-tree --write-tree` returns 0, no conflicting file, against main 638ef80f and against the hotfix head 95d258172f. `tests/structure_budgets.json` is merged as the sum of both changes there, so it must be measured again on the joined tree.

## Not run, left for a box

- `disinfection_cycle.py --hours 6` (the whole matrix and the null digests) and the other slab rows, `rv_loop.py` with its nine rows. Each takes over two minutes here; round 2 has them for ab74c976, and this round changes neither the planner nor the credit rule.
- `tests/features_dhw.py` whole, the mutation ledger's new rows, `structure.py`, the architecture score, the goldens, `stress.py` and `harness_headers.py`.
- The D12 cycle table for this head: not seen by me.
