Prework: 1 now, 3 plan, 5 low

# prework-r13-learner-and-scope: #4750 and #4749

Base: main 9fdad610b6. Patch: `refs/heads/handoff-wip/prework-r13-learner-and-scope`, one commit, 65651c194e.
Six of the seven member issues are repaired on main; #4662 is repaired in part (row 4). The walk found one live fault to repair now and three for the plan.

| # | Sort | Fault | Seam | What a user sees | Set-ups, how often | Measured (null control) |
|---|---|---|---|---|---|---|
| 1 | NOW | Hot water restarts on the rooms' recovery time, not the tank's own | `away.solve_bands`, `away.resolve`, `coordinator._resolve_away` | Lukewarm water on coming home | Separate tank or combi store, a house still warm (mostly summer), small pump or large tank; each such return with a stated time | Set minimum 45 C. 2 kW and 200 l: 39.9 C at the return; 2 kW and 300 l: 33.9; 1.5 kW and 300 l: 30.9. Nulls: nobody away, 1.5 kW and 300 l: 54.8; 5 kW and 200 l: 55.0; winter, 2 kW: 55.0 |
| 2 | PLAN | After an absence the rooms are only brought to the lowest allowed temperature | `away._planned_end`, `away._planned_fields`, the comfort term of the solve | A cooler house on coming home | One zone measured; any heating season return inside the plan | 19.36 C at the return, comfort 21, minimum 19; 20.06 four hours later. Same house with someone home: 20.59 |
| 3 | PLAN | The learned heat loss absorbs internal gains the model does not know | `thermal_learning._async_learn_house`, `fabric_learning.fold_house_heat_loss_step`, `DEFAULT_INTERNAL_GAINS_LEARNING_ENABLED` | A plan that thinks the house holds heat better than it does | Every install with gains learning off whose gains are not 0.3 kW, all the time | True gain 0.8 kW, day 45: loss 8.8 % low. Nulls: true gain 0.3: 0.3 % low; learning on, gain 0.8: +0.04 % |
| 4 | PLAN | Rest of #4662: an interval's draw is taken as constant, so a draw that follows the price is booked at the interval's mean price | `ledger.interval_parts`, `coordinator._accumulate_energy` | Cost a little too high, so savings a little too low | Update interval longer than a price step or across its edges (30 minutes is the default) | Synthetic draw, 3 kW in cheap quarters and 0.5 kW else: booked 1.7 % too high on average, up to 4.3 %, 15 of 16 cells. Null, constant 2 kW: 0 of 16 |
| 5 | LOW | A holiday that starts tomorrow is unknown until midnight (`away._holiday_days` reads a calendar only while it is on) | | | | 0.36 K cooler at 07:00 than when known the evening before |
| 6 | LOW | A zone set to zero loss drops its measured loss (`zone_groups.reanchor_zone_losses`) | | | | 0.20 against 0.30 kW/K; with 0.05 in place of 0.0 it stays 0.30. The two-zone form does not accept 0 (0.001 is its least); whether a zone group can hold 0 was not traced |
| 7 | LOW | One day type of hot-water habits for the whole plan (`coordinator._dhw_plan_fields`) | | | | Sunday to Monday: Monday's lowest tank 46.07 C as shipped, 45.99 with a day type per hour; no harm |
| 8 | LOW | The savings back-fill weighs weekend hours with weekday comfort (`scenario_savings._thermostat_weight`) | | A slightly wrong past-month figure | | Read in the code, not run |
| 9 | LOW | The recovery estimate holds the present outdoor temperature for the whole ramp (`coordinator._recovery_off_loop`) | | | Matters only for a return beyond the plan | Read in the code, not run |

## Row 1, NOW: merge now

- **Repair.** `tank_recovery_hours` works out the tank's reheat at full power; `with_tank_recovery` starts the hot water that long, plus the existing hour of margin, before the return. The rooms' rule is untouched. About 30 lines in `away.py`, one changed line in the coordinator, no budget raised.
- **After it.** 2 kW and 200 l: 54.3 C at the return; 1.5 kW and 300 l: 48.9 C. The winter case is the same before and after.
- **Mutation proof.** Eight mutants, among them the wiring in the coordinator taken out. Each fails at least one check. The guard for a tank already hot survived at first; a check was added and it now fails.
- **Other set-ups.** Reheat estimated for one and two zones, combi stores of 270 and 1000 l, a wood tank with coil, no hot water and a pump of 0 kW: 0 to 9 h, capped at 24 h. Only separate-tank houses ran in the closed loop.
- **Seam and rework.** The patch sits in `away.py` and one call in `coordinator._resolve_away`. R12-SIMPLIFY-P11 lists `away.py`, R12-LEDGERED-SURVIVORS owes mutation sites there, and R12-OWNER-COMBI-LAYERED may change how a combi store's reheat is worked out. The objective function work does not touch it: the patch changes when the hot-water minimum applies, not what it costs. My estimate is at most 10 to 15 lines moved or rewritten; the checks and the reproducer survive.
- **Second attack.** A planner could fold the rule into a general "reach this by then" for rooms and tank (row 2). That would absorb these lines, not reverse the behaviour.
- **Tests.** The scoped gate names 34 scripts for this patch. Each passed on the final commit, run one by one, `env_drift.py --all origin/main` among them. The patch merges cleanly into main 112bd310b5; the scripts were not run there.

