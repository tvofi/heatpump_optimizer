Second review: no blocking finding 4f22da566f81cd1901e7de5d68f155c06f877bd8

# R13-SEAM-STEP-KERNEL: second review (base 4989674191b5ee3234660bd0163b33c0d2ca9c96)

Read in full at 10023b669a, then by difference at a01edac393, 696222f63b and 4f22da566f. Nothing blocked at 696222f63b either; F1 and F2
were open there and are settled by 8cf2bee50b, which is in the head named above. Base and head always ran on one x86-64 machine.
My findings were on this ref (1e5d0daec2) before I read the first review.

## Findings, none open

**F1, low, settled. Two or more circuits: a source with a capacity warmed the tank while a room was short.** Proven by a probe; main is worse.
- Line at 696222f63b: `valve_store._at_one_water`, l.656, `heat = np.maximum(sum_circuits(got.stores) + source, ...)`. What a warm slab got over
  its need was booked as a negative store, and the sum over the circuits kept that loss while the cold room was short.
- It broke "serves the circuits first, and only what it has beyond them warms the tank" (`series_lift`). The plan's own promise (#5254) held.
- To see it there: two floors, radiators above and a floor slab below, manual valve, 300 l at 22.1 C, curve 28.2 C, upper room 18.0 C, slab
  26.7 C, pump off, source 4 kW. Asked 4.76 and 1.05 kW, given 2.65 and 0, while 1.35 kW warmed the tank. Main gives 0.32 and 0.
- Over 129360 random deliveries: 23936 on main, 2791 at 696222f63b (at most 3.6 kW), 0 at 4f22da566f.
- The repair bounds the tank's part by what the tank holds above its coldest circuit. That bound is needed: the same cut without it drew the
  tank far below that circuit in 897 deliveries. With it: 0 below it (142 before), 0 under what no source gives, 0 falling as capacity rises.

**F2, last bit only, settled. A one-zone house without a valve, with a room source: the step ended on other floats than the batch.** Main too.
- Line at 696222f63b: `zone_physics._step_unvalved_1z`, l.946-948, the outdoor air's term before the room source; 7e-15 K at most.
- At 4f22da566f the order is the batch's: 0 apart in 132 such houses, and in 150 houses of every shape with no, one or two floors' room source.

Note: the order in `_held_list` for two floors' heat in a house of one zone is held by no check of the group: with the old order back, the block
in `features_surface.py` and the hand figures in `guard_pins.py` pass. Last bit only. The other three undone lines of the repair are caught.
Note: "`k_slab / (ua + k_slab)` spelled only in `valve_store`" is not met to the letter: `emitters.in_series` is a second spelling, for floats,
registered in `tests/entities.py`.
Note: cost against main, processor time, at 696222f63b: a batch of 16 plans by 96 quarters with a capped source 0.92 to 1.14, a step 0.92 to
1.13, the rest even. At 4f22da566f, two floors, 35 and 300 l: the batch 1.07 to 1.18, a step 0.98 to 1.14, no source even within 6 %
(least of two or three rounds on a busy machine). That is 3 to 11 % over 696222f63b for the batch: small, and no reason to hold the change.

## The two reviews side by side
- Only the first: a capped source halved what the colder circuit got (settled before the head I began with); 0 over 0 at a source of 0 kW (came
  and went between my heads); the freeze checks of `tests/entities.py` red. I ran its probes: clean at a01edac393, the freeze probe at 696222f63b.
- Only mine: F1 and F2. The first review has since seen both on its own houses (its F5 and F6) and graded F1 blocking; I graded it low, since
  main is worse and no circuit got less than without a source. It is repaired, so the grade no longer decides anything.
- Both: the batch's cost under a capped source (1.00 to 1.28 at 10023b669a).

## Followed to the end and found right (at 696222f63b or before unless a head is named)
1. 600 random houses, step, batch, steady hold, limits, steps of 0.05 to 3 h: equal to main but for the named changes (#5114, #5254, #5406).
2. 696222f63b to 4f22da566f, 300 houses: only capped sources move (10 houses) and steps with a room source (3, by 2e-15 K).
3. Step against batch: no source, uncapped, capped. Hot-water walk and the learners' replay, 450 houses.
4. The certificate on and off: 0 of 428 walks change (main 12, up to 7.2 K). Limits equal on 7200 cases.
5. The finder's harnesses at both ends: every fault they show on main is gone.
6. Walks with a capped source against none: rooms at most 0.0065 K colder (main 17.5 K), never over the capacity, no energy lost.
7. Whole day plans: 34 of 34 houses without a capped source equal to the last bit; of 48 priced, none worse than the plan of main by over 0.63 %.
8. NaN and infinite inputs, one at a time, 2154 runs: as main but for the named changes and an infinite free heat with a capped source, which no reader lets in.
9. 1143 given and cached arrays made read-only: nothing writes into them. One slab is now a view; its three readers copy it.
10. Steady hold not finite in 132 of 600 random houses, the same on main: emitters shut or a slab that passes nothing; for 4 I saw no cause.
11. An empty circuit list cannot reach the limits; one zone, zone groups, two floors, bypass circuits, a bent emitter, two tanks refused.
12. Every caller steps through the kernel; the only other laws (`lower_zone_at_rest`, the solver's closed forms) were on main before.
13. The group's own checks hold at 4f22da566f; main fails five of the seven, and 696222f63b the two that are new or widened.

## Not read or not run
No suite, mutation run or structure metric; the golden claims' figures not computed again, nor whether 8cf2bee50b moves a fixture with a capped
source.
Left: at 4f22da566f the paths 4, 5, 7, 8 and 9 and the hot-water walk were not run again; I read its difference whole, timed it, and ran 2, 3, 13 and F1, F2.
