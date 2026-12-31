# Re-verification, letter a (HEAD 9fdad610; BRIEF.md names 5f85c2f1)

Run from the repo root with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components python3 harnesses/a/<script>`.
Exit 1 = fault shows. Paths below are under custom_components/heatpump_optimizer/.

| id | status | guarding / faulty symbol | evidence | line |
|---|---|---|---|---|
| 4653 | REPAIRED (sibling LIVE: L1) | thermal_learning.py:1239 _fold_capacity; coordinator.py:6560 _capacity_caps | ran (dev/audit/harnesses/r12_capacity_envelope_roundtrip.py --cell winter_cold:auto: 0 violations, min_ratio 1.0000) | evidence and cap share one COP law |
| 4436 | REPAIRED | pump_arbiter.py:1788 _served -> 1388 _leased | ran s4436.py (DHW-only ends at minute 91; null room 21: no cap) | lease counts the served leg |
| 4437 | REPAIRED | away.py:482 solve_bands | ran s4437.py (away 0 kWh on 4 set-ups; home 3.35-4.21 kWh) | draws, learned target, margin zeroed |
| 4664 | REPAIRED | ledger.py:887 book_metered, :360 drawn; pv.py:160 paid_price | ran s4664.py | surplus kWh at export (forecast surplus, not measured) |
| 4661 | REPAIRED (minor sibling) | optimizer.py:3954 buffer_modelled(several_zones) | ran s4661.py (4 re-solves telescope; valved null too) | trajectory published, seed advances |
| 4571 | REPAIRED | ledger.py:972 build_savings_row | ran s4571.py | floor read on the published lines |
| 4649 | REPAIRED | thermal_model.py:2207 store_step (combi is now a separate DHW node) | ran s4649.py (min 10.00 C = floor) | old combi-buffer draw seam gone |
| 4655 | REPAIRED for space heat; mirror LIVE: L2 | duty_legs.py:382 unserved_heating, optimizer.py:770 _served_space | ran s4655_mirror.py, s4655_arbiter.py | hot-water share under 5 min still booked |
| 4656 | REPAIRED (minor sibling) | thermal_model.py:2348 heat_per_cop_kw beside_kw, :3594 level=sp+dw | ran s4656.py (scalar walk; batch twin read) | two-leg step derated at combined level |
| 4657 | REPAIRED (residual noted) | optimizer.py:5383, :5534 (heat_space = received) | ran s4657.py | both paths book the received draw |
| 4706 | REPAIRED | coordinator.py:3616, scenario_savings.py:468, sysid.py:421 | ran s4706.py | three seams use the part-load law |
| 4707 | REPAIRED | plan_slots.py:73 spend, :59 paid_prices | ran s4707.py | views = narrative = objective |

## L1: what-if and price tiles drop the fuse-guard and capacity-curve ceilings
- Seam: coordinator.py `_whatif_solve` (~8108-8140) builds `power_caps_extra` from the `power_cap_kw` override and silent mode only. The live `_solve_record` (coordinator.py:4055-4062) also applies `solve_record.fuse_caps` and `_capacity_caps`.
- Reproducer: s4653_whatif_caps.py (ask = target already in force). Fuse guard (10 A, 1 phase): live ceiling 2.3 kW, published 22.28, what-if 26.30, delta +4.02, peak 5.0 kW. `capacity`: ceiling 3.0 kW, 23.83 vs 26.30, delta +2.47. `null` (both off): delta 0.00. Card path and price-tile path (base=record) read the same.
- User sees: wrong cost delta, monthly delta, peak kW and comfort figures on the card and price tiles; a plan the fuse would not allow is priced. The published plan and pump commands are unaffected.
- Set-ups: fuse_guard_enabled or capacity_curve_enabled (both default off). Every what-if where the ceiling binds. Nothing upstream prevents it (ran through async_simulate).
- Fuse advisor: not checked (it passes its own power_cap_kw).
- Repair: capture the two ceilings on the loop into WhatIfSnapshot (or reuse the base record's) and compose them in `_whatif_solve` with quiet_windows.tighten_caps. coordinator.py plus whatif.py.

## L2: a hot-water share under 5 minutes is booked but never commanded (mirror of 4655)
- Seam: duty_legs.py `_split` (`to_space`) collapses the step to heating; `unserved_heating`/`serve_solved` (duty_legs.py:382-428) clear only unserved space heat, never unserved hot water.
- Reproducers: s4655_mirror.py (production solves): 1-4 steps per 24 h plan, 0.22-0.73 kWh electrical booked with no hot-water leg, 1.77 kWh over five cells; `null` (Observe, pump orders its own duties): 0. s4655_arbiter.py: space 5.38 + DHW 0.62 kW, Control writes only "Heating"; null DHW 3.0 kW writes "DHW (Hot Water)" then "Heating".
- User sees: the tank gets less heat than the plan's trajectory and cost say; the next solve re-reads the tank and can re-plan it. Low. Only Pump duty control = Control.
- tests/features_plan.py:~695 lists "a dropped hot-water share" as a null control, so the space-only scope was deliberate; the issue's suggested fix asked for the mirror.
- Arrival: ordinary plans, no bad input needed.
- Repair: extend the unserved/serve_solved rule to the hot-water draw (move it to a served step or clear it). Inside duty_legs.py plus the optimizer caller; the hot-water planner may need the bar.

## Siblings that still decide the fact differently (not counted as LIVE)
- 4657 (ran): published power_schedule, plan total_cost, slot costs and narrative price the shipped level; predicted_cost and the accuracy promise (coordinator.py:7215 received_schedule) price the received one. With a learned approach: 1.30 vs 0.86 (space), 2.10 vs 1.63 (with DHW), synthetic approach. Magnitude scales with the approach.
- 4656 (read): learner interval replay (thermal_learning.py:337 replay step, :878 space_power port) passes no level_kw, so a two-leg interval derates at the space draw alone. Opt-in derate only.
- 4661 (read): tank_memory.py:236 asks buffer_modelled(two_zone_enabled), the optimizer asks several_zones; zone groups without two floors get no buffer stand-in before the first plan.
- 4706 (read): optimizer.py:976 comfort shortfall = heat/COP without the part-load law (a shortfall figure, not a commanded draw).
- 4664: day score books at spot on purpose (comment at coordinator.py:7310).

## Checked, no divergence found
4436: _lead_mode writes without the lease, but an off pump resets the lease. 4437: card what-if while away is banded. 4571: scenario row passes its own lines. 4649: scalar walks all go through store_step.
