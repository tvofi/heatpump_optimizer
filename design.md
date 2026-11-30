# R11-DHW-CANDIDATE-STAGE: the measurement first. Two findings do not reproduce, two need a second owner, and nothing is built in production

Designer seat, round 1. Base, code read and `origin/main`: 39c91a61a1e0369ca897c03a7934433ffcdc4196 (`VERSION` 10.1.12). No predecessor: R11-OUTSIDE-HONEST-DHW-RUNS merged as pull request 3805 (274078eab0). Its approved note (design/R11-OUTSIDE-HONEST-DHW-RUNS ce85b10049, verdict 53b01494c8) routed carries 20 and 22 here. The carries rest on outside pull request 3529 by Bankaifan, read as data at 1f9daef4d9 (`git fetch origin refs/pull/3529/head`); the settle, the tail and the figures quoted as theirs are the contributor's, with thanks. One Linux box: `/opt/hpo/venv-ci`, `OPENBLAS_CORETYPE=Haswell`, `PYTHONPATH=tests/hastub:custom_components:tests`. The three spikes change no production line. They are not on this ref, because `bus.sh push-design` carries one file; each is described below by what it calls, which is enough to rebuild it.

## Measurement at the base (the brief's first step)

**(a) Carry 20, the settle and unengaged combi double heating.** Spike s_refused runs the combi fixture of `dev/audit/harnesses/r11_honest_dhw_runs.py`'s `combi` arm under three arms: a start priced (0.5), cannot duty-cycle, and unengaged. Each arm runs with the default exchange rounds and with `_COMBI_EXCHANGE_ROUNDS` at 0, which is the null. It replays the last `simulate_trajectory_with_dhw` call whose arrays equal the published pair. During the replay it wraps `ThermalModel.simulate_step` and sums `_step_buffer_refused` times dt after each step. On a combi install the store is the buffer node (`thermal_model.py:4918`, `buffer_exo_kw=exo_i`), so the kWh the walk refuses at the store's limit is booked on that ledger and not on the separate tank's.

| arm | rounds | refused kWh | combined steps under the floor | space kWh | hot-water kWh | worst gap K |
|---|---|---|---|---|---|---|
| start priced | default / 0 | 0.000 / 0.000 | 0 / 0 | 14.82 / 14.82 | 30.42 / 4.76 | -0.983 / 27.997 |
| cannot duty-cycle | default / 0 | 0.000 / 0.000 | 0 / 0 | 14.83 / 14.83 | 30.42 / 4.74 | -1.011 / 27.960 |
| unengaged | default / 0 | 0.000 / 0.000 | 0 / 11 | 14.84 / 14.84 | 30.42 / 5.34 | -1.008 / 29.452 |

Instrument control: the same replay with hot water at p_max on every step refuses 112.09, 112.22 and 112.15 kWh, so the ledger is live. A first cut read `store_step`'s refused term. That term is the separate tank's, and it printed 0 under the control as well, so that cut was discarded. **Carry 20 does not reproduce.** The walk refuses no heat engaged or unengaged, and at the default rounds no arm ships a combined step under the floor. The carry's "the unengaged one ships 1" now reads 0; only the null ships them (11). The contributor's 14.5 to 12.2 kWh comes from one install and is a different quantity: space heat a trim removes. Nothing here measures that quantity at its limit, and the brief's metric is the refused heat.

**(b) Carry 22, two descents against each arm alone.** Spike s_scan calls `_switch_solve` from `dev/audit/harnesses/r11_honest_starts_runs.py`. That is the duty-switch solve the repair's scan used; at -4 degC it prints the 35.8049 that `descents` prints. Settings: price phase 30, outdoor mean -8 to 4 degC, arms both, operand and unpriced. The null is the empty pair, which must give one plan across the arms. The repair's two figures reproduce exactly: at -2 degC at this base `both 31.4801, operand 31.4193`, and at -6 degC on the tree before pull request 3805 (908956ba3c) `both 43.2343, operand 42.8717`.

