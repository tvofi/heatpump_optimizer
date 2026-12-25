Batch C of round 12: nine reviewed changes on batch B (#4918, `ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89`), which is merged; the base is main at `0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c`.

Closes #4664
Closes #4662
Closes #4707
Closes #4709
Closes #4571
Closes #4721
Closes #4552
Closes #4559
Closes #4655
Closes #4401
Closes #4724
Closes #4437
Closes #4478

## What it holds

Each item was reviewed at the sha in the second column. Its text below is its own body's; its proofs and figures are in that body.

| item | reviewed sha | its body | its verdict | in one line |
|---|---|---|---|---|
| R12-SEAM-modes-F | `f446439774c80be2bcf35738cde573cd834a6ec7` | `handoff-body/r12-fix-modes-f-r3` | `probe/pre-modes-f-r3-f4464397-local` | away recovery buys in the cheap hours; a failed candidate never replaces a solved plan |
| R12-NZONE-PHYSICS | `8a9f83efdd1415897ed42241f66e2bb544e3edbd` | `handoff-body/r12-fix-nzone-physics` | `probe/pre-nzone-physics-r2-8a9f83ef-local` | zone groups run in the heat model; no form writes them yet |
| R12-MOVE-M1-INPUT-BOUNDARY | `f07477bfd77220a2243e3d0b3e582499d7c6aa5b` | `handoff-body/r12-fix-m1-input-boundary` | `probe/pre-m1-input-boundary-f07477bf-local` | a raw value or a clock stamp is read by its one owner |
| R12-SEAM-money-settlement | `4a90d7e9fd14d4eb89a0a6e89a530f5cc5f7d44d` | `handoff-body/r12-fix-money-settlement` | `probe/pre-money-settlement-4a90d7e9-local` | the ledger books a settled interval |
| R12-SEAM-solver-dhw-legs | `a83ac26029bc30bbccfb6e487260f54efc9e2fa9` | `handoff-body/r12-fix-solver-dhw-legs-r2` | `probe/pre-dhw-legs-a83ac260-local` | hot water is priced and booked in the leg that makes it |
| R12-SEAM-learners-sysid-F | `4549481ee7ca2b6246b268823419e60d350aef53` | `handoff-body/r12-fix-learners-sysid-f` | `probe/pre-learners-sysid-f-4549481e-local` | heat loss and gains are fitted per hour of day |
| R12-MOVE-M2-SOLVE-PIPELINE part P1 | `837d6856bbb3d4d61589b632c4b58d66f3542f25` | `handoff-body/r12-fix-m2-p1` | `probe/pre-m2-p1-837d6856-local` | the solved half of the payload is built outside the coordinator |
| R12-NZONE-LEARNER part 1 | `5da34abdfbfb26a9a574146ef233ab577648a3d1` | `handoff-body/r12-fix-nzone-learner-p1` | `probe/pre-nzone-learner-p1-5da34abd-local` | the lower floor's loss learner leaves the coordinator |
| R12-SEAM-cycle-lifecycle | `5870eac3fec322a6e4835a092c53ae493cf2cc46` | `handoff-body/r12-fix-cycle-lifecycle` | `probe/pre-cycle-lifecycle-5870eac3-local` | an unload ends what the entry started |

### Resolved by hand

| file | taken |
|---|---|
| `services.py` | a plan for hot water is refused where there is none, then the shortened expiry is said |
| `docs/configuration.md` | both sentences |
| `away.py`, `solve_bands` | the bands are modes-F's; a hot-water step while away and not recovering has no draw, target or margin, as dhw-legs says |
| `coordinator.py`, `_record_accuracy` | the pairs of the interval in force (learners-sysid-F) read by money's parts of an interval |
| `external_heat.py` | `_split_wood_energy` passes the sample limit on |
| `published_plan.py`, `plan_view.py` | money's paid prices, in the module m2-p1 moved the view to; prices and powers are padded with 0 past a short list |
| `early_cutoff.py`, `coordinator.py` | the arm takes the interval in force and the entry's own `spawn` |
| `scenario_offer.py` | cycle-lifecycle's backfill, asking the recorder for money's units |
| `tests/features_surface.py` | money's check that a late backfill leaves another's registration is gone with the registry that cycle-lifecycle deletes |
| the other test files | both sides added sections or names at the same place; all stay |

### Added beside the merges

- Checks for lines no check read: a captured price is what an interval pays, with its null control; the grid fee; why an hour of solar surplus is refused, by reason; and the text of an options page gets its values (`tests/features_cycle.py`, `tests/features_plan.py`, `tests/config_flow_steps.py`). Each was red with its line turned.
- `dev/audit/config`: D6's s11 test files go to s10, which had room.
- `tests/entities.py`: `_widened` is `_cv_widened`, since modes-F's product code defines the first name.
- `tests/structure_budgets.json`: the merge driver adds up both sides' reductions, so the rows are the joined tree's measured ones. None is above main's or batch B's.

### Not built here

- D16-s2-01 (high) and D9-s2-01 stay open for parts P4 and P5 of R12-MOVE-M2-SOLVE-PIPELINE, as does issue #3794.
- Ids of these groups without a published section stay open carries on the roster.

## Items

### R12-SEAM-modes-F

Away recovery buys in the cheap hours before the return, a pinned step that could not run and a shortened expiry are said, and a failed candidate never replaces a plan that solved (R12-SEAM-modes-F, ADR-R12-049). None of these behaviours carries an issue, so this closes none.

- **D6-s11-14/away-recovery-peak**: reproduced, fixed. Recovery gave the whole plan the configured band at once, so heat was bought at any price from that moment. A return inside the plan now ends the setback one margin (1 h) before it, step by step (`away.solve_bands`, `OptimizationConfig.in_force_at`), and the solve picks the hours. A return the plan cannot see keeps the estimated ramp. The rails' floor, the why-now drivers and the card's what-if read the same setback. Hot water has one band per plan and still gets its minimum back when recovery starts.
- **D6-s4-01/pins-dropped**: reproduced, fixed. `ManualOverride.record_solve` names each step pinned on that got no power in `not_run_space` and `not_run_dhw`; the card says it. `_apply_pins_to_bounds` is unchanged: the drop is right, its silence was not. Reusing `released_*` lost: its event and texts say safety released the slot, which is untrue here. No event is fired for a step that did not run.
- **D6-s9-01/expiry-clamped**: reproduced, fixed. The clamp stays. The reply carries `requested_expires_at` and one warning names both times. Refusing the call lost: it would break automations that work today.
- **D5-s4-04 lead 2** (`_co_optimize`): reproduced, fixed. The coordinator raises on a failed status, so an adopted failed candidate threw away a plan that had solved.
- **D5-s4-04 lead 3** (`objective_value`): reproduced, a failed solve still has a finite score. The fix is where it is ranked: `_better_objective` never lets a failed plan displace a solved one, on either side.
- **D5-s4-04 lead 1** (`_power_to_displace_schedule`): the number reproduces (step 0 displace -1.7 to -2.0 with solar factor 1.0 to 0.6), not changed. `docs/heat-curve.md` states this bias over the first eight hours as the design, and no effect on the room was measured. The code comment that says otherwise stays with its text group.

What a user sees change: with a return time set, the house stays set back longer and can be cooler at the return than before. It is planned to be at the minimum temperature an hour before the return, where the old plan was often warmer. At a flat price too: 19.30 °C against 19.97 °C at the return in the finder's 18.6 °C house.

**Repair after the block of 5f4e25bbdb (class-open).** Every value the setback reaches is now read for the time it is used at.

- **B1**: `_power_to_setpoints` maps each step's power from the floor in force at that step, `_zone_setpoints` returns that same series for both zones, and `_idle_action` takes the target in force at the asking time. An indoor set-point is written at 16.0 °C again while the plan holds heat off.
- **B2**: `_fold_away` publishes `away.setback_floor_c`'s value as `min_temperature`, the floor the solve holds now. During recovery with the return ahead that is the setback's, named beside the configured one. An away state with no target publishes the 16 °C the solve falls back to; the old check pinned the configured floor there and is changed.
- **B3**: the wrapped call is restored and `max_class_loc` stays at its record. The two excess rows fall by code that left.
- **Found by the class rule, not in the verdict**: the degree price tiles. `price_tiles.specs` moves the configured schedule only, so before the return the tile's schedule was the plan's own. With the return 23 h away a degree priced at 0.00 a month, and with 12 h at about five times its value. `price_tiles.tile_base` moves the set-back schedule by the same degree. Its check runs in `tests/features_plan.py`, the plan seam's script.
- **Note not-run-shared-step**: `record_solve` reads `channel_heating_steps` with the other channel, so a small space step beside hot water is not called not run.
- **Found by a surviving mutant**: the "two-zone" house of the previous head's check was not two-zone (`two_zone_enabled` is no config key), so its row measured the space-only house again. It is now one, and a check pins what each house is.

Text written to the new behaviour here: the README's manual-plan note, `docs/configuration.md` (`apply_manual_plan`), `docs/how-it-works.md` (away recovery), and the service field's description in every catalogue. This touches what D6-s4-01, D6-s9-01 and D6-s11-14 describe; what is left of them stays with their text groups.

Stacked on handoff/r12-batch-a at 324ee832aae81a54ce0133ea46cbb16ec9301b94, merged in; the pull requests that batch carries land first.

### R12-NZONE-PHYSICS

R12-NZONE-PHYSICS. The zone groups R12-NZONE-SCHEMA stores now run in the heat model: any number of zones, 1 to 32, on one implicit step. Built on `design/r12-nzone-physics-r2` at `b41ce49608a797377389793b51e61d57ec20d171` as amended by `design/r12-nzone-physics-reconcile` at `78359e6f99eb15b8c45f1fbd36a3d6d74a04d687`.

stacked on `2d9479b74e15db7a5bca0523d4694e53dc01b3b5` (R12-NZONE-SCHEMA, `handoff/r12-fix-nzone-schema`) and stacked on `5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40` (R12 plant shape part 2, `handoff/r12-fix-plant-shape-f-p2`). #4905 and #4859 are on main and in the merge base. The diff that is this group's own is `git diff 5d8cfe4d2524a4cac31f143eb0a92b75d2f6cd40 HEAD` less the schema's files.

No form writes zone groups yet, so no install runs the new step until R12-NZONE-CONFIG-FLOW. An install without them runs the arithmetic it ran before.

- `zone_physics.py` (new, pure): `build_step_operators` factors the coupled air and slab balance once per horizon step, `step_air_slab` takes the step, and `simulate_nzone` walks a batch. The pump's heat is handed in as kW, never as power, so the split over groups stays apart from the compressor's law.
- The step is backward Euler with each slab eliminated from its own balance. Its matrix has a non-negative inverse at any mass and step length, so the air and the slabs never need sub-steps. Only the draw through a valve is explicit, and `nzone_substeps` divides the step for that alone.
- `valve_store.py`: K-circuit draw, curve, top equilibrium and second-source split. `zone_bypasses_valve` answers for the house whether any circuit goes around the valve; the draw and the diagram read each group's own flag. An unvalved plant's `direct_excess_kw` is taken per circuit.
- The two-floor store laws moved from `thermal_model.py` to `valve_store.py`, and the body of `_simulate_step_two_zone` to `zone_physics.step_legacy_two_zone`, so both steps use one copy.
- `topology.py` and `process_plant.py` draw one place per group; `slab_seed.py` and `diagnosis.py` read the groups; `ThermalParameters.several_zones` decides which layouts the plant can have.

### R12-MOVE-M1-INPUT-BOUNDARY

fix: a raw value or a clock stamp is read by its one owner, and a set-back clock no longer lengthens a hold (R12-MOVE-M1-INPUT-BOUNDARY)

stacked on 324ee832aae81a54ce0133ea46cbb16ec9301b94 (`handoff/r12-batch-a`), not on main. Design: `design/m1-input-boundary` at ba2e807090f9d403c4aad30f9fc6647e69dd685a, approved at `design-verdict/r12-m1-input-boundary` 14f996af834c2c3e188f4df42ba66b3e7d314e92. Paths without a directory are under `custom_components/heatpump_optimizer/`.

Every finding was measured again at the stacked base; none was already cured there.

| finding | at the base | at this head | null control, the same at both ends |
|---|---|---|---|
| D1-s2-10, confidence after a 60 min step back | 1.6667 | 1.0 | 1.0 at 0 min, 0.6667 at 30 min |
| D1-s2-79, summed age error over both 2026 clock changes | 120 min | 0 | a January hour reads 60 min |
| D1-s3-84, booleans kept of `[true, false]` | 2 | 0 | `["1.5", "2"]` keeps 2 |
| D7-s3-05, checks that take a boolean, of 4 | 4 | 1, `_fold_away` in `coordinator.py`, left out by ruling | `("5", 5)`, `(5, 5.0)`, `(True, True)` stay the same setting |
| D14-s3-93, one cycle without a pump-heat reading, judge's plant | 6.38 -> 0 kWh, fire share 0.29 -> 1.00, 6.09 kWh excess free heat over 6 h | 6.38 kWh and 0.29 kept, 0.17 kWh | no gap: 6.81 kWh; separate tanks: 0 kWh and share 1 |
| siblings, minutes to act with the clock set back 60 min | `allow_on` 70, `_probe_waits` and `_fit_waits` 10140 | 10, 0, 0 | steady clock 10, 10080, 10080 |

The 0.17 kWh left on D14-s3-93 is what the judge's own perturbation leaves too: the one cycle's coupling is not credited while it is unknown. The design's note read 0.00 at an older main.

What changed:

- **Values.** `const.finite_float` stays the one owner of "a finite number or refused". `const.typed_number` is new beside it, for the two seams that read neither text nor numpy scalars: the hot-water inlet and the step of `_on_grid`. The weather parser calls `finite_float`. `_same_setting` counts a boolean against a number as an answer. `_on_grid` leaves a value alone on a NaN step, where the base raised ValueError.
- **Ages.** `state_age` subtracts instants through `drift.utc_instant`.
- **A clock set back.** The external-heat fade and the cut-off's hold restart, so neither outlasts its window. A probe or fit stamped ahead of the clock is no run. The weather refresh goes out at once.
- **Provenance.** `valve_store.wood_coupled` tells "no coupling" from "not known". A joined tank keeps its split and its anchor through a missing reading.

**Departure from the note, raised here.** The spike's `_split_wood_energy` wrote two fields of the detector's state from outside its owner. `tools/audit/archscore/score.py` read that as `shared_inplace_writes` 0 -> 2, dS -8.6269, inadmissible. The function keeps its name, place and behaviour, but now returns the split and the detector assigns it.

Alternatives and why each lost are in the note: a new boundary module (a second owner of one rule), one more `isinstance` per site (the state that produced these findings), and one shared clamped-clock helper (the right answer after a step differs per site).

**Unbuilt, open carries of this group:** D1-s3-05, D1-s3-08, D1-s3-77 and D1-s3-83 have no section in the finding texts at `design-input/r12-finding-texts` 270ae5a772. The group's Carry 1 (text rule): no sentence that D5-s4-05, D5-s4-20, D5-s8-04, D5-s8-09, #4387, #4388, #4389 or #4393 describes is changed. Carry 2 (D14-s3-93) is built. Carry 3 (`coordinator.py` left out) is kept.

Combination matrix (D12), the approved design's rows this diff reaches:

| setup | behaviour | checked by |
|---|---|---|
| null control: optional keys absent | no changed branch is reached | `tests/env_drift.py --all` against the merge base: no unclaimed drift |
| hot water on, inlet sensor absent or present | the mean, or the reading; None, NaN and a boolean give the mean | `tests/features_inputs.py` |
| wood tank joined to the buffer | the split is kept through each of the four missing readings, and through two hours | `tests/features_inputs.py` |
| wood tank separate | no pump-origin energy, share 1, with or without a gap | `tests/features_inputs.py` |
| external heat fading | the same fade; restarted after a step back | `tests/features_inputs.py` |
| Open-Meteo on | the same series; booleans dropped; refresh after a step back | `tests/open_meteo.py` |
| pump switch and room thermometer, cut-off | the same hold; at most `MIN_OFF` after a step back | `tests/features_actuation.py` |
| experiments on | the same clocks for past stamps; one ahead of the clock does not wait | `tests/features_actuation.py` |
| options and assistant forms | a boolean against a number is an answer, else unchanged | `tests/config_flow_steps.py` |

Sibling sites. The two step-back commands of the design ref, read again at the base: `proto/elapsed_window.py` lists 60 open comparisons (57 at this head), `proto/elapsed_across.py` 17 at both. The design counted 57 and 19 at an older main. Of the 60, this diff covers 5 (`allow_on` and `_probe_waits` correct the stamp itself, so they stay listed), 8 are without fault and 47 are carried. Of the 17, 11 are without fault, 1 and 5 are carried. These replace the note's counts.

Reachability: Home Assistant stamps states in UTC and no writer in the tree sets a boolean inlet or grid step, so D1-s2-79 and D7-s3-05 close contracts, not wrong values seen today.

### R12-SEAM-money-settlement

R12-SEAM-money-settlement, stacked on 4623d0ed (handoff/r12-batch-b, with main 4230235a). ADR-R12-006: the ledger books a settled interval; the coordinator hands it over.


- **#4662**: the pending snapshot carries a price row per quarter (spot, fee, scenario price, surplus). `ledger.interval_parts` cuts the interval at those rows and at the local month start, and each part books in its own month before `_roll_month` freezes it. Tomorrow's prices that arrive during the interval fill rows that had none.
- **#4664, D6-s4-01/pv-surplus-cost**: a kWh under PV surplus costs the export compensation, in the settlement, the savings lines, the scenario lines and its backfill, the plan cost and the narrative. `pv.paid_price` owns the rule. The bill lines still sum to the total cost; the grid fee books bought kWh only. The memo line `surplus_covered` is not billed, and the contract comparison settles bought kWh.
- **#4707**: `plan_slots.spend` prices the plan once, from unrounded power and price.
- **#4709**: `ledger.savings_pct` is the only percentage. It is unknown for a thermostat cost at or below 0.01, and is not clipped.
- **#4571**: a savings row's meter floor reads the row's own lines.
- **#4721**: checks pin the frozen receipt's billed lines and the 24-month retention.
- **#4552**: batch-b fixed the same missing coverage floor (D14-s3-11). Its code and texts are taken whole and this branch's copy is gone, so this diff holds no line of it.
- **#4559**: every `figure_currency` call passes the adopted code. Two dispositions remain, coordinator construction and the first config flow, where nothing is adopted yet.
- **D6-s4-01/fuel-added-midmonth**: a month's first booking stamps that fuel is accounted from there on, so a source added later keeps the month's saving. A month an earlier release booked is still withheld.
- **D6-s6-05**: a step is solar when the surplus covers at least half its draw, and only the covered kWh are told as solar. A step is weather pre-heat when colder or windier weather follows within 12 h, the room stores heat and the price is not already the reason.
- **Statistics units (carry of #4842)**: the recorder is asked for °C, kWh and kW, and rows are read in the unit asked for.
- **Carry of #4835, one-zone valved**: the buffer gap is priced at the COP midway between its two ends, not at the 70 °C cap.
- **Carry of #4835, two-zone unvalved**: the likely cause in the carry is refuted. Holding the reference at its own equilibrium reads further from zero (see Figures). The cause is that the start debited the plan's extra heat uncapped while the end credited what was still held at its caps. The start now debits only the excess the plan gave up.
- **Carry of #4835, xfails**: both strict xfails are bounded assertions, and each of the three settlement mutants fails one.

Design choices, and why the alternatives lost:
- The parts use the hours-weighted mean price. The draw inside one interval is one meter reading, so energy times that mean is the piecewise sum. Settling at every price boundary would need a meter reading there.
- `REFERENCE_BASIS` is not bumped. A bump withholds the open month's saving on every install, and only installs with PV changed basis.
- The unlisted alternative for #4664, pricing covered kWh in the contract comparison too, lost because they cost the same under every contract.

Text: `docs/dashboard-card.md`, `docs/how-it-works.md`, `README.md` and the card's `receipt.covers` (six languages) state the new behaviour, for D6-s4-01 and D6-s6-05. The other findings of the text rule describe nothing this diff changes.

The responsive-draw mean of #4662 rises, see Figures: the total over a price-responsive day is no closer than before; the interval, its month and its fee are now right.

#4700 stays open: the unpinned sites of its three modules get killing checks or triage rows here, and `mutation-autofix` records the pins.

The review's two points at e64103d8, both built, failing check first:
- The operation score took solar cover on the paid side only, so a solar house that shifts nothing scored full marks. The day book grades timing at the spot price again, on both sides. A flat buyer with the same cover would need each interval's surplus kept until the day closes; the grade is about when the pump ran, so that lost.
- The card's plan editor prices a step's total draw as the plan does: up to the surplus at the solve's export price, the rest at the import price. The space plan publishes `pv_export_price` where it has a surplus, and `SlotModel.price` is the card's one pricing function. A check reads the plan's own totals back from it on a solar day.

Merges, conflict by conflict. 740a5e5f first, then handoff/r12-batch-b at f452357c, then its tip 4623d0ed, which conflicts nowhere. The batch was named at f563ce82; that commit is over five of its own structure rows, which f452357c repairs, and the tip's scope relief is what keeps D5's seat s4 under its cap here.
- `coordinator.py` `_accumulate_energy`: the per-part booking stays, and the hot-water share takes the stack's tank capacity argument.
- `coordinator.py` `_raise_cop_issue`, the capacity envelope, `strings.json`, the six translations, `README.md` and `docs/how-it-works.md`: batch-b's side whole.
- `config_flow.py`: the adopted currency stays, on batch-b's form of the grid-fee step.
- `tests/features_cycle.py`, `features_model.py`, `features_plan.py`, `features_surface.py`: both sides' sections, this branch's first.
- `tests/features.py`: batch-b's half-month helper. Two lines of this branch fold, so the file stays under its freeze.
- `tests/golden/card_claimed_drift.txt`: this branch's `savings_page` line stays.

Combination matrix (D12): `tests/features_*.py`, check `matrix: ... keep kWh, cost, bill, reason, month-share and savings laws`. Pairwise cells over price source, grid fee, PV surplus, house, hot water, second source, meter, scenario savings and baseline, each settled through `_record_accuracy`. Its null control books a flat, unshaded, one-month cell bit for bit as a one-row pending, and its planted fault breaks the bill law.

### R12-SEAM-solver-dhw-legs

Group R12-SEAM-solver-dhw-legs. Round two. Stacked on `handoff/r12-batch-b` 4623d0ed, by the orchestrator's note of 24 December. It merges after batch B.

What each part does:

- **#4655.** Where the arbiter commands the pump's duty (`pump_duty_mode: control`), a both step served whole hot water booked a heating draw no leg ran. `duty_legs.serve_solved` reads those steps off the solved plan, bars them, and the optimizer re-solves the levels between the bars. A third route was found: on a clamped install, a heating draw under the pump's floor beside hot water reads as no heating. Elsewhere the pump orders its own duties and nothing changes.
- **#4401.** Leg minutes compare within a millionth of a minute, so a leg sized exactly to a bound no longer depends on its step's index. A planned leg is credited at most the arbiter's one-minute tick of its elapsed part. From `prework/r12/4401`, re-verified here.
- **#4437.** While the away setback is in force the solve plans no draws, no learned window target and no learned margin. The away minimum and the legionella cycle stay. Recovery restores the home profile.
- **#4724.** The contention drop and the joint minimum-run pass each have a work-count pin with a null control.
- **D2-s2-05.** The hot-water program compares derated heat with the headroom at the same law, and prices the energy at the draw it takes.
- **D12-s3-04.** A hot-water block runs at 0.8 of nameplate or at the pump's minimum, whichever is higher, so a charge is placed where the minimum is above 0.8.
- **D9-s1-01, partial.** A descent whose inputs repeat within one solve is not run again. The arms and their remaining descents are unchanged (`## Figures`), so the processor-budget claim itself is not closed.
- **D9-s1-02, partial.** A tank temperature's COP column is computed once per planner, and the store program yields to other threads every eight steps. The program's own search is unchanged.
- **Plant-laws carries.** The planner sizes a charge at both legs' level. `_hot_water_better` keeps the published walk, which is now the tank the planner sizes for; its docstring says so. `_better_objective` still prices hot water at its own draw, so a shared step never outbids comfort between arms.
- **Away survivors.** `interpret_presence`, `resolve` and `comfort_lookup`'s local-time conversion are pinned.

Alternatives refused. Zeroing the heating share in `duty_legs.availability`, the finding's suggested fix, was built and measured first: it reads the profile a solve starts from, and it raised one day's objective from 29.12 to 29.73 by barring steps the solve could have served. Applying the rule on every install moved most hot-water goldens and has no meaning where no leg is served.

### R12-SEAM-learners-sysid-F

fix: fit heat loss and gains per hour of day, run experiments at 30 minutes, and size every sample limit by the interval (R12-SEAM-learners-sysid-F)

stacked on 4623d0edbece451292d3d31bd79af3880a78a15b (`handoff/r12-batch-b`, which holds 184f5c2283d17344659b54954fbc5a0c40ae9d8a of `handoff/r12-fix-learners-admission-f`). The design is c057a1ae2dd065ecfae8c311ef8b10149866ffa2, with the four rulings that dispatched it. Every finding was measured again at 184f5c2283 first; "base" below means that commit.

| finding | reading at the base | at this head | null control |
|---|---|---|---|
| D2-s3-81, learned / true hourly shape of the gains | 0.2279 (judge); the in-tree check fails | 1.0000 | flat gains move nothing |
| D2-s3-82, heat-loss error at 0.1 degC room noise, five weathers | +0.2005 (judge) | +0.0062 (-0.0369 to +0.0871) | no noise: 0 |
| D2-s3-05, the same at 1 and 2 K outdoor noise | -0.1797, -0.4707 (design) | +0.0085, +0.0263 | no noise: 0; a dT that moves only with the hour of day is no evidence |
| D2-s3-83, charging samples to within 1 K after a sensor change | 2.5: already cured by the base for the supply, buffer and hot-water sensors; the coupling share survived a changed buffer or wood tank sensor | 2.5; the coupling share is voided too | an unchanged install keeps all sixteen states |
| D5-s3-09, bad windows that leave samples behind | reproduces at 184f5c2283; the batch this now stacks on cured it on its own, and its helper is the one kept | 0 | a longer clean list loads its last window |
| D14-s2-07, samples a restart keeps of 21 with one over 75 K | 0 | 20 held, 20 kept | leads of 0 and 75 K themselves are kept |
| D6-s1-88, no-sample intervals; sweeps not of 5 half hours; probe cells unlike their size | 1; 3; 5 | 0; 0; 0 at the interval in force (see Null control) | 30 min equal at both ends |
| D6-s11-10, false texts of five | 5 | 1, a harness residue: it expects 60-minute commands, which no longer exist | |
| D7-s2-01, weight of a night without measured heat | up to 1.0 | at most 0.5; of 78 stress nights 10 fits over 10 % wrong are still adopted, as ruled, but after the blend no scale moves over 10 % (worst 0.107 before, by the design, and 0.085 now) | a metered night keeps 1.0 |
| D3-s1-03, the prior pins | a halved prior passed every check; the doubled case no longer reproduces, one check already catches it | halved and doubled both fail | the metered night does not move with the COP prior |

Leads: sweep levels skipped at 60 and 120 min (7) reproduces and is D6-s1-88's defect. The probe past its window reproduces and is fixed. The heat-loss scale kept after an outdoor sensor change does not reproduce: at 184f5c2283 the scale 1.3 with 60 samples reads 1.0 with 0 after the change, because its `SENSOR_LEARNERS` table voids it. The check here pins ruling 3's nulls: a restart, an unavailable sensor and the same entity saved again empty nothing. The two mutation survivors of `_slab_drift_bias_halfwidth`: 2035e51b has its test. ad24faa5's comparison is deleted, because at cost3 <= cost4 the F value is at most 0, the later test returns 0.0, and nothing separates the two.

What changed, and what each choice replaced:

- **The joint fit** centres each hour of day and takes the dT one interval earlier as its instrument, so the noise in it is not in the residual.
- **Its variance gate** is 2 K^2 within the hours, not 4 K^2 in all. This departs from the design's "the gates stay", under ruling 4's "if you find a cheap way". A 2 K daily swing used to fill half of the 4 and is now centred out, so calm months fell back to the older fold. Calm weather, three seeds each: 0.1 degC readings +0.0025, +0.0314, -0.0019 (gate 4: -0.1074, +0.0314, -0.1589; base: +0.0235, +0.0258, +0.0213); 0.1 degC white noise +0.0363, -0.0331, -0.0089 (gate 4, the judged seed: -0.0786; base: +0.5797, +0.3469, +0.5231). At a 1 K spread the gate stays shut and 0.1 degC readings read -0.142 on two seeds. A test holds six cells under 0.05, inside the ruled 0.15. A longer lag (2, 4, 8 intervals) was tried and does not help.
- **The flow bias's sensors** extend the base's `fabric_learning.SENSOR_LEARNERS`. The design's second table and its own stored stamp were drawn before that table existed, and two would be a parallel mechanism.
- **An experiment** updates every 10, 15 or 30 minutes, never slower than configured. The phase decides; nothing is stored.
- **The last command** of an experiment stands one interval like the others. The review of 40dc2bb2a7 blocked on this: `step` ends an experiment in the call that returns its last command, so the scheduler read an ended phase and let that command stand for the whole configured interval, and a probe sized for 2.0 h ran 3.5 h at 120 minutes. `SystemIdentification` now keeps when it last returned a command, and the experiment's interval stays in force while that command stands. A flag cleared in the next cycle was refused: a mode change in between would leave it set.
- **One function**, `longest_sample_hours`, gives the longest gap that is still one cycle: the floor each site had, or 1.25 intervals. `pairs_interval` is handed the limit instead of importing it.
- **A probe** waits, or is cut, so that it ends in the cheap night. The pinned check "a probe starts at 03:00 on a night too short for a sweep" is reversed, with its reason beside it (ruling 1).
- **An unmetered night** moves the scale at most half way (ruling 2). One estimated heating sample makes a night unmetered.

Two accepted costs, from the design: at 120 min a real power cut that leaves the last save 90 to 150 min old no longer reads as one; and lowering the interval from 120 to 30 can open the recovery window once, as today.

Merge with the batch, by union: the early cut-off takes the interval in force and the hand-back its own step; the next-room gate reads `SOLVING_MODES` and the interval in force; `flow_lift.py` keeps the batch's `_stored_window` and drops this branch's second one; the sensor paragraph keeps the batch's room heat source exception; both check blocks of `tests/features_actuation.py` stay.

Combination matrix (D12): the design's section "Siblings and D12 matrix" is it. Each row's behaviour is driven in `tests/features_model.py`, `tests/features_actuation.py` or `tests/features_inputs.py`; intervals 10, 15 and 30, no wood tank, recovery off and gains learning off are the nulls. `tests/golden.py` in drift mode reports no drift, so nothing is claimed. The design's three searches were run again on the merged tree and return no further limit on one cycle's length.

Texts written to the new behaviour: `docs/how-it-works.md` (sensor changes, the outage gap, unmetered nights, the interval during experiments, the probe's window, the sweep's reason, the internal-gains row) and `docs/configuration.md` (*Recalculate every*). The README's "half an hour each" is now true and stays.

The design's three carries stand as its section "Decisions, carries, limits" routes them, and nothing is added: the joint moments are not stored, so a restart returns to the per-hour fold until 192 samples (issue 4750); the upper end of `pairs_interval` is now the longer of 2 h and 1.25 intervals (the card's visual group); the class id N-fixed-cycle-length is not in `dev/audit/config/bugclasses.json` (the product class-close group). They are stated here and not under Forward-carry because the offline carry check reads the round-11 roster, which knows none of the three; all three are in `handoff/audit-r12-roster`.

Release notes line: another outdoor, supply, buffer, hot-water or wood tank sensor empties what was learned from the old one; a restart or an unavailable sensor empties nothing. Measurement experiments now recalculate at least every 30 minutes, whatever *Recalculate every* says.

### R12-MOVE-M2-SOLVE-PIPELINE part P1

Group `R12-MOVE-M2-SOLVE-PIPELINE` part P1 (`ADR-R12-041`): the solved half of the payload is built outside the coordinator.

`published_plan.py` (new) takes a plan, the running action and the few settings a view is drawn with, and returns the solved slice of the payload, or the not-run one. `plan_views`, `dhw_confidence_band`, `solved_payload`, `unsolved_payload` and `plain_types` leave `coordinator.py`, whose `_build_data_dict` spreads the returned slice. No published value changes and no entity changes. The production code is the approved patch (`design/r12-move-m2-solve-pipeline`; the P1 patch is the same at `32d7aaa00049` and at `0091184a`) with one comment more and the base's own change to the not-run half carried into it: `unsolved_payload` reads `dhw_heating_active` off the running action, because a boost runs without a plan.

The approval's conditions:

1. Structure and architecture score were read at the base and here before the handoff; no count rises (`## Figures`). The first cut of the patch raised `layer_violations` from 2 to 4 and `unloaded_package_imports` from 0 to 1. The module now names the solver's result and the accuracy record in annotations only, and the coordinator's unused import is gone.
2. `tools/audit/archscore/planted/redteam/20b_hub_event_pkg_wrap.py` anchors on the coordinator's `class` line. The case is applied to a pinned older tree, so the anchor must stand there too; it stands once in both.
3. `tools/audit/classes/p2_fact_twice.py` judges `plan_views` in `published_plan.py`. `tests/entities.py` resolves the two payload halves in `published_plan`, through the merge sources `_build_data_dict` returns. `debugger.py`, `entity.py` and `payload.py` docstrings name the new functions.
4. `R12-SEAM-money-settlement` is not handed off, so nothing of it is carried here. Whichever lands second carries its change into `plan_views` and reads the payload comparison again. The exact-value check in `tests/features_plan.py` then shows that change as moved slots and totals.
5. The import check reads what a fresh interpreter has loaded, not the module's import lines.

### R12-NZONE-LEARNER part 1

R12-NZONE-LEARNER, part 1 of 2: the learner of the lower floor's share of the heat loss leaves `coordinator.py`, with the numbers it had. No behaviour changes for one zone or two floors. Part 2, which learns any number of zone groups, stacks on this. The design is `design/r12-nzone-learner`; its approving verdict leaves part 1 as it is.

- `zone_learning.py` (new, 80 lines, pure) owns a zone's learned ratio on its configured loss: which zones can be measured, the gates, the step and the bounds.
- `coordinator.py` keeps the freeze question, the replay and the save, as the module functions `_async_learn_splits` and `_apply_split`, over one record `_splits` in place of two attributes. The method and the setter are gone.
- `fabric_learning.py` gets the 6 K and 1 K gates, which both loss learners share, beside the step they guard.
- `tests/harness.py` has three helpers, `lower_split`, `set_lower_split` and `learn_lower`. About 120 lines of `tests/features.py` and a few in four other scripts now go through them. No check was dropped or loosened.
- Two mutation survivors handed to this group are killed: `dd37b134` and `ad24faa5`, both in `sysid._slab_drift_bias_halfwidth`.

Two small differences, neither reachable in a running house: the old learner returned early on a lower-floor temperature of `None`, which `ThermalState` never holds; and a ratio that is not a number now leaves the sample count alone too, where the count used to rise.

The merge with learners-sysid-F had two conflicts by hand: the import lists of `coordinator.py`, where both sides' names stay less `DEFAULT_LOWER_FLOOR_LOSS_RATIO`, and two check sections added at one place in `tests/features_model.py`, both kept. The merge of its repaired head had none.

#### Setups (D12)

| Setup | Behaviour | Null control |
|---|---|---|
| Two floors, lower thermometer | Same bits as the base over 180 random intervals | Dropping the dark, 6 K or 1 K gate changes them |
| Two floors without it; one zone; one zone with a stray one | Ratio unchanged, no sample | Dropping the thermometer condition learns |
| Lower or outdoor thermometer unread | Frozen, noted, span not clean | The same interval read: one sample |
| Sunlit interval; failed replay | No sample, span clean | The same interval dark: one sample |
| Heat counter span | Reaches the learner with the span's heat | A span whose gate failed does not |

### R12-SEAM-cycle-lifecycle

Closes #4478. Closes #4462.

R12-SEAM-cycle-lifecycle: an unload lets every write in flight land, ends the entry's other work, and only then hands the pump back.

stacked on b1ba6677b1800414aff5631b3a290cc61d698e2b (`handoff/r12-fix-4855-m1`). Main has merged #4907 and #4855 since, so that base is on main, and this branch took main at b3809bfe1a. The merge had no conflict. It was needed: against the old base the body push refuses two merge subjects that only main's copy of the lane reads, and one pin main had added went stale with the line it names.

**The fault.** Work belonging to one config entry ran as free-standing tasks. An unload restored the pump while an off write was still on its way, so the off landed last and the pump stayed off with nothing recorded to turn it back on.

**The change**, as the approved design (`design/r12-seam-cycle-lifecycle` 3dfeec0688, verdict `design-verdict/R12-SEAM-cycle-lifecycle-r3` 85f39dbc53) has it:

- `entry_tasks.py` (new) owns one run's background work. At the end, stop work is cancelled, and loads and saves are awaited. A load is never cancelled while a save may be waiting for it.
- `off_restore.py` holds each write in flight from its arm to its landing. An unload's first step refuses new writes, then waits for those in flight, with no time bound (ADR-R12-008). A restore that is not the unload's own then does nothing.
- One rule holds for every actuator write: it opens a block, and asks inside it whether the entry still commands. #4854's writes are under it too.
- The circulation pump's call is now blocking, as every other write was.
- `worker_pipe.py` (new) takes the solver process's pipe code out of `coordinator.py` and gives the send a deadline. This is the payment the design names.

| finding | built as |
|---|---|
| D1-s1-71, #4478 | the in-flight blocks, the registry and the order in `async_shutdown` |
| D14-s1-01, #4462 | `pump_arbiter.release` drops the supply wiring, whose callables reach the coordinator |
| D1-s1-03 | the ledger load is awaited; one that still lands late starts no backfill |
| D1-s1-04 | the backfill task table is gone: a ledger loads once per run |
| D1-s1-05 | both offer searches are stop work |
| D1-s1-06, D1-s1-74 | flushes follow the shutdown, the cancelled refresh is awaited, a released entry's listeners are not called |
| D1-s1-73, D9-s2-03 | `forget_entry` drops the leaving entry's latches only |
| D9-s2-02 | the newest 64 fenced causes are kept |
| D1-s3-04 | no rerun on a thread when Home Assistant's stop killed the worker |
| D1-s3-71 | `worker_pipe.send_job` |
| D1-s3-76 | the reference days run inside the what-if's own error handling |
| D14-s1-02 | a save made during the offer flags' read stays |
| D14-s3-03 | an overlapping room-history read that lands second is dropped |

**Not built:** D14-s1-03. Only its register row is on origin, with no text. It stays an open carry of round 12.

**The verdicts' notes.** drc-6, 7, 11, 12, 13 and 14 each have a test. drc-8, 9 and 10: a latch's subject is compared whole, against every string the entry configures at any depth, topics included. drc-12: the pump-mode return is held under the row's key. drc-2: the tests' doubles build the real registry. drc-3 and 16: closures and suites below. drc-15: both merged diffs were re-read, and `actuator_writes.py` lists the same 12 senders here.

**Stated limits, unchanged from the design.** A switch whose own turn-off action waits for a reload of this same entry waits for itself. The disinfection write stops being awaited after 10 s, so a slower switch can still land after the unload. An `off_loop_timeout` latch names no entry, and stays while another entry is loaded.

**Departures from the design's text.** `spawn` is a required argument of `early_cutoff.arm`: an optional one would have left the untracked start in place. A failed setup's end also marks the work it waits for, not itself alone (drc-11).

## Head

`62f74ff25777401fe9dcddffce4831c11936d8b3`: `2d960d090165f03f968d9f9980b2b1939ec28733` and, after it, 381 new rows under `tests/mutation_ledger`, 98 new checks in `tests/features_cycle.py` and one in `tests/features_inputs.py`; no production line. Figures below that name an earlier head were read there.

**Nothing merges before the records below and the verdict are in.**
- In: the mutation table merged with main at `0e6d4a5b3d`, exit 0, 481 unpinned sites against 524; at `2d960d09`, gate parts a, c, d and h, self-test part i, coverage with its ratchet, and nightly-ha on both versions.
- Running: closures; `tests/entities.py` with `tests/structure.py`; `tests/class_ratchet.py` with `tests/doc_claims.py`; self-test parts e and g.
- The verdict is not written at this head.

## Mutation proof

Each item's proof is in its own body, taken at the reviewed sha. The joins add no behaviour of their own.

## Null control

Each item's null control is in its own body. An install without zone groups runs the arithmetic it ran before (R12-NZONE-PHYSICS).

## Figures

Each item's figures are in its own body, taken at the reviewed sha. On the joined tree, at `2566b9b875c265c57adfe1d76c4a1964a90e7d49` on Linux:

- All eight features scripts passed (`ciproxy/batchc-2566b9b8-features`): `tests/features.py` 6488 checks, `features_surface.py` 1122, `features_model.py` 617, `features_plan.py` 448, `features_actuation.py` 325, `features_inputs.py` 254, `features_dhw.py` 60, `features_cycle.py` 28.
- `tests/doc_claims.py`, `tests/config_flow_steps.py`, the typing ruler and `tests/env_drift.py --all` passed (`ciproxy/batchc-2566b9b8-rest`).
- `tests/class_ratchet.py` and `tests/harness_headers.py` (119 checks) passed; `tests/entities.py` failed 3 of 3337 (`ciproxy/batchc-2566b9b8-entities`). Two came from batch B and went with its last commits. The third counted 1088 unpinned sites against the cap of 779. The rows and checks added since bring it under: 481 unpinned sites against 524.
- `tests/structure.py` whole and with history passed (`ciproxy/structure-c2566b9b8-d410bd7`).

After that head only batch B's last commits came in: one reader of the operating mode in `entity.py`, `climate.py` and `switch.py`, and rows of the mutation ledger.

`tests/stress.py` at `ff89bc11`, whose product code this head shares: the same four checks fail as on batch B, and no other (see `## Red checks`). The coverage step at `2d960d09` (`ciproxy/batchc-2d960d09-coverage`): its measurement and its ratchet exit 0; the record reads FAIL because `tests/golden.py` and `tests/entities.py` went red under the coverage tracer, which the step does not judge. `golden.py` compares solver figures strictly, where this batch claims its drift; `entities.py` had 5 of 3340 red there, four of the reach tracer run under a tracer and the unpinned total, 894 against 779.

**The audit scopes are cut again.** `dev/audit/config/scopes.json` moves text between the seats of D5 and D6 and takes none out. D5's s2, s8, s10 and s7 hold 4039, 4344, 4354 and 4474 units, under the limit of 4500. `tools/audit/check_scopes.py` finds the seats disjoint and complete.

## Architecture score

Architecture score: dS +2.4092 IMPROVES

`tools/audit/archscore/score.py --diff`, batch C over batch B. Read at 5ea352d5; the only file changed since is `tests/entities.py`.

- duplication_copies 5 -> 4
- coord_footprint 2499 -> 2445
- coordinator_multiassigned_attrs 98 -> 96
- computed_attr_access 27 -> 26 (gate only)

This pull request over main, 6f2a57ea to 2d960d09, batches A and B included: dS +6.8178, IMPROVES.

- duplication_copies 6 -> 4
- dead_members 1 -> 0
- coord_footprint 2513 -> 2445
- coordinator_multiassigned_attrs 98 -> 96
- coordinator_private_reach 7 -> 2
- computed_attr_access 27 -> 26 (gate only)


## Red checks

- `tests / stress`: a pull request does not run `tests/stress.py` unless it changes that script or its budgets. Batch B names two winter rows over their time budgets on main's push; this batch does not cure them. At `ff89bc11`, whose product code this head shares, 4 of 136 checks fail, the four of batch B by name.
- `tests / mutation`: added sites without a ledger row at the heads named in the items' bodies. See `## Unpinned sites`. The cheaper detector exists: `tools/pr/ci_predict.py --only mutation`.
- `tests / nightly-ha`, run in the cloud at `2d960d09` merged with main: stable 2026.12.3 passes all 67 checks. Floor 2025.6.0 passes 64: `hb:positive_control` and `run:exit_status` fail where the box does not let the stack sampler look, and `log:no_worker_exit` came in one of two runs, a warning while Home Assistant stops ("process worker exited rc=None"). By reading, the stop closes the solve worker's pipe while a learner's replay is about to use it; main has the same lines. Not cured here; it goes to R12-CLASS-CLOSE-PRODUCT.

**Batch B's commits lie under this head.** Each red on them is named and answered in its own body (#4918), and quoted here; "this head" in a line means batch B's.

Every check that failed on a commit between main and this head, answered by name. Most ran on commits of the contained pull requests, the last on this one at `663c82dd84f4ed1196b5969c27a4129339192082`. The bodies of #4910, #4858, #4809, #4912, #4914, #4909 and batch A's give the job numbers and the longer readings.
- `arch-score / arch-score`, at `1a9285d3` and `b1ba6677b1`: the bodies then had no line for `coord_footprint`. Answered under `## Architecture score`; no code change. The cheaper detector exists: `tools/audit/archscore/gate.py` with the body, minutes.
- `governance / instrument-self-tests`, at `b779d7ff06`: `tools/audit/product_reads.py --self-test` wanted `price_model`, which got its first `log_held` site in #4809, in `HOLD_MODULES`. It is listed at this head. That self-test is the cheaper detector, it exists, seconds.
- `governance / policy-docs`, at `8dfa1a74cb`, `f69199b5b8` and `663c82dd`: the job runs the base's copy of `tools/policy/field_coverage.mjs`, which refuses #4858's new budget rows until #4858's copy is on main. Nothing on a branch can turn it green, and it can be red here for that reason. The cheaper detector exists: this head's own copy of that program, which `graders-head-copy` runs.
- `governance / wave-script`, at `c0d43e053a`, `1959104b`, `81a35b0c` and `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. It came from main with #4870 and #4904 repaired it; this head holds #4904. At `ffe2a716c7` its agreement step failed on a pin commit that lacked main's newer files; both agreement programs read ok there when run by hand. The cheaper detectors exist: `fold_ledger.py check` and the two agreement programs, seconds.
- `tests / closures`: `UNDER-SCOPED` at `28028f372e` and at `f57c2603`, repaired by `closures-autofix`; `COPY-CLAIMED` at `e3bcf5b88e`, repaired by a rename. `closure.py no-copies` passes here. The cheaper detectors exist: `closure.py no-copies`, seconds, and `./tests/derive_closures.sh --single <script>`.
- `tests / fast (3.14, 1/4)`, at `8b2ac2127f`: `tests/entities.py` on two owner and log-flood rows of #4809, fixed at `eb0e37a0bf`. At `459a8346896673f7eb0c73476d1fce1da76ff1b0`, "run.sh leases a FULL or stress run itself". The check's example of a script that needs no slot was `tests/structure.py`. With #4858's counters that script takes 129 s on GitHub's runner, against 34 s on main, and the closures job recorded 145.1 s; the limit is 69 s. So `tests/gate_lock.py` gives it a slot, which is right, and the example is now `tests/open_meteo.py`, 0.3 s. `tests/entities.py` is the cheaper detector in both cases; it exists.
- `tests / fast (3.14, 2/4)`: at `c93e0369` the #4479 census in `tests/features_plan.py`, repaired by #4909 and green here, 13 of 13; at `8f4b36f271` a learner missing from a census in `tests/entities.py`, registered since; at `0b5224e682` a line count in `tests/features_frozen_budgets.json`, re-recorded since. The two scripts are the cheaper detectors; they exist.
- `tests / fast (3.14, 3/4)`: the class ratchet, N-stale-step-actuation 31 over 30, whose enumerator #4873 repaired, and N-silent-zero 53 over 52, repaired by a log line; `tests/doc_claims.py` on an untyped parameter, typed since; `tests/features.py` at `8b2ac2127f`, two clock checks fixed at `eb0e37a0bf`. The cheaper detectors exist: `tests/class_ratchet.py`, about a minute, and `tests/doc_claims.py`.
- `tests / fast (3.14, 4/4)`, at `ad1ea5dc9a`: the class ratchet, N-swallowed-failure 56 over 54, inherited from main and repaired there in `0c3dbf01`, which this head holds. `tests/class_ratchet.py` is the cheaper detector; it exists.
- `tests / mutation`: added sites without a ledger row at the heads named in the items' bodies, and at `663c82dd84f4ed1196b5969c27a4129339192082` one, `climate.py:175`. It has its row at this head. The cheaper detector exists: `tools/pr/ci_predict.py --only mutation`, about a minute.
- `tests / mutation-autofix`, at `9a8f8189` and `ad1ea5dc`: added sites a seat had still to answer; each has a row now. No cheaper detector exists than the measurement itself.
- `tests / nightly-ha`, floor and stable, at `663c82dd84f4ed1196b5969c27a4129339192082`. `a4:failed`, `a4:unavailable`, `a4:buttons` and `a4:no_stale`: after the price source failed, 52 entities stayed available.
  - Cause: the check, not the product. It got past the last good prices by serving a curve that had ended. Since `24dbb3def6` (#4489) such an answer is refused and the good prices stay, so the failure after it was rightly bridged. #4809's own runs did not start this job.
  - Repair, in `tests/nightly_ha.py`: the source stays broken until the published prices have run out on Home Assistant's clock, and the ended curve is a check of its own, `a4:ended_refused`. A cheaper detector did not exist and does now: `tests/entities.py` walks a4 over the real price fetch, with a bridge that never ends as its control. It is red on the old walk.
  - The other two of the six: `run:exit_status` repeats that the container ended with 1 because of a4. `log:no_integration_traceback`, on stable alone, is the test's own stack sampler that crashed (`RuntimeError: Unhandled frame owner -85`, from `RemoteUnwinder`). The scan counts a traceback when the package's name stands in the 40 lines after it. It can come again, and its log decides each time.
- `tests / nightly-status`, at `663c82dd`, `0437a8e4`, `8fefed0c`, `f57c2603`, `b1ba6677` and `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check. No cheaper detector exists in a pull request.
- `tests / replay`: at `a12036a4` `install-away.json: cycle_cost`, 0.2724 over 0.2503, where the loop was not slower but the ruler on that runner faster, 0.23 % more Python calls by count; the same row at `459a8346896673f7eb0c73476d1fce1da76ff1b0`, 0.2539 over 0.2503, 1 of 232 checks; at #4809's round 3 `synthetic-dhw-only.json: cycle_cost`, 2.3292 over 2.2742, on a runner that measures 2.2607 without that change. The cheaper detector exists for the first: the call count in `dev/audit/harnesses/r11_replay_loop_span.py`. None exists for the runner's own spread.
- `tests / typing`: at `24dbb3def6` one `no-any-return`, fixed at `8b2ac2127f`; at `d78ba59519` one mypy error of #4842, gone since. The cheaper detector exists: `tests/typing_ruler.py --mypy`, about 14 s.


## Unpinned sites

381 ledger rows were added after `2d960d09`: kills, each recording one script going from green to red, and one gap row, `duty_legs.py:43` (owner `debt:D3-s3`, due 2027-01-11), because the tool's changed line there is not valid Python. Unpinned total: 481 against 524 on main at `0e6d4a5b3d`.

## Forward-carry

- New since the note, and one-sided: the second bound in `classify` of `dhw_learning.py`, and `_send_again` in `pump_arbiter.py`; `_leased` there is now `_lapsed`. They join the 45 the note lists by name, and `_close` in `heat_energy.py` is still the first to take, since it gives a learner a wrong number. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-CLASS-CLOSE-PRODUCT; reported to the orchestrator for that brief
- New and without fault: `_decide` and `_write_persistent_target` in `heat_curve.py` against `NOT_HELD_RETRY_S`, whose comment means the wall clock, and `_is_falling` in `dhw_learning.py`, a rate. Carry: dismissed: no fault in either
- `_plan_is_stale` and `_fold_away` in `coordinator.py`, the second being the last site of D7-s3-05. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-SEAM-inputs-freshness-F; reported to the orchestrator for that brief
- `store._number`, `drift._finite_floats` and `assistant._validate_number` raise OverflowError on an integer of 400 digits; whether storage can deliver one is not measured. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-CLASS-CLOSE-PRODUCT; reported to the orchestrator for that brief
- D1-s3-05, D1-s3-08, D1-s3-77 and D1-s3-83 are unbuilt for want of a text. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-MOVE-M1-INPUT-BOUNDARY; reported to the orchestrator for that brief
- `design/learners-sysid-f` changes the one-hour limit inside `account_provenance`. Whichever merges second passes the limit through and runs both harnesses again. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12\'s, so it refuses the destination, R12-MOVE-M1-INPUT-BOUNDARY; reported to the orchestrator for that brief
- A combi store's published disinfection peak stops 0.48 C under the store's rating (59.52 C of 60 C at 18 C outdoors), because `combi_dhw_net_kw` refuses the charge over the rating before the house's draw of the step; with colder weather more (away at 0 C outdoors: 58.13 C, and 18.80 kWh against 19.55 kWh at 74bd407a). It is #4908's law, present at 1a9285d3 without this group. It lands in `custom_components/heatpump_optimizer/thermal_model.py`. For #4908's group on the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- Hot water booked on a step the arbiter serves as pure heating, the mirror of #4655: base and head alike book 0.547 kWh (on/off) and 0.654 kWh (modulating) of about 8.2 kWh on the cold winter day, 0.150 kWh on one mild day and 0 on the other seven. Serving it means a higher charge level beside strong space heat, which displaces heating, so it needs a design. It lands in `custom_components/heatpump_optimizer/dhw_planner.py`. For the next group on the solver seam of the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- D9-s1-01's remaining share: 49 descents on the priced two-zone day, each with inputs of its own. Fewer of them means fewer arms or starts, which changes plans. It lands in `custom_components/heatpump_optimizer/optimizer.py`. For the next group on the solver seam of the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- `_combi_dhw_exo` still walks a combi store's charge at its own draw at a derate, because a `tests/features_model.py` check pins that. The arms' `dhw_alone` walk stays too: published shortfalls of up to 1.33 K remain, and without it a derated house's heated arm prices above the all-off one. It lands in `custom_components/heatpump_optimizer/optimizer.py`. For the next group on the solver seam of the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- The minimum-run lead. Carry: dismissed: the named stage is not the cause

## Friction

none

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) for the code-owned files in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
