Design review: approve 2651b7376ea628448b34d8fa50c666f86df43485

Group R11-OWNER-FLOW-METER-HEAT, round 2. I read `design.md` from a detached worktree at 2651b7376e and checked its claims against the tree at 17e6fb1fbb. The note's stated base, 9425e7af4f, is an ancestor of 17e6fb1fbb, and `custom_components/` is identical between the two. I also read the previous verdict 1ad1a65404 and `git diff 17a62c1444..2651b7376e`. The harness reported no token count.

## Round-1 points, closed

1. class-open (diverter): closed. (b) now gives both placements. (c) gates the running branch on `heat_energy.observed_duty` (heat_energy.py:219) and `heat_sees_dhw`. A DHW run on a space-side meter reads `None` and raises no problem. The matrix carries both diverter rows. The call site moves to after `_observe_heat_energy`, so the cycle's own signals are read. At coordinator.py:6595-6623, the old and new positions have `rooms.record`, `supply_hold.cycle_pass`, `pump_signals.read`, `pump_arbiter.own` and `_observe_heat_energy` (coordinator.py:1123) between them. I grepped all of these, and none reads `_flow_bias` or the water temperatures `observe_water` writes. `observe_water` is the only caller of `read_heat_output_kw` (flow_meter.py:150), so the guard has one site.
2. harness: closed. The harness is at acd3d9156f (`dev/audit/harnesses/r11_owner_flow_meter_house.py`). It voids the run unless P0 and PC hold on the `house` arm (lines 50-51 and 211, exit 2). The emitter-node input is prototyped inside the harness. R1 is dropped, with its reason given. R2's arm uses the emitter input. R3's wood row (-9.08) and emitter-ΔT row (+20.00) return to within 1 %, which meets the threshold stated in round 1. The post-hoc condition is labelled as post hoc, and the slab-row cost is routed to the owner.
3. architecture-unsound (hybrid composition): closed. The serial order is COP-source, P1, hybrid part 1, P2. Hybrid part 1 is the one owner of the emitter-node law. Where both keywords are set, measured q wins and f divides it. The three valve functions (thermal_model.py:2333, :2504, and the batch branch) are in the hot files. The D8 re-decision is carried to R11-OUTSIDE-HYBRID-SOURCE.

The round-1 carries n1-n4 are absorbed into the note. The null control holds as claimed. Of the coordinator goldens, `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal` and `coord_two_zone` name `flow_meter_entity` only as an unconfigured `sensor_gap_advisor` feedback gap. None of them configures the flow-plus-probes triple, so only `tests/golden/config_flow.json` moves, as the note states.

## Notes for the fixer

- The head commit 2651b7376e deletes the harness that acd3d9156f added, so it is not in the tree at the reviewed SHA, and a fixer branch cut from main will not have it. P1/P2 must land it under `dev/audit/harnesses/`, classified per `tests/closure.py` (closure or `INERT`), so that the run at both ends and the fix review use the same file. Carry: R11-OWNER-FLOW-METER-HEAT (item r2-1)
- The hot files list the inlined batch branch, but the note also says "only the scalar step takes the keyword" and that batch parity holds at `None`. Touch the batch branch only as far as hybrid part 1's return shape needs. Add a scalar-versus-batch parity check at keyword `None`. Carry: R11-OWNER-FLOW-METER-HEAT (item r2-2)
- The note's claim that nothing between coordinator.py:6595 and :6623 reads what `observe_water` writes is shown by grep, not by a test. Add a test that pins the order: `observe_water` runs after `pump_signals.read` and `_observe_heat_energy` in the same cycle. Carry: R11-OWNER-FLOW-METER-HEAT (item r2-3)
- The 0.02 kg/s minimum flow is a new constant (`FLOW_MIN_KG_S` does not exist at 17e6fb1fbb). Name it in `const.py` and pin it in `docs/configuration.md`, as the note's first fixer note says. Carry: R11-OWNER-FLOW-METER-HEAT (item r2-4)

## Decisions still open (owner), named at approve

No fixer is dispatched before the owner's ruling on these is quoted here.
- decision: owner. The thermal power entity ranks above flow-derived heat. The note keeps this default; it is today's behaviour.
- decision: owner. P2 trades R3's slab-transfer row (+0.71 → +3.28) for the wood row and the emitter-ΔT row (-9.08 and +20.00 → under 1 %). The note's default is to build P2.
