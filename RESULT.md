Prework: 4 now, 7 plan, 7 low

Classes: #3744 with #4732 (one fact decided twice, differently) and #4736 (a bad value let in).
Measured at origin/main 9fdad610. Main has since moved to f0bc7a27 with no change under `custom_components/`; the four patches merge onto it without conflict.
Patches: `refs/heads/handoff-wip/prework-r13-two-rules-and-bad-input`, four commits, one per NOW row. No pull request was opened.
Harnesses: `harnesses/README.md` lists each script, its fault and its control command.

## What was already repaired

Every one of the 42 member issues, 23 findings and 32 sweep instances of #3744 is repaired at the place it names, except one leftover of #4458 (row P5). Per-issue evidence, marked `ran` or `read`, is in the `REPORT.md` of `harnesses/a` to `harnesses/d`. The reported "what-if while away caps the mold floor too low" is repaired too: `whatif.py` `mold_cap_c`, coldest room 20.79 in both plans. The rows below are siblings nobody had named.

## NOW, in order of harm

| | N1 | N2 | N3 | N4 |
|---|---|---|---|---|
| Fault | A time window without a day, typed before a window with a day, is dropped on all seven days | An impossible heat, flow, pump-power or room-source reading is believed | The first setup's Hot water page, submitted as shown after a tank sensor was chosen, stores hot water as off | A target temperature that is not a number is accepted |
| Where | `dhw_schedule.py` `parse_weekly_windows` | `inputs.py` `read_power_kw`, `read_state_power_kw`, `read_flow_kg_s` | `config_flow.py` `async_step_dhw` | `coordinator.py` `async_set_target_temperature` |
| What a user sees | `06:00-08:00, weekend 09:00-10:00` gives Monday to Friday no hot-water window. A dropped silent or supply-off window lets the pump run when it was told not to | Far too little heating planned: 4.9 kWh against 56.1 (heat meter in kW that sends watts), 5.6 against 56.9 (one flow reading of 65535 L/min), 5.2 against 60.6 (room source stuck at 65535 W). One 65535 W pump reading books 32.8 kWh into the lifetime totals | Hot water is never planned although a tank sensor is set | The next plan is empty until a reload |
| Set-ups | Any with windows by day. The card writes this text when a weekend row is added under daily rows | Any with a heat meter, flow meter, pump meter or room-source meter | New installs that take the full setup with a tank sensor; not quick setup, not reconfigure | Any, when an automation sends `nan` |
| How often | Every day once such a text is stored | Always with a wrong unit; on each fault code otherwise | Every such setup where the box is not ticked by hand | Rare. That Home Assistant itself lets `nan` through is from knowledge, not run |
| Commit | `fd66d19b9e` | `19c40b7126` | `d991a33243` | `62ac147fb9` |
| Lines in the component | 7 added, 7 removed | 32 added, 5 removed | 4 added, 4 removed | coordinator 8 added, 8 removed; one type annotation in `comfort_band.py`; one message in 7 text files |
| Failing test first, and red again with the repair reverted | 9 checks red | 9 checks red (power), 3 (flow) | 1 check red | 1 check red |
| Seam | window grammar | the shared input reader | setup flow | coordinator, target write |
| Who may rewrite it | No planned group names this parser. R13-HOT-WATER-STEP works in `dhw_planner.py` | R12-ONE-ENGINE lists `inputs.py`, for zones, not for this reader | R12-NZONE-CONFIG-FLOW and R13-ASSISTANT-REMOVAL touch the same file, not this step | R12-NZONE-CYCLE-SURFACE and any move out of the coordinator |
| Rework expected (estimate) | 0 lines | 0 to 10 lines: the ceilings may move into a shared table | 0 to 2 lines | 3 lines move with the method |
| What survives | all | test, reproducer, ceilings | test, reproducer | test, reproducer, texts |
| **Recommendation** | **merge now** | **merge now** | **merge now** | **merge now; lowest urgency** |

Objective function work changes none of these lines: none of them is in the solver or its cost terms.