## Row 2, PLAN: the rooms at the return

- **Cause, as far as measured.** Since 0b086f51ce the plan ends the setback one hour before the return and buys the heat in cheap hours. Before that hour only the setback is asked for, after it the minimum is the floor. The plan itself promises 19.35 C with 58 of 80 kWh used, so it is not short of power. This is intended trading by the solve, which is why it is not a hotfix.
- **Options.**
  1. The band from the start of the recovery, as before that commit: 20.64 C at the return, 3.37 dearer over the 20 h (44.34 against 40.97 in price units), 2.1 kWh more.
  2. A floor at the return at the level the house holds when occupied, the hours before it left free. Keeps the cheap hours; not measured. My recommendation.
  3. Leave it and say in the text that the house returns at its lowest allowed temperature. No cost, no gain.
- **Order.** With or after R12-SEAM-solver-objective, since the comfort weight decides the size of the shortfall. Before R12-SIMPLIFY-P11 rewrites `away.py`.
- **Harness.** `harness/away_room_return.py shipped | ramp | home`.

## Row 3, PLAN: gains absorbed by the heat loss

- The repair of #4667 and #4668 works only where gains learning is on, and it is off by default. Off, the model holds 0.3 kW and there is no setting for it.
- **Options.** Turn the learning on by default (the joint fit reads the loss to +0.04 % here); or keep it off and fit the gain for the loss alone; or add a setting for the gain. The first is the least code, but it changes every install and needs the combination matrix first. My recommendation is the first, behind that matrix.
- The cost in comfort or money was not measured. The two errors cancel near the average outdoor temperature and grow away from it.
- **Order.** Independent of the solver groups; before R12-ONE-ENGINE, which lists `learner_progress.py` and `zone_learning.py`.
- **Harness.** `harness/members/gains_off.py off|on <true gain>`.

## Row 4, PLAN: money inside one interval

- The price, fee and month are now split at their edges; the draw is not. One mean reading of the interval is spread evenly over the pieces.
- **Options.** Share the energy over the pieces by the plan's own steps, scaled to the meter: no new reading, wrong where the pump ignores the plan. Or read the meter at each price edge: exact, one more read per quarter hour. Or keep it and state the error. My recommendation is the first; not measured.
- **Order.** No roster group I found owns the settlement in round 13. It is separate from the solver work.
- **Harness.** `harness/members/price_settle.py`.

## The seven members at main

| Issue | Repaired by | Read here |
|---|---|---|
| #4670 | #4845 | Every censored arm keeps 6.0 kW; the honest arm learns 5.0 |
| #4667 | #4812 | Learning on, day 45: loss +0.04 %, gains +0.001 kW. Learning off is row 3 |
| #4668 | #4812 | Gains error +0.019 kW at the 0.05 C noise the issue names, was +0.142 |
| #4430 | #4857 | Economy and open window at away 10 C: +0.000 K against auto; at 18 C they lower the room by 0.32 and 0.23 K, as they should. Night bound 15.00. At comfort weight 1 five steps still read below 15, lowest 14.90, the priced floor's slack. |
| #4438 | #4857 | The return's comfort is now the target. The shortfall it was measured by is row 2 |
| #4662 | #4919 | In part: 0 of 16 constant-draw cells off, 15 of 16 with a draw that follows the price (row 4) |
| #4665 | #4918 | 0 steps off, was 10 |

## Not judged

- Carried defects outside these two classes, checked by reading only: a combi store with a buffer probe alone never sees an unplanned charge (`heat_energy.unplanned_charge` needs a tank reading); a finished charge that reads as running without a duty report; the learned lower-floor ratio not read by the group engine; zone groups behind a throttling valve. They belong to the groups that carry them.
- The walk was a search of the learner folds and of the places that read a time, price or comfort at one instant, then a reading of the likely ones. It was not a line-by-line reading of all modules: `external_heat.py`, `price_model.py`, `drift.py` and `battery.py` were searched, not read.
- No point of security or privacy was found.

## Harnesses

Run from a tree's root with `PYTHONPATH=tests/hastub:custom_components:tests`. `harness/members/` holds the finders' harnesses as ported to main; they import helpers from their own folders, so lay them over the finders' refs (`r12pre/find/D2-k3`, `D17-k1`, `D17-k2`).
