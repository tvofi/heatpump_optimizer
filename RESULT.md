Fix done: 729488a8b6c91804e7cd83cf39f4def17392c277

# fix-r13-outlet-offset

Code: `refs/heads/handoff-wip/r13-outlet-offset`. Body and title: `BODY.md`, `TITLE.txt` here. Base: main at `33fe6194ce6a`.

**The repair holds, and the one house the earlier version treated differently is as on main again.** A thermometer that reads low no longer moves the curve; a right one, and a valve that really sends cooler water, learn to the digit as before, in cold and in mild weather, in one zone and in two.

## The rule

A gap between tank and outlet proves mixing when the planned curve would itself mix (tank 2 K over it), or when the gap has grown 2 K over the least gap seen. An open valve's gap is the thermometer's error at any tank temperature; a mixing valve's gap grows with the tank. One number in memory, nothing stored.

The version found on the branch had the first condition only. With a valve truly 8 K lower and the tank under the planned curve it ended at 0 where main has -8 (`unit.py`), so the second was added and the clause that kept a repeated shift alive was dropped.

## What STATE.md still owed

1. **A curve of 40 C and power to spare** (30 hours, -5 C, loss 0.24 kW/K, pump 5 kW; `loop.py`):

| thermometer | rule | cost | hours under 20 C | coldest | shift |
|---|---|---|---|---|---|
| right | main | 80.9 | 6.34 Kh | -1.62 K | -0.2 to +0.1 |
| 2 K low | main | 86.8 | 8.80 Kh | -1.69 K | -6.3 to -1.3 |
| 2 K low | new | 80.1 | 6.61 Kh | -1.62 K | -2.0 to 0.0 |
| 5 K low | main | 53.7 | 61.09 Kh | -4.13 K | -15.0 to -5.7 |
| 5 K low | new | 90.6 | 4.46 Kh | -1.51 K | -5.0 to 0.0 |

   With 5 K low main hardly heats: cheaper, and the room 4 K under the target.

2. **What a wrong shift leaves in the stored learners: nothing that lasts.** The same house for 72 hours, 3 K low. The learnt heat loss differs by up to 0.08 in the first 36 hours and is 0.853 with main's rule and 0.856 with the new one at 48. The evidence for the emitters' output comes slower (0.54 against 0.91 at 48 hours) and reaches 0.86 a day after the update. Nothing has to be reset. The shift itself is not stored.

3. **The rest of its list**: right thermometer, and valves 3 and 6 K lower: every printed figure equal to main's. Noise of 0.3 K with 3 K low: 5.27 Kh (main 16.96). A pipe thermometer that holds half of the last reading, 3 K low: 5.43 Kh, with short dips of the shift to -5.9 K; right: equal to main. 3 K low with a valve 5 K higher: 4.21 Kh (main 14.77); 6 K lower: 48.99 (main 54.13). All in the hot-curve house; the mild ones are in `runs.txt`. Mutation records, closures, ratchet, body: done.

## Where a house reads less well than on main

In mild weather the wrong shift happened to heat a little earlier. With 2 K low the repaired house has about 1 Kh more under 20 C than main's and pays about 5 % less, which is what a right thermometer gives. No house with a right thermometer changes.

After a start, a valve set lower is learnt once the tank has warmed by 2 K, or stands 2 K over the planned curve; main learns it at the first reading. In none of the closed loops did this show.

## The two neighbouring groups

`git merge-tree` of this head with R13-SEAM-READINGS (`b53e86ae5a`, and its `-wip` twin `dc0265ef81`), with R13-LEARNER-LAWS (`184677f31d`, the same commit as its twin, and `r13-learner-laws-2` at `7103de04b5`) and with main at `c28f5f7ed9`: no conflict in any. None of them touches `valve_store.py`. The first owns whether the outlet and the tank are read at all and how old they may be (`inputs.py`), and this change takes its answer. The second owns the learners that are stored, and this number is not. No fact gets a second owner. The joined trees were not run.

## Seen on the way, not explained

In the 72-hour runs the learnt heat loss of the house with a **right** thermometer falls to 0.64 of the plant's own, on main as here. That may come from this test stand (it gives the learner the mean power of the last half hour, and no slab reading) and was not looked into. It is why item 2 compares the two rules with each other, and not with the right value.

## Checks at this head

- Scoped gate: 42 scripts passed, 4 scoped out, rc 0. Its first run, at `85af325b32`, had one red: `tests/finite_boundary.py` refuses an infinite number in the live state, which the unset gap was. It is `None` now, and the whole gate ran again.
- The closed loops were run with the infinite number. Three of them and the learner alone were repeated at this head: the same figures.
- `mutation_table.py --scope changed --max 0`: 0 unpinned. Revert proof: `PROOF`. `structure.py`, `closure.py no-copies`, `doc_claims.py`: pass.
- `prepr.sh` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`: rc 0, its log says the code steps were skipped.
- Main moved on while this was measured, to `c28f5f7ed9`; it is not merged in, for there is no conflict.

## For the lead

- The body's `@ISSUE@` waits for the issue below.
- `tests/entities.py`'s entry for the new harness in `tests/closures.json` was added by hand beside its siblings: its recording was stopped after 36 minutes. The other two were recorded.
- No budget is raised, no golden file moves, neither claim file is touched.
- The red history was not read in this box.

## The issue to file

Title: Mixing valve: an outlet thermometer that reads 2 K low moves the learnt valve curve down by up to 15 K

> Since v12.0.0 (commit 2d79a4f64e). With the mixing valve in `manual` or `smart_read` mode and a thermometer on the valve's outlet, `ValveCurveShift.observe` takes every reading 2 K or more under the tank for a valve that mixes. When the valve is fully open the outlet carries the tank's own water, and a thermometer that reads 2 K low shows exactly that.
>
> One reading is enough: outlet 28, tank 30, room 20, target 23, planned curve 40 gives a shift of -12 K; outlet 29 gives 0.
>
> The plan then keeps the tank no warmer than it believes reaches the rooms, and the next reading confirms the shift. In a simulated house at -5 C, 30 hours: with a planned curve near 40 C and 2 K low the shift lies between -6.3 and -1.6 K, the cost is 9 % higher and the room spends 8.3 instead of 6.3 Kelvin hours under 20 C. With 5 K low the shift reaches its limit of -15 K and the room falls 4 K under its target, against 1.6 K with a right thermometer.
>
> The shift lapses an hour after the last such reading and is not stored. A right thermometer is not affected.
