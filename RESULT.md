PoC done
# R13-NZONE-ROOM-LAW: what a trial found (2 January 2027)

**In short.** The law, the walk, the ceilings and the judge fit today's code. **The approved design does not fit in one place: the water.** The houses it admits (no mixing valve) run on the nameplate emitters, here nine times the first figure, and no learner corrects that. Planned on them, room control made the day worse. The group's place in the plan stands; the design needs the four changes below first.

**Stood on** `handoff-wip/r13-seam-speed-wip` d74d1ed585 merged with `handoff-wip/r13-one-engine-end-wip` 0305090fe3; both hold `r13-step-kernel-wip` 696222f63b. Both moved meanwhile (5622f51bc1, 3e0d30ef30), neither in `zone_physics.py`. Read: `design/r13-per-room-r5` 50a1936267, `design/r13-emitter-known` a0d1ee4bdd. R13-QUICK-SOLVE has no code yet: mine is the product's space-only solve from the plan in hand alone.
**Houses:** 3, 8, 32 equal rooms, 0.15 kW/K, 6 kW pump, 96 quarters, no hot water. `cool`: a quarter to a third of the rooms wanted at 17.5, winter. `mixed`: that and sun in a third, April. `sun`; `small` (one emitter at 0.4); `alike` (the control). Objective: bill, comfort and end heat; lower is better.

## Answers, dearest first

**1. The emitters are wrong exactly where this group works.** E8 admits only houses without a throttling valve. There the emitter learner stops with `no_valve`, `zone_conductances` keeps the nameplate (1.40 kW/K here, first figure 0.153), and R13-EMITTER-KNOWN refuses its first figure because "no water temperature is modelled there". This group models it.
The shift (C14) at the same temperatures, `cool`, 8 rooms: 0.18 K on the nameplate, 1.31 K on the first figure; a pump told that water gives 3.9 % too little heat. Closed days, planned every 2 hours, against the first plan, in a house whose emitters are the first figure and share one water:

| house | plan on | promised | real, day 1 | real, day 2 |
|---|---|---|---|---|
| cool, 3 rooms | nameplate, split by share | -9.9 | **+11.4** | **+133.5** |
| cool, 8 rooms | nameplate, split by share | -8.5 | **+68.9** | not run |
| cool, 3 / 8 rooms | first figure, split by water | -2.2 / -1.7 | -0.2 / +0.2 | -1.8 / -2.0 |
| sun, 8 rooms | first figure, split by water | 0.0 | +7.6 | -75.9 |

*Controls:* real house as planned: promised -9.9 and -8.5, real -9.5 and -7.8. Solved once more without ceilings: at most 0.09 in 4 houses. *Wrong later if* real emitters are near the nameplate: that the first figure is true is assumed, not measured.
**Change:** the law takes the weaker of the two figures per group, inside the law only, so today's plan does not move. Before R13-NZONE-ACTUATION writes a shift, a measured supply temperature must confirm the figure: a new row in C10.

**2. Two rules of the design exclude each other.** "Ceilings far above give today's plan to 1e-9" holds only with heat split by share times opening on the nameplate (1e-11, all three sizes). The design's own spike splits by water (`circuit_supply`): the same power then puts rooms up to 0.68 K elsewhere. On the first figure it is up to 2.4 K with either split, as 55 C water cannot carry today's plan on the cold day. Promised against real in `small`, 3 rooms, first figure: by share -416 and -3; by water 0 and 0.
**Change:** split by water, and compare "far above" with the first plan, not today's. Note: `nzone_first_ua` ignores `emitter_share`, so a small emitter that a person entered is lost.

**3. The extra solves cost several whole solves.** Seconds on a Pi 4 (CPU over `reference_solve`, times 0.115), one run at a time; the same house varied by up to 1.8 times.

| house | whole, today | quick, no law | first plan | ceilings | pump again | sum | second start |
|---|---|---|---|---|---|---|---|
| 3 rooms, cool / mixed | 8 / 6 | 1 / 1 | 1 / 6 | 0.3 / 0.5 | 7 / 12 | **8 / 18** | +15 / +32 |
| 8 rooms, cool / mixed | 18 / 12 | 3 / 4 | 22 / 22 | 0.7 / 0.7 | 10 / 15 | **33 / 38** | +23 / +33 |
| 32 rooms, cool / mixed | 39 / 29 | 7 / 11 | 29 / 77 | 2.1 / 1.6 | 23 / 53 | **53 / 132** | +37 / +94 |
| cool, 3 / 8 rooms, changes 1 and 2 | 5 / 20 | 1 / 3 | 13 / 50 | 0.6 / 0.2 | 6 / 18 | **19 / 68** | +15 / +48 |
| 32 rooms, cool / mixed, changes 1 and 2 | 42 / 29 | 7 / 11 | 81 / 29 | 1.5 / 5.0 | 42 / 43 | **124 / 77** | +87 / +73 |

