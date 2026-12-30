Fix review: changes needed 820242c65bb0f6e8631a0d9b985768e3d2442776
COMPLETE

Batch R + Combi, physics part, round 2. Base a5b4956115. The branch had not moved. Paths are under `custom_components/heatpump_optimizer/`. Harnesses are in `harness/`, output in `out/`. `limit.py` and `combi.py` are round 1's; `balance2.py`, `step_eq.py` and `life.py` are grown from round 1's and the probes' harnesses; the rest are mine. None is the author's.

**In short.** The known live installation is clearly better than on v11.2.0 and v11.3.5, the store maximum is held in every combi form, and the prepared-plant step is exact. Three things block. All three are regressions against a5b4956115, and the first two have a small repair that I proved in memory or in a scratch copy.

## Blocking

**F1. Without a valve, the buffer tank's standing loss disappears.** `zone_physics.py:274` (`_unvalved_flows`: `stood = buffer`), and the prepared step, `:856` and `:883`, which copies the tank as it was.
- House: every house without a mixing valve that has a buffer tank, one zone or two.
- Number: a 200 L tank stands at exactly 38.0 C for 48 h, and my books miss 1.78 kWh against 1.8 kWh of standing loss. The branch's own first-law oracle fails by 2.76 kWh over two days (`2z_no_valve`). At a5b4956115 all 38 oracles pass. About 1 % of the heat, so small in money, but the balance does not close and a test is red.
- Origin: a5b4956115 has `stood = buffer - buffer_loss_kw(p, buffer) / buffer_capacity(p) * dt` (`zone_physics.py:262` there). Commit 01c4a99ce8 dropped it; its message lists round 1's note N1, which was about this tank.
- See it: `python3 tests/physics_metamorphic.py` (9 s), or `harness/bal_nv.py`.
- Smallest repair: put that line back and apply the same loss in the prepared step. With `harness/loss_repair_probe.patch` the residual is 0.003 kWh, 38 of 38 oracles pass, and five of the 16 failures in F3 clear. If the tank should be reheated instead of cooling (N1), the pump must pay for it.
- Carry: R12-ONE-ENGINE

**F2. A directly fed slab beside radiators loses the bent emitter law (B4).** `valve_store.py:943`: `if not p.nzone_active and not p.slab_fed_direct and house_emitters(p).bend`.
- House: two zones, one slab fed around the valve, radiators in the other circuit, emitter evidence learned. Without evidence, or without radiators, the flow equals a5b4956115 to 4e-15 K.
- Number, full evidence, the flow asked to hold 21 C, and what it holds by a5b4956115's law:

| emitters up/down | outdoor | a5b4956115 | head | head holds |
|---|---|---|---|---|
| radiators/floor | -15 | 39.73 | 39.20 | 20.65 |
| radiators/floor | -5 | 34.51 | 33.85 | 20.57 |
| radiators/floor | 5 | 29.13 | 28.50 | 20.60 |
| floor/radiators | -15 | 42.59 | 41.84 | 20.52 |
| floor/radiators | -5 | 36.77 | 35.71 | 20.34 |
| floor/radiators | 5 | 30.67 | 29.58 | 20.33 |

- The plan hides it: planned K.h under 20 C is the same within 0.1. What is off is the valve curve.
- See it: `harness/direct_rooms.py <tree> asis`.
- Smallest repair: delete `not p.slab_fed_direct and `. In memory (`direct_rooms.py <head> bent`) all six flows then equal a5b4956115 to two decimals.
- Carry: R12-OWNER-EMITTER-P3

