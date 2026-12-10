R11-D12-tank-ambient-entity: carry 19bc2919 of R11-D12-tank-ambient (outdoor placement), owner ruling 2026-12-05 "yes, add it". The brief asks for a designer first; the roster's `resume` for this group (handoff/audit-r11-roster) dispatched the fixer directly, "M: no design per decision 0014", so no architect note exists and none was followed.

An optional entity, `buffer_room_temp_entity` (options flow, heat-storage page, the "Room the tanks stand in" section beside `tank_room_temperature`), reads the air around the buffer tank. `ThermalParameters.buffer_room_temp` is its reading, or else the tank-room number. Every buffer standing-loss reader takes it in place of `tank_room_temp`.

Decisions, each with the alternative that lost:

- **Which tanks follow the sensor:** the buffer, and a combi store, because a combi store *is* the buffer (`dhw_store_of`'s combi branch). The separate hot-water tank and the wood tank keep the number. The brief names the buffer's surroundings. A sensor that moved every tank would contradict the number for tanks that do not stand beside it.
- **Read per step = each refresh and each solve:** the reading rides `_model_corrections`, the one chokepoint through which the live model and every solve's record already take the inlet probe. The reading is held across the horizon. Lost: a per-plan-step series following the outdoor forecast. An arbitrary room sensor has no forecast, and a series would turn the DHW LP's constant gain `UA·T_room·dt/C` into a per-step input (`## Forward-carry`).
- **Through `InputReader`, under the install's staleness rules:** `entry_reader(...).read(CONF_BUFFER_ROOM_TEMP_ENTITY)` with a polling limit of `QUIET_STORE_MAX_AGE_MINUTES` (air beside a tank is quiet), the same on-change limit (named "fails safe": a stale probe falls back to the number), and the `OUTDOOR_AIR_RANGE_C` window (an outdoor buffer's air is outdoor air). Unset, stale, unavailable, unknown, non-numeric, outside the window or missing from the state machine all read `None`, which means the number and never a guess. Lost: the bespoke age test `_dhw_inlet_c` uses, which bypasses the reader's unit, window and future-stamp rules.
- **One resolver for both live sensors:** `_live_sensor_fields` (coordinator.py, module level) now resolves the inlet (probe, else the seasonal model) and the buffer room. The inlet's three-line resolution left the coordinator class (max_class_loc 7627 → 7622). Lost: a fourth read inside `_update_current_state` beside the valve target. It would have added class lines at zero headroom and published a snapshot each cycle. A read there would have put the probe in the Input Problem sensor's health; read here, it is not listed there. The inlet probe is not listed either, for the same reason.
- **Learned buffer cooling rate:** neither re-anchored nor migrated. It is a conductance at the reference difference, and `fold_buffer_cooling` now fits new intervals against the probe's reading (`_async_learn_buffer_cooling`). The stored payload is unchanged.
- `TANK_ROOM_AMBIENT_TEMP`, a second name for `DEFAULT_TANK_ROOM_TEMP` (one concept, two names), is removed. Its two dataclass defaults, two test references and dev/audit/harnesses/r10_dhw_charge_settle_p90.py read the const. The census's fixed-ambient rule (`_tr_fixed_ambients`) now admits only `const.DHW_COOLING_REFERENCE_AMBIENT_TEMP`.

**A triage record this diff falsified.** tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json argued `max(0.0, temp - room)` equivalent because the number is capped at 35 °C, the bisection floor. A probe can read above it, and then the clamp binds. The record is deleted. The check "under 60 °C air the charge ceiling takes no gain from it, closing at the pump's own 50 °C; a 20 °C room's loss closes it lower" kills the clamp dropped by hand: it reads 50.47 against 50.0.

## Setup matrix

The D12 axes the entity reaches, every row driven through the coordinator's own read (`_tr_coord` → `_refresh_model_corrections`) in tests/features_model.py's section "the buffer's room follows an optional sensor, the number its fallback (R11-D12-tank-ambient-entity)". The rows are the full product, 2 × 3 × 2 × 2 × 3 × 2 = 144, asserted as `len(_TR_MX_ROWS)`:

| axis | values |
|---|---|
| buffer | absent (one zone, no valve: not modelled as a store), present (two zones, throttling valve) |
| probe | absent (not configured), live, unavailable (configured, state `unavailable`) |
| number | unset (20 °C), 12 °C |
| secondary heat | none, wood tank (two-tank) |
| hot water | none, separate tank, combi |
| season | heating (2 °C air, 50 °C buffer), cooling (32 °C air, 22 °C buffer) |

Per row: `buffer_room_temp` is the probe when live, else the number. `tank_room_temp` is the number. The store's room is the buffer's only when `combi_tank_active`; a combi option with no modelled buffer is no combi store, and the row asserts that. An absent or unavailable probe leaves the scalar, batch and hot-water walks bitwise equal to the row's no-probe twin. A live probe moves a modelled buffer, scalar and batch both, toward its air (colder in heating, warmer in cooling), moves a combi store the same way, and leaves an unmodelled buffer and a separate hot-water tank bitwise unmoved. The plan has no cooling duty, so "cooling" is the cooling season: air above the buffer, where the signed standing term becomes a gain.

Beyond the matrix: every reader the AST enumerates (`_tr_readers`, now including `buffer_room_temp`; 22 at this head) is driven again with the probe live at 8 °C over the unset number. The 11 readers in `_TR_FOLLOWS` move the number's way; `_held_state` is inert to 1e-12, as the predecessor's census established. The rest are bitwise inert. A second AST rule holds `_TR_FOLLOWS` equal to the production readers of `buffer_room_temp` plus the combi store, so the follow set cannot drift from the code. The edge, in tests/features_inputs.py's section "the buffer-room sensor at the edge: options field, entry slot, live read": the options field (one, `plant_room`, no default), the entry slot, and the resolver beside the inlet's mean.

## Merge

