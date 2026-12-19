STATUS: FINAL

# R12 pre-intake: D12 (generalization), slice 1 of 3

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Seat: `scopes.json` D12 `seats` index 0 = `s1`, steps **M1** (inventory and cell ledger) and **M6** (perturbation). `check_scopes.py --repo . --seat D12-s1` prints 128 lines (M1+M6 × every `custom_components/heatpump_optimizer/*.py`): the seat runs against the whole package, through the cell universe below.

Findings: **1** (`D12-k1-1`, medium, `topology.py:rank_sensor_advisor`). Security/privacy (DX0) matters found: **0**.

## Coverage (M1)

Enumerator: `python3 tools/audit/enumerate.py d12-cells --pairs` (27,719 lines at the baseline). The levels-only form, `d12-cells`, prints 242.

| part | universe | examined | how |
|---|---|---|---|
| level cells | 236 | 234 | `harness/cells.py`: setup, one real coordinator cycle and all 6 platforms per cell |
| pair cells, run | 14,686 | 14,686 | `harness/cells.py --pairs --skip-reducible --shard i/4` |
| pair cells with one `=absent` side (other than indoor or outdoor) | 12,322 | 12,322 by equivalence | the reference plant already omits that slot, so the config built is byte-identical to the other side's level cell; the ledger row names that level |
| surface cells (card, 5 blueprints) | 6 | 6 | sub-seat harness `harness/surface/states.py` + `card_cells.mjs`, 12 install cells × 7 card views × 5 blueprints |
| `ha_version_floor` / `ha_version_typed` levels and their pairs | 471 | 0 | **not_reached**: the hastub carries one HA version, so a cell cannot select another; needs a real-HA lane (`tests/nightly_ha.py`) |

`ledger.tsv` (cell, source, test) joins: `enumerate.py d12-cells --pairs --ledger ledger.tsv` prints `not run` for exactly 477 lines (the 471 ha_version cells and the 6 surface cells, which the sub-seat harness examined outside the ledger format).

**Usable bar per cell.** The cycle (`coordinator._async_update_data`, solve inline) does not raise. A plan is published (`_optimization_result`), or a named refusal is given (fixed modes publish none by design). Every platform's `async_setup_entry` completes. Every added entity's state, attributes and availability read without raising. No invented plant: no DHW power without `dhw_enabled_from_config`; no wood trajectory without the furnace; the model's `two_zone_enabled` matches `two_zone_from_config`; no entity of an unconfigured DHW, wood, PV or lower-floor feature reports available unless its own input slot is mapped.

**Result.** Levels: `RESULT cells_failing=0` of 234 (`runs/run_levels.txt`, with the lower-floor cell re-run after the gate correction in `runs/level_lowerfix.txt`). Pairs: 0 failing of 14,686. The first pass flagged 171 pairs, all `lower_floor_temp available`. That was a harness gap: the sensor publishes the mapped thermometer's reading (`sensor.py:1145-1170`, `_input_slots`). The corrected harness re-ran all 172 pairs containing `CONF_LOWER_FLOOR_TEMP_ENTITY=present`, `RESULT cells_failing=0` (`runs/pairs_lowerfix.txt`). Refusals: 501, all in `operation_mode` off, comfort or boost, where no solve runs by design. thread_factor 1.000 on every run; load1 0.9 to 5.

## M6 perturbation

Command for every row: `PYTHONPATH=tests/hastub python3 harness/cells.py --mutate M --perturb P` (level universe, 234 cells; outputs in `runs/`).

| mutate (production, in memory) | perturb none | plant shrunk |
|---|---|---|
| none (null control) | 0 | drop_indoor 0, drop_outdoor 0, drop_dhw 0, drop_wood 0, drop_pv 0, drop_zone 0 |
| `cycle_raise_no_indoor` | 1 | drop_indoor **234** |
| `phantom_dhw` (every `dhw_enabled_from_config` reader sees a tank) | 227 | drop_dhw **233** |
| `phantom_zone` (every `two_zone_from_config` reader sees two zones) | 230 | drop_zone **231** |

Shrinking the plant does not move the honest tree's count (0 → 0 under every drop). Under each defect mutation, the count rises when the plant shrinks. The harness is therefore sensitive to the defects it counts, and the zeros are an executed result, not a deaf harness.

## Non-findings (each with its command above)

- **Indoor sensor omitted.** The plan still publishes. `indoor_temp` and the climate entity go unavailable. This is documented as optional ("Clearing it leaves the plan on its own model", `docs/configuration.md:691`; `climate.py:128`).
- **DHW thermometer mapped with no tank volume.** DHW is planned. By design, `dhw_enabled_from_config` counts a mapped thermometer as presence (`thermal_model.py:1191-1205`).
- **Single zone.** `lower_temp_trajectory` is filled with the room's trajectory. Readers go through `OptimizationResult.zone_trajectories(two_zone)` (`optimizer.py:2868`). Payload-level DHW and buffer defaults on a no-DHW plant are not published: their entities are unavailable and disabled by default.
- **Other axes with no failing cell.** All 5 layouts, 3 compressor modulations, 3 pump-duty modes, 4 mixing-valve modes, 3 combi presets, 3 two-zone modes, wood type and packing, both price sources, 3 grid-fee modes, 5 operation modes, 4 structures, 3 foundations, 5 eras, 2 emitters, tank volume and house size at min/default/max, 8 price shapes, 5 climates, 6 languages, unit variants for power (4), temperature (7), energy (3) and flow (8): 0 failing as levels and in every pair. Unit correctness itself is D8's.
- **Blueprints, all 5** (sub-seat). `bp_fail=0` over 12 cells. The checks moved under `--mutate headroom_zero` (0 → 9) and `no_manual_attr` (0 → 11).
- **Card** (sub-seat). `card_throws=0` over 12 cells × 7 views. The DHW, zone, wood and PV detectors read 0 on plants lacking the feature. They moved under `phantom_dhw` 9 → 54, `phantom_zone` 9 → 27, `phantom_wood` 9 → 59, and the card edit `assume_dhw` gave throws 0 → 9. The only phantom row on the card is the one D12-k1-1 counts.

## Leads (outside this seat's cells; not measured)

- `notifier.py:136` `_comfort` compares only `schedule[].room_temp` with `min_temperature`. A two-zone plant's lower floor may never raise comfort_at_risk. Owner: notifier / D1.
- The `floor_return_temp_entity` advisor candidate (`topology.py:1646`) is not checked for whether its slab subject exists on a radiator-only plant. Owner: the D12 seat owning M4.

## Coverage gaps (named)

- **HA version axis** (471 cells): see the table above.
- **Entity states.** `cells.py` gives each mapped slot one plausible state chosen by slot name (`_state_for`). Malformed, stale or unit-wrong states are D8's.
- **One cycle.** Each cell is setup plus one cycle. Multi-cycle learning across cells is not covered.
- **Blueprint templates** were checked structurally (keys, entity states, service calls); jinja2 is not installed, so they were not rendered. The wood-present branch of `notify_wood_cheaper_window` was not exercised: the wood sensor needs a wood price.
- **Surface cells** used 12 hand-built install cells, not the full pair population.
- **Exposure:** `docs/configuration.md:691` was read to classify the indoor-omitted cell.

## Files

- `findings.jsonl`: the finding.
- `ledger.tsv`: the cell ledger.
- `harness/cells.py`, `harness/advisor.py`, `harness/surface/{states.py,card_cells.mjs}`: copy each to `dev/audit/rounds/round12/D12/` in a baseline tree and run from the root with `PYTHONPATH=tests/hastub`.
- `runs/`: every quoted output.