**F3. `tests/features_model.py` fails 16 checks that do not fail at a5b4956115, then stops (B3 is not closed).** Line 15852 calls `coordinator._replay_step`, which this head does not have; 9 `R.check` calls after it never run. a5b4956115 fails 6 other checks and stops earlier, at :14588, so the two checks beyond that line (the `dhw_setpoint` allowlist and `tank_levels`) have no base result.
- Five of the 16 are F1. One group is a second physical fault, `sysid.py:271-279` (`_held_groups`, the branch without a valve; read in the code, the figures are the tests'): it sends all of a zone's heat through the slab, although radiators beside the floor give theirs to the air.
  - House: no valve, radiators and floor heating in the same zone.
  - Number: the start state for identification has the slab 0.97 K off and the room drifts 0.08 K; radiators on both floors drift 0.012 K, and up to 0.045 K on one floor.
- The other causes were not traced: the ceiling's limits read 0 times instead of once (2 checks), `no derate takes no factor`, a reader of the one slab outside the list, #4929/#4930 (slab seed from the return sensor), the options-edit census, and the two beyond :14588. Some may be tests that need moving, not faults.
- See it: `PYTHONPATH=tests/hastub python3 tests/features_model.py` (about 8 minutes here); the list is `out/features_model_fails_head.txt`.
- Smallest repair: F1; in `_held_groups` split each zone's heat over its circuits as the branch with a valve does; bind the moved name at :15852; then settle each remaining check on its own.
- Carry: R12-ONE-ENGINE

## Notes

- **N1. A mixed ("uniform") store plans its disinfection too short.** `dhw_planner.py:493-496`: the ramp that places the cycle puts the whole charge into the upper part, but only `1 - combi_charge_below` of it goes there. With the cycle due, 60 C allowed and 46 C at the start (50 C in one row), no uniform plan of 7 reaches 60 C (warmest 55.9 to 56.5); a5b4956115 reaches it in 7 of 7, and the layered store reaches it here. **Hygiene holds:** re-planned every half hour, the tank is at 60 C after 2 plans at share 0.3 and 4 at 0.7. Only the plan's time and cost are wrong. Repair: scale the ramp's charge by the upper part's share. `uniform.py`, `why.py`.
  Carry: R12-OWNER-COMBI-LAYERED
- **N2. With a store maximum under 60 C the owner is told the wrong reason.** The cycle now ends at the maximum, but `running_cycle.judge` knows only the pump's outlet limit (`legionella.py:568`). A tank stopped at 55 by the store maximum is reported as "the heat pump stopped", with the advice to check the pump. An entered outlet limit of 55 gets the right text. `notice.py`, on the judge alone.
  Carry: R12-OWNER-COMBI-LAYERED

## What held

1. **B1, the store maximum: closed.** All four forms (unasked, layered, uniform, tank in tank) at maxima 50, 55, 58, 62 and 70, and at an outlet limit of 55: the plan is never over the limit and the written set-point equals it. At 62 and 70 the cycle reaches 60 C, but for the uniform plan (N1). `forms.py`.
2. **Valve law against main.** `valve_store.py` and `emitters.py` were compared function by function. `_bent_curve` differs in text (10 passes, no convergence stop) but gives the same flow to 8e-5 K on 20,000 random houses. F2 is the one correction of main I found lost in the valve law. `pump_heat_stop_c`, main's stop for a combi store's space heat, is gone too: the lower layer is now a part of its own, held to the store maximum. I read that as intended.
3. **The known live installation: better.** Lives in a plant that takes nothing from the tree, 24 h first and 24 h counted, a plan every half hour, end heat counted. Head is seeded as the product does it with one probe: the lower layer from the previous plan.

| outdoor, price | version | cost | K.h tap under 45 | rooms, C | warmest store |
|---|---|---|---|---|---|
| -10, typical | v11.2.0 | 63.0 | 0.19 | 20.8-21.4 | 47.4 |
| -10, typical | v11.3.5 | 65.0 | 0 | 20.8-21.2 | 49.9 |
| -10, typical | head | 40.1 | 0 | 20.4-21.1 | 50.4 |
| 7, typical | v11.2.0 | 31.1 | 0.38 | 21.0-21.6 | 48.9 |
| 7, typical | v11.3.5 | 26.3 | 0 | 21.0-21.4 | 48.7 |
| 7, typical | head | 13.5 | 0 | 20.1-20.9 | 50.2 |
| -10, moderate | v11.2.0 | 60.1 | 0.28 | from 20.4 | 45.8 |
| -10, moderate | head | 48.8 | 0 | 20.3-21.0 | 50.8 |

   The limit is 70 C and the lowest room allowed is 20 C. Head runs the rooms 0.2 to 0.7 K cooler, so part of the saving is that. With two probes: 43.8 at -10 and 15.5 at 7, no tap miss, rooms from 20.2 C. Null, separate tanks at 7 C: 11.8 at head, 11.8 at a5b4956115, 12.0 at v11.2.0.
4. **Balance, direct group, ceiling, return.**
   - Behind a valve the balance closes to 0.011 kWh a step and 0.15 kWh a day on 16 cases, two real floors and a direct slab among them. A planted leak of 0.05 kW shows as 1.1 to 1.35 kWh. Without a valve: F1.
   - Small directly fed group: no room over 21.4 C. In a life at -10 C (two zones, direct group): 41.4 against 66.7 at a5b4956115, rooms 19.7 to 21.7 C, no hour of the day under 20.
   - No plan and no life went over 23 C.
   - Return after 60 h away: 19.9 C at the hour of return for separate tanks and combi, 19.3 to 19.7 C for radiators; a5b4956115 gives the same within 0.1 K. The combi house now does set back, to 16.2 C, where a5b4956115 stayed at 20.8.
5. **The prepared step.** Equal to the full engine to 4e-14 K: 13 houses with and without evidence, six step patterns from 5 minutes to 2 hours, random weather, power and valve target. That is why F1 is in both. Learned heat loss is within 0.33 % of 2ac50c3b08 and equals round 1's head. One fit takes 1.2 to 1.9 times the CPU, against 18 to 25 before.
   - Solve time against 2ac50c3b08 on 12 houses: 0.88 of the total, median 1.13. Three houses are over 1.5 (1.54 to 1.58), all of them plans of a second or less.
6. **Null without a combi store.** 82 houses: the hot-water plan is identical on all. Cost moves -0.75 to +1.41 %; radiators without a valve -0.53 %; rooms by at most 0.14 K. None is bit-identical, for the reason round 1 gave (the time stepping).

## Not covered

- The other reviewer's files, the options pages, cooling, and mutation of the code.
- The whole gate. `physics_metamorphic.py` and `features_model.py` were run; `guard_pins.py` was not.
- Lives: one day per row and one price seed. v11.3.5 was not run on the moderate price. The uniform and tank-in-tank stores were not lived.
- F2 was measured at the valve curve and in the plan, not in a life.
- My first lives of head gave the lower layer the top probe's reading, which this head does not do. They showed rooms down to 19.3 C, are void, and are not published.
- `sys_compare.txt` compares stepped and batched rollouts at head only.
- `carry_audit.py` and the archscore pair were not run.