- A gradient batch costs 45, 80, 195 ms with the law (3, 8, 32 rooms), 8, 17, 59 today; a descent also takes more of them.
- **The rooms are cheap; solving the pump again is not.** Ceilings with the heat held bring 58 to 88 % of the gain in `cool` and `mixed` on the nameplate, 26 to 41 % in `sun`. With changes 1 and 2: 50 to 74 % with 3 and 32 rooms, but 1 % in `cool` with 8.
- From the last plan and ceilings one more round costs 3 to 38 s (`cool`), 9 to 55 s (`mixed`), for at most 0.4; once it ended 0.6 worse.
- The second start won by more than 2 % in 5 of 44 houses, by 4 to 10 % in four, by half of a gain of 2 in one.
- "Until solving again gains nothing": 5 solves and 59 s for 0.09 of 39.
- With hot water the whole solve alone takes 7, 13, 55 s; the law was not run there.

**Change:** ceilings every cycle with the heat held, one pump solve after them in the background, the first plan solved at most twice, the second start once a day. The chain breaks the owner's 60 s in `mixed` at 32 rooms, and after changes 1 and 2 in both at 32 and in `cool` at 8.

**4. The judge needs a margin.** `_better_objective` takes any gain over 1e-9. In `alike` it took ceilings worth 0.000004: E7 would count that day and open control for no gain. Another quick solve without ceilings moves the objective by up to 0.2 %, and once ended 0.8 % **worse** than its start.
**Change:** a margin of 0.3 %, and the plan in hand always stays a candidate. No run needed a second judge.

**5. How often a ceiling binds.** Of the room-quarters with the pump running: `cool` 20 to 25 %, `mixed` 21 to 50 % on the nameplate; `cool` 11 to 14 % with changes 1 and 2. `alike` reads 9 % for no gain, so count gains, not ceilings.

**6. May a person see the figure?** Not `room_gain`: it is mostly comfort (`sun`, 3 rooms: -377, while the bill rises by 0.8). Nor the bill: on the nameplate it was promised 4.0 lower and came out 7.6 higher; with changes 1 and 2, 1.2 lower and 1.4 higher (`cool`, 3 rooms, day 1). Show which rooms are held, and at what temperature; money only after shadow days compared with the meter.

**7. The rest fits.** The law is a third span in the walk, about 60 lines (`room_trial.py`, `hook.patch`); the exact step takes its heat unchanged. Sub-steps by the design's rule: 2 on the nameplate, 1 on the first figure. Lowering one ceiling never warmed its room.

## First failing tests
1. `features_model.py`: a direct house of groups, one room closed: the shift is the weaker figure's. Red: seven times too small.
2. `features_plan.py`: 8 rooms alike give `room_ceilings` None. Red with a margin of 1e-9.
3. `features_plan.py`: `cool`, 3 rooms, two closed days on first-figure emitters: no worse than the first plan. Red on the nameplate: +145. One day misleads (the `sun` row).
4. `physics_metamorphic.py`: ceilings far above equal the first plan; each row of a batch of ceilings equals itself alone.
5. `stress.py`: a row each for 3, 8 and 32 rooms with the law.

## Traps
- `_with_group_continuation` reads `cands[first]`, the start after those handed in. With only the plan in hand it fails, and the solve returns a guess with status `failed` (for R13-QUICK-SOLVE).
- A batch of ceilings has equal powers, so `parted` walks one row: it must read the ceilings. With the last block's rows first, shared starts are walked once.
- Without hot water the solve is `_solve_space_only`, not `_solve_space`.
- The pump's heat is fixed before the walk, so the COP term must scale it inside. Below 35 C water that term is 1.
- The roster's files lack `zone_physics.py`, `valve_store.py` and `optimizer.py`, which the design changes.

## Left to ask
Once code stands: the real quick solve, hot water with the law, the single descent of R13-SEAM-OBJECTIVE. Not tried: C4's standing ceilings, slab houses and a pump told a water temperature in a closed day, a real Pi 4. For the owner, through the designer: may room control start without a supply sensor? Recommended: no.

**Run again:** merge the two heads (conflicts: imports, one slot list), apply `hook.patch`, then `TREE=<checkout> python3 day2.py 8 cool winter_cold`; likewise `loop2.py`, `loop_2d.py`, `shift.py`, `null.py`, `micro.py`, `hotwater.py`. Tables: `A.out`, `B.out` (three at a time), `C.out`, `D.out`, `E.out` (closed days), `F.out` (one at a time).