| install, tree | days where both scores above its better arm (> 1e-4) | largest excess | null days that differ |
|---|---|---|---|
| duty-cycle, base | 2 of 13 (-3, -2 degC) | 0.0608 | 0 of 13 |
| modulating clamped, base | 6 of 13 | 0.1018 | 0 of 13 |
| duty-cycle, before 3805 | 4 of 13 | 0.3626 | 0 of 13 |

Where the excess arises: `r11_honest_starts_runs.py stage 1 0` at the base looked at 21 engaged stage calls with two relaxed plans. Against the first plan alone, 10 scored below, 11 equal and **0 above** (rc 0). So the candidate stage ships the lower plan on every call. **Carry 22 reproduces, but not in this seam.** The excess enters through what later calls are handed: the hot-water re-plans and `HeatPumpOptimizer._co_optimize` (`optimizer.py:4096`) after the first space solve. That is the non-convex path the block's own comment names (tests/features.py:99189 "stages after the commit move it").

**(c) Carry 21, the clamped tail.** `r11_honest_dhw_runs.py tail` at the base gives the combined draw's start count as 5.00 with the tail allowed and with it refused, on all three installs and the combi fixture. **That reproduces: the tail saves no start in 4 of 4 cells.** On the modulating clamped install the allowed tail ships raised to the floor: energy 26.23 against 26.04 kWh, worst gap -0.221 against 0.881 K. The planner's tail costs energy once the projection raises it.

**(d) Carry 3, #3849 case 6.** Spike s_gap uses the same house made on/off (`clamp_planned_levels`, which `declared_modulation` maps `on_off` to) at the reporter's 0.53 kW floor and cycling cost 1.0, at outdoor -4 to 6 degC in steps of 2. Per day it counts maximal runs of one or two off steps in the published space plus hot-water draw (at or under 0.1 kW), each between steps above it. Over those 6 days it ships **0** pauses of one or two steps between running steps. The null, cycling cost 0 on the same days, ships 6 such pauses on 5 days, so the detector reads them where no start is priced. Case 6 does not reproduce on this synthetic install at v10.1.12. The reporter's house is not in the tree and was on v10.1.1, before pull request 3805 committed hot water as runs.

## Owning seam, and the two stops

The candidate stage in `custom_components/heatpump_optimizer/optimizer.py` (`_relaxed_plans`, `_descent_pair`, `_commit_runs`, `_run_plans`) and the last lines of `_combi_flux_exchange`. `dhw_planner.py` and `dhw_charges.py` are callers only. `tests/seam_map.json` maps coordinator units only, so it needs no entry.

- **Carry 22: design finding, report and stop.** The per-call choice is already the minimum (0 of 21 above). No shape in this seam can lower the final objective. Keeping each descent's pair through the hot-water re-plans and judging at the end belongs to `_co_optimize` and `_better_objective`, a second owner. It would also double that path's solves on a Raspberry-Pi-class target (`D9.md`). The `_commit_runs` docstring (`optimizer.py:692` "one more relaxed") reads true per call, and the existing check "a solve that prices a stop commits both descents and ships the lower" pins it per call. No restatement is owed.
- **Carry 21: design finding, report and stop.** `project_planned_levels` lives in `thermal_model.py:1698`, not `optimizer.py`. Its contract is "A value in (0, p_min) ... a switch-plus-setpoint surface delivers as p_min". A tail that ships under the floor on a clamped install would therefore change that function, and it would need a write surface that ends a run inside a step. Neither is in this seam. Without both, the plan would publish energy the pump does not deliver. The pinned checks it would move, all in tests/features.py's R10-DUTY-SWITCH-PLANNER-PRICE block:
  - tests/features.py:98132 "fixed-speed: every shipped total is 0 or p_max". A tail is a total in (0, p_max).
  - tests/features.py:97672 "no charged step ships heating under the" floor, and tests/features.py:97696 "heating shipped under p_min beside hot". Both read sub-floor levels on a clamped install.
  - tests/features.py:98640 "the predicted cost is the energy of the delivered". On a clamped install, a tail's shipped level and its delivered draw differ.

  The measurement gives no start to buy with that change (0 of 4 cells). The owner's ruling to build it is recorded as `pending owner confirmation` against this stop.

