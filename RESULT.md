INCOMPLETE
# R13-SEAM-STEP-KERNEL: second review of a01edac39300ecb1dbcbaf956ab39dfe7bd08549 (base 4989674191b5ee3234660bd0163b33c0d2ca9c96)

My own findings, written down before the first review was read. Base and head ran side by side on one x86-64 machine.

## Findings, none blocking

**F1, low. Two or more circuits: a source with a capacity warms the tank while a room is short.** Proven by a probe; main is worse.
- Line: `valve_store._at_one_water`, l.656, `heat = np.maximum(sum_circuits(got.stores) + source, ...)`. The common clip in `series_lift` (l.638)
  gives each circuit its part of the capacity by its curve, not by its need. What a warm slab has over its need is booked as a negative store,
  and the sum over the circuits keeps that loss while the cold room is short.
- Broken promise: `series_lift`'s docstring and 50e85a9b76, "serves the circuits first", and the check "under the return a source's first
  kilowatts go to the circuits ...", which has one circuit only. The plan's own promise holds: never less than without a source.
- To see it: two floors, radiators above and a floor slab below, manual valve, 300 l at 22.1 C, curve 28.2 C, upper room 18.0 C, slab 26.7 C,
  pump off, source 4 kW. Asked 4.76 and 1.05 kW, given 2.65 and 0, and 1.35 kW warms the tank. At 6.5 kW, more than the house asks, the room
  is still 1.1 kW short and the tank takes 2.85 kW. Main gives 0.32 and 0 at 4 kW.
- How often: 8 to 56 of 480 random cases in each of nine houses with several circuits, 0 in the three with one. Two days with the pump off: rooms
  at most 0.26 K colder (750 l) than when the circuits come first, 0 in the median of 216 walks; main 0.81 K.
- Repair tried: `np.minimum(sum_circuits(np.maximum(got.stores, 0.0)) + source, sum_circuits(asked))` in place of that sum: 0 of 5760 cases short,
  none under what the tank alone gives, none falling as the capacity rises. The check needs a case with two circuits.

**F2, last bit only. A one-zone house without a valve, with a room source: the step still ends on other floats than the batch.** Proven; main too.
- Line: `zone_physics._step_unvalved_1z`, l.946-948 adds the outdoor air's term before the room source, the batch (`_free_heat`, then `held_rise`)
  after it. 25 of 80 houses, 7e-15 K at most; 0 of 80 with the outdoor term added last, and 0 without a room source.
- Promise: `_step_unvalved_fast`, l.979, "ends on the floats of the same schedule run whole". The new check has no room source.