`0ddfe466e323c0e07ae3a84dc9fd3aae44853a13` merges origin/main `513331e0b9` (after #4201, the v10.3.0 stamp, #4139 and #4212) into this PR's head `081d1144d4c5882d94ab14688f20963a0c5e6603`, a two-parent merge, with the repository's merge drivers installed (`python3 tests/env_drift.py --install-merge-driver`: `MERGE-CLAIM: already-installed`); no production line edited. GitHub read the PR `DIRTY`.

- tests/golden/claimed_drift.txt: the claimnotes driver refused (the stamp emptied main's list under `claims-for: 10.3.0`, and this branch's side carried its `config_flow` claim). Resolved by hand to main's file plus this branch's own `config_flow` line, unchanged; nothing inherited. `claims-for: 10.3.0` equals `VERSION`; tests/golden/card_claimed_drift.txt is byte-identical to main's.
- tests/structure_budgets.json: the ledger driver resolved it to main's caps plus this branch's existing delta: class_excess_loc 16985 → 16986 (+1), module_excess_loc 21559 → 21574 (+15), max_class_loc 7584 → 7579 (-5). The +1 and +15 are the raise under `## Raise justification`, the same as at 081d1144 against its base; the merge adds no growth. `python3 tests/structure.py` at the merged tree: `STRUCTURE RATCHET PASSED`, each of the three rows at its cap.
- tests/closures.json: the ledger driver merged `tests/features_inputs.py`'s closure as a set (132 entries).

## Head

`0ddfe466e323c0e07ae3a84dc9fd3aae44853a13` is this body's code head: the merge under `## Merge`. Measured at this head, PYTHONPATH=tests/hastub, x86_64, OPENBLAS_CORETYPE Haswell, origin/main 513331e0b9, 2026-12-10T20:56Z:
- Scope, `python3 tests/closure.py select --diff 513331e0b9`: `MODE: SCOPED -- 38 script(s) run, 3 scoped out`. The scripts whose closure includes a conflicted or driver-merged file (tests/golden/claimed_drift.txt, tests/structure_budgets.json, tests/closures.json), each run alone: `GOLDEN_MODE=drift python3 tests/env_drift.py --all` (base 513331e0b9) NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main; NO STALE FIXTURE: 56 committed fixture(s); `python3 tests/structure.py` STRUCTURE RATCHET PASSED; `python3 tests/entities.py` ALL 2942 ENTITY CHECKS PASSED; `python3 tests/golden.py --only config_flow` ALL 1 GOLDEN SCENARIOS UNCHANGED; `tests/features_inputs.py` (the set-merged closure's script) ALL 52 FEATURE CHECKS (inputs) PASSED. Also `tests/features_model.py` ALL 164 FEATURE CHECKS (MODEL SEAM) PASSED and `tests/doc_claims.py` ALL 462 checks PASSED (the 40-word comment check over tests/features_plan.py included); the rest left to CI.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED -- 0 new unpinned site(s) against 513331e0b9f0bf7a4113aa37904115286b43f188 to drive`, `PIN KILLED: nothing to pin`.
- The fix's own reverts re-drawn at this head's line numbers (main moved them): `python3 tools/audit/seat/mutant_run.py --probe --diff 513331e0b9...HEAD --mutant '<site> LINE_REVERT' (12 sites, every LINE_REVERT its --list draws) --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, rc 0:
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:4322 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:5578 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:1376 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:3815 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:6234 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/sysid.py:251 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2104 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2152 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:3838 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:4530 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:121 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:282 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- No production line changed since `081d1144`: `git diff 081d1144d4c5882d94ab14688f20963a0c5e6603 0ddfe466e323c0e07ae3a84dc9fd3aae44853a13 -- custom_components/` carries main's own delta and no other: its patch-ids equal those of `git diff 975a8ee04d 513331e0b9 -- custom_components/` (`SAME`), and the control, the branch's own delta `git diff 975a8ee04d 081d1144 -- custom_components/`, `DIFFERS`; so the mutation proof and figures below, measured at earlier heads, describe the same branch code.

Earlier heads, kept for their measurements:

`081d1144d4c5882d94ab14688f20963a0c5e6603` merges the authored code head `f9fcc5abe5ed3b52e489599306343a19a14a83e5` and then merges origin/main `975a8ee04d` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`f9fcc5abe5ed3b52e489599306343a19a14a83e5` merges main `2ebc53eb34` into `4768343c`; resolution under `## Merge`. Measured at this head, PYTHONPATH=tests/hastub, x86_64, OPENBLAS_CORETYPE Haswell, origin/main 2ebc53eb34, 2026-12-10T17:57Z:
- Scope, `python3 tests/closure.py select --diff 2ebc53eb34`: `MODE: SCOPED -- 38 script(s) run, 3 scoped out`. Run here: `tests/features_model.py` ALL 164 FEATURE CHECKS (MODEL SEAM) PASSED; `tests/features_inputs.py` ALL 52 PASSED; `tests/features_actuation.py` ALL 124 PASSED; `tests/features_plan.py` ALL 172 PASSED; `tests/config_flow_steps.py` ALL 782 checks PASSED; `tests/doc_claims.py` ALL 462 checks PASSED (the 40-word comment check included); `tests/structure.py` STRUCTURE RATCHET PASSED; `tests/entities.py` ALL 2942 ENTITY CHECKS PASSED, the template arm ("the template arm turns the acceptance red ... (and the real template keeps it green)") among them; the rest left to CI.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all 2ebc53eb34cc58fa336d21eba1bacce5fcd34176`: NO UNCLAIMED DRIFT: 56 scenario(s) checked; NO STALE FIXTURE: 56.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (0 new unpinned sites against 2ebc53eb34).
- `node tools/policy/policy_lint.mjs` (the acceptance entities.py's template arm runs) exits 0 at this head, at the old head 4768343c and at main 2ebc53eb, also with GITHUB_TOKEN and GITHUB_REPOSITORY set; ciproxy/4154-4768343c's rc=1 for the arm's live run (1 of 2940 at 4768343c) is not reproduced at either head here, so no branch cause was found and no file was changed for it; CI at this head is the authority.
- The fix's own reverts re-drawn at this head's line numbers (main moved them): `python3 tools/audit/seat/mutant_run.py --probe --diff 2ebc53eb34...HEAD --mutant '<site> LINE_REVERT' (12 sites) --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, rc 0:
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:4322 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:5582 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:1371 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:3807 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:6240 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/sysid.py:251 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2104 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2152 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:3838 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:4530 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:121 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:282 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

`4768343c9aff7cee83f3c1ae8984615557d011c9` merges main `6ece58f` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reads DIRTY only on tests/structure_budgets.json, claimed_drift.txt and closures.json, which the repository merge drivers (LEDGER-MERGE, claimnotes) resolve; merge-tree shows no content conflict). The reviewed code is unchanged.

`31296f226b122fd5609e006c3f4038a7cb9616ab` merges main `12c3eaa` into the previous head: an automatic merge by the orchestrator, no resolution (its only reds are inherited from a merge base before #4209/#4210, which cure them on main). The reviewed code is unchanged.

`a2453ea7bdbba914d4f27fb772c869ece7d13eaa` merges the authored code head `6091ad6608e216c3b31656a6b539f162d2380c7c`.

`6091ad6608e216c3b31656a6b539f162d2380c7c` (handoff/r11-d12-tank-ambient-entity-4154-conflict3) merges origin/main `025e1231ea` into the previous head `52c6609f844e1d801e82fce9218dab6e964d6fbb`; the conflict and its resolution are under `## Merge`. Measured at `6091ad6608e216c3b31656a6b539f162d2380c7c`, PYTHONPATH=tests/hastub, x86_64, OPENBLAS_CORETYPE Haswell, origin/main 025e1231ea, 2026-12-10T03:00Z:
- `python3 tests/features_inputs.py`: ALL 52 FEATURE CHECKS (inputs) PASSED; `python3 tests/features_model.py`: ALL 99 FEATURE CHECKS (MODEL SEAM) PASSED; `python3 tests/features_plan.py`: ALL 165 FEATURE CHECKS (PLAN SEAM) PASSED; `python3 tests/features_actuation.py`: ALL 117 FEATURE CHECKS (ACTUATION SEAM) PASSED.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (0 new unpinned site(s) against 025e1231ea).
- vacuous probe (proto/vacuous-probe, `--head HEAD --base 025e1231ea`): `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (12 line revert(s), 0 hand-owed)`.
- Scope, `python3 tests/closure.py select --diff 025e1231ea06937cd3ccfc1f6f82264e136f9465`: `MODE: SCOPED -- 37 script(s) run, 3 scoped out`; the scripts above run here, the rest left to CI.

`e2dbc43c718ef65877613c01f97d4ad7d60c7ca9` merges the authored code head `1e1b381c68be322c08ccc2b12b8bd4472f0cd320`.

`1e1b381c68be322c08ccc2b12b8bd4472f0cd320` (handoff/r11-d12-tank-ambient-entity-4154-conflict2) merges origin/main `53a7d0b2c4` into this PR's head `4ffbaf9795a74be350e43d8c6335bb68a34f2b1a` by hand (conflict-resolution seat), with the repository's merge drivers; no other change. `git merge-tree --write-tree --name-only origin/main 4ffbaf97` reported one content conflict, tests/features_inputs.py:

- tests/features_inputs.py: both sides appended a section at one place, this PR's "the buffer-room sensor at the edge: options field, entry slot, live read (R11-D12-tank-ambient-entity)" and main's "R11-D12-no-indoor-house: the house with no indoor reading" (with its curve-learner check). Resolved by keeping both whole, this PR's first; no line of either side is edited. The imports each section needs auto-merged.
- Ledger-driver merges: tests/structure_budgets.json (base plus both deltas; against origin/main 53a7d0b2c4 the head is class_excess_loc 16929 → 16930, module_excess_loc 21479 → 21494, max_class_loc 7588 → 7583, the same +1 and +15 as `## Raise justification`), tests/closures.json (`features_inputs.py` merged as a set), tests/golden/claimed_drift.txt (claimnotes driver). thermal_model.py, the card, features_model.py auto-merged.

Measured at `1e1b381c68be322c08ccc2b12b8bd4472f0cd320`, PYTHONPATH=tests/hastub, x86_64, OPENBLAS_CORETYPE Haswell, origin/main 53a7d0b2c4, 2026-12-09T20:22Z:
- `python3 tests/features_inputs.py`: ALL 52 FEATURE CHECKS (inputs) PASSED; `python3 tests/features_model.py`: ALL 99 FEATURE CHECKS (MODEL SEAM) PASSED.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tests/entities.py`: ALL 2926 ENTITY CHECKS PASSED.
- `python3 tests/features.py`: ALL 6462 FEATURE CHECKS PASSED.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all 53a7d0b2c4377239a35341e4a17fb4f36a944d29`: NO UNCLAIMED DRIFT: 56 scenario(s) checked; NO STALE FIXTURE: 56.
- `python3 tools/audit/archscore/score.py --diff 53a7d0b2c4377239a35341e4a17fb4f36a944d29`: `Architecture score: dS +0.0012 IMPROVES` (coord_footprint 2478 → 2476).
- Scope, `python3 tests/closure.py select --diff 53a7d0b2c4377239a35341e4a17fb4f36a944d29`: `MODE: SCOPED -- 37 script(s) run, 3 scoped out`; the scripts above run here, the rest left to CI.
- The production diff against main is unchanged by this merge (no file under custom_components/ was in conflict), but main's own edits moved line numbers, so the fix's own reverts are re-drawn at this head: `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<site> LINE_REVERT' (12 sites, one flag each) --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, rc 0:
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:4312 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:5572 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:1370 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:3784 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:6210 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/sysid.py:251 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2102 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2150 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:3840 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:4520 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:120 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:281 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  coordinator.py:4312 and thermal_model.py:2102 remain the two `NameError` kills `## Mutation proof` already disqualifies as proof; the other ten stand at these lines in place of the older line numbers.
- `python3 vacuous_probe.py` (proto/vacuous-probe) on this body at this head: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (12 line revert(s), 0 hand-owed)`; on the body before the re-drawn PROOF lines it printed rule C 6.
The earlier paragraphs below describe earlier heads; their figures are not re-measured here.

`663a180552e826f74aea890509740daf68cbb223` merges the authored code head `6c1a490ba01242df2bd70890a8665c97040e186b` and then merges origin/main `0f62c9d2cc` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`6c1a490ba01242df2bd70890a8665c97040e186b` (handoff/r11-d12-tank-ambient-entity-4154-d09) merges origin/main `2d1d24a48c` (Merge #4186) into the previous head `b440c4114597d4e0940bdc78f74d4d0f14785ad8` by hand (conflict-resolution seat), then repairs one semantic conflict in tests; no other change. `git merge-tree --write-tree --name-only origin/main b440c4114597` reported one content conflict, custom_components/heatpump_optimizer/thermal_model.py:

- thermal_model.py: main (#4001, R11-OUTSIDE-HYBRID-SOURCE P1) moved the valve-store block (`_valve_ua` through `valve_charge_demand`) into the new custom_components/heatpump_optimizer/valve_store.py under public names; this PR changed two lines inside that block, the buffer standing loss in `_single_valve_rates` and in `valve_charge_demand`, from `tank_room_temp` to `buffer_room_temp`. Resolved by taking main's move whole and applying this PR's two edits at their new places, valve_store.py `single_valve_rates` (line 120) and `valve_charge_demand` (line 281). Both sides' edits outside the block auto-merged (main's `buffer_capacity` rename beside this PR's `dhw_store_of` combi room). Count rule, `grep -c`: `tank_room_temp` reads in thermal_model.py are 7 at `b440c411` and 7 at this head; `buffer_room_temp` reads across thermal_model.py + valve_store.py are 8 at this head, 8 in thermal_model.py at `b440c411`.
- tests/features_model.py (auto-merged, semantically stale): this PR's `_TR_FOLLOWS` named `("thermal_model", "_single_valve_rates")` and `("thermal_model", "valve_charge_demand")`, while main's `_TR_DRIVERS` re-keyed them to `("valve_store", ...)`. At the bare merge commit `420a57896511377062efafab7faf89eb254f6af7` the script read `2 of 93 FEATURE CHECKS (MODEL SEAM) FAILED` (the probe census and the follow-set AST rule); the two keys re-pointed in `6c1a490ba01242df2bd70890a8665c97040e186b`, it reads `ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED`.
- Ledger-driver merges: tests/structure_budgets.json (base plus both deltas; against origin/main 2d1d24a48c the head is class_excess_loc 16930 → 16931, module_excess_loc 21483 → 21498, max_class_loc 7589 → 7584, the same +1 and +15 as `## Raise justification`), tests/closures.json (`features_inputs.py` merged as a set). optimizer.py, features.py and features_model.py auto-merged.

Measured at `6c1a490ba01242df2bd70890a8665c97040e186b`, PYTHONPATH=tests/hastub, x86_64, OPENBLAS_CORETYPE Haswell, origin/main 2d1d24a48c, 2026-12-09T00:46Z:
- `python3 tests/features_model.py`: ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED; `python3 tests/features_inputs.py`: ALL 46 FEATURE CHECKS (inputs) PASSED.
- Null control, main's versions at this tree (`git show origin/main:tests/<s>.py`): features_inputs.py ALL 43 PASSED; features_model.py `2 of 86 FAILED`, the two checks this PR rewrote ("the fixed ambient names survive only as the default's definition and the two dataclass defaults", the census's reader set). The merge base's version run at `b440c411` fails the same two (`2 of 76 FAILED`), so the merge adds no red to main's checks.
- The two relocated edits reverted by hand, one at a time (valve_store.py:120, then :281, `buffer_room_temp` back to `tank_room_temp`): each turns features_model.py `2 of 93 FAILED` on the probe census and the follow-set AST rule, the reasons the fix states. This replaces the `thermal_model.py:2362` and `:2509` PROOF lines under `## Mutation proof`, whose lines left that file.
- The fix's own reverts re-drawn at this head's line numbers, `python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<site> LINE_REVERT' ... --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, 12 sites, rc 0:
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:4312 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:5572 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:1365 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:3786 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/optimizer.py:6212 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2104 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:2152 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:3842 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/thermal_model.py:4522 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:120 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/valve_store.py:281 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/sysid.py:251 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
  coordinator.py:4312 and thermal_model.py:2104 are the two `NameError` kills `## Mutation proof` already disqualifies as proof; the other ten stand at these lines in place of that section's older line numbers.
- Gate, scope `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 37 script(s) run, 3 scoped out`; run here: `python3 tests/structure.py` STRUCTURE RATCHET PASSED; `python3 tests/entities.py` ALL 2926 ENTITY CHECKS PASSED; `GOLDEN_MODE=drift python3 tests/golden.py` NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main, NO STALE FIXTURE: 56; `python3 tests/features.py` ALL 6462 FEATURE CHECKS PASSED; the rest left to CI.
- Under every kernel CI draws, `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- `python3 vacuous_probe.py` (proto/vacuous-probe) on this body: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (12 line revert(s), 0 hand-owed)`; on the body before the re-drawn PROOF lines it printed rule C 11.
The earlier paragraphs below describe earlier heads; their figures are not re-measured here.

`b440c4114597d4e0940bdc78f74d4d0f14785ad8` merges main `e55e4ed` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`e2bd1e7d3e6cfa7790e765056f8662b19a2c0979` merges the authored code head `f8546e54d7c3b64346731bcb4ae65319f7c49613` and then merges origin/main `bd8cfa6d12` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`f8546e54d7c3b64346731bcb4ae65319f7c49613` merges origin/main `bd8cfa6d` (the v10.2.3 stamp) into this PR's head `1f889701` by hand (conflict-resolution seat). `tests/features_inputs.py` held three conflicts, each both sides appending at one place (two import groups and one test section); both are kept whole, this PR's first, and every line each parent added against the merge base is present in the merged file, which compiles. `tests/structure_budgets.json` merged by the ledger driver (base plus both deltas: class_excess_loc 16984, max_class_loc 7614, module_excess_loc 21678); `tests/structure.py` on the merged tree: STRUCTURE RATCHET PASSED. No cap exceeds either parent's except by this PR's own earlier raise. The claimnotes driver kept this PR's `config_flow` claim under main's `claims-for: 10.2.3`.

`1f889701d40a423ecc12274438d3442552795afe` merges the authored code head `86efa050be3f4f25d58a8c81806f4cb03336c97f` and then merges origin/main `3deb75ef54` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`86efa050be3f4f25d58a8c81806f4cb03336c97f` (handoff/r11-d12-tank-ambient-entity-4154-conflict2) merges origin/main `0f8d28a7c2` (Merge #4150) into the previous head `b675a585f982e1b4880d7496a82633335c0138b9`, 2026-12-07T05:36Z. `git merge-tree --write-tree origin/main b675a585` reported one conflict, tests/features_model.py: main's diagnosis-guard section (R11-MUTPIN-diagnosis, #4145) and this branch's buffer-room section were both appended at the script's end; both are kept, this branch's first, and no production file changed in the merge. `PYTHONPATH=tests/hastub python3 tests/features_model.py` at this head: `ALL 79 FEATURE CHECKS (MODEL SEAM) PASSED` (the 144-row D12 matrix check and main's three diagnosis checks among them); `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

`b675a585f982e1b4880d7496a82633335c0138b9` merges the authored code head `ec8b3262c466a2e5f7edc1e2a2b217d7edf538d6` and then merges origin/main `578ebe43c3` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`ec8b3262c466a2e5f7edc1e2a2b217d7edf538d6` (handoff/r11-d12-tank-ambient-entity-4154-conflict) is this body's code head: origin/main `0dca3ae40a` (v10.2.2 stamp) merged into the PR head 0764278663 together with the red-repair handoff `1cef92f1f51c3f94605a01bcc647e62b618a5f68`. The PR was conflicting after the stamp; two paths conflicted and both are resolved without changing production code:

- tests/features_inputs.py: main's flow-meter section and this branch's buffer-room section were both appended at the file's end; both are kept, and this branch's separate harness import is dropped because main's harness line already imports `FakeHass` and `FakeState`.
- tests/golden/claimed_drift.txt: the stamp expired the sibling tank-ambient claim; this branch's `config_flow` claim for `buffer_room_temp_entity` is kept.

`4cbea7631d` (closures-autofix's re-record) is an ancestor of this head, so tests/closures.json lists the 8 files `## Red checks` names. The code under review is unchanged; the figures below were measured at `f2c0f0466c7371b0153d8010550be2e5fbc831e9`, merge base f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 (origin/main, Merge #4113), 2026-12-06T02:10Z to 03:17Z, and are not re-measured on the conflict merge.

## Mutation proof

The fix's own reverts, `python3 tools/audit/seat/mutant_run.py --probe --diff <base>...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`. Measured at 4c99f09545 against f6ac703681; the eight optimizer.py and thermal_model.py sites, whose line numbers moved with the merges of main, re-run at 86efa050be against 0f8d28a7c2 (2026-12-07T05:40Z to 06:05Z): `PROOF ... optimizer.py:1363`, `3784`, `thermal_model.py:2154`, `2362`, `2509`, `3999`, `4653 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`, each printed in that form (the eighth, thermal_model.py:2106, is the NameError kill below):

- `PROOF custom_components/heatpump_optimizer/coordinator.py:5541 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (`_async_learn_buffer_cooling` back to `tank_room_temp`)
- `PROOF custom_components/heatpump_optimizer/optimizer.py:1363 LINE_REVERT: ...` (`_thermostat_demand`), the same text
- `PROOF custom_components/heatpump_optimizer/optimizer.py:3784 LINE_REVERT: ...` (`_buffer_survival`)
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6209 LINE_REVERT: ...` (`_buffer_charge_ceiling.net`)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2154 LINE_REVERT: ...` (`dhw_store_of`, combi)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2362 LINE_REVERT: ...` (`_single_valve_rates`)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2509 LINE_REVERT: ...` (`valve_charge_demand`)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3999 LINE_REVERT: ...` (`_simulate_step_two_zone`)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:4653 LINE_REVERT: ...` (`simulate_trajectory_batch`, buffer)
- `PROOF custom_components/heatpump_optimizer/sysid.py:251 LINE_REVERT: ...`. This kill comes only from "the probe-following readers are the AST's readers of buffer_room_temp ...", because `_held_state` discards the hold power the room fixes. No value check can see it, by design.
- `custom_components/heatpump_optimizer/thermal_model.py:2106 LINE_REVERT` (2105 at 4c99f09545; mutant_run prints PROOF for it at 86efa050be, and applied by hand it stops tests/features_model.py at `NameError: name 'TANK_ROOM_AMBIENT_TEMP' is not defined`) and `PROOF custom_components/heatpump_optimizer/coordinator.py:4281 LINE_REVERT` die of `NameError` (the base text names `TANK_ROOM_AMBIENT_TEMP` and the local `inlet`, both gone). That is not the fix's reason, so they are no proof. The behaviour they stood for is the alias's removal and the inlet's fold, held by "the fixed ambient name survives only as the default's definition, its delta and its alias" and "the live-sensor resolver returns the probe beside the inlet's configured mean (10 °C, no inlet probe)".

The added lines, the other drawn mutants (`--list` minus LINE_REVERT, same command): every one KILLED but two. The added statements: const.py 1013 (the key), 1820 (its age row), 1961 (its window row); coordinator.py 2884, 2885, 2886 (the resolver), 4269 (its call); thermal_model.py 512, 513, 807 (the field and property), 2149, 2360, 4651. Constant swaps and deletes on the touched lines: optimizer.py 1359 CONST_SWAP, 6209 RETURN_DEL and CONST_SWAP, 1358 and 3777 STMT_DEL; thermal_model.py 2153 CONST_SWAP, 2105, 2508 and 3998 STMT_DEL; sysid.py 244 STMT_DEL. The two:

- `PROOF custom_components/heatpump_optimizer/entry_config.py:137 STMT_DEL: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit` and `PROOF custom_components/heatpump_optimizer/config_flow.py:1659 STMT_DEL: killed by tests/features_inputs.py, ...`. The slot survived tests/features_model.py, so "the entry parses the sensor as an entity slot: its id, and unset when absent" was added for it.
- custom_components/heatpump_optimizer/sysid.py:251 CONST_SWAP (the slab row's right-hand side `0.0` to `1.0`): a constant that predates this diff, on a line it changed only in the tank row's room term. The predecessor dismissed the same site. See `## Unpinned sites`.

By hand, a scratch `git worktree` at HEAD: optimizer.py:6209 with `max(0.0, temp - p.buffer_room_temp)` replaced by `(temp - p.buffer_room_temp)` turns "under 60 °C air the charge ceiling takes no gain from it ..." red, `[(50.47255737357773, 48.582327836193144)]`, and nothing else.

Fix reverted (base production, head tests/features_model.py, a `git worktree` at f6ac703681): the script stops at import, `ImportError: cannot import name '_live_sensor_fields' from 'heatpump_optimizer.coordinator'`.

## Unpinned sites

`tools/pr/ci_predict.py` (prepr's `ci predict` step) at this head: 3 sites the diff adds with no ledger pin, predicted ADDED UNPINNED on `tests / mutation`. Two STALE PIN records named lines this diff rewrote. They are deleted in f2c0f0466c because mutation-autofix never drops one: `_model_corrections` GUARD_OFF 6028069f (the inlet guard, now `_live_sensor_fields`' conditional, which the same tests/features.py inlet checks drive) and `_buffer_charge_ceiling.net` RETURN_DEL c52b53d0.

- custom_components/heatpump_optimizer/optimizer.py:6209 CLAMP_DROP: pinned by mutation-autofix. Killed here by "under 60 °C air the charge ceiling takes no gain from it, closing at the pump's own 50 °C; ..." (`## Mutation proof`, by hand), which replaced the falsified survivor_triage record.
- custom_components/heatpump_optimizer/optimizer.py:6209 RETURN_DEL: pinned by mutation-autofix. Killed here (`PROOF ... optimizer.py:6209 RETURN_DEL`) by the census drivers; old pin c52b53d0 deleted.
- custom_components/heatpump_optimizer/thermal_model.py:807 RETURN_DEL: pinned by mutation-autofix (the `buffer_room_temp` property's return; no old pin). Killed here (`PROOF ... thermal_model.py:807 RETURN_DEL`) by the probe census and the matrix.

custom_components/heatpump_optimizer/sysid.py:251 CONST_SWAP (`## Mutation proof`) is not a site the CI lane draws; ci_predict lists none at it. Carry: dismissed: a pre-existing constant the room does not reach, no CI-lane site

## Null control

- No sensor configured: the parameters carry `buffer_room_current = None` and `buffer_room_temp = 20.0` ("null control: with no sensor configured the parameters carry no reading and read the 20 °C reference room"). `_model_corrections` publishes `None`, which equals the dataclass default, so no reader moves.
- A probe reading the number's own 20 °C is bitwise equal to no probe for every census reader ("a live buffer-room probe moves exactly the buffer's readers the number's way; a 20 °C probe is no probe, bit for bit"). In the matrix, an absent or unavailable probe is bitwise equal to its twin in all 96 such rows.
- Goldens: `PYTHONPATH=tests/hastub GOLDEN_MODE=drift python3 tests/env_drift.py --all f6ac703681eb68fc7d03ea01a0b4e97d13dccf40` reads `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`. Every solve fixture is byte-identical. Only the float-free `config_flow` moves, its 3 leaves "present on one side only". It is claimed in tests/golden/claimed_drift.txt, replacing #4113's claim line, and re-recorded with `golden.py --record --only config_flow`.
- Stored learner state: no payload key added or read; the buffer cooling rate is stored as before.

## Raise justification

class_excess_loc +1 (the `buffer_room_temp` property on `ThermalParameters`) and module_excess_loc +15: config_flow.py +2 (field, import), const.py +3 (key, age row, window row), coordinator.py +8 (resolver, import, net of the class's -5), thermal_model.py +2 (field, property, net of the alias's -4). Recorded with `python3 tests/structure.py --record --allow-regression=...`, the reason in 4c99f09545's message, under the mandate in force (RULINGS.md, scope all, until 2026-12-15T12:00Z); approval stays the reviewer's at merge.
Payments tried: the five below, three taken and two refused, measured with `python3 tests/structure.py`.
- taken: `TANK_ROOM_AMBIENT_TEMP` removed (thermal_model.py -4);
- taken: the inlet's live-or-seasonal resolution moved out of the coordinator class into the shared resolver (class -5, so max_class_loc fell 7627 → 7622 and is re-recorded);
- taken: the new field's comment, the property's docstring, the age row's comment and the resolver's docstring compacted (from +31 to +15);
- refused: moving `_live_sensor_fields` and `_dhw_inlet_c` into inputs.py, under its 2000-line limit. That would move module lines to a module the metric does not reach, and it would pull `dt_util` and the seasonal model into the pure layer: code moved to an unmeasured path, which fixer.md step 17 refuses;
- refused: inlining `_dhw_inlet_c` into the resolver. tests/finite_boundary.py and dev/audit/rounds/round11/D1/s2/staleness_unread.py drive it by name.
- considered at merge head 1e1b381c, refused: compacting `_live_sensor_fields`'s docstring (coordinator.py, -2 lines). It is the one place that states each field's fallback (the inlet's seasonal model at amplitude zero, the room probe's staleness rules and `None` → the tank room), so the lines carry rules, not spent prose; and it would move the PROOF lines' coordinator.py line numbers without a code change.
Architecture score: dS +0.0012 IMPROVES

## Figures

At `f2c0f0466c7371b0153d8010550be2e5fbc831e9`, PYTHONPATH=tests/hastub, this host (x86_64, OPENBLAS_CORETYPE Haswell):

- tests/features_model.py: ALL 73 FEATURE CHECKS (MODEL SEAM) PASSED (66 at the merge base): `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- tests/features_inputs.py: ALL 18 FEATURE CHECKS (inputs) PASSED (15 at the merge base): `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`
- under every kernel CI draws: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`
- D12 matrix rows: 144, `len(_TR_MX_ROWS)` asserted equal to 2·3·2·2·3·2 in the check. Null control: dropping the `combi_tank_active` key made the 8 buffer-absent combi rows red (the first draft of the check).
- readers driven with the probe: 22, `_tr_readers()` compared as a set to `_TR_DRIVERS`; follow set 11, compared to the AST's `buffer_room_temp` readers. Null control: sysid.py:251 reverted turns that comparison red (`## Mutation proof`).
- probe read cases: 11 (`_TR_READS`), one per way a configured probe can be usable or not, each against the 12 °C number
- structure: `python3 tests/structure.py` passes at the recorded budgets (`## Raise justification`)
- Architecture score: `python3 tools/audit/archscore/score.py --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40` reads `Architecture score: dS +0.0012 IMPROVES` (coord_footprint 2473 → 2471)
- scope: `python3 tests/closure.py select --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40` reads `MODE: SCOPED -- 36 script(s) run, 4 scoped out`. Run at 004a78f8f2 as `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 ./tests/run.sh`: `5 TEST SCRIPT(S) FAILED` (env_drift.py --all: config_flow unclaimed; features.py 3 of 6461: the runtime-field and staleness registries; entities.py 6 of 2896: the configuration reference, the falsified triage mark, the features.py line freeze; doc_claims.py: two comment sentences over 40 words; typing_ruler.py: a bare `dict` return). Each was repaired and its script re-run alone: `env_drift.py --all` as above under `## Null control`; `PYTHONPATH=tests/hastub python3 tests/features.py` ALL 6461 FEATURE CHECKS PASSED and `python3 tests/entities.py` ALL 2896 ENTITY CHECKS PASSED on the tree committed as 22a01db98d; `tests/doc_claims.py` ALL 449 checks PASSED, `HPO_TYPING_PYTHON=/opt/hpo/venv-ha/bin/python python3 tests/typing_ruler.py` ALL 9 and ALL 12 PASSED, `tests/features_model.py` and `tests/validate.py` (NO ISSUES) at bfa19a6741; f2c0f0466c deletes two ledger files only. The other 31 scripts the scope ran passed, stress.py and harness_headers.py among them
- `python3 dev/audit/harnesses/features_freeze.py --check`: FEATURES FREEZE: HOLDS (0 refusal(s)). tests/features.py is at its frozen 106452 lines.

## Red checks

- `tests / closures`, red at 081d1144 (job 149403225073): `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py`. Inherited from main, not this branch: tests/entities.py's `Path("tools/audit/seat/verify_eight.py")` read entered main in 0cd09e404c (`git log -S'Path("tools/audit/seat/verify_eight.py")' origin/main -- tests/entities.py`), an ancestor of 081d1144 and of origin/main 513331e0b9,, and main's own tests/closures.json omits the file from `tests/entities.py`'s closure as 081d1144's does. Not repairable by a closure re-record: `./tests/derive_closures.sh --single tests/entities.py` at this head (Linux, the sanctioned path) ran entities.py to exit 0 and then refused with `closure: files on the INERT list are actually read by tests: tools/audit/seat/verify_eight.py ... re-run this merge -- check refuses this pair on CI`, writing nothing (`git status` clean afterwards). `verify_eight.py` is INERT by a pattern in tests/closure.py, not by name (`git show origin/main:tests/closure.py | grep -n verify_eight` prints nothing), so the repair is an exception in tests/closure.py, a gate file whose edit turns this PR's scope `FULL`; it is main's to make, outside this re-merge's resolution delta, and this red recurs on every PR whose scope selects tests/entities.py until it lands. Cheaper detector: the same `closure.py` INERT-read check, run by `derive_closures.sh --single` on the commit that added the read (0cd09e404c); process state (b) if that commit's prepr skipped closures under `PREPR_SKIP_CLOSURES=1`, which this seat did not verify. Carry: dismissed: inherited from main, repaired by the re-derive in this head
- `tests / closures-autofix` (job 149444109781): `closures-autofix: skip-merge-failed -- THE REPAIR DID NOT HAPPEN`; the bot could not merge main into the then-`DIRTY` head. The merge under `## Merge` removes that precondition; nothing else owed. Carry: dismissed: cured by this merge
- `gate` (jobs 149403457098, 149455901343): `FAIL tests / closures: failure (this run)`, the aggregate of the red above; no cause of its own. Carry: dismissed: aggregate of tests / closures
- `tests / nightly-status`: not in the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, so not owed (defect-root-cause.md). Carry: dismissed: not an owed red
- `governance / instrument-self-tests` (owner-only canary; self-tests outside tools/audit/seat/) is main's D5 cap red, cured by hotfix #4209; nothing in this diff reaches it, and the dispatch brief records it as not owed here. `tests / nightly-status` and guard_pins 'Buffer tank: 35 L' are main's.
- `budget-raise-gate / budget-raise-gate` (red at 081d1144, jobs 149402158075 and 149402030222): class_excess_loc 16985 → 16986 and module_excess_loc 21559 → 21574 against origin/main 513331e0b9 at this head, in tests/structure_budgets.json, red until an approving review at the head. The red is the approval point the raise requires (`## Raise justification`), not a defect. `python3 tests/structure.py` caught the growth locally before the first push, so no cheaper detector is owed.
- `pr-contract / pr-contract` and `gate`, red at the previous head 4ffbaf97 (job 148265306716, run 48272629671): the codescan_wait step ends `FAIL closed: this run's codeql jobs were not listed finished after 600 s`. The step waits on CodeQL; nothing in this diff reaches it. Its repair is #4199's, not this PR's; the dispatch brief records it as not owed here.
- `tests / closures`, introduced by this branch, not inherited: job 146130663656 (run 47664282717, at 90b2140bda761d4568b533389d18514c644d6e2a) and job 146146357267 (run 47667823290, at 37614645a4e2749b33c3a6366b58be9139f5bb73) each end `UNDER-SCOPED: tests/features_inputs.py really reads 8 file(s) the committed closure does not list` (config_flow.py, device_prefill.py, name_match.py, prefill_offer.py, quick_setup.py and three tests/hastub modules: data_entry_flow.py, helpers/selector.py, helpers/translation.py). Cause: 0a35f720ce added the module-level `from heatpump_optimizer import config_flow as _br_cf` to tests/features_inputs.py without re-recording its closure; `features_inputs.py`'s closure lists config_flow.py at neither origin/main 3f0c3c8393 nor this head. Repaired by closures-autofix's `ci: re-record closures` 4cbea7631d (github-actions[bot], 2026-12-06T16:01Z), which adds exactly those 8 files and is on the pull request's head 0764278663; it is not an ancestor of this handoff ref 1cef92f1f5, whose parallel merge of 37614645a4 predates it, so this ref's tests/closures.json still omits the 8 files and the carry onto #4154 keeps 4cbea7631d. Cheaper detectors, two, both existing: (1) `tools/pr/ci_predict.py`'s under-scoped arm, about 13 to 17 s inside every prepr, ran and printed `CI PREDICT: no closures, fast, governance or instrument red predicted` at this head with both its own copy and origin/main f119b8260f's; process state (c). Its `SEARCH = ("", "tests", "tests/hastub")` omits `custom_components`, so `top_imports` resolves `from heatpump_optimizer import config_flow` (and `const`, `import heatpump_optimizer.config_flow`, `from heatpump_optimizer.config_flow import X`) to no file, while its null controls `from harness import FakeHass` -> tests/harness.py and, from coordinator.py, `from . import config_flow` -> config_flow.py resolve. Adding the package root to the search is one more static path probe per unresolved import, inside the arm's existing seconds, against the 46 min the red job ran (15:11Z to 15:57Z in job 146130663656's log) plus an autofix cycle per miss, for every test diff adding a top-level `heatpump_optimizer.*` import. Carry: R11-PREDICT-RESIDUE. (2) prepr's closures step, a local `derive_closures.sh --single tests/features_inputs.py` (41.7 s recorded at 4cbea7631d), which the owner's scoped-prepr ruling skips (`PREPR_SKIP_CLOSURES=1`) and leaves to closures-autofix by design; no change owed there. Carry: dismissed: owner ruling skips it
- `tests / mutation`, predicted by `tools/pr/ci_predict.py`: the three ADDED UNPINNED sites under `## Unpinned sites`. mutation-autofix committed their pins in 37614645a4 (`ci-autofix.md`), merged into this head. The cheaper detector exists and ran: `tools/pr/ci_predict.py` inside `prepr.sh`, about 19 s here, which is how the sites are named above. No further detector is owed.

## Forward-carry

- Carry 0, installs table row for the probe (body item b1c9c37d): the supported-installs registry (`tools/audit/enumerate.py d12-installs`) is not on main at this merge base; it is in R11-DOCS-SUPPORTED-INSTALLS's open work. The row's gate is the per-refresh read: true only with `buffer_room_temp_entity` configured, `also_needs` that key. The production predicate is `ThermalParameters.buffer_room_current is not None` (set by `_live_sensor_fields`). A gate true on the number's fallback is refused by the registry's empty-M branch. Carry: R11-DOCS-SCREENSHOTS
- Carry 1, tank standing loss by surroundings (body item eee44c8d): enters only citing a production predicate, `needs hot-water tank or buffer tank`; no `when=` gate is added by this diff. Carry: R11-DOCS-SCREENSHOTS
- A forecast-following buffer room: an outdoor buffer could follow the outdoor forecast per plan step, not only the probe's reading held over the horizon. That makes the DHW LP's constant standby gain a per-step series. It is an owner product question; the 2026-12-05 ruling (an entity with the number as fallback) did not cover it. Carry: R11-D12-tank-ambient-entity
- dev/audit/rounds/round10/D2/s1/m1_thermal.py perturbs `tm.TANK_ROOM_AMBIENT_TEMP`, which this diff removes. It is an earlier round's evidence. Carry: dismissed: earlier rounds' evidence records stay as written

## Friction

- seat-identity: contradiction: the dispatch brief's standing terms name commit identity `tvofi`, the fire prompt pins `hpo-fixer`; the merge commit is authored `hpo-fixer`, the fire prompt being the seat's own text. Carry: dismissed: the fire prompt's pin is the later instruction
- derive-closures: cost: `./tests/derive_closures.sh --single tests/entities.py` recorded for 37 min here (20:19Z to 20:56Z, `derive.log`'s record and done stamps) and then refused on main's INERT read (`## Red checks`); a first run was killed at the harness's 30-min default background limit. Carry: dismissed: harness limit, not a repository defect

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none







