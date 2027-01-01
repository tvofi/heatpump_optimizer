Fix review: request_changes e88fae268bbec8c01824c9e30b0af04099079a86 class-open

Round 1. Merge base 2c64fe34c4. `handoff-wip/r13-hotfix-setpoint-climb` has since moved to 81a00e3370: one production line (`min(hi, ...)` dropped, where `out <= hi` already holds) and one test value. My 45-case stop grid gives the same output at both heads, so its findings hold there too; everything else was taken at e88fae26 only.

## Blocking

**B1. One stop the set-point did not cause brings #5064 back in full for up to a day.**
`_feedback_stopped` stores the last pass's `gap_k` for any running-to-stopped edge, whatever ended the run, a single 0 kW meter pass included. For `FEEDBACK_STOP_MEMORY` (a day) `_on_asked_side` then returns `out`, the round-up at or over the water, for every step deeper than that gap less 0.3 K. The barred state is the law of the issue: the target follows the supply up. Only the day, a restart or a shallower stop changes it.

On the builder's own plant (`_sc_loop`, 1 K step, plan 0.5 kW, 4 h, so 2.0 kWh planned), with the meter reading 0 kW for one minute:

| case | base | head | head, 0 kW at minute 10 / 25 / 40 | same, memory ablated |
|---|---|---|---|---|
| stop hysteresis 2 K, load 8, bias 0.5 | 9.70 kWh, set-point 55 | 3.09, 46 | 9.70 / 9.70 / 9.69, 55 | 2.87 / 2.91 / 2.97 |
| the same, 4 K | 9.70, 55 | 3.09, 46 | 9.70 / 9.70 / 9.69, 55 | 2.87 / 2.91 / 2.97 |
| cold start 33, load 4, bias 0.5 | 9.91, 55 | 3.06, 32 | 9.90 / 2.89 / 2.92 | 2.92 / 2.89 / 2.92 |

On my plant (two nodes, PI pump, 3 h, 1.5 kWh planned), 2 K hysteresis, bias 0.4, the compressor stopped once at minute 20: base 2.78, head 4.70, head with the memory ablated 1.74. Here the head is worse than the release. With no stop the head is at 1.59.
A pump with 2 or 4 K of hysteresis does not stop at a gap of 1 K, so what is remembered there is false. No added test runs the closed loop through such a stop; `_sp_memory` pins the barred value (35.0 at water 35.0) for one pass, not what it does as the water moves.
Harness: `harness/builder_plant.py`, `harness/bar.py`.
Carry: #5064

**B2. A pump with the 0.5 K stop hysteresis the law's own comment names can go from steady to climbing.**
My plant, 1 K step, 0.1 K sensor, no bias, 3 h: base 1.75 kWh, no start, set-point at most 45; head 5.26 kWh, 4 starts, set-point 55. The same happens at steps of 0.5 and 2 K and over the three heat losses tried, for start hystereses of 0.5 and 1 K (`harness/variants.py`). 0.7 K does it at a 1 K step on a small water volume. It depends on the plant: at a 0.5 K step and the middle water volume (`harness/cause.py`, cap 0.4) the head is better than base, and on `_sc_loop` with load 4 the head has one restart and a mean of 1.02 kW against 1.10, both twice the plan.
Mechanism: the step under the water stops the pump, and B1's barred state follows. Part of it is older: the base law also climbs once such a pump has been stopped from outside (`cause.py`, KILL@3). The change adds the stop. My first guess, that the stop teaches a false sensor offset, did not hold: ablating that left most cases about as they were.
The builder's `tight` case is near this class and asserts only the number of starts, not the draw.
Carry: #5064

What would clear both: the barred state must not raise the set-point of a pump that draws over its plan, and a closed-loop check must run through an outside stop and a 0 kW pass, asserting draw and set-point. Feasibility only (`harness/lead.py`): keeping the run's last sent value while barred gives 1.5 to 2.6 kWh in all 27 cases with 0.7 K to 2 K; at 0.5 K it still reaches 4.35, so that class needs its own answer or a stated limit.

## Points

1. Reproduced with my own plant at the merge base, 1 K step, whole-degree sensor: bias 0.4 gives 4.87 kWh and 55 degrees, bias 0.8 gives 5.16 and 55 (1.5 planned). At the commit 1.71 and 1.67. Without bias my plant does not climb at base (1.67). The finder's harness for D16-s2-71 was not run: I found no entry under that id in the seat's published report. My plant uses the coordinator stub of `tests/plants.py`; the physics are mine.
2. The cause is repaired in the right place, `_on_asked_side`, for a run that never stops. The stop memory is the special case that reopens it (B1).
3. Nulls. Arbiter writes over 288 cases (flow and return, four plans, three steps, three temperatures, with and without the power sensor): option off 0 of 144 differ, option on without a power sensor 0 of 72, a 0.1 K step 0, coarse steps with the loop on 14, all in the law the change means to alter. Largest difference on a fine step in the closed loop: 6.05 to 5.85 kWh at a 2 kW plan (6.0 planned). Plans: the diff touches no solver, plan input or plant model, and `env_drift.py --all` against the merge base is green; I ran no separate plans per zone, store or combi layout.
4. Update from v12.0.0: a record written by the merge base's `persist_record` (set-point 55) loads at the commit with the same four keys; the new fields are in memory only. A closed loop begun at 55 degrees at the commit stays near its plan: 1.66 kWh in 3 h, no start, no reset. Passes.
5. Nine mutants of mine on `tests/features_actuation.py`, baseline green: all nine fail it (side removed, memory ignored, memory two days, bar margin doubled, low limit dropped, outage learns, start lift rounded to nearest, stop bound 0.5, side taken from the raw reading). `structure.py` passes. No golden or claim file, `VERSION`, manifest or notes heading is touched; `env_drift.py --claims-only` is green. **Not complete:** I ended the scoped gate (35 scripts) after nine green steps, `features.py` among them, and no red, because this head must change; it is owed at the repaired head. `mutation_table.py --scope changed --max 0` was not run, for the same reason.
6. `git merge-tree` of both heads with main c2da67a40c and with buffer-rate 9ab077303b, emitter-jump f47d9c04af, floor-reason b524c0a33e and late-quarter 20957512e7: all clean. The closures files merge by the ledger driver with emitter-jump and late-quarter, which asks for a rerun of that gate after the merge. No order is forced.
7. `BODY.md` is not there yet: left, as the brief allows.
8. Unpinned sites do not count against this head.

## Notes

Note: test-weakened: `features.py`'s 0.5 K step check went from exactly one start and a falling speed to at most two starts and under half the option-off draw. That accepts the stop B2 is about; revisit it with the repair.
Carry: #5064
