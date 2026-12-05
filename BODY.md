R11-OWNER-HEAT-BLOCK, owner item (tvofi, 2026-12-04), built to the approved design `design/r11-owner-heat-block` c8db65340e2fa46c722bba6a703e0992735446c3 (Design review: approve, `design-verdict/r11-owner-heat-block` 2cf96ad5). The card gets a third panel under the two boosts with 2/4/6/8 h pills that blocks space heating, cooling and hot water for the chosen period, and looks and works like the boosts. Holds and protections override the block while they act and the block resumes (R-B). The block is open to all users through `set_boost`, like a boost (R-C). No finder harness: owner report; the design's synthetic fixture is `tests/block_duty.py`'s coordinator stub.

What moves, by owner (`boost.py` owns the change, the callers consult one predicate each):
- `boost.BoostState` gains `block_length`, the mirror of `length`. Start, extend and the clock-step hold run through the boost's own helpers over an (expiry, length) pair (`_slots`, `length_of(block=)`, `started(block=)`, `extend(block=)`). No helper is copied. `set_block` takes `CHANNEL_ALL` (every channel the entry has), `duration` and `extend`. A press under a live floor is accepted and shown held off.
- The full-block predicate `BoostState.full_block` is true for a panel block, for both switches on, or for the space switch on a tankless entry. Under it, `_zero_blocked` writes `heat_pump_on` false and mode `idle`, and `pump_arbiter.step_supply` returns false. A single-channel block keeps the `heat_pump_on` invariant. A space block writes the ECL displace minimum (`BoostOverlay.ecl_min`) and tags `space_reason`/`dhw_reason` with the new idle code `payload.REASON_BLOCK`.
- The hold-off verdict `boost.hold_off` replaces `release_blocked`. It runs once per cycle in `boost.apply`, is kept in `BoostState.held_off`, and is never persisted. A floor holds a block off for at least `HOLD_OFF_MIN` (60 min), then until its resume test fails by a margin: room `RESUME_ROOM_K` 0.5 K, outdoor `RESUME_OUTDOOR_K` 1 K (through `pump_arbiter.block_cold_lease`'s new margins), tank `RESUME_TANK_K` 2 K. `pump_arbiter._arbitrate` no longer pops a block.
- The cooling arm is `boost.supply_link`, wired as `supply_hold.block_link` inside `hold_supply`, `frost_hold.gate` and `fault_hold.gate` in `coordinator._write_supply`. Under a full block it writes OFF over cooling and sets the persisted mark `cool_off`. When the full block leaves force, it writes ON once until the switch reads ON.
- Store: `block_<channel>/hours` (only when not 2 h) and `block_cool_off` are declared in `store.py`. A 2 h block stores the bytes it stored before.
- `set_boost`: `block` field, `all` channel, refusals `boost_all_needs_block` and `block_length_needs_all`. `boost_invalid_duration` now reads "a boost or block lasts".
- Switches: a live block switch publishes its `started_at`/`finishes_at`/`duration` window, `block_release` while held off, and `cooling_not_blocked` on the space switch when the pump cools and no supply switch is readable.
- Card: `BoostStrip` draws the block row with the boost rows' own render, press, pending, countdown, +1 h, Stop and refusal paths. The new L keys `boost.block`, `boost.block_sub`, `boost.block_sub_nodhw`, `boost.start_block`, `boost.free_dhw`, `boost.free_space`, `boost.held`, `boost.cooling_continues` and `reasons.block` exist in en, sv and de.
- Learners: a space block freezes them like a boost: present in `blocked`, its end settles with the block's start (`_block_ended`, `freeze_end`, `_clear_spent`). The design said "present and in force". Presence also freezes a held-off interval, the fail-closed side `space_learning_frozen` names (a skipped interval loses convergence, a folded one corrupts a persisted parameter). This departure is raised for the reviewer.

The five carried items (verdict "Notes for the fixer"):
- setpoint-row: no actuator writes `action["setpoint"]` outside a boost. The block leaves the setpoint as planned, so `record_setpoint_override` books no block-time delta. Pinned by "setpoint-row: a block leaves the planned setpoint" in `tests/block_duty.py`.
- valve-target: a blocked step keeps the plan's `valve_target` (the tank-hold schedule, `coordinator.py`'s smart-write reads it). Pinned by "valve-target: a blocked step keeps the plan's valve target" and the D12 buffer row.
- marker-only-if-on: the mark is set only where the switch read ON. Pinned by "marker-only-if-on: a switch already off is not marked, and nothing turns it on at the end".
- cooling-holdoff-resume: a DHW hold-off during a full block in cooling ends the full block, so the link writes ON once and cooling runs for the hold. When the hold clears, the block resumes, writes OFF and re-arms the mark. Pinned by the three checks "a DHW hold-off during a full block in cooling writes ON once", "the ON landed", "the block resumes: OFF again and the mark re-armed". This is intended per decision (1).
- circulation-trace: `circulation.command`'s two callers are in `coordinator._async_drive_pumps`. The DHW loop's `on` comes from `pump_schedule.vvc_should_run_at` (the DHW schedule) and the space pump's from `pump_schedule.space_pump_should_run` over the solved plan's `power_schedule` (`_optimization_result`). `curve_driven` reads `heat_pump_on`/`displace_value`. Neither reads the action's power. Under a block the circulation pumps keep the plan's schedule and move water with no heat. None of them writes the supply switch.
- mode-idle-readers (design carry): the action's `mode` readers are `climate.py` (attribute), `sensor.py` (action sensor state), `debugger.py`, `heat_curve.py` (attribute), the `system_identification` tests in `pump_arbiter.py`/`supply_hold.py`/`boost.py`/`coordinator.py`, and `boost.overlay`'s hot-water relabel. None switches the supply. "idle" is not "system_identification", so no experiment path triggers.

