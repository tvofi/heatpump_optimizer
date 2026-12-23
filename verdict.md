Design review: approve 781b4e5dc1781a1c9fb12721d2af0d9a60e138f2

- Reviewed: `refs/heads/design/R12-SEAM-plant-laws` at `781b4e5dc1` (`design.md`, round 2), as the delta from `f5c324a327`, against base `7aaeca63f4`; plan `plan/r12` at `56aaa3b951`; the round-1 verdict at `d04809952c`.
- Line numbers are at `7aaeca63f4`; paths are under `custom_components/heatpump_optimizer/` unless given in full.
- Read, not run: nothing was executed for this verdict. Token count: not reported by this harness.

## Round-1 points

1. **`sysid.py:310` replay: answered.** `_valve_drive` inverts with `power_for_heat_kw` in the same change as the bookings, with a book-then-replay round trip at derate 0.2 and derate 0 as its null.
2. **Experiment sizing: answered.** The top heat (`:1641`), the sizer's maximum and answer (`:1955`, `:1988`, `:2004`) and the adoptability check (`:2058`) go through `HousePlant`. Every remaining census site has a disposition.
3. **M8-C and sysid: answered.** The band and derate arrive on `HousePlant.pump`, which `HousePlant.of_params` fills and `coordinator.py:10781` already passes. The harness calls `step` with no `house`, so the note expects 25 to 12, and a named check covers the 12.
4. **Inverses: answered.** `power_for_heat_per_cop_kw`, `added_power_for_heat_per_cop_kw`, `dhw_power_kw`, `dhw_added_power_kw` and `refill_power_kwh` are floored here, with a tree check on their production calls.
5. **`dhw_planner.py:875`: answered.** Both sides read `valve_store.dhw_coil_debit`. `dhw_draw_scale` never exceeds 1, so a planner bounded at scale 1 never counts on more relief than the walk gives.
6. **`sysid.py:250`: answered.** It reads `floor_weighted_room`. A sweep of the tree found one other such spelling, the valve equilibrium (`valve_store.py:368`), already listed. The clamped losses have a disposition.
7. **#4769: answered.** The sweep is a counted census over setups and COP readers, cited in the body. The members are #4650 and #4652, and the census reads both bounds.

## Decisions

Both round-1 decisions are ruled, at `refs/heads/inbox/r12-seam-plant-laws` line 1. None is open.

- (a): "keep the space solve's batch and the dhw_power inverses (dhw_power_kw, dhw_added_power_kw, added_power_for_heat_per_cop_kw, refill_power_kwh) in THIS group". The note does. What it still carries to R12-SEAM-solver-dhw-legs is the hot-water planner's own search, in `dhw_planner.py`, which that group holds.
- (b): the group may edit the files outside its roster entry "only for the sites its findings name; list each such file and site in the note". The note lists them.

## Checked and holding

- The space objective and its batch twin already receive the hot-water plan (`optimizer.py:5629`, `:5689`), so `WeatherSeries.dhw_power_kw` needs no new data flow there.
- Siblings: of the open designs read, R12-NZONE-PHYSICS names this group as a predecessor and re-reads its merged diff. None names a function or field this note adds.

## Notes for the fixer

- `Carry: R12-SEAM-plant-laws (item dr2-1)`: `_tighten_buffer_caps` (`optimizer.py:5400`, inverse at `:5426`) replays the space schedule on the raw `weather`, and `optimizer.py:4985` runs it on solves with a hot-water plan too. It is not a caller of `_with_buffer_exo`, so the note's file list does not name it. The note's own rule covers it: `result` holds both legs. Pass the hot-water draw and invert at the combined level. Otherwise, with a derate, it sees more heat than the objective did and cuts the caps too far. This is a carry and not a revise point because the design's shape does not change.
- `Carry: R12-SEAM-plant-laws (item dr2-2)`: `dhw_charges.py:187` and `dhw_planner.py:2148` call `dhw_heat_kw` with a COP of 1.0 to get heat per unit of COP. With the floor inside that law, a COP of 1.0 always floors and the derate vanishes, so `_to_ceiling` asks for too much draw. Pass the step's real COP, and test a fill to the ceiling at derate 0.2.
- `Carry: R12-SEAM-plant-laws (item dr2-3)`: `refill_power_kwh` is reached through `_refill_law`, whose callback receives only heat over COP, summed over stores with different COPs. Settle which COP floors that sum, and keep the scalar and batch settlements on the same float.
- `Carry: R12-SEAM-plant-laws (item dr2-4)`: M8-C calls `power_for_heat_per_cop_kw(p, demand / cop)` with two arguments. Keep that call valid, so the finder's harness runs unedited at head.
- `Carry: R12-SEAM-plant-laws (item dr2-5)`: the round-2 note dropped round 1's evidence paragraph. It still applies: one check per issue, red at main; `tests/wood_advisor.py` for #4695 and the hybrid level; the finder harnesses at both ends; the mutation proof on the floor in `derated_cop` and the bound in `direct_excess_kw`.
- `Carry: R12-SEAM-plant-laws (item dr2-6)`: show the #4769 census red at main for both #4650 and #4652. Its axes have no wood tank with a coil, though it says it reads the wood maximum; add that setup.
- `Carry: R12-SEAM-plant-laws (item dr2-7)`: a tank at the inlet has a draw scale of 0. `dhw_coil_debit` must not divide by it when it returns the unmet share to the nominal draw.
- Round 1's carries dr1-1 to dr1-5 stand. The note addresses dr1-1, dr1-2, dr1-4 and dr1-5; dr1-3 is met by taking the excess off the pump's heat, the circuit and the balance alike.
