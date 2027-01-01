Fix done: 25537fa70ca5b11e78137c3473386b4ae8e19c20

Branch: handoff-wip/r13-hotfix-late-quarter, fast-forward from 20957512. Both #5065 and #5079 are in it. BODY.md and TITLE.txt are beside this file; the body lint reads 0 errors. The red history was not read here.

## To decide first
**The compressor of a house held to its floor stops more often than on main**: 56 against 46 in 24 timings of slow solves, 6 h each, 15 against 10 of them for ten minutes or less. Stops at a quarter's boundary are level (35 and 36); inside a quarter, when a plan lands, they are 21 and 10. In the three traced, the landing plan books nothing later either. Why it is more often than on main is not isolated. Not repaired: letting a running pump finish its quarter needs exceptions for off orders, quiet windows and blocks. In the 390-cell grid starts are 54 on both trees.

## The blocks
- **Round 1, B1** (capped charge stopped): repaired. Whether a leg runs is read by the control's own rule; how much is a ceiling. The half-quarter rule is gone, so the first charge's wait costs nothing more than on main.
- **B2, B3**: the fuse key is the real one; the pipeline holding to no plan turns a check red.
- **Round 2, B1** (boost at the lowest set-point): repaired and checked on the repository's fixture, switch and global mode, maximum 60, 75 and none, flow and return. A manual plan and a schedule have no check of their own; only the pass whose shortest run kept the heating is asked at the lowest level.
- **Round 2, B2** (levels under the floor): 0 minutes in the grid and in the 24 timings. Stops: above.
- **(a)** a started charge keeps its power to its shortest run. **(b)** the surviving mutant has a check. **(c)** one cause named: a ceiling under the pump's floor closed the quarter. Over five timings: main 8, round 2's head 19, this rule about 10. The rest is the open point above.
- **(d)** shortest run 0, 5-minute solves, cold at minute 2: first hot water after 9 minutes against 5, but 13 minutes under 45 °C against 43. With a 2.1 kW fuse 9 against 5, and 33 minutes against 23.

## Against main
| | main | here |
|---|---|---|
| Fuse, 90 evenings, min under 45 °C | 2020 | 1478 |
| the same, hot-water starts | 399 | 395 |
| No fuse, 15 evenings, min under 45 °C | 907 | 235 |
| #5079, 72 cases, min to the first hot water | 1031 | 368 |
| Grid, 390 cells, min to the first hot water | 3982 | 1214 |

**Not "no worse in every row":** in 5 of the 90 capped evenings the minute count is higher, by at most 15; the tank is colder by at most 7.4 K min. Worst cells of each rule are in BODY.md. A shortest run of 30 cannot be set; a stored 30 reads as 10.

## Checks
- Scoped gate: 41 scripts, 40 pass. `tests/typing_ruler.py` counts 29 errors, the same messages as on main. The gate ran on 0d7fc51e and the box restarted in its last part; `stress` and `harness_headers`, and the scripts the later comment and type lines touch, ran on this head.
- Mutants: 0 left. No budget raised, two fall. Goldens: no drift, nothing claimed.
- Closures of `tests/entities.py` and `tests/class_ratchet.py` recorded here: both already named the harness, the table is unchanged. `closure.py check` was not run by itself.
- Merges clean with main 371bff4f1b, buffer-rate 9ab077303b, emitter-jump 51faa806ac, floor-reason 788116a2e0, setpoint-climb 37189b668b. The merged trees were not tested.
- Figures were measured on 0d7fc51e; no behaviour changed after it.
- No real heat pump or Home Assistant was used.
