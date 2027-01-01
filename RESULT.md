Fix review: request_changes 366ae4ed9e5457cc8fe7f56bb3c77bdbf6365aef class-open

Round 2, the difference from e88fae26 only. Merge base 2c64fe34c4. B1 and B2 of round 1 are settled as they were written; the repair opens two new faults (B3, B4) and leaves the gate red (B5).
The branch has since moved to 7f89ac9733: a type annotation and one condition respelled in `desired`, one budget figure. B3 and B4 give the same output there, case for case.

## Blocking

**B3 (new). After a hot-water step the heating step starts at the gate value, and the compressor stops.**
While a deeper step must wait, `_on_asked_side` writes `max(floor, min(out, last))`. `last` is whatever the arbiter wrote last, and on a hot-water step that is the gate (25). So the first heating pass writes the lowest heating value (26 on a 1 K step) to a pump whose supply reads 34 to 50, and it stops.
Fifteen minutes of planned hot water, then 0.5 kW of heating, the compressor running across the change, through the whole `_arbitrate` pass:

| set-point step | merge base | e88fae26 | this head |
|---|---|---|---|
| 0.5, 1 and 2 K, each with a stop hysteresis of 2, 4 and 8 K: cases with a stop | 0 of 9 | 1 of 9 | 9 of 9 |
| 0.1 K (null control) | 0 of 3 | 0 of 3 | 0 of 3 |

At a 1 K step it also happens with the supply already down at 34 or 40 and with a 1.5 kW plan; at a 3 kW plan, where the pump is under its plan, it does not. With `last` used only when it is at least the lowest heating value, the stop is gone in all of these. That change passes every check of the new test section, so no test sees this fault.
Harness: `harness/after_dhw.py <tree>`, `harness/after_dhw_min.py <tree>`.
Carry: #5064

**B4 (new). A sensor that reads over the pump's own is no longer corrected on a coarse step, and the run stays near 2 kW on a 0.5 kW plan.**
The new line in `_feedback_running` sets `ask_k = 0` whenever the written step is deeper than 0.31 K. On a whole-degree step that is nearly every pass, so the offset (`offset_k`, which the law lets go to 1.5 K) is not learned. The value held is then over the pump's own reading and it does not slow down. Builder's plant, 3 h, 1.5 kWh planned, no stop of any kind; kWh, with the last hour's mean kW:

| step, sensor, offset | merge base | e88fae26 | this head | this head without that line |
|---|---|---|---|---|
| 1 K, 1 K, 0.5 K | 7.68 (2.09) | 2.35 (0.79) | 2.44 (0.81) | 2.39 (0.77) |
| 1 K, 1 K, 0.8 K | 7.76 (2.08) | 2.18 (0.66) | 5.29 (1.98) | 2.29 (0.72) |
| 1 K, 1 K, 1.4 K | 7.91 (2.08) | 2.35 (0.75) | 5.44 (1.98) | 2.45 (0.74) |
| 1 K, 0.1 K, 0.5 K | 7.69 (2.08) | 2.03 (0.66) | 5.21 (1.98) | 2.29 (0.74) |
| 0.5 K, 1 K, 1.0 K | 7.81 (2.08) | 3.91 (0.62) | 7.80 (2.13), set-point 55 | 3.95 (0.69) |

It also keeps a wrong offset: where the meter reads 0 kW for 6 minutes or more with a 0.5 K offset, the head stays at +0.32 K and 55 degrees, 7.66 kWh in 3 h; 3.35 without the line.
The line cannot simply go: the check "at its minimum" needs it (a pump that cannot go under 1 kW then starts 6 times an hour). The two cases must be told apart, for example by whether the draw is already at the pump's minimum. The closed-loop checks use offsets of 0 and 0.5 K with a whole-degree sensor only, which is the one pair that passes.
Harness: `harness/bias.py <tree> <head tree>`, `harness/offset.py <tree> <head tree>`.
Carry: #5064

**B5. The scoped gate is red at this head in two scripts the change reaches.**
- `tests/features.py`, 1 of 6435: "null control: with default options every set-point an indoor or flow unit writes, and every held FlowCommand, is main's, cell for cell". The moved cells it prints are the `space` and `both` duties at 0 kW of planned heating on a flow unit, which is the #5079 change the commit intends. The pinned cells and the check's wording need the exception, stated.
- `tests/doc_claims.py`, 1 of 493 (green at the merge base): the "feedback floor" sentence of `docs/configuration.md` is no longer found, because the rewritten paragraph breaks the line between "It goes" and "no lower than 0.3 K". Rewrapping cures it.