Round 2 repair (verdict `verdict/4097`, blocked at 7aa7a9a4, architecture-unsound): the panel's +1 h re-blocked a channel the user had switched off, against the design's "`extend` adds to every live channel's block". `boost.set_block` now writes the channels `boost._block_targets` returns: a single channel is itself; `CHANNEL_ALL` is every channel the entry has, and under an extension (`active` with `extend`) only those whose block is live (`BoostState.block_active`, which a held-off block also satisfies). A freed channel stays free, so the +1 h no longer rebuilds a full block that writes the supply OFF over cooling. With no channel live (the card shows +1 h only while running), the press changes nothing rather than starting a block the user did not choose.

Alternatives measured and why each lost: (1) the filter inline in `set_block`, a function handed the coordinator: `score.py --diff 7aa7a9a4` read coord_footprint 2471 -> 2473, dS -0.0012 WORSENS. (2) a `BoostState` method: `tests/structure.py` read class_excess_loc 17011 -> 17015 against a zero-headroom budget. (3) changing `BoostState.extend`'s "off, start one of `delta`": that rule is also the single-channel boost's (`set_channel`), which the verdict does not block. Taken: a pure module function over the `BoostState`, coord_footprint 2471 -> 2467.


Round 3 repair (verdict `verdict/4097`, blocked at 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb, `class-open: axis d12 unenumerated`): the extend filter in `boost._block_targets` was correct but untested on the rows where no channel is live after it, so the reviewer's M1 (`... or entry`) and M2 (`if extending and len(entry) > 1:`) survived both scripts. No production line changes: `git diff 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb HEAD -- custom_components/ tests/golden/` is empty. The repair adds `tests/boost_duration.py`'s `_extend_matrix` and row X3, and `tests/block_duty.py`'s `_d12_matrix` row E9. Together they drive every row of the matrix below through `set_boost` (the switch's `async_turn_off` frees a channel, as the user would).

### D12 combination matrix of `set_block` / `_block_targets`

