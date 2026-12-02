Design review: revise 9e0b51c255eddd7f1a783d08bc18d9ea4e0b0b70 class-open

Round 2 (delta review, owner ruling on later rounds). Reviewed `git diff d3aa740c 9e0b51c2` on `design.md` from a detached worktree at 9e0b51c255; tree read at origin/main 9ad238f108 (the note's base, unmoved). Design ref unmoved at verdict time. The COP sibling was read at its approved tip `design/r11-outside-cop-source` 37fdcb7a13 (verdict f6691adc). Merged sibling R11-OWNER-EXTHEAT-OVERRIDE (#3874) checked against D8: no seam conflict (the switch is inert when the detector is built disabled). Request 4001 read as data.

## Revise point

1. **class-open, space trajectories built outside the objective (D3 "by construction", section 7; `optimizer.py:5965`, `:6005`, `:5252`, `:2072`).** D3 keeps the source off `WeatherSeries.from_horizon` and attaches it only in the objective, so every other consumer of a from_horizon weather simulates the house without the source unless the note rules it in. Section 7's track grep lists these callers for unpacking but rules none in or out, and three of them are the point-2 class in another call:
   - `_optimize_with_dhw` publishes its trajectory and takes its end state from `simulate_trajectory_with_dhw(weather=WeatherSeries.from_horizon(h), ..., end_state=published_end)` (`optimizer.py:5965-5979`), and `optimized_end = published_end[0]` (`:6005`) feeds `_settle_horizon`. On any house with hot water planned, the published plan and the end state sag exactly as round-1 point 2 described for `_replay_end_state`, and `_replay_end_state` is not called on that path, so part 2's replay null (invariant vii) does not reach it.
   - `_tighten_buffer_caps` re-simulates "the same physics the objective did" (`optimizer.py:5252`) from the caller's `weather`; with the store share changed by the source the refused-heat steps move, so caps would be cut on a trajectory the solve does not believe.
   - The combi space-net walk (`optimizer.py:2072`) reads the buffer under the space schedule; note n3 asserts no hot-water figure moves but no part puts the series there.
   Fix wanted: either (a) rule each of `:5965`, `:5252`, `:2072` and `dhw_planner.py:823` in or out in section 7 with its reason and attach the series at each one ruled in, extending invariant (vii) and part 2's null to `_optimize_with_dhw` (published last row and `optimized_end` equal the objective's trajectory with the mode on, on a DHW fixture); or (b) invert D3: `from_horizon` carries the series and `_compute_baseline_power` alone strips it (one exclusion site, enforced by the same part-2 reference null), which makes every other consumer correct by default. (b) is the smaller and sounder shape; either closes the class. `dhw_planner.py:823` is the wood-coil read and is out under D7's refusal with the wood group; say so.

## The eight round-1 points

1. Plant law: **resolved.** D2's water-side split is the series-lift balance: with W = ua·ΔT_design/spread, R = flow − q/W, f = (min(tank, L) − R)/(L − R) is the stratified-section share for both L = curve and a hold section above the curve (with a mixing valve the tank-loop flow is q/(c(L − R)), which gives the same f). Negative f books the source charging the pump's section; energy closes per step. Arm share is computed from mass flow in the harness, independent of the kernel's expression, and moves with spread and hold temperature.
2. simulate_step callers: **resolved for the eight sites named** (grep at base matches section 7; 6411 out, 6552 in, `_replay_step` at `coordinator.py:1029` in, `away.py`/`sysid.py`/`diagnosis.py`/`topology.py` out with reasons). The class is still open at the trajectory sites above; that is the revise point.
3. Goldens: **resolved.** Parts 1, 2 and 4(b) byte-identical; part 3 claims `config_flow.json` structurally with direction; block and `describe_setup` slot absent when off keep the `coord_*` fixtures and card states; `card_claimed_drift.txt` named.
4. Saving in three places: **resolved.** Terminal cap in `_terminal_cost` (objective; `_terminal_cost_batch` shares its `term_spec`, so the twin follows); settlement cap and `ledger.py` in part 4 under each answer; realised fuel stated as modelled via `_replay_step`.
5. Reference null: **resolved** as part 2's null. D3's construction is what opens the class in the revise point; option (b) there keeps this null as the enforcement.
6. Learner freeze: **resolved** as a stated, routed trade-off; narrowed row and consequence written. One gap is a carry (r6).
7. Layouts: **resolved.** Checked against `topology_layout_valid` (`const.py:455-480`): `two_tank_4way` needs a wood probe, so refusing with the wood group closes it; `valve_upper_direct_slab` and `no_valve` refused with keys; stored-then-invalid is inert with a reason.
8. COP assumption: **resolved in substance.** The approved COP tip 37fdcb7a `design.md:14` keeps `marginal_cop`, `compute_cop` and `compute_cop_dhw` signatures and states this group's seam unchanged; the hybrid reads no `lift_factor`. The preamble still cites the superseded 1a8fe6160e; carry r5.

## Routed decisions (not mine; the design is sound under either answer)

- decision: owner. Section 4's (a)/(b): parts 1 to 3 are identical under both; part 4 is specified for each.
- decision: owner. D8's learner trade-off on boiler-primary houses: the pump-or-source choice does not read the frozen learners; both outcomes (accept, or ask for another freeze shape) leave parts 1 and 2 unchanged.
- decision: orchestrator. Contributor's tank-connection answer: D2 states the behaviour for top-up (L = curve), held section (L = hold temperature) and whole-tank charging (mode plans no pump heat, documented). Not a block.

## Notes for the fixer

- Part 1's failing test (curve 35, spread 5, slab 24, tank 30) gives R = 30 only when the emitter's design flow-to-zone difference is 11 K; at the default `emitter_design_delta_t` 15 K, R = 31.33, f is about −0.36 and the source books about 1.36 q, not "the whole delivery". Pin `emitter_design_delta_t` in the fixture or assert f and both shares numerically. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r5a)
- Re-cite the COP sibling at its approved tip 37fdcb7a (`design.md:14`) in the part-1 body and re-check the three signatures at that group's merged head before part 1 opens. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r5)
- D8's "pump-side kinds keep learning" includes `Sample.PLANT` (tank standby, buffer, COP; `learning_freeze.py:38-39`). A negative store share or a held source section puts source heat into the tank the buffer learners read; part 3's freeze arm should cover PLANT's tank and buffer samples and refuse them in intervals where the modelled source charge into the store is above zero, keeping the COP sample. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r6)
- `Sample.CEILING` is in `_ROOM_AIR_KINDS`; state in the freeze arm whether the running-draw ceiling is affected by the source (it should not be: it is a pump draw), and pin it admitted. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r7)
- The round-1 carries r1 to r4 and the note's n1 to n6 stand as written. Carry: R11-OUTSIDE-HYBRID-SOURCE (item r8)

Seat tokens: the harness reports none for this seat.

Design review: revise 9e0b51c255eddd7f1a783d08bc18d9ea4e0b0b70