What changes for existing installs:

- **N1.** A stored text of this shape regains its hours at upgrade, supply-off windows included. A supply-off window that main ignored can then overlap a hot-water window; what the plan does with that overlap was not driven. A text already saved through the card or `apply_schedule` lost its window when it was saved and is not restored: the release note should ask users to look at their windows. Over 20,000 generated texts the new reading differs from the old only where a window without a day comes first, and it never removes hours.
- **N2.** A refused reading counts as missing and is reported as implausible; the heat estimate then falls back to electricity times COP, not to zero. The existing check of #4501 that read 1e306 kW as ordinary was changed.
- **N3.** Someone who chose a tank sensor only for display now has to untick the box, which is shown ticked.
- **N4.** An install that already stored `nan` loads the default 21.0 without a notice, as today.

Attack on the rows: N1 and N3 were attacked by a worker that had not written them, and held (`harnesses/c/attack_*`). N2 lost its house-meter part in this step: when that reading is missing the fuse guard counts no other load, so refusing it could make an install with the fuse guard worse than today (row P2). N4 was only read again.

## PLAN

| | Fault and numbers | Set-ups | Seams, options, cost (lines are estimates) | Order |
|---|---|---|---|---|
| P1 | The what-if builds its own inputs, so a change of nothing gives another plan than the live one. Fuse guard: live capped at 3.68 kW, what-if not, monthly figure off by 503. Learned capacity: 7.89. Wood heat: 5.1. Manual pins: 0.35. A comfort question asked while away overrides the setback: +262 a month shown, 0 in truth. Card and price-tile figures only; no pump command | Fuse guard, learned capacity cap (both off by default), wood, manual plan, away | `coordinator.py` `_whatif_solve` against `_solve_record`; `whatif.py`. A: derive the what-if from the live solve record, +60/-70, also closes away, moves about nine checks. **B: one function for limits and extras, +40/-25, closes all but away, which needs about 8 more; recommended.** C: patch each omission, about 25, lets the two lists drift again. The check near `tests/features.py:36255` pins "the what-if gets no cap" and must move. Full input table: `harnesses/f/REPORT.md` | Before or with R12-NZONE-CYCLE-SURFACE (same method) |
| P2 | One 65535 W reading of the house meter becomes the month's peak: 65.5 kW, capacity cost 5243 against 360. It also lifts the threshold for later peaks | House meter with a capacity tariff | Fixed 60 kW; or a ceiling from the entry's fuse; or refusing known fault codes by value. A 125 A supply carries 87 kW, so a fixed 60 refuses a real house. **First** make `_power_headroom` safe when the reading is missing. `harnesses/e/PLAN-e2.md` | After N2 |
| P3 | A price entity in öre without a unit is read as kronor. Fee 45: 1.2 kWh of space heating against 14.1, room 18.5 °C against 19.3, with a notice. Fee 4.5: 5.5 kWh in all against 18.5, **no notice**. Export 45: savings 119 against 12, no notice. The import price has the same hole | Fee, export or import price entity without a unit | `coordinator.py` `_grid_fee_entity_value`, `_audit_grid_fee`, `_pv_export_price`. The code says it deliberately warns and does not change the value, so this is the owner's rule to keep or change. Options: a lower notice bound; a notice for export and import; refusing a price without a unit | Money seam |
| P4 | A hot-water share under 5 minutes is booked but never commanded: 1 to 4 steps a day, 0.22 to 0.73 kWh. The tank gets less than planned until a later solve | Pump duty control set to Control | `duty_legs.py` `_split`, `unserved_heating`, `serve_solved`, and the optimizer's caller. Extend the rule for unserved space heat to hot water. `tests/features_plan.py` near 695 holds today's scope | With R12-SIMPLIFY-P09, which rewrites `duty_legs.py` |
| P5 | Leftover of #4458: Block Space Heating leaves the pump in Heat + DHW. That a real pump then heats was not verified | Control, a mode list without a hot-water-only choice, no space setpoint entity | `pump_arbiter.py` `_row_mode`. A repair notice, 20 to 30 plus texts, is safe on every set-up; refusing the press, 40 to 50, is not; supply off, 30 to 50, can stop reheating | Any |
| P6 | The hot-water circulation pump follows its windows in a house that is away, for draws the plan holds at zero | Circulation pump plus away | Built and attached: `patches/plan-circulation-while-away.patch`. Not NOW: three modules, and a loop standing still for weeks where disinfection is off is a hygiene choice. Hold off, or hold off with a short daily flush (6 to 10 more), or as today. **Related: a disinfection cycle outside a window gets no circulation at all, today or with the patch** | With R12-OWNER-DISINFECTION-CYCLE |
| P7 | Boost Space Heating pressed while the optimizer is Off shows boost, pump on and 5 kW, and writes nothing | Any | `boost.py`. Refuse the press, or leave the overlay out while Off. A wrong figure, no command | Any |

