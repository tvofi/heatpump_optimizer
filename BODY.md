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

## Head

641b95999941e8881475d1c1d08c1cd5fe6ed4dc on origin/main 37086c73d85be71e3f64b801695be40ed9befa92, measured 2026-12-05.

The head is a merge of origin/main 37086c73 (after #4013 and the v10.2.0 stamp) into b2c54e7d. The one file GitHub reported conflicting was `tests/structure_budgets.json`; locally its `ledgermerge` driver kept the lower value of each row, and `python3 tests/structure.py --record` at the merge head measured the same values, so only `recorded_at` moved (37086c73). `module_excess_loc` is 21675 (main 21676, branch 21677); no row raised. No production file conflicted.

The previous head, 6881775628, merged origin/main 86fe6ee5 into 77ad42b1. Main moved `coordinator._write_supply`'s supply chain into `supply_hold.gated`, which notes a write reason on the duty ledger. The branch's block link (`supply_hold.block_link`) is passed as `gated`'s `link` gate. It runs after `supply_write` and before `hold_supply`, the same order as at 77ad42b1, and a write it changes is noted `supply_hold`. `tests/block_duty.py` keeps both sides' sections (`_heat_block_panel` and main's `_ledger_kept`). Evidence 10 now reads the gate order from `supply_hold.gated`'s `gates` tuple; dropping the `link` gate from that tuple turns the check red.

## Mutation proof

Each drawn as `LINE_REVERT` by `python3 tools/audit/seat/mutant_run.py --list --diff $(git merge-base origin/main HEAD)...HEAD` and probed with `--probe --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>'`:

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

- No block pressed: `tests/block_duty.py`'s D12 rows apply the overlay with no block. Each row asserts the action equals the plan base byte for byte. "null control: with no block and no mark the link passes cooling's None" covers the supply link.
- A 2 h switch block stores today's bytes ("null control: a two-hour block stores the bytes it stored before the panel", `tests/boost_duration.py`). A lengthless single-channel block is the switch's two hours ("null control: a single channel's lengthless block ...").
- `node tests/card_drift.mjs`: identical in all 50 states, so no card golden moves and `tests/golden/card_claimed_drift.txt` is byte-identical. `GOLDEN_MODE=drift python3 tests/golden.py` against the merge base: NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes.
- Hysteresis: with margins and the minimum zeroed, the same oscillating room flaps (≥ 6 resumes in 4 h). With them, it never resumes. That is the check's own null control.
- At the base, the new checks fail: `tests/boost_duration.py` 4 of 54 FAILED (the panel service raises `value must be one of ['dhw', 'space']`, and three length and mark checks fail). `tests/block_duty.py` raises `AttributeError: ... no attribute 'hold_off'` after failing "expiry at the end drops a space block and settles its learner tail" and "a due cycle holds the block off ...". `tests/card.mjs`, against the card at the base: 12 new `block:` checks fail, and the null control "no space block switch, no block row" passes.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base $(git merge-base origin/main HEAD) --scripts tests/block_duty.py,tests/boost_duration.py,tests/features_surface.py`: 65 new sites; 55 pinned in the first pass, the ten survivors each given a killing check in `tests/block_duty.py`, then 9 and 1 pinned: `PIN KILLED: 1 pinned, 0 left unpinned`. 26 ledger pins on lines this diff replaced (ci_predict's STALE PIN set) deleted by hand, as its repair line says.
- `PYTHONPATH=tests/hastub python3 tests/block_duty.py`: ALL 248 BLOCK DUTY CHECKS PASSED at the merge head (D12 rows, evidence items 3-11, one check per mutation survivor).
- `PYTHONPATH=tests/hastub python3 tests/boost_duration.py`: ALL 63 BOOST DURATION CHECKS PASSED (evidence items 1-2, persistence).
- `node tests/card.mjs`: ALL CARD CHECKS PASSED (13 new block-row checks; 12 fail against the base card, the null control passes).
- `node tests/card_drift.mjs`: identical in all 50 states.
- `GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py`: NO STALE FIXTURE, 56 fixtures.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: ALL 6461 FEATURE CHECKS PASSED (also at the merge head); `tests/entities.py`: ALL 2891 ENTITY CHECKS PASSED; `tests/doc_claims.py`: ALL 449 checks PASSED.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: MODE: SCOPED, 33 scripts run; every script `scope.run` names but `stress.py` (CI's mutation check) ran green at this head or its parent.
- `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/block_duty.py` (and `tests/boost_duration.py`): red on none across SkylakeX, Haswell, Sandybridge, Nehalem.
- `GATE_SCOPE=auto PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh` at 641b9599: MODE: SCOPED; CI PREDICT: no closures, fast, governance or instrument red predicted against 37086c73. Its instrument self-test step read 597 passed, 5 failed: those checks cover prepr's own read-age bound, skip-line naming and the off-Linux 6b opt-in, from a detached head on macOS. This diff touches no file under `tools/`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: STRUCTURE RATCHET PASSED at the 37086c73 merge head; every row at or under both sides (`module_excess_loc` 21675), no row raised.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: dS +0.0006 IMPROVES (coord_footprint 2475 -> 2474). The block helpers take `BoostState`, not the coordinator. The first cut read 2475 -> 2503.

## Unpinned sites

`prepr.sh`'s diff-mutant pass (`MUTANT_CMD` block_duty and boost_duration) left these `LINE_REVERT` sites alive. Each disposition:
- `custom_components/heatpump_optimizer/boost.py:812`, `custom_components/heatpump_optimizer/coordinator.py:7606`, `custom_components/heatpump_optimizer/pump_arbiter.py:1424`: docstring lines. The revert changes no behaviour (equivalent mutant).
- `custom_components/heatpump_optimizer/coordinator.py:7609` (after the merge): the revert drops the `link` argument to `supply_hold.gated` and raises on every supply write. `PROOF custom_components/heatpump_optimizer/coordinator.py:7609 LINE_REVERT: killed by tests/block_duty.py, which the diff changed; green on the head and on an inert edit`.
- `custom_components/heatpump_optimizer/services.py:688`: the fallback wording. `tests/entities.py`'s "every raise ... falls back to English its catalogue message states" refuses a fallback that differs from the catalogue's "a boost or block lasts". That check went red on this branch's own mismatched fallbacks (`services.py:704`/`:709`) before they were aligned.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