Neither file changed between this head and 7f89ac9733.
Carry: #5079

## Points

1. Round 1's findings on its own harnesses.
   - B1, `builder_plant.py`, 4 h, 2.0 kWh planned, meter at 0 kW for one minute at 10 / 25 / 40: merge base 9.70 in all, set-point 55; e88fae26 9.70 / 9.70 / 9.69, 55; now 3.40 / 3.35 / 3.33, at most 48. Cold start: 9.91 in all; 9.90 / 2.89 / 2.92; now 5.19 / 3.49 / 3.49, at most 37. Settled.
   - B1, my plant, 2 K hysteresis, sensor offset 0.4, one stop at minute 20: 2.78, 4.70, now 2.43. Settled.
   - B1 in shapes round 1 did not use (`shapes2.py`, 4 h, merge base 9.70): two false zeros three minutes apart 3.71; one every 20 minutes 5.97; a restart every 30 minutes 3.62; a restart and then a false zero 3.50. Settled for these. A false zero of 6 minutes or more is not: that is B4.
   - B2, `variants.py`, 162 cases: the head never draws over 1.1 times the base, never starts more often, highest set-point 46, most 1.84 kWh against 2.45 at the base. `bar.py`, 45 cases: never over the base. Settled.
   - B2 in new shapes (small and large water volume, 4 K per kW, 2 K step, offsets of 0.5 K either way, 1 kW plan; 0.5 K hysteresis): the draw is never over the base and the set-point at most 48, but the head has 2 to 7 starts in 4 h where the base has 0 to 4. See the first note.
2. The change reads as two parts. `CoarseStep` does what its text says, apart from B4's line beside it. `_unplanned_heat_c` (#5079) does what it says: 0 kW of planned heating keeps the heating value in force, and a gate left by a hot-water step is replaced by the lowest level's value there. That is exactly the guard B3 lacks.
3. Nulls. One pass over 8640 cases (flow and return, option on and off, with and without a meter, three steps, four plans, three temperatures, five duties, three values in force, running and stopped): 861 differ. With the loop off and heating planned, 0 differ. With the loop on, heating planned and a 0.1 K step, 0 differ. The rest are the 0 kW steps of #5079 and the coarse steps of #5064. `env_drift.py --all` and `--claims-only` against the merge base are green. No golden or claim file, `VERSION`, manifest or notes heading is touched.
4. Tests. Ten mutants of mine on the new section, each of another rule: all ten fail it (`mut2.txt`). `structure.py` passes. `mutation_table.py --scope changed --max 0` refuses at this head for two pins of `desired` whose line was respelled; 7f89ac9733 puts that line back, and there it names 47 unpinned sites in `arbiter_record.py` and `pump_arbiter.py`. They do not count against the head. Scoped gate, 35 scripts selected: 31 green. `features.py` and `doc_claims.py` are red by the change (B5). `entities.py` (1 of 3533, the pull-request template's acceptance) and `typing_ruler.py` (29 errors, none in a changed module) are red here with the same failures at the merge base, so they say nothing on this head. I ran the last scripts beside the gate's own queue and ended that queue once each script had a result.
5. `git merge-tree` of this head with main 9e1e24775d, buffer-rate 9ab077303b, emitter-jump a5fa9adf3d, floor-reason 788116a2e0 and late-quarter 20957512e7: all clean.
6. `BODY.md` is not there.

The plant of B3, B4 and `shapes2.py` is the builder's (`_sc_loop`) or uses its constants; the hot-water step before it is mine. The finder's own harness for D16-s2-71 was not run: round 1 found none published.

## Notes

Note: test-weakened: `features.py`'s 0.5 K step check now allows 6 starts in its run, where the merge base asked for one and e88fae26 for two. It fits what the head does with a 0.5 K stop hysteresis, and the commit says so; the limit is not in `docs/configuration.md`.
Carry: #5064

Note: residual-climb: with a 0.5 K stop hysteresis and a 0.5 K step, a stop from outside can still end in a climb (`cause.py`: offset 0.4, smallest water volume, 3.09 kWh in 2 h and 55 degrees; merge base 3.13 and 55). No worse than the release.
Carry: #5064
