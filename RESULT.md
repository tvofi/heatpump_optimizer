Fix review: request_changes 76e327108faa18d0a8063f07b1a59e74af4ae56b class-open: a heating boost over a hot-water quarter, and a landed level under the pump's floor

**The branch moved during this review**, to fb379d2f48a8d8085ce5b33bb015c8cd2990f8d5, which descends from the reviewed commit. This verdict and its numbers are for 76e32710. Only quick checks were run at the new head: B1 reads 55 °C again in the direct probe; B2's probe of `landed` finds no case under the floor, its closed loop was not re-run; **B3 and the `features_cycle.py` half of B4 still fail there**. Its new production code (`duty_switch.carried`, `kept_at`, the lowest-charge rule) has not been reviewed.

Round 2, the difference from 20957512 only, and point 4b (#5079) as the orchestrator's note adds it. Merge base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Simulated houses with real solves; no real pump or Home Assistant. Round 1's own harness is not on its ref, so its findings were re-run with the branch's `dev/audit/harnesses/late_plan_closed_loop.py` on all three trees, plus scripts of the reviewer's. Neither is the finder's.

## Blocking

**B1. A person's heating boost in a hot-water quarter is written at the lowest heating set-point.**
`flow_anchor.asked_kw` replaces a 0 kW level by the band's lowest whenever the plan step is hot water alone. It is not told of a boost. Where the set-point entity's maximum reads above 70 °C or does not read, a boost has no ceiling of its own and follows the planned level, which is 0 kW there.

| Repository's own boost fixture, hot-water step, one pass | Merge base | Here |
|---|---|---|
| maximum 75 °C | 55 °C | **35 °C** |
| no maximum | 55 °C | **35 °C** |
| return set-point, maximum 75 °C | 55 °C | **30 °C** |
| maximum 60 °C (null) | 60 °C | 60 °C |

- The boost switch and the global boost mode give the same numbers. Steps planned as heating are equal on both trees.
- The docstring says a boost keeps the ceiling; that holds over an idle plan only. The new check passes a boost's level as 5 kW, which these installs never get.
- Asked: a live boost keeps the set-point it has on the merge base, with a check on an entity without a usable maximum.
Carry: #5079

**B2. A plan that lands inside a quarter can stop a running compressor.**
`solve_lead.landed` sets heating for the rest of the quarter to (booked mean - what already ran) / share left, clipped at 0 and with no regard to the pump's floor. The pump control reads a level under the plan's floor as off. Example, floor 1.0 kW, 1.5 kW running, 1.0 kW booked, 53 % of the quarter over: 0.44 kW is published, and the pump is off until the next quarter.

House with levels held to the floor, five timings of slow solves (3 to 10 min), 6 h each, no cold tank:

| | Merge base | Here | Here, heating left at its booked mean |
|---|---|---|---|
| Minutes with heating booked under the floor | 0 | **45** | 0 |
| Compressor stops | 2 | **14** | 8 |
| of them 10 minutes or shorter | 0 | **14** | 6 |

- The lowering causes all the minutes under the floor and about half of the extra stops. The cause of the other 6 stops was not isolated.
- Asked: a leg the plan books as running is not published at a level the control will not run, and the closed loop is shown for a floor-held house by its compressor stops.
Carry: #5065

**B3. Two new type errors, where the repository's count may not grow.**
`tests/typing_ruler.py` measures 31 errors here, 29 at round 1's head and 29 on the merge base, in the same box. The 29 are the same on both of those and lie in files this branch does not touch. The two new ones are `no-any-return` in `solve_lead.py`, line 34 (`steps_over`) and line 70 (`_top`): each returns an untyped numpy result from a function declared to return an array. By the pinned count of 0 this turns the check red by itself.
Carry: #5065

**B4. Three gate scripts that the branch itself turns red.**
- `tests/features_cycle.py`: "order: one plain run causes its effects in the one order, cut by the solving optimizer" fails and the script ends there with a KeyError, so its later checks do not run. All 105 checks pass at round 1's head and on the merge base. The fixture's record has `limits=None`, and the pipeline's new call `solve_lead.landed(result, record.inputs.limits, optimizer)` reads `limits.held_kw`; the run ends as `solve_failed`.
- `tests/features_plan.py`: 1 of 703 fails, "#3529 m3/m8". It expects that an 8-minute rest of a hot-water step is not entered; the rule of #5079 enters it. Either the expectation is stale or the rule goes too far for a leg read from the pump's own duty signal: the fixer says which, and the check follows.
- `tests/doc_claims.py`: 1 of 493 fails, the comment ratchet: a sentence over 40 words in `duty_switch.py` (3 to 4), "Its whole length from ``start``". All 493 pass on the merge base.
Carry: #5079

## Round 1's findings

1. **B1 (capped charge stopped by every slow plan): settled.** Fuse at 2.1 kW, 8-minute solves, a plan every 15 minutes, asked at the quarter's start: minutes under 45 °C round 1 97, here 35, merge base 18; hot-water starts 15, here 4, base 4; K min short 83.2, here 22.7, base 20.9. Shape round 1 did not use, a 7 A fuse: 240 min and 16 starts at round 1's head, here 41 and 3, base 24 and 3. 14-minute solves, 2.1 kW, plan 15 min after the last: here 27 to 28 min, base 28 to 64.
2. **B2 (no fuse armed in the test): settled.** The key is `main_fuse_amperes`, and five houses with a charge well under 2.5 kW are checked.
3. **B3 (no test when the pipeline holds to no plan): settled.** The same mutant now fails "a charge a fuse makes small is still a charge".

## The points

- **Null controls.** Eight houses at 20-second solves, five plans each (one zone, two zones, no hot water, commanded valve, hand-set valve, floor-held, fuse, fuse with two zones): schedules, tank temperatures and costs equal to the merge base to the last digit.
- **Point 4b, #5079, the fault.** Plan every 15 min, 18 s solves, minutes to the first hot water, tank cold at minute 2 / 5 / 8 / 13. Shortest run 15: base 60 / 60 / 30 / 60, here 15 / 15 / 15 / 15. Shortest run 10: base 15 / 15 / 60 / 30, here 15 / 0 / 0 / 0. 5-minute solves, shortest 10 and 15: base 33 to 65, here 5 to 20. The issue's 61 minutes is matched by 60; its 38 at 10 minutes was not re-derived (60 here).
  The branch's harness, a plan every 5 minutes, solves of 1 s, 18 s and 5 min: worst row at 10 and 15 is 65 on the base and 11 here. A shortest run of 30 is outside the option's 0 to 15, and its rows equal those of 10.
- **Point 4b, heating after hot water.** It never ran shorter than its minimum between two hot-water runs on either tree.
- **Point 4b, the other side.** Shortest run 10 and 15, 16 runs of 2 h: compressor starts from standstill 6 here, 4 on the base. Mode legs, idle counted in as the documentation does, keep their minimum on both. Hot water with power on ended under its minimum in 5 of 16 runs here (1, 4, 7, 7 and 13 minutes) and in none on the base: see the notes.
- **Tests.** 13 mutants of the reviewer's: 12 fail `guard_pins.py` or the changed sections, 1 survives (notes).
- **Merges.** Clean with main e91184b5e62b and with buffer-rate 9ab077303b3c, emitter-jump a5fa9adf3dba, floor-reason 788116a2e0b9 and setpoint-climb 7f89ac97338a.
- **BODY.md** is not there for this head, so nothing was checked against it. VERSION, manifest, notes and goldens are untouched.

## Notes

- Note: behaviour: a hot-water run entered in the last minutes of its quarter stops when the next plan makes the following quarter idle, down to 1 minute with power. `docs/configuration.md` now says the shortest length carries such a leg into the next step; before an idle step that is true of the mode, not of the charge.
  Carry: #5079
- Note: behaviour: with the shortest run at 0 and 5-minute solves, a tank cold at minute 2 gets hot water after 20 minutes against 5 on the base.
  Carry: #5065
- Note: tests: `ctx.off_or_held(forced_off)` put back to `forced_off` in `dhw_charges.ship_charges` is caught by neither script.
  Carry: #5065
- Note: behaviour: round 1's what-if note (a what-if is solved without the hold) was not looked at again.
  Carry: #5065

## Gate and mutation table

- Scoped gate against the merge base: `MODE: SCOPED -- 41 script(s) run, 4 scoped out`, 6 reported failed. Four are the branch's: `features_plan.py`, `features_cycle.py`, `doc_claims.py` (B4) and `typing_ruler.py` (B3; it also fails on the merge base in this box, with the 29).
- The other two, `stress.py` and `harness_headers.py`, ended after 0 seconds without running; the reason was not established. Run on their own at this commit both pass, 139 and 123 checks.
- Goldens: 57 scenarios, no unclaimed drift, no stale fixture. `structure.py` passes.
- `mutation_table.py --scope changed --max 0` passes with an empty pool: 0 unpinned sites, no mutant run. The evidence for the tests is the reviewer's 13.
- The red history of the commits was not read here.
