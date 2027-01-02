**Does v12.0.1 count a house loss learnt on v12.0.0 twice, as the emitter-known branch does? No.** The reviewer's house (radiators, 5 kW, 0.15, manual valve, stored loss x3.00 after 192
samples, no emitter sample) costs 39, 38, 38 c a day on v12.0.0 and on c30f79a4c502, rooms 20.2 to 20.7 C in both: without a sample both plan with the nameplate's emitters (flow 24.5 C at
-4 C), those the loss was learnt against. The error meets such a house with its first emitter samples, on v12.0.0 at once (flow 46.0 C): 59, 22, 27 c, the loss down to x1.10 in three days. The
joined head moves with the evidence: 41, 42, 40 c after one sample (30.4 C), v12.0.0's course from three on (45.4 C: 54 c the first day, loss to x1.75), and its loss learner is v12.0.0's, unchanged.

# Deep reading of v12.0.1, by house and by event

Read: `custom_components/`, v12.0.0..c30f79a4c502 (the joined head), and #5209 beside it (ba491cec00a9, cfa21d5cc92f, a205e0a20c34). Simulated: production's coordinator, arbiter and
solver minute by minute in a small house: 111 days, each under v12.0.0 and the joined head (some with #5209 too, which acts on a frequency only), and main or a repair alone where they differ.

**Nothing I saw speaks against releasing v12.0.1.** No fault was found that exists only because the repairs meet. One fault is new against v12.0.0: finding 1, on main since #5792.

## Findings, by weight
1. **Medium; new since v12.0.0, on main (#5079 in #5792) and in the joined head.** In frost the rooms are heated for up to ten minutes at the start of a step planned for hot
   water alone, and this can repeat half hour after half hour. It needs a power switch, the frost hold (on by default, below +2 C), a mode select with *Pump duty control* at Control, and
   a plan that books hot water in the running step where the plan before it had none. The order: a hot-water leg that began late is carried into the idle step after it
   (`duty_switch.carried`), so the pump still stands in DHW at the next quarter-hour; there the frost hold writes Heating (`pump_arbiter._served`); the new plan wants hot water,
   but `duty_switch._kept_leg` takes that Heating for a heating leg entered from hot water and keeps it 10 minutes, with a heating set-point and the compressor on; hot water
   starts at minute 10, is carried again, and so on. v12.0.0 writes that Heating as the idle step begins, so it is old enough by then. Should: a Heating the frost hold wrote is
   no leg of the plan and is not kept. Minutes in Heating in such steps, v12.0.0 / joined head: scripted plan with hot water in each running step, 0 C, one boost of six minutes:
   6 / 46 (main alone 46), and the tank ends at 45.3 / 40.1 C; solved at minute 3 of the quarter: 6 / 22; at minute 8, no boost: 0 / 15; at +6 C: 0 / 0. Eight days and nights
   planned by the solver, -6 to +1 C: 89 / 147 minutes, more in five, less in one; compressor starts 35 / 52 (not all traced to this), energy 76.7 / 76.5 kWh, tank at the end within 0.1 C or warmer, lowest room 0.2 and 0.4 K lower in two of the eight (20.6 C, floor 20.0).
2. **Low; v12.0.0 the same.** A pump whose mode select offers Heating and DHW but no combined mode: a hot-water boost pressed while the plan heats writes nothing, since both
   duties together have no mode there (`pump_arbiter._mode_for`). At -6 C the tank read 41.8 C at the press and 41.6 C seventy minutes later; on a milder day hot water came 40
   minutes late. With #5209 the frequency for both duties is sent meanwhile: 2.5 kW into the rooms instead of 0.64 (`barred` is False where no mode is found).
3. **Low; v12.0.0 the same.** Frequency control without a water set-point: an idle step under the frost hold writes no frequency, so the last one stands: 64 Hz and 1.76 kW in
   five idle quarters of one night, 72 Hz for 55 minutes after a tank boost.
4. Suspicion, not settled: the power loop may note a low stop when the supply is switched off by hand while it keeps a low value.

## What is lost if #5209 waits
Nothing v12.0.0 has: the joined head sends the frequencies v12.0.0 sends, and no text of the release speaks of #5209. Minutes in which the frequency lies more than 1 Hz from the
answer to the planned power, of the minutes planned, without #5209 and with cfa21d5cc92f:

| day | house with a compressor frequency | without | worst part | with |
|---|---|---|---|---|
| 0 C morning, tank boost, restart | mode select, combined mode or not | 135 of 330 | hot water 90 of 200, up to 18 Hz | 15 of 345 |
| the same | and a water set-point | 205 of 425 | hot water 140 of 215, heating up to 36 Hz | 30 of 410 |
| the same | zones, a hall without heat | 75 of 355 | hot water 40 of 120 | 35 of 340 |
| -12 C | with and without a water set-point | 60 of 480 each | hot water up to 22 Hz low | 15 of 480 each |
| -6 C evening, tank 41 C | no combined mode | 150 of 345 | all hot water, up to 66 Hz high | 35 of 480 |
| the same, disinfection on | mode select | 90 of 240 | hot water 60 of 75, up to 66 Hz high | 30 of 465 |
| -2 C night | without / with a water set-point | 155 of 405 / 165 of 360 | hot water, nearly all | 15 of 405 / 15 of 345 |
| block, boost, restart, cut solve | four houses | 395 of 1480 | shared steps without a combined mode, all 130 | 155 of 1440 |

The lowest room temperature stays within 0.1 K and the lowest tank temperature within 2 C either way. cfa21d5cc92f equals ba491cec00a9 in every row of 13 of 14 days; in the 14th a kept heating leg no longer gets the hot-water
frequency, as the repair promises. a205e0a20c34 gives the rows of cfa21d5cc92f on six days; the case of its last commit (a sweep in a shared step) came up in none: read, not run.

## Houses walked and found right
A cold day, 0 C: block 10:20, restart 11:40, block again 12:35, tank boost 13:20, unblocked 14:20; coldest room, joined head / v12.0.0:
flow set-point and mode, block lifted at 18.78 C, again at once after the restart, 18.7 / 17.4; return set-point and switch 18.7 / 17.6; frequency and mode 18.7 / 17.4; frequency
and water set-point 18.6 / 17.5; curve offset 18.7 / 18.5; hybrid 18.7 / 17.4; zones 18.7 / 18.2; slab loop 18.0 / 17.6; two floors with a steered valve: Heating at 18.76, v12.0.0
DHW; on/off switch at 5 C: on again at 18.80, v12.0.0 stays off; indoor set-point: 23.5 written at the floor, v12.0.0 nothing.
A person's change, a price gap, a cut solve, a stuck or missing sensor: every row as at v12.0.0, or other by #5064 alone. Update from v12.0.0's stores: nine days as at v12.0.0;
under a block with the room below the floor, heating starts in the first cycle. By reading: the block floor with away, mold floor, unknown outdoor, no tank, no indoor sensor and
#5077; tank recovery with away, block and a cut solve; #5143 with a cancelled restore; #5176 with v12.0.0's stored `slab_c`; #5188's home choice; the power loop under block, boost,
hot water and defrost; docs and texts in six languages.

## Not read, not run
`emitters.py` after line 372 (unchanged), the tails of three German texts. Not run: two slabs, days of 23 and 25 hours on the joined head, a disinfection held over a heating
step, most of the random days of the last batch.