## Shape

None in production. Every arm is either unreproduced (20 and case 6) or stopped on a second owner (21 and 22). A shape the measurement does not show is owed is not built.

## Alternatives

- **Settle pass (the contributor's, as written at 1f9daef4d9):** it trims space runs against the exchange's last hot-water plan. It lost because the walk refuses 0 kWh in every arm, so the trim would remove heat the store accepts, and its keep-rule would be checked against a limit no plan reaches.
- **Carry 22, the final pick in this seam (both descents run through `_co_optimize`):** it lost on call count, two full co-optimisations per solve, and on state ownership, because the pair being compared is the co-optimiser's.
- **Carry 21, raise the tail in the projection (today):** this is today's code, measured above: +0.19 kWh and no start saved.

## Sibling sites

`git grep -n "_relaxed_plans(\|_commit_runs(\|_combi_flux_exchange(" 39c91a61a1 -- custom_components` finds these call sites: `optimizer.py:5118` and `optimizer.py:5119` (the space solve), `optimizer.py:5690` (`_commit_runs`) and `optimizer.py:4140` (the exchange). None changes. `git grep -n "project_planned_levels(" 39c91a61a1 -- custom_components` finds `optimizer.py:158`, `:190`, `:344` and `:620`. All of them are callers of the `thermal_model.py` owner in the carry 21 stop.

## Evidence plan, if the orchestrator dispatches an instrument-only fixer

There is no failing test, because nothing is built. The measurements land as harness arms, so the record can be re-run:
1. An arm of `dev/audit/harnesses/r10_combi_tank.py`, as the brief names it: s_refused's table with its p_max control. It exits 1 if the control refuses nothing.
2. An arm of `dev/audit/harnesses/r11_honest_starts_runs.py` with s_scan's scan and its empty-pair null. It exits 1 on a null day that differs.
3. s_gap as a mode of the same harness, with its cycling-cost-0 null.

No golden moves and no claim line is owed. Mutation proof: delete each arm's control or null branch, and the arm's exit must change.

## Hot files, position, carries

After: none. Hot only if the instrument fixer dispatches: the two harnesses and `tests/closures.json`. Carries received: 20, 21 and 22 (carry 0, 1 and 2 of the payload) and #3849 case 6 (carry 3).

## Decisions routed

- decision: orchestrator. Carry 20 closes on (a): 0 kWh refused in all six cells, with the control at 112 kWh.
- decision: orchestrator. Carry 22 routes to the co-optimisation seam (`HeatPumpOptimizer._co_optimize`): 2 of 13 duty-cycle days and 6 of 13 modulating-clamped days score above their better arm, against 0 of 21 stage calls above.
- decision: owner. Carry 21: the owner's ruling is pending owner confirmation against the second-owner stop (`thermal_model.py` and the write surface), with the 0-of-4 start figure.
- decision: orchestrator. Carry 3 (#3849 case 6) closes on (d) for this install. A replay of the reporter's own house needs a bundle that the tree does not hold.

## Notes for the fixer

- `r10_combi_tank.py exchange` prints `exchange_rounds=0` at the base, where the `combi` arm counts 4 rounds. Since pull request 3805 the rounds build on a second planner, so the counter that wraps `planner_._build_dhw_requirements` sees none of them, and its null prints the same 0. The count needs a counter on the rounds' own planner. Carry: R11-DHW-CANDIDATE-STAGE (item n1)
- The combi store's refused heat is `_step_buffer_refused`, not `store_step`'s refused term. That term read 0 even under the p_max control. Carry: R11-DHW-CANDIDATE-STAGE (item n2)
- Every figure here comes from one box and one kernel class. Before quoting a figure, re-run it under `tools/audit/seat/cloud-setup.sh --kernels`. Carry: R11-DHW-CANDIDATE-STAGE (item n3)
- Credit Bankaifan and pull request 3529 by name in every commit message and body. Carry: R11-DHW-CANDIDATE-STAGE (item n4)

Seat tokens: the harness reports none for this seat.
