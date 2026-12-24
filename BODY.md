The solver plans a house stored as any number of zone groups, and holds each group to its own comfort (R12-NZONE-SOLVER, ADR-R12-033 Stage A).

stacked on 11c74a8bf6 (handoff/r12-fix-nzone-physics, with the schema at 2d9479b74e and plant shape part 2), eacf481480 (handoff/r12-fix-solver-tank-credit) and 1d8f7cf780 (#4871). Design: 3dad8dc1ca, approved at 88d17cf5ca.

- **One table.** `zone_solver.py` states the house as rows: its groups, its two floors or its one zone. The breach cost, the stored heat, the caps and the reference thermostat run over the rows. A house without groups gets the same floats as before.
- **Own comfort.** `away.solve_bands` adds `zone_bands`, per group only the fields its stored figures decide. `zone_configs` reads them back, an override included. A group without figures is the house in every mode.
- **Degree tiles** also send `zone_shift_c` on a house with groups, so every group's targets move by the tile's degree.
- **Judged per group.** The settlement measures each group against its own target. The breach report, the step reasons, the why-now drivers and the pin release read the group with the least margin over its own floor.
- **Room lift per group.** `rooms.resolve` and `floor_limits` answer per group. The coordinator passes no group temperatures yet, so the lift stays gated as `house_unknown` until R12-NZONE-CYCLE-SURFACE.
- **Result.** `OptimizationResult.zone_temps` holds each group's air by id.

### Two things beside the approved design

- **Section 6 is amended by the orchestrator's ruling of 2026-12-24: the groups' reference opens settled.** The design started each group at its own target. One pump in a fixed split then drifts, and the saving books the drift. The stock two floors at -5 C, flat, no valve: 45.84 kWh a day and 0 drift as two floors; as two groups, started level, 49.44 kWh with 8.59 kWh of heat booked. `settled_floors` now serves groups too, and both read 45.84 kWh (45.85 and 45.85 behind a valve). One group, and a house with a group that has no emitter, open level.
- **The continuation covers every start.** Section 3 left it to the split-house test whether the solver tolerates a floor price that grows with K. It did not: on a day whose floor binds, one zone cut into 32 groups cost 89.7 against 81.6 with hot water, though the K = 1 plan scores the same under K = 32. The two-floor solve already refines its first start at half the price, 1/K. With groups every start now descends at 1/K of the price, on both solve paths, and the best joins the plain guess.

| Same house, objective | K = 1 | 2 | 8 | 32 |
|---|---|---|---|---|
| -18 C, no hot water, before | 70.23 | 72.48 | 72.60 | 72.99 |
| -18 C, no hot water, now | 70.23 | 70.88 | 70.67 | 70.77 |
| -18 C, hot water, before | 81.58 | 82.15 | 87.10 | 89.74 |
| -18 C, hot water, now | 81.58 | 80.93 | 81.55 | 81.43 |
| 5 C, no hot water, now | 5.047 | 5.047 | 5.047 | 5.047 |

K = 1 alone moves from 69.99 to 70.61 over four BLAS kernels (0.9 %), so the test allows 1.8 %.

### The review's notes

- ns-13: a valve hold asks the warmest of the groups' floors; a solve with `smart_write` and a price peak is tested.
- ns-14: `zone_away_drops`, each group's own.
- ns-15: `mold_cap_c` is the group's target before away where it stores a day figure, else its stored maximum. The guard's series arrives cut at the house's target, asked or stored, so a card ask reaches such a group.
- ns-16: R12-SEAM-modes is on main and in this head.
- ns-17: the files are `zone_solver.py`, `optimizer.py`, `rooms.py`, `away.py`, `whatif.py`, `price_tiles.py`, `slot_drivers.py`, `comfort_floor.py` and `valve_store.py`; `ledger.py` and `coordinator.py` are untouched.
- ns-18: `ECONOMY_ABSOLUTE_FLOOR` is imported. The widening rule has one copy, `widened_floor`, which the house and the groups call.
- One reading differs from the spike: a tile asked of a house at home reaches the groups without bands. The spike would have moved a holiday figure two degrees there; it moves one.

The two carried halves of the flat-price finding need nothing here: #4871 made the check a fixed plan, and tank-credit prices the span.

### Combinations (D12)

| Setup | No groups stored (null) | Groups stored |
|---|---|---|
| One zone, two floors | bit-identical | K = 1 to 32, each its own band |
| Buffer none, small, store | bit-identical | one tank row; its cap uses the groups' summed demand |
| Valve none, manual, read, write, direct slab | bit-identical | settled reference; one valve target |
| Wood tank | bit-identical | a store of the settlement |
| Hot water off, separate, combi | bit-identical | both paths read the groups from the one-row batch |
| Room list, lift on | bit-identical | per group, gated until the group temperatures arrive |
| Economy, open window, away, holiday | bit-identical | by the group's own figures |
| Card ask, degree tile | the same asks | follows the house where the group stores nothing |

### Cost

CPU seconds of one 96-step solve, one BLAS thread, the -18 C day: stock one zone 2.2; K = 1, 2, 4, 8, 16, 32: 4.3, 9.1, 8.3, 9.8, 18.7, 29.0. A mild day: 1.8; 2.2, 4.9, 5.3, 5.9, 10.2, 16.2.

### Alternatives considered

- A third arm for groups beside the two old ones lost: each rule would have three copies.
- Averaging the linear breach over K would also have passed the split test, but a small cold room would pay 1/K of the price.
- Settling the groups in a second function lost to widening tank-credit's.

## Head

89a40b4efec6f4cb71b4e53bd469406c3abdf657

## Mutation proof

- `PROOF custom_components/heatpump_optimizer/zone_solver.py:471 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

By hand, each in its own copy of the tree, against the zone block of `tests/features_plan.py`:

- the exchange sign turned: 'stored heat counts each group's air to its own target' and two more red
- the shift applied before the clip: 'a degree tile moves every target of every group' red
- the `zone_shift_c` cast removed: the degree-tile check red
- the 1/K descent removed: 'one zone cut into K equal groups plans as the one' red
- the least margin replaced by the coldest group: 'the binding group is the one with the least margin' red
- `settled_floors` kept to two floors: 'groups open settled whatever the two-floor flag says' red
- cost weight 0.5 replaced by the area ratio: 'two floors read the zone table to the bit' red

## Null control

- Twelve stock plants (one and two floors, with and without hot water, valve none, read, manual) solve to the bit as on the merged base, every field of the result compared.
- 57 golden scenarios against the merged base: no drift, both claim files untouched.
- Every new check carries its null: a group without figures, a house without groups, or equal targets.

## Figures

| Figure | Command |
|---|---|
| 42 zone checks | `PYTHONPATH=tests/hastub python3 tests/features_plan.py` |
| 57 goldens: nothing drifts against the stacked base; tank-credit's claims, already in that base, read as unused there | `python3 tests/env_drift.py --all <tank-credit's base merged with 740a5e5f5e>` |
| structure: class excess 15983, module excess 20794, methods over 150 lines 11 | `python3 tests/structure.py` |
| strict typing errors 0 | `python3 tests/typing_ruler.py` |

At the merge b0145a6a19 all 32 scripts that reach the diff were run whole, `tests/features.py` (6488 checks) and `tests/features_plan.py` (445 checks) among them; every one passes but the four under Red checks. Twelve stock plants solve bit for bit as on the stacked base. After it only comments were cut, on an equal AST, and the scripts that read the source were run again at the head: `tests/entities.py`, `tests/doc_claims.py`, `tests/class_ratchet.py`, `tests/structure.py`, `tests/typing_ruler.py`, `tests/guard_pins.py` and `tests/harness_headers.py`, with the same result.

The cost, drift-of-the-reference and split-house readings were taken with throwaway drivers; the split house and the two-floor equality are also checks in the suite.

## Red checks

- `tests/backtest.py`, 'storage pays where the spread is wide, beyond any arm asymmetry': red on tank-credit's own head, whose repair is in progress. It is taken here by merge when it lands.
- `tests/entities.py`, 'the unpinned total may only fall': 911 unpinned sites against a cap of 779. The stacked base alone reads 787. The 52 pins of lines this diff moved or rewrote are removed. Moved code loses its pins; `mutation-autofix` re-pins killed sites.
- `tests/harness_headers.py`: `dev/audit/harnesses/duty_switch_seeded_descent.py` lacks the thread pin that main's contract scan (#4888) now asks of it. The file is tank-credit's, byte for byte.
- `tests/doc_claims.py`, the comment ratchet: one sentence over 40 words in `tests/features_plan.py` ('What the live half never reads'). It comes with the trial stack 740a5e5f5e, byte for byte.

The branch is merged with the trial stack 740a5e5f5e. In its one conflict, `_publish_breach_reports` keeps the stack's per-step gaps and takes them against the binding group's floor. The stacked base reads 4516 units in audit scope D5 s4 against a cap of 4500, so 34 comments that restate the next line are cut from `optimizer.py` and `valve_store.py`; the head reads 4497.
- `tests / mutation` at 89a40b4efec6: red by construction on the 367 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

Of the 146 sites this diff adds or edits, none is left alive without a reason. Two are ties with a triage in the ledger. The rest are killed and are pinned by `mutation-autofix`.

- `custom_components/heatpump_optimizer/away.py:425 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/comfort_floor.py:15 CONST`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/comfort_floor.py:46 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/comfort_floor.py:46 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/diagnosis.py:71 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/ledger.py:87 CONST`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:265 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:265 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:273 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:275 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:375 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:407 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:407 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:410 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:869 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:878 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:964 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:966 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:966 CMP_BOUND`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:966 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:969 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1042 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1065 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1078 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1079 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1079 CMP_BOUND`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1079 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1082 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1089 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1091 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1092 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1096 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1109 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1275 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1277 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1308 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1332 CONST`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1732 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1736 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:1739 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:2790 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:2801 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3478 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3481 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3532 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3568 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3576 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3577 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3589 CMP_BOUND`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3589 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3591 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3605 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3609 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3753 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3753 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3755 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:3761 CLAMP_DROP*2`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:4028 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:4034 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:4079 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:4931 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:4933 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:4952 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:4962 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5036 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5120 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5183 CMP_BOUND`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5183 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5329 CMP_BOUND`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5425 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5451 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5540 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:5545 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6158 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6162 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6169 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6169 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6171 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6173 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6307 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6389 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6393 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/optimizer.py:6395 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/price_tiles.py:241 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:138 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:214 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:221 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:223 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:223 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:223 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:357 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:357 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/process_plant.py:357 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:333 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:335 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:360 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:398 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:402 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:404 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:414 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:416 CLAMP_DROP*3`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/rooms.py:417 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/slab_seed.py:128 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/slab_seed.py:134 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/slot_drivers.py:58 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/slot_drivers.py:61 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:271 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:272 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:274 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:411 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:422 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:422 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:635 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:640 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:640 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:659 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:676 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:2133 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:2153 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:2156 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:3245 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:3658 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:3732 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:3956 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:3960 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:4098 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/thermal_model.py:4103 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/topology.py:920 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/topology.py:933 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/topology.py:936 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/topology.py:938 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/topology.py:943 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/topology.py:1041 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:104 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:104 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:382 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:465 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:511 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:513 CLAMP_DROP*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:515 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:532 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:538 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:542 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:544 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:545 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:551 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:694 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:699 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:701 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:701 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:882 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:966 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:969 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1001 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1008 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1014 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1049 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1123 CMP_BOUND*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1127 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1134 CMP_BOUND*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1138 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1138 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1195 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1222 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1284 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1303 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1330 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1343 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1346 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1352 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1364 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1366 CMP_BOUND*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1366 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1368 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1396 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1398 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1404 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1405 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1406 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1407 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/valve_store.py:1412 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:31 CONST`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:45 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:45 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:50 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:55 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:100 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:102 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:106 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:108 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:112 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:114 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:120 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:124 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:129 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:131 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:133 CMP_BOUND*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:133 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:139 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:146 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:154 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:154 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:154 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:157 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:157 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:157 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:159 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:164 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:169 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:171 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:173 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:174 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:177 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:179 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:183 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:192 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:192 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:196 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:202 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:204 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:206 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:211 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:219 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:219 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:221 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:223 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:238 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:241 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:243 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:245 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:245 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:252 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:257 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:262 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:262 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:282 CMP_BOUND*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:282 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:286 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:295 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:298 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:311 BOOLOP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:311 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:313 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:315 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:317 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:327 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:347 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:374 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:378 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:388 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:415 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:432 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:461 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_groups.py:462 CMP_BOUND`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:105 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:116 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:120 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:122 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:123 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:127 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:128 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:128 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:168 CLAMP_DROP`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:206 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:210 CLAMP_DROP*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:211 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:217 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:236 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:242 CLAMP_DROP*2`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:263 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:266 GUARD_OFF`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:268 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_physics.py:363 RETURN_DEL`: comes with the stacked heads or is killed there; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:32 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:58 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:82 CLAMP_DROP*2`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:82 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:89 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:90 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:91 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:92 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:93 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:115 CLAMP_DROP*2`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:120 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:124 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:126 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:127 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:131 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:132 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:133 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:133 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:136 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:138 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:140 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:149 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:151 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:154 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:160 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:163 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:164 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:168 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:169 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:181 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:185 CLAMP_DROP*2`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:186 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:190 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:195 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:201 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:207 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:207 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:213 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:225 BOOLOP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:225 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:226 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:227 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:228 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:262 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:288 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:290 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:292 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:298 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:303 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:311 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:330 CLAMP_DROP*2`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:344 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:359 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:359 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:363 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:367 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:372 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:377 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:379 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:399 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:403 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:404 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:405 CLAMP_DROP*2`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:406 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:419 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:440 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:443 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:445 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:446 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:470 CLAMP_DROP*2`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:471 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:485 CLAMP_DROP`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:488 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:500 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:504 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:505 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:510 GUARD_OFF`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:513 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:525 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.
- `custom_components/heatpump_optimizer/zone_solver.py:534 RETURN_DEL`: killed by the zone block of `tests/features_plan.py` or a script that pins the older line; `mutation-autofix` pins it.

## Architecture score

dS +0.0000 NULL; computed attribute reads fall from 30 to 27.

## Forward-carry

- The two coordinator arguments of the room lift, the house rails (`delivered_floor_c`, `early_cutoff.py`) and K columns of room heat. Carry: R12-NZONE-CYCLE-SURFACE
- The what-if editor should say that a group with its own figure does not follow a house ask. Carry: R12-NZONE-CARD-DOCS
- `tests/features_plan.py`, the outlet check of plant shape part 2: tank-credit's span price no longer charges the combi past the outlet at a peak of 6.0, so the check's peak is 20.0 here. Whichever of the two merges second needs it. Carry: R12-SEAM-solver-tank-credit

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
