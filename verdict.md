Fix review: blocked ab8602d745a87e5673f805c0da252bae2592e9b6 code: the new switch-on pass captures the number a pump shows while off as the user's baseline, and Off writes it back

pending-ci: gate

Reviewed: the group's one commit on b1ba6677, against ADR-R12-008, the roster brief with its carries, the finding texts and the draft body.

## Blocking

**The supply switch's switch-on now starts a pass at the instant the switch reads on (`pump_arbiter._listen`), when the set-point entity can still show the pump's off number.** `ev/switch_on_probe.py` runs the real coordinator class on the stub: pump's own set-point 45, off number 25, plan 38, the entity leaving the off number 3 s after the switch (25 s gives the same).

| Case | b1ba6677 | this head |
|---|---|---|
| no baseline armed, write taken | baseline 45, Off writes 45 | baseline 25, Off writes 25 |
| the same, indoor set-point (own 21, off 16) | baseline 21 | baseline 16 |
| baseline armed, the pump drops that first write | 38 written and held | reads 45 after 3 min, two misses, the "does not hold a write" repair raised |
| null: the entity already shows its own number at switch-on, no baseline armed | 45 | 45 |
| null: baseline armed, write taken | 40 | 40 |

The first case is stored and survives a restart. It needs a pump that is off when control first writes after an On or a new setup. The second needs a pump that ignores a write as it starts. The body gives the first hazard itself as its reason not to write ahead of the switch; the listener meets it a moment later.

**Restart of Home Assistant while the pump is off** (`ev/restart_probe.py`): a stored baseline of 40 stays 40 at both ends, so the restart itself captures nothing. With nothing stored it is the first case again (45 against 25). With a stored baseline and a dropped first write it is the second case, because the record is stored too (38 held against 45 left). An unavailable or unknown set-point at switch-on is not captured and not written, at both ends.

Wanted: both cases, and each across a restart, as failing checks first, with their nulls, and the finder's `m3_switch_on_order.py` still at 0 in every arm. Carry: R12-SEAM-actuation-step

## What holds

| Harness | b1ba6677 | this head |
|---|---|---|
| `m3_minrun_resolve.py` modbus_tank_asked_s | 325 | 0 |
| `m3_tail.py` late, null_late | 2, 0 | 0, 0 |
| `m3_switch_on_order.py` after partial, tank asked | 60 | 0 |
| `b9_dhw_lease.py` max_dhw_only_min | 173 | 91 (room_below_plan 1 at both) |
| `entB_block_space_gate.py`, clock frozen | 1, null 1 | 0, null 1 |

By reading, nothing blocking in: the late cut behind the step gate, the lease on the served duty and its two resets, the block's rows, the displace noted on a landed send, the lag's clock, the valve and frequency rounding, the silent ceiling, and the three tank minimums turned into store temperatures.

## Merge

One conflict with 0437a8e4 and the same one with 1a9285d3: `boost.py`, `persist_room_source`. Both changes are wanted: keep this head's `if await save_held(...)` and call the renamed `room_source_store`. The new check in `tests/features_actuation.py` that replaces `_room_source_store` must follow the rename. I read that merge as a delta.

## Not run

- `tests/features.py`, `tests/features_actuation.py`, `tests/manual_plan.py`, `tests/block_duty.py`, `tests/entities.py`, `tests/structure.py`, `tests/stress.py`, golden, closures, class enumerators and every mutant. pending-ci: gate

## Findings

- Note: a residual that both ends share. While the supply switch itself reads unavailable, the pump does not count as off. A pass at start-up then captures 25 as the baseline where none is stored, and with one stored it can latch the write as not held. The rule wanted above could cover it: capture nothing while a configured switch does not read on. Carry: R12-SEAM-actuation-step
- Note: the on/off rule for the card's silent windows (the ceiling is dropped, the window stays silent) stands in the code only; `docs/configuration.md` tells the reader about the pump's own schedule, which keeps the pump off instead. One sentence is owed. Carry: R12-SEAM-actuation-step
- Note: the body says the ledger plans a lapsed step as the baseline "as before". Under Observe that is new: the lease no longer runs there, so the step stays hot water, as the new check states. The body should say so. Carry: R12-SEAM-actuation-step
