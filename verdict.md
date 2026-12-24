Fix review: merge 8c4cc0581d0bd9021b9b268486b02cac3d4bedee

pending-ci: gate

Delta reviewed: 89a40b4efec6f4cb71b4e53bd469406c3abdf657 to this head. The full reading of the group is the verdict 8b8f695b on that head, which one name blocked. That name is cleared, and the finding beside it is built.

## What changed since

- **The block.** `zone_solver._bounds` is now `_band_edges`, in its two places. `python3 tests/closure.py no-copies` prints that no test file defines a symbol production also defines.
- **The store room.** The exception for a group without an emitter is gone from `_thermostat_held_state`. The earlier reviewer's own probe, unchanged, at this head, -5 C, a day of the reference:

| store room | without a valve: opened level | without a valve: as booked | behind a valve: opened level | behind a valve: as booked |
|---|---|---|---|---|
| no target of its own (21 C), no emitter | 47.9 kWh, drift +14.4 | 41.9 kWh, drift -0.9 | 48.7 kWh, drift +17.3 | 42.2 kWh, drift 0.0 |
| the same with 1 % emitter | 47.0, +13.0 | 41.7, -0.9 | 46.5, +12.9 | 41.6, 0.0 |
| 17 C, no emitter | 37.0, +1.0 | 36.3, -0.9 | 37.1, +1.8 | 36.5, 0.0 |

  These are the figures he predicted from his copy. The new check holds both plants, and its level half shows that it can fail.
- **The merge with batch B f452357c.** Three test files conflicted; both sides are kept in each, and the frozen line count is the merged one. No production file conflicted.
- **The comment cuts** remove comments only. No statement moves with them.
- **One older check** in `tests/features_plan.py` handed the optimizer a parameter object where its signature asks for a model; it now hands it a model. The three closure rows follow the new import of batch B.

## Run at this head

- `tests/structure.py` passes. No budget row of this group goes up.
- 14 stock plants, every result field hashed: the same as at 89a40b4e.
- The earlier reviewer's whole solves of 1, 2 and 4 groups, unchanged. Free and under a fuse ceiling every figure is the same as at 89a40b4e. Under a capacity price the figures move, also on the stock two floors (objective 30.6387 to 30.6388), so the move comes with batch B's solver. The groups gain: 30.289 to 30.179 with two, 33.791 to 32.777 with four. Published cost is still power times price, no step passes its ceiling, and the projected peak is 1.78 kW as before.

It merges without conflict with main 4230235a, batch B 4623d0ed and the input-boundary group f07477bf.

## Findings

- nz4-1 (note). A store room without a target of its own is held at the house's 21 C by the reference as well. To get there the reference heats the other rooms to 24.7 C and buys 41.9 kWh, against 36.3 kWh when the room is given 17 C. The plan is judged by the same target, so the comparison is fair, but the user pays for warmth nobody asked for. The form that lets a user store groups should ask for a target, or a lowest temperature, for a room without an emitter. Carry: R12-NZONE-CONFIG-FLOW
- nz4-2 (note). It conflicts with batch C 7ead43eb in `away.py`, `optimizer.py`, `tests/features_model.py` and `tests/features_surface.py`, and with the money settlement 4a90d7e9 in `optimizer.py`, the claimed golden values and four test files. The merged head needs a reading of those hunks. Carry: dismissed: read as a delta on the merged head

Not run here: `tests/features_plan.py` and the other whole suites, the goldens, `tests/typing_ruler.py`, `tests/entities.py`, the closures, the mutants, `tests/stress.py` and the full gate.