## LOW

- L1. `legionella.py` `counted_from` is not pulled back after the clock is set back, so a first disinfection comes that much later. Patch attached, 3 lines: `patches/low-disinfection-countdown-clock.patch`.
- L2. A solar sensor has no upper bound; 65535 W/m² trips the open-window detector. It lowers comfort only with an option that is off by default.
- L3. The card judges "inside a hot-water window" by the browser's clock; it matters only to a viewer in another time zone.
- L4. `store_schema.DOMAINS` admits 1e12 from a damaged store file.
- L5. A list stored as building era, foundation, wood type or packing raises at load or publish; only a hand-edited store can hold one.
- L6. `setup_history.py` and the PV production meter have no ceiling, and 65535 W on a heat meter in watts is still under its 100 kW ceiling.
- L7. Four figures are still decided by two rules, with no harm shown: planned cost by shipped or received hot-water draw (#4657), replay part-load of a two-part step (#4656, read), `tank_memory.py` keyed on the two-zone flag (#4661, read), comfort shortfall without part-load (#4706, read).

Unclear: a frequency entity that declares a maximum of 65535 gets a recommendation of 3276.8 Hz (the write was not driven); absurd limits declared by a setpoint entity would clamp a write to them (no real source found); the published hot-water minimum stays at the configured value while away (read).

## Suites on the four patches together

Head `19c40b7126`, one BLAS thread, `PYTHONPATH=tests/hastub`. All ended 0:

| At the head | |
|---|---|
| `features` 6447, `entities` 3498, `config_flow_steps` 1451, `features_surface` 1474, `features_model` 1199, `guard_pins` 1198 | passed |
| `features_actuation` 741, `features_plan` 690, `doc_claims` 493, `features_inputs` 403, `finite_boundary` 167, `typing_ruler` 12 | passed |
| `golden` 57 fixtures, no drift; `validate`; `structure` with no budget raised | passed |

`features_cycle` 105, `features_dhw` 217, `setup_check` 396, `manual_plan`, `assistant` 217, `debug_collect` 238 and `edge` passed one step earlier, at `6d9b317d2c`. The head differs from it only in type annotations: `typing_ruler` was red there with four new errors.

The reproducers for N1 to N4 exit 1 on 9fdad610 and 0 at `6d9b317d2c`. `harnesses/e/r_peak.py` still exits 1: that is P2.

Not run: `stress`, `backtest`, `optimality`, `cycle_lane`, `class_ratchet`, `block_duty`, `boost_duration`, `boost_drift_replay`, `deployment_shape`, `wood_advisor`, `solar_alignment`, `arch_score`, the card's browser suite, `prepr.sh`, and the scoped gate itself. No pull request body was written.

## Limits

- No real heat pump and no real Home Assistant was used; plan figures are from the test house.
- Not compared for class P2: most of `off_restore.py`, the learning in `duty_switch.py`, and `disinfection.py` against `legionella.py` (not driven).
- The class P1 list of `tools/audit/classes/p1_nonfinite_input.py` marks 66 of 132 places; they were sorted mostly by reading.
- Rework figures and PLAN costs are estimates.
