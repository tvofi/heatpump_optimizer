# State: design-r13-hot-water-step
- Base: d162a52a6ae45f8774d5795d4018bd75d8fc53a0 (r13-hotfix-joined). Plan: e4dd4e526652eb91e5290cbb87befd3b7184daf6.
- All five findings reproduce exactly on the base with the finders' harnesses (ref dispatch/judge-r13).
- spike/: bench.py and arms.py (first control), bench2.py and arms2.py (both controls, later arms), live.py and server.py (driven houses), owed.py, checks.py.
## Measured
- Control 1, 68 own-tank houses, 3 price seeds: take-back and scored candidate, nobody misses more (204 plans an arm). Mean bill 22.218 to 22.140 and 22.167 SEK (one zone), 24.222 to 24.140 and 24.100 (two).
- Cold two-zone cause: no planner fault. Driven 24 h, 4 houses, 1 seed, tap K*h under 42 C: layered two zones 0.00 inside the use windows, 3.01 outside, where the plan owes only the idle minimum. Separate 3.11, layered one zone 2.48: not special to two zones. v11.3.5 with its minimum raised for the exchanger 0.38. Schedule off (owed all day): 0.00 in the house with the largest shortfall.
- Lazy least-run stage: same bits in 16 of 16 houses, tank steps 7844 to 6489.
- 191 of 350 planned hot-water steps rise under 0.5 K in the plan's own walk: the per-step no-rise verdict cannot be right for them.
- CORRECTED: a first control 2 run was void. The arm `reach` raised on houses whose need lies above the outlet limit and the bench dropped them. The bench now stops with VOID on any error.
- Need above the outlet limit (above.py, 9 houses): the base stops short of the least any plan can miss: layered at 50 C 21.11 against 16.72 K*h, uniform 41.43 against 32.32. One pass over whole steps (arm settle: drop, move, add; never misses more) reaches 16.72 and 32.67, at 1.1 and 8 SEK a day more.
- The store program as a scored candidate (arms prog, cut) made own-tank houses at a 50 C outlet miss more, 0.14 to 0.24: refused.
## Running
- final.sh: finders' harnesses on a scratch tree with the pass, control 2, control 1, driven houses.
## Before
- Control 2 (stores x zones x outlet none/45/55 x three weathers x 3 seeds; arms base, reach, cut), then control 1 for arm cut.
## Ruled out
- The bound of 49f6d69ba0: the cold two-zone measurement does not ask for it.
- A script behind the figures of pull request 5033: none on origin.
- First schedule-off run (3.25 K*h): a fault of the rig, the plant drew by the windows and the planner did not. Corrected.
