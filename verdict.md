Design review: approve 4f7c96badd78d77584864c55f7e8119423855337

Round 3 (delta review, owner ruling on later rounds). Reviewed `git diff 9e0b51c2 4f7c96ba` on `design.md` from a detached worktree at 4f7c96badd; tree read at origin/main 9ad238f108 (the note's base). Design ref unmoved at verdict time. Prior verdict: 0bcb637dc3 (revise, one point, class-open).

## Round-2 point: resolved

D3 is reversed as option (b) proposed. Checked against the tree:
- The weather is built once by `_horizon_weather` (`optimizer.py:3188`, used at `:4514`), and `from_horizon` (`thermal_model.py:3242`) is the copy every from_horizon consumer reads: `optimizer.py:2067` (combi walk in `_combi_flux_exchange`), `:5457` (`_solve_objectives`), `:5602` (space-only, feeding `_tighten_buffer_caps` and `_settle_horizon`), `:5842` and `:5969` (`_optimize_with_dhw`'s published trajectory and `published_end`), `dhw_planner.py:831` (wood-coil read, out under D7). `_with_buffer_exo` uses `dataclasses.replace`, so the field survives the combi attach. Every site the round-2 point named now simulates the one weather by default.
- The single exclusion covers every reference simulation: `_compute_baseline_power` callers are `optimizer.py:5645`, `:5988`, `:6331-6332` (reference_day). `_thermostat_held_state` and `_held_reference` (`optimizer.py:1079`, `:1131`) read first-step scalars (outdoor, wind, rain, solar, humidity) and run no trajectory over the series, so `_start_gap_cost` stays source-free with the full weather. `_day_mean_weather` (`:3227`) builds field by field and copies no new field.
- Invariant (vii) and part 2's nulls now reach the hot-water path (published last row and `optimized_end`), `_tighten_buffer_caps`' refused track and the combi buffer track. The two new mutation targets (delete the clearing line; delete the copy in `from_horizon`) each fail a named null.

## Carries r5a, r5, r6, r7: folded

- r5a: part 1's failing test pins `emitter_design_delta_t` at 11 K and adds a 15 K row asserting return 31.33, share near −0.36 and source near 1.36 q, computed from the water-side balance in the test. The numbers check.
- r5: preamble cites the COP note's approved tip 37fdcb7a13, line 14, with a re-check at its merged head.
- r6: `Sample.PLANT` split by an evidence flag on the `unplanned_charge` pattern; tank and buffer refused under a source charge into the store, COP kept; a row in the freeze arm.
- r7: `Sample.CEILING` pinned admitted with its reason.

## The widened freeze (D8): sound, not an overreach

Each added refusal follows from the same rule the round-2 note already used (a learner whose sample includes heat the source put in, unmetered, is contaminated):
- `Sample.ROOM_AIR` (fabric learners) and `Sample.OCCUPANCY` (internal gains) both fit the room's response to delivered heat; with source heat at the emitters and no meter for it, both read it as house behaviour. Round 2 left ROOM_AIR to the freeze arm; deciding it by the rule is the sounder shape.
- `Sample.METERED_SPACE_HEAT`: refusing it is correct whatever the meter's position, because the learner pairs that metered heat with the house's response, which also includes the source's heat.
- `Sample.TANK_DRAW` refused only while the source owns hot water and is available: a source reheating the hot-water tank masks the temperature drops the draw learner reads. Admitted otherwise. Correctly narrow.
- `Sample.DELIVERED_RATIO` admitted: the pump's defrost derate, asked against delivered on the pump side, has no source heat in it.
No behaviour outside the trade-off moves: the widening changes which learners idle, not the plan. Owner ruling 2026-12-02 (tvofi) accepts the freeze as designed, so it is no longer routed; the technical judgement above stands on its own.

## Routed decisions

- decision: owner, made: saving (a), in hybrid mode only. Part 4 now carries a failing test, three nulls (mode off, firewood, unavailable) and mutation targets on each subtraction; mode-off and firewood arithmetic stay bit for bit. Sound.
- decision: owner, made 2026-12-02: D8's learner freeze accepted as designed. Section 9's "open" line is stale; the fixer records it as made.
- decision: owner, made 2026-12-02: the 2026-11-04 firewood rule is reverted, built by R11-OWNER-WOOD-COST-SAVING after this group. Part 4's "firewood keeps the 2026-11-04 arithmetic bit for bit" is a valid boundary for this group; reuse is a carry below.
- decision: orchestrator: the contributor's tank-connection answer. D2 states the behaviour for each case; not a block.

## Notes for the fixer

- The freeze is accepted; the user docs (part 3, `docs/configuration.md`) state the full refused set as D8 lists it, OCCUPANCY and TANK_DRAW included, not only "house-response learners". Carry: R11-OUTSIDE-HYBRID-SOURCE (item r9)
- Part 4 as written is hybrid-specific: the predicate sits in `wood_fuel.py` beside `saving_includes_wood`, but planned fuel comes from the objective's fuel term and realised fuel from `_replay_step`'s modelled source heat, and the refill cap in `_deferred_energy_cost` reads the hybrid source's cost. Build the three subtractions over a per-source fuel-cost figure (planned, realised, refill cap) that a second source supplies, with the hybrid as its first supplier, so firewood plugs in without a second copy of each subtraction; firewood's planned and realised figures (the wood forecast's heat and the ledger's `wood_heated`, each times a wood cost) and whether its refill value is capped are that group's to define. Carry: R11-OWNER-WOOD-COST-SAVING
- `_compute_baseline_power` passes the weather's fields to `simulate_step` one by one (`optimizer.py:6378-6411`), so the source reaches it only if the step call is given it; keep the clearing line anyway (it is the mutation-pinned exclusion) and put the step call's source argument from the cleared weather, never from the horizon. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r10)
- `_held_reference` and `_thermostat_held_state` take the source-carrying weather through `_start_gap_cost`; add an assertion in part 2's reference null that `_start_gap_cost` is bit-identical with the mode on and off, so a later change reading the series there fails loudly. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r11)
- The round-1 and round-2 carries (n1 to n6, r1 to r7, r5a) stand as the note lists them. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r12)

Seat tokens: the harness reports none for this seat.

Design review: approve 4f7c96badd78d77584864c55f7e8119423855337