Axes: the setup inputs `set_block` and `_block_targets` read. The rule is `awk '/^def _block_targets/,/^async def set_extheat_block_ignored/' custom_components/heatpump_optimizer/boost.py | grep -oE "[a-z_]+\(coord\)|coord\.[a-z_]+|held\.[a-z_]+" | sort | uniq -c`. It returns one setup read, `has_hot_water(coord)`, which is the DHW axis: tank and combi both read true, tankless reads false. It returns one state read, `held.block_active`, which reads `BoostState.blocked` alone (`block_active`'s body). The other reads are `held_for`, `session_restored`, `persist`, `held.set` and `coord.async_request_refresh`. Buffer, secondary heat, mixing valve, control surface, emitters, zones and each optional sensor are not read here, so no row is drawn for them: the target set is the same with each present or absent. A block's effect per setup downstream of the targets is the round-1 `_d12_matrix` rows, which this delta does not change. Cooling is read downstream at the supply link, and the row where the filter decides it (E9) is drawn.

The values the code distinguishes: channel `all`/single; press start/extend/cancel; per channel at the press, live (`block_active` true: running, or held off by a floor) or not live (freed by its switch, lapsed but not yet expired, boosted, never pressed). Rows:

| row | setup | test name | expected | result |
|---|---|---|---|---|
| E1 | tank, all, extend, both live | `boost_duration` "extend: 60 adds an hour to every live channel's block, the start kept" | both +1 h | ok |
| E2 | tank, all, extend, space live, DHW freed | `boost_duration` "extend after dhw's switch-off adds an hour to space alone, dhw stays free" | space +1 h, DHW free | ok |
| E3 | tank, all, extend, DHW live, space freed | `boost_duration` "extend after space's switch-off adds an hour to dhw alone, space stays free" | DHW +1 h, space free | ok |
| E4 | tank, all, extend, both freed | `boost_duration` "D12 E4 tank, both channels freed: extend starts no block" | no block | ok |
| E5 | tankless, all, extend, space live (null control) | `boost_duration` "D12 E5 tankless, space block live (null control): extend adds the hour" | space +1 h | ok |
| E6 | tankless, all, extend, space freed | `boost_duration` "D12 E6 tankless, space block freed: extend starts no block" | no block | ok |
| E7 | tank, all, extend, space live, DHW lapsed unexpired | `boost_duration` "D12 E7 tank, hot water's block lapsed unexpired: ..." | space +1 h, DHW's lapsed end kept | ok |
| E8 | tank, all, extend, space boosted, DHW live | `boost_duration` "D12 E8 tank, space boosted beside a hot-water block: ..." | DHW +1 h, the boost kept, no space block | ok |
| E9 | cooling, tankless, all, extend, space freed (and live, its null control) | `block_duty` "D12 E9 cooling, tankless, space block freed: extend writes no OFF over cooling; ..." | freed: the link writes no OFF; live: the supply stays OFF | ok |
| E10 | tank, all, extend, space held off by a floor, DHW live | `boost_duration` "D12 E10 tank, space block held off by a floor: ..." | both +1 h | ok |
| S1 | tank, all, start | `boost_duration` "a six-hour panel block blocks space and hot water for six hours each" | both blocked 6 h | ok |
| S2 | tankless, all, start | `boost_duration` "a tankless entry's panel block is its space block alone, a full block" | space alone | ok |
| C1 | tank, all, cancel | `boost_duration` "active: false clears both channels" | both cleared | ok |
| C2 | tankless, all, cancel | equivalent to C1 and S2: the same `return entry` line with `entry = (space,)`. E6's freed state is reached through the space switch's cancel. | space cleared | equivalent |
| X1 | tank, single channel, start or cancel | `boost_duration` "null control: a single channel's lengthless block is the switch's two hours, unstored length"; `block_duty`'s switch rows | that channel alone | ok |
| X2 | any entry, single channel, extend or length | `boost_duration` "a single channel's block with a length is refused, translated" | refused `block_length_needs_all` before `set_block` | ok |
| X3 | tankless, single DHW block | `boost_duration` "D12 X3 tankless: a hot-water block is refused like a hot-water boost, nothing blocked" | refused `boost_no_hot_water` | ok |
| — | cooling, tank, all, extend, both freed | equivalent to E9: the same empty target set as E4, so no full block and no OFF | no OFF | equivalent |
| — | cooling, tank, all, extend, one freed | not a full block (`full_block` needs every channel), so the round-1 check "invariant: a single-channel space block keeps heat_pump_on and the plan's mode" applies | no OFF | equivalent |
| — | lapsed or boosted on a tankless entry | equivalent to E6: `block_active` is false for each, and E7/E8 pin that on the tank | no block | equivalent |

Null control: E1, E5 and E10 are rows whose behaviour the repair must keep, and each passes with the repair reverted. The production and golden diff of this delta is empty, so no install's goldens move.

## Head

cfe00ec2223d4ea474fa740300a00ea0e9c397db, measured 2026-12-05T23:20Z against origin/main 3f27f27d600a4427b574d282377658979ecb700f (merge base: 3f27f27d, `git merge-tree --write-tree origin/main HEAD` exits 0). It is three commits on the reviewed head aa887ab897d2695a613654a8a4f7d70875bbf4c5:
- 55d64109c0992a27f34ce0583009171463248149, the merge of origin/main 3f27f27d600a4427b574d282377658979ecb700f into 7292082024b0fc977c91e036ee9e456aa2ab56b8 (parents in that order; `git diff aa887ab897d2695a613654a8a4f7d70875bbf4c5 7292082024b0fc977c91e036ee9e456aa2ab56b8` is empty, the same tree).
- 980167ceaed968b1e656d978aa9df90e1e289e60, `python3 tests/structure.py --record` at the merge: `module_excess_loc` 21670 -> 21669 and `recorded_at`, the row structure.py names `IMPROVED AND NOT YET RECORDED` on the merged tree; no row raised.
- cfe00ec2223d4ea474fa740300a00ea0e9c397db, the merge of aa887ab897d2695a613654a8a4f7d70875bbf4c5 into 980167ce (parents in that order), so the head fast-forwards from the PR head; `git diff --stat 980167ce cfe00ec2` is empty.

Delta for re-review from aa887ab897d2695a613654a8a4f7d70875bbf4c5: the conflict resolution only.

`git merge-tree --write-tree origin/main aa887ab8` exited 1 on one content conflict, `custom_components/heatpump_optimizer/supply_hold.py`, and only on its `from . import` line: main's 7ae5498a46 (#4114) imports `off_restore` for the cooling pass's hand-back, this branch imports `boost` for `block_link`. The resolution is the union, `from . import boost, fault_hold, issues, off_restore, pump_mode`. Every other hunk of the file merged without conflict: main's `cycle_pass` hand-back (`off_restore.async_cycle(..., cooling=True)` under `note_cooling(...) is not None and not fault_hold.held(entry)`) and this branch's `switch_reads_on`, `block_link` and the `link` gate in `gated`'s `gates` tuple are each byte-identical to their side (`git diff origin/main HEAD -- <file>` shows only this branch's hunks; `git diff 7292082024 55d64109 -- <file>` shows only #4114's). coordinator.py, the card, docs/configuration.md and tests/features.py auto-merged; structure_budgets.json merged through the ledgermerge driver.

The two behaviours do not share a write: the cooling hand-back restores the `off_restore` keys registered `cooling=True` (rule `git grep -n "cooling=True" -- custom_components/`: `pump_mode.py` two keys, `heat_curve.py` two consumers), none of them the supply switch, which the block link alone writes in cooling.

Previous rounds' head notes follow, describing 7292082024 and earlier.

7292082024b0fc977c91e036ee9e456aa2ab56b8 on merge base a181b4980afbc8872e431c4f27b75932fdfd3599, measured 2026-12-05 against origin/main 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (`git merge-tree --write-tree origin/main HEAD` exits 0, so there is no re-merge). Four test-only commits sit on the reviewed head 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb and touch `tests/boost_duration.py` and `tests/block_duty.py` alone. Figures marked "at f60a011d" are round 2's and describe production lines this round does not change. Round 2's body named 37086c73 as the merge base. At 06b97f28 it is a181b498, because the bot merged main as 2309cdef. Corrected here.

641b9599 (whose merge with the delivery-row commit b2c54e7d is the reviewed head) is a merge of origin/main 37086c73 (after #4013 and the v10.2.0 stamp) into b2c54e7d. The one file GitHub reported conflicting was `tests/structure_budgets.json`; locally its `ledgermerge` driver kept the lower value of each row, and `python3 tests/structure.py --record` at the merge head measured the same values, so only `recorded_at` moved (37086c73). `module_excess_loc` is 21675 (main 21676, branch 21677); no row raised. No production file conflicted.

The previous head, 6881775628, merged origin/main 86fe6ee5 into 77ad42b1. Main moved `coordinator._write_supply`'s supply chain into `supply_hold.gated`, which notes a write reason on the duty ledger. The branch's block link (`supply_hold.block_link`) is passed as `gated`'s `link` gate. It runs after `supply_write` and before `hold_supply`, the same order as at 77ad42b1, and a write it changes is noted `supply_hold`. `tests/block_duty.py` keeps both sides' sections (`_heat_block_panel` and main's `_ledger_kept`). Evidence 10 now reads the gate order from `supply_hold.gated`'s `gates` tuple; dropping the `link` gate from that tuple turns the check red.

## Mutation proof

Round 4 (conflict repair; probes at 980167ce, whose tree is cfe00ec2's), one probe per side of the resolution, each with `PYTHONPATH=tests/hastub`:
- `#4114`'s side, `--diff 7292082024b0fc977c91e036ee9e456aa2ab56b8...HEAD` (main's changes into this branch):
  - `PROOF custom_components/heatpump_optimizer/supply_hold.py:76 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit` (the resolved import line without `off_restore`).
  - `PROOF custom_components/heatpump_optimizer/supply_hold.py:288 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit` (the cooling hand-back dropped).
- This branch's side, `--diff origin/main...HEAD`:
  - `PROOF custom_components/heatpump_optimizer/supply_hold.py:76 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (the resolved import line without `boost`).
  - `PROOF custom_components/heatpump_optimizer/supply_hold.py:222 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (the block link dropped from `gated`).
No new check was needed: each side's existing checks fail when that side is dropped from the resolved file.
- Main's #4114 removed 36 lines above them in `coordinator.py`, so two of this branch's earlier-proved line reverts sit at new numbers; re-run at 980167ce (cfe00ec2's tree) with `--diff origin/main...HEAD`:
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:7491 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:7605 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit` (`gated`'s call with the `link` argument)

Round 3 (D12 matrix): each new row kills a hand mutant of `_block_targets` (or of `handle_set_boost` for X3) that no other row kills. Rule for the table below: `tools/audit/seat/mutant_run.py --probe --diff 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb...HEAD --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>'`, and a per-mutant run of both scripts in a `git archive` copy of the head, listing each `FAIL` line. All mutants edit production lines the delta does not add, so each probe also prints the advisory `rule C`. That is expected for a test-only repair that pins the round-2 predicate.

| mutant (edit to `boost.py`'s `_block_targets` return or guard) | probe | FAIL rows, both scripts |
|---|---|---|
| M1t `... held.block_active(one, now)) or (entry if len(entry) > 1 else ())` | `PROOF M1t_tank_both_freed_reblocks: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit` | E4 only |
| M2 `if extending and len(entry) > 1:` (the reviewer's) | `PROOF M2_tankless_unfiltered: killed by tests/boost_duration.py, ...` and `PROOF M2_tankless_unfiltered: killed by tests/block_duty.py, ...` | E6, E9 |
| M4 `held.blocked.get(one) is not None` (key presence, not liveness) | `PROOF M4_key_presence_not_liveness: killed by tests/boost_duration.py, ...` | E7 only |
| M5 `held.block_active(one, now) or held.active(one, now)` | `PROOF M5_boost_counts_as_live: killed by tests/boost_duration.py, ...` | E8 only |
| M6 `held.block_active(one, now) and len(entry) > 1` | `PROOF M6_tankless_live_dropped: killed by tests/boost_duration.py, ...` | E5 only |
| M7 `held.block_in_force(one, now)` (a held-off block not live) | `PROOF M7_held_off_not_live: killed by tests/boost_duration.py, ...` | E10 only |
| M8 `services.py` `if active and channel == boost.CHANNEL_DHW and tankless and not block:` | `PROOF M8_tankless_dhw_block_admitted: killed by tests/boost_duration.py, ...` | X3 only |
| M1 `... or entry` (the reviewer's) | run, not probed (M1t is its tank half) | E4, E6, E9 |
| M3 `if False:` (the extension filter off) | round 2's `:935 GUARD_OFF` PROOF | E2, E3, E4, E6, E7, E8, E9 |

The repair reverted is the test files at this head on a `git archive` of 7aa7a9a4, round 2's base production. There `tests/boost_duration.py` prints `6 of 71 BOOST DURATION CHECKS FAILED` (E2, E3, E4, E6, E7, E8) and `tests/block_duty.py` prints `1 of 249 BLOCK DUTY CHECKS FAILED` (E9). The script then had 71 checks: X3 came one commit later and pins main's refusal, not the repair. E1, E5 and E10 pass there, and they are the matrix's null controls (behaviour the repair keeps). No other pinned row passes with the repair reverted.


Round 2 repair: `mutant_run.py --list --diff 7aa7a9a41683d30601b68b3d404511b592a090f9...HEAD` draws eight sites; each probed with `--probe --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/boost_duration.py'`, none survived:

- `PROOF custom_components/heatpump_optimizer/boost.py:958 STMT_DEL: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/boost.py:958 LINE_REVERT: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/boost.py:959 LINE_REVERT: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/boost.py:933 GUARD_OFF: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/boost.py:934 RETURN_DEL: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/boost.py:935 GUARD_OFF: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/boost.py:936 RETURN_DEL: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/boost.py:937 RETURN_DEL: killed by tests/boost_duration.py, which the diff changed; green on the head and on an inert edit`

`:935 GUARD_OFF` (the extension filter off) and `:936 RETURN_DEL` are the repair's predicate: the freed channel is re-blocked.

Rule C sweep, the round note's `vacuous_probe.py --repo . --head HEAD --base a181b4980afbc8872e431c4f27b75932fdfd3599 --body <this body>` at the head. Before this sweep it printed `rule A 0, B 0, C 26` (29 line reverts). The reviewer's round-2 Residual named the 26, all on round-1 lines. Each of the 29 reverts in its `--spec-out` was run by `mutant_run.py --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>'`, `tests/boost_duration.py` first, then `tests/block_duty.py` over its survivors, then `tests/features_surface.py` over theirs. Each run printed `SURVIVED NULL` first. The killing script per line:

- boost.py:243 LINE_REVERT: killed by tests/block_duty.py
- boost.py:334 LINE_REVERT: killed by tests/boost_duration.py
- boost.py:444 LINE_REVERT: killed by tests/boost_duration.py
- boost.py:445 LINE_REVERT: killed by tests/boost_duration.py
- boost.py:639 LINE_REVERT: killed by tests/block_duty.py
- boost.py:659 LINE_REVERT: killed by tests/block_duty.py
- boost.py:708 LINE_REVERT: killed by tests/block_duty.py
- boost.py:960 LINE_REVERT: killed by tests/boost_duration.py
- boost.py:1029 LINE_REVERT: killed by tests/block_duty.py
- boost.py:1041 LINE_REVERT: killed by tests/block_duty.py
- boost.py:1044 LINE_REVERT: killed by tests/block_duty.py
- boost.py:1050 LINE_REVERT: killed by tests/block_duty.py
- boost.py:1064 LINE_REVERT: killed by tests/block_duty.py
- boost.py:1068 LINE_REVERT: killed by tests/block_duty.py
- coordinator.py:7492 LINE_REVERT: killed by tests/block_duty.py
- coordinator.py:7606 LINE_REVERT: killed by tests/block_duty.py
- payload.py:147 LINE_REVERT: killed by tests/block_duty.py
- pump_arbiter.py:1430 LINE_REVERT: killed by tests/block_duty.py
- pump_arbiter.py:1431 LINE_REVERT: killed by tests/block_duty.py
- pump_arbiter.py:1461 LINE_REVERT: killed by tests/block_duty.py
- pump_arbiter.py:1467 LINE_REVERT: killed by tests/block_duty.py
- pump_arbiter.py:1989 LINE_REVERT: killed by tests/block_duty.py
- pump_arbiter.py:2063 LINE_REVERT: killed by tests/block_duty.py
- pump_arbiter.py:2064 LINE_REVERT: killed by tests/block_duty.py
- services.py:208 LINE_REVERT: killed by tests/boost_duration.py
- supply_hold.py:222 LINE_REVERT: killed by tests/block_duty.py
- switch.py:216 LINE_REVERT: killed by tests/boost_duration.py
- switch.py:217 LINE_REVERT: killed by tests/boost_duration.py
- services.py:688 LINE_REVERT: killed by tests/entities.py (run `--in-place`: a `git archive` copy cannot run `tests/entities.py`, whose unedited run there exited 1 and read `UNMEASURED NULL`)

Round 1, each drawn as `LINE_REVERT` by `python3 tools/audit/seat/mutant_run.py --list --diff $(git merge-base origin/main HEAD)...HEAD` and probed with `--probe --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>'`:

- `PROOF custom_components/heatpump_optimizer/boost.py:659 LINE_REVERT: killed by tests/block_duty.py` (a held-off space block zeroed anyway)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1426 LINE_REVERT: killed by tests/block_duty.py` (the arbiter drops a held-off space duty)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1463 LINE_REVERT: killed by tests/block_duty.py` (the cold lease's resume margin)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2041 LINE_REVERT: killed by tests/block_duty.py` (step_supply under a full block)
- `PROOF custom_components/heatpump_optimizer/services.py:208 LINE_REVERT: killed by tests/boost_duration.py` (channel all refused by the schema)

- `PROOF custom_components/heatpump_optimizer/boost.py:1030 LINE_REVERT: killed by tests/block_duty.py` (the room floor's resume margin)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:7495 LINE_REVERT: killed by tests/block_duty.py` (the overlay's ECL minimum)
- `PROOF custom_components/heatpump_optimizer/payload.py:147 LINE_REVERT: killed by tests/block_duty.py` (`REASON_BLOCK` an idle code)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1427 LINE_REVERT: killed by tests/block_duty.py` (a held-off DHW block)
- `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1971 LINE_REVERT: killed by tests/block_duty.py` (`_share` under a held-off block)

Each `green on the head and on an inert edit`, as `mutant_run.py --probe` prints. The line numbers are those of 115bc978..c0c409bf+1, the tree the probes ran on; later commits touched only tests and text above none of those lines.

## Null control

- Round 3: the null-control rows E1 (tank, both live), E5 (tankless, live) and E10 (tank, held off) are green at the head and on the reverted production. Each new row's mutant leaves all three green except its own (M6 reds E5 alone, M7 reds E10 alone). E9's own null control is the live tankless extension over cooling: the supply stays OFF (`links["live"] == (False, False)`), green under every mutant. `git diff --quiet 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb HEAD -- custom_components/ tests/golden/ && echo PRODUCTION+GOLDEN DIFF EMPTY` prints `PRODUCTION+GOLDEN DIFF EMPTY`, so an install that sets none of this PR's keys computes what it computed at 06b97f28.

- Round 2: the freed-channel checks "extend after dhw's switch-off adds an hour to space alone, dhw stays free" and its swapped twin in `tests/boost_duration.py` have as null control the both-live check "extend: 60 adds an hour to every live channel's block, the start kept", green at both ends. With this commit's `tests/boost_duration.py` copied onto a `git archive` of 7aa7a9a4, the two new checks FAIL (`2 of 65 BOOST DURATION CHECKS FAILED`) and the both-live one passes; at the head `ALL 65 BOOST DURATION CHECKS PASSED`. This is the verdict's `ev/extend_freed_channel.txt` measurement driven through the user's path (the block switch's `async_turn_off`, then `set_boost{all, block, extend: 60}`) rather than `BoostState.set`, where the fix does not sit.

- No block pressed: `tests/block_duty.py`'s D12 rows apply the overlay with no block. Each row asserts the action equals the plan base byte for byte. "null control: with no block and no mark the link passes cooling's None" covers the supply link.
- A 2 h switch block stores today's bytes ("null control: a two-hour block stores the bytes it stored before the panel", `tests/boost_duration.py`). A lengthless single-channel block is the switch's two hours ("null control: a single channel's lengthless block ...").
- `node tests/card_drift.mjs`: identical in all 50 states, so no card golden moves and `tests/golden/card_claimed_drift.txt` is byte-identical. `GOLDEN_MODE=drift python3 tests/golden.py` against the merge base: NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes.
- Hysteresis: with margins and the minimum zeroed, the same oscillating room flaps (≥ 6 resumes in 4 h). With them, it never resumes. That is the check's own null control.
- At the base, the new checks fail: `tests/boost_duration.py` 4 of 54 FAILED (the panel service raises `value must be one of ['dhw', 'space']`, and three length and mark checks fail). `tests/block_duty.py` raises `AttributeError: ... no attribute 'hold_off'` after failing "expiry at the end drops a space block and settles its learner tail" and "a due cycle holds the block off ...". `tests/card.mjs`, against the card at the base: 12 new `block:` checks fail, and the null control "no space block switch, no block row" passes.

## Figures

Round 4 (conflict repair), at 980167ceaed968b1e656d978aa9df90e1e289e60 (tree of cfe00ec2), each with `PYTHONPATH=tests/hastub`:
- `python3 tests/features.py`: ALL 6461 FEATURE CHECKS PASSED.
- `python3 tests/features_actuation.py` (#4114's cooling-writer checks, among them "the cooling hand-back: each armed space writer restored once to its baseline ..." and "the cooling hand-back is held while the fault hold latches, and lands once it clears"): ALL 105 FEATURE CHECKS (ACTUATION SEAM) PASSED. `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none.
- `python3 tests/block_duty.py` (this PR's D12 rows for the block's cooling link, E9 among them, and the link's order in `gated`): ALL 249 BLOCK DUTY CHECKS PASSED. `python3 tests/boost_duration.py`: ALL 72 BOOST DURATION CHECKS PASSED. Both counts equal round 3's at 7292082024.
- `python3 tests/structure.py` at the merge 55d64109 before the record: `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED` (`module_excess_loc` 21670 -> 21669); after `--record`, at 980167ce: STRUCTURE RATCHET PASSED.
- `python3 tests/closure.py select --diff 3f27f27d600a4427b574d282377658979ecb700f`: MODE: SCOPED -- 35 script(s) run, 5 scoped out. Per the owner's ruling only the scripts above ran locally; CI runs the rest.
- `vacuous_probe.py` (fetched from `proto/vacuous-probe`) `--repo . --head HEAD --base 3f27f27d600a4427b574d282377658979ecb700f --body <this body>`: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (29 line revert(s), 0 hand-owed)`. Its null control is the same command on this body before the two re-numbered `coordinator.py` reverts were recorded: `FAIL ... rule A 0, B 0, C 2` (`coordinator.py:7491`, `:7605`).
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at cfe00ec2: rc=0; `PR-BODY: 0 error(s)`; CI PREDICT: no closures, fast, governance or instrument red predicted against 3f27f27d600a. The closures step is skipped by the owner's ruling (scoped prepr only), not by a failure.

Round 3, at 7292082024b0fc977c91e036ee9e456aa2ab56b8:
- `PYTHONPATH=tests/hastub python3 tests/boost_duration.py`: ALL 72 BOOST DURATION CHECKS PASSED (65 at 06b97f28, plus the seven rows E4 to E8, E10 and X3).
- `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: ALL 249 BLOCK DUTY CHECKS PASSED (248 plus E9).
- `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/boost_duration.py`, and the same for `tests/block_duty.py`: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none (each).
- `python3 tests/closure.py select --diff 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb` (this round's delta): MODE: SCOPED -- 4 script(s) run, 36 scoped out. The four `scope.run` names: `tests/boost_duration.py` and `tests/block_duty.py` above, `tests/doc_claims.py` ALL 449 checks PASSED, and `tests/entities.py` ALL 2896 ENTITY CHECKS PASSED. `tests/doc_claims.py` first refused the extend matrix's docstring (comment ratchet, a sentence over 40 words, long units 2275 -> 2276), and the second commit split it.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, no row moved (a test-only delta).
- `git diff --stat 06b97f2806c3bbbf9fc4a8efe2fd15a7cf2b0adb HEAD`: `tests/block_duty.py` and `tests/boost_duration.py` only.
- `vacuous_probe.py` (fetched from `proto/vacuous-probe`) `--repo . --head HEAD --base a181b4980afbc8872e431c4f27b75932fdfd3599 --body <this body>`: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (29 line revert(s), 0 hand-owed)`. Its null control is the same command on this body before the rule C sweep was added: `FAIL ... rule A 0, B 0, C 26`.

Round 2, at f60a011d (unchanged production; not re-taken):

- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 7aa7a9a41683d30601b68b3d404511b592a090f9 --scripts tests/boost_duration.py`: PIN KILLED: 4 pinned, 0 left unpinned (`_block_targets` `:933`/`:935` GUARD_OFF, `:937` RETURN_DEL, `set_block` `:959` BOOLOP), the four sites prepr.sh's ci predict read as `tests / mutation ADDED UNPINNED`.
- `python3 tools/audit/archscore/score.py --diff 37086c73d85be71e3f64b801695be40ed9befa92` at f60a011da214271ace09e7cdf809054132e2eee2: Architecture score: dS +0.0029 IMPROVES, coord_footprint 2472 -> 2467.
- `python3 tools/audit/archscore/score.py --diff 7aa7a9a41683d30601b68b3d404511b592a090f9` at f60a011da214271ace09e7cdf809054132e2eee2: Architecture score: dS +0.0023 IMPROVES, coord_footprint 2471 -> 2467.
- `python3 tests/structure.py` at f60a011da214271ace09e7cdf809054132e2eee2: STRUCTURE RATCHET PASSED, class_excess_loc 17011 and module_excess_loc 21675, no row moved.
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py` at f60a011da214271ace09e7cdf809054132e2eee2: ALL 12 typing-ruler source checks PASSED (the inline cut read `boost.py 1`, an assignment error, before it was typed and then replaced).
- Round 2 seams, rule `git grep -n "extend=" -- custom_components/` (every site passing an extension into a boost or block press) at f60a011da214271ace09e7cdf809054132e2eee2, four lines: `boost.py` `set_block` (`held.set(one, active, now, block=True, duration=duration, extend=extend)` over `_block_targets`): closed in this diff. `boost.py` `set_channel`: one channel the press names, where "off, start one of `delta`" is the boost's own rule, so no channel other than the pressed one is touched: not this class. `services.py` `handle_set_boost` (`setter(..., extend=extend)`): the caller of both; a single-channel block with `extend` is refused (`block_length_needs_all`, pinned). `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`data-boost-extend`): the sender, drawn only while the row is running; unchanged.
- `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/boost_duration.py` at f60a011da214271ace09e7cdf809054132e2eee2: ran SkylakeX Haswell Sandybridge Nehalem; red on none.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base $(git merge-base origin/main HEAD) --scripts tests/block_duty.py,tests/boost_duration.py,tests/features_surface.py`: 65 new sites; 55 pinned in the first pass, the ten survivors each given a killing check in `tests/block_duty.py`, then 9 and 1 pinned: `PIN KILLED: 1 pinned, 0 left unpinned`. 26 ledger pins on lines this diff replaced (ci_predict's STALE PIN set) deleted by hand, as its repair line says.
- `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: ALL 248 BLOCK DUTY CHECKS PASSED at f60a011da214271ace09e7cdf809054132e2eee2 (D12 rows, evidence items 3-11, one check per mutation survivor).
- `PYTHONPATH=tests/hastub python3 tests/boost_duration.py`: ALL 65 BOOST DURATION CHECKS PASSED at f60a011da214271ace09e7cdf809054132e2eee2 (evidence items 1-2, persistence, the round 2 freed-channel pair); 2 of 65 FAILED with the same script on 7aa7a9a4's production code.
- `node tests/card.mjs`: ALL CARD CHECKS PASSED at f60a011da214271ace09e7cdf809054132e2eee2 (13 new block-row checks; 12 fail against the base card, the null control passes).
- `node tests/card_drift.mjs`: identical in all 50 states at f60a011da214271ace09e7cdf809054132e2eee2.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py` at f60a011da214271ace09e7cdf809054132e2eee2: NO UNCLAIMED DRIFT over 56 scenarios against origin/main, NO STALE FIXTURE over 56 fixtures; both claim files byte-identical in the three-dot diff.
- At f60a011da214271ace09e7cdf809054132e2eee2: `PYTHONPATH=tests/hastub python3 tests/features.py`: ALL 6461 FEATURE CHECKS PASSED; `tests/entities.py`: ALL 2896 ENTITY CHECKS PASSED; `tests/doc_claims.py`: ALL 449 checks PASSED.
- `python3 tests/closure.py select --diff 7aa7a9a41683d30601b68b3d404511b592a090f9` (the repair's own delta): MODE: SCOPED -- 28 script(s) run, 11 scoped out; all 28 `scope.run` names ran at f60a011da214271ace09e7cdf809054132e2eee2 with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`, exit 0 each (a loop recording each script's exit code; at the repair's first cut `tests/typing_ruler.py` exited 1, which this head fixes). Against the merge base the scope is MODE: SCOPED, 34 scripts; the six beyond the repair's (`backtest.py`, `edge.py`, `optimality.py`, `stress.py`, `validate.py`, `md_tables.mjs`) select on files this repair does not touch and were green at 641b9599 in round 1 and in CI at 7aa7a9a4.
- `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/block_duty.py` (and `tests/boost_duration.py`): red on none across SkylakeX, Haswell, Sandybridge, Nehalem.
- `GATE_SCOPE=auto PREPR_SKIP_CLOSURES=1 MUTANT_CMD='env PYTHONPATH=tests/hastub python3 tests/boost_duration.py' bash tools/pr/prepr.sh <body>` at f60a011da214271ace09e7cdf809054132e2eee2: rc=0; MODE: SCOPED; CI PREDICT: no closures, fast, governance or instrument red predicted against 37086c73; instrument self-test 602 passed, 0 failed. Its diff-mutant pass (`MUTANT_CMD` boost_duration alone, over the merge-base diff) warns 32 `LINE_REVERT` survivors, all on round-1 lines outside `_block_targets`/`set_block`; round 1's pass and the reviewer's 22 mutants drove them with `tests/block_duty.py`.


## Unpinned sites

The line numbers below are round 1's tree. At this head, every line revert the probe draws is killed (`## Mutation proof`, rule C sweep). That includes `services.py:688`, killed by `tests/entities.py`, and `coordinator.py:7606`, killed by `tests/block_duty.py`, the line that is now `gated`'s call.

`prepr.sh`'s diff-mutant pass (`MUTANT_CMD` block_duty and boost_duration) left these `LINE_REVERT` sites alive. Each disposition:
- `custom_components/heatpump_optimizer/boost.py:812`, `custom_components/heatpump_optimizer/coordinator.py:7606`, `custom_components/heatpump_optimizer/pump_arbiter.py:1424`: docstring lines. The revert changes no behaviour (equivalent mutant).
- `custom_components/heatpump_optimizer/coordinator.py:7609` (after the merge): the revert drops the `link` argument to `supply_hold.gated` and raises on every supply write. `PROOF custom_components/heatpump_optimizer/coordinator.py:7609 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`.
- `custom_components/heatpump_optimizer/services.py:688`: the fallback wording. `tests/entities.py`'s "every raise ... falls back to English its catalogue message states" refuses a fallback that differs from the catalogue's "a boost or block lasts". That check went red on this branch's own mismatched fallbacks (`services.py:704`/`:709`) before they were aligned.

## Red checks

Rule: `gh api --paginate repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs` per sha of `git rev-list 37086c73d85be71e3f64b801695be40ed9befa92..2309cdefc25df30e26e6d8eaae8863fb0c4996c7` (the range `prepr.sh --body-check --pr-branch fix/r11-owner-heat-block` reads), each red's sha tested with `git merge-base --is-ancestor <sha> 7aa7a9a41683d30601b68b3d404511b592a090f9` (this group's commits) and against origin/main 7eec6bb9. 2309cdef is the merge-main bot's merge of main into the reviewed head 7aa7a9a4; it brings #4014's (`fix/r11-seam-combi-split`) branch commits, all on origin/main, into the range. The commits this repair adds (7aa7a9a4..f60a011d) carry no check run; CI read 7aa7a9a4 `GREEN ... red: none` (`verdict/4097`, `merge_train.py classify`).

- `budget-raise-gate / budget-raise-gate`: red on 17 commits in the range, 0 of them this group's; each is #4014's or a main commit, on origin/main. No detector is owed by this pull request: the red is on that pull request's lane, already merged. Carry: dismissed: a red on another merged pull request's commits, not on this branch's.
- `prelude`: red on 1 commit in the range, 0 this group's (#4014's `ci: merge main` f5580bb7). Answered as above. Carry: dismissed: a red on another merged pull request's commits, not on this branch's.
- `tests / closures`: red on 5 commits, 0 this group's. Answered as above. Carry: dismissed: a red on another merged pull request's commits, not on this branch's.
- `tests / mutation`: red on 8 commits, 0 this group's; this repair's four added sites are pinned (`## Figures`, `mutation_table.py --pin-killed`), and prepr.sh's ci predict reads no `tests / mutation` red at f60a011d. Carry: dismissed: a red on another merged pull request's commits, not on this branch's.
- `tests / nightly-status`: red on 14 commits, 1 of them this group's (b2c54e7d, the delivery-row commit); outside `merge_train.py owed-reds`' set, so owed no answer (`defect-root-cause.md`); named because the lint lists it. Carry: dismissed: not in the owed set; nightly-status grades main.
- `tests / replay`: red on 5 commits, 0 this group's; outside the owed set. Carry: dismissed: not in the owed set and not on this branch's commits.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
