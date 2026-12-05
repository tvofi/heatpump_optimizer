# Design: R11-DOCS-SUPPORTED-INSTALLS — a generated supported-installs table

Base `004f30d3f57ac9e9c82076b3eeba6d30821c2e62` (origin/main at dispatch; no predecessor has a handoff head this note reads, so code was read here). D12 survey read at `645103d8281ccf4e272250669e122dd969845e87` (survey/r11-d12-generalization, SURVEY.md "Combination axes used"). Seat: designer-r11-docs-supported-installs; token count: not reported by this harness. Behaviour change in production: none. No finder harness: owner report (tvofi 2026-12-05, the group's brief is the evidence).

## 1. Owning seam
Docs claim verification (D6). Owner: `tools/audit/enumerate.py`, which gains one universe that computes every cell from production predicates; `tests/doc_claims.py` only calls it (one new arm); `docs/setup.md` and `README.md` only carry its output and a link. Production modules are read, never edited: `custom_components/heatpump_optimizer/config_flow.py` (`_OPTION_FIELDS` and its `when=` gates), `custom_components/heatpump_optimizer/thermal_model.py` (`dhw_enabled_from_config`, `two_zone_from_config`, `buffer_is_store`), `custom_components/heatpump_optimizer/wood_fuel.py` (`wood_furnace_on`), `custom_components/heatpump_optimizer/sensor.py` (`valve_throttling`), `custom_components/heatpump_optimizer/entity.py` (`has_hot_water`). One owner; no split.

## 2. Shape
**Page.** A new section in `docs/setup.md`, "Before you start: what works on your install", placed ahead of the first setup screen; one static markdown table between two comment markers (begin/end supported-installs), then its footnotes. README links it from "Supported heat pumps and controls" (one sentence after the control-path table) and from "Known limitations" (lead sentence). No interactivity.
**Rows** = user-facing features, one each. **Columns** = only the gating axes, each a requirement, never a product: DHW tank · Buffer as store · Wood / secondary heat · Cooling circuit · Indoor sensor or room list · Control surface (switch / set-point / curve / frequency) · Two-zone · Also needs (a non-axis sensor, footnoted). **Cells**: `yes` (works with or without), `needs X`, `not with X`, each limitation one footnote `[n]`.
**Registry** (new data file, does not exist yet: dev/audit/config/supported_installs.json): per row a label, the docs anchor it links, a gate, the owning module, and `planned: <GROUP>` while an open group changes it. A gate is either a dotted production predicate over a config mapping or a const key whose presence gates (for example `CONF_HEAT_PUMP_SWITCH_ENTITY`). No cell is written by hand.
**Cell rule** (linear, 2 + levels calls per row): build the full install F (every axis present) and the plan-only install E (empty config). If gate(F): cell(A) = `needs A` when gate(F − A) is false, else `yes`. If not gate(F): cell(A) = `not with A` when gate(F − A) is true, else `yes`. Control surface evaluates gate(E + level) per level.
**Universe**: enumerate.py gains a d12-installs universe printing one line per cell (`installs <row>\t<column>=<cell>`), and with `--markdown` the table block. Its `--self-test` arm plants a fake predicate, flips it, and empties the registry (refusal, never pass), as every universe does.
**Check** (`tests/doc_claims.py`, one arm): parse the block in `docs/setup.md`, compare cell by cell with the universe, fail closed on any difference; refuse (i) a `when=` predicate in `_OPTION_FIELDS` that no row or explicit `not user-facing` registry entry names (today 7 distinct gates, one an unnamed lambda at `config_flow.py:1715`, the cooling-circuit field); (ii) a row gate that is no longer referenced in its owning module (AST name reference), so a deleted guard reddens; (iii) a column with no `dev/audit/config/objective.json` population axis (see Carry 1); (iv) any `planned` mark at stage (b). Anchor: an empty block is red.

```
before: README prose limitations ──(hand-written)──► reader
after:  production predicates ─► enumerate.py d12-installs ─► docs/setup.md block
                                   ▲                             │
                     tests/doc_claims.py arm ◄────────compare────┘ (red on drift)
```
Invariants: production behaviour and goldens untouched; every cell recomputable by one command; a gate change moves the table or reddens the check, never neither.

## 3. Rows, with the planned ones (draft cells from the code at base; stage (b) regenerates all)
| Feature | Gate (owner) | Draft cell | Planned by |
|---|---|---|---|
| Price-optimised 24 h plan published (null control) | none | yes everywhere | — |
| Pump switched to the plan | `CONF_HEAT_PUMP_SWITCH_ENTITY` | needs switch | R11-D12-idle-floor (standby threshold) |
| Frost hold | `_power_switch` (config_flow) | needs switch | — |
| Heat-curve displace | ECL110 topics / `CONF_HEAT_CURVE_DISPLACE_ENTITY` | needs curve | R11-D12-cooling-writers (#4114) |
| Space set-point writes, pump duty | `_water_space_setpoint` | needs set-point | R11-D12-cooling-writers |
| Frequency control | `CONF_COMPRESSOR_FREQ_ENTITY` | needs frequency | R11-D12-idle-floor |
| Hot-water planning and windows | `dhw_enabled_from_config` | needs DHW | R11-D12-apply-schedule-dhw |
| Legionella cycle | `dhw_enabled_from_config` | needs DHW | — |
| Tank standing loss by surroundings | tank-ambient option / entity | needs DHW or buffer | R11-D12-tank-ambient (#4113), R11-D12-tank-ambient-entity |
| Buffer planned as a store | `buffer_is_store` | needs buffer + throttling valve | R11-D12-card-buffer-label (#4116) |
| Mixing-valve recommendation | `valve_throttling` (sensor) | needs throttling valve | — |
| Wood furnace planning, cheaper-window | `wood_furnace_on` | needs wood | R11-D12-wood-hp-tank-probe (#4112), R11-D12-wood-plant |
| Savings figure | none | yes; footnote: firewood cost | R11-OWNER-WOOD-COST-SAVING (#4067) |
| Plan starts from measured room | `CONF_INDOOR_TEMP_ENTITY` | needs indoor sensor | R11-D12-no-indoor-house |
| House, curve, comfort, lead-time learners | learner evidence gate | needs indoor sensor or rooms | R11-D12-no-indoor-learners |
| Room thermometers, room lift | `CONF_ROOM_TEMPERATURE_ENTITIES` | needs room list | — |
| Two-zone model | `two_zone_from_config` | needs two-zone | — |
| Cooling | cooling guard | not supported; writers hold while the mode reads cooling | R11-D12-cooling-writers |
| Card setup diagram, what-if | none | yes | R11-D12-card-buffer-label, R11-D12-apply-schedule-dhw |
Rows cut by the running D12 survey pass 3 (dispatch/probe-r11-d12-survey-p3) enter at stage (b); check (i) refuses a new gated field that no row names.

## 4. Alternatives (each lost in code terms)
- Interactive widget on `docs/index.html`: the doc_claims product-page arm refuses stray numbers and third-party requests, and GitHub/HACS render no script; the owner ruled it last resort.
- A new page `docs/supported-installs.md` (does not exist): adds a README Documentation row, which the product-page arm requires mirrored as a docs card on `docs/index.html`, and takes the file out of the INERT `docs/` prefix in `tests/closure.py` — three pinned surfaces for one table; `docs/setup.md` is already in doc_claims' closure and in this group's files.
- A section in `docs/configuration.md`: hot file of four open groups (tank-ambient, tank-ambient-entity, wood cost saving, R11-SEAM-docs) and pinned by `tests/entities.py` (#937) for field coverage; it is the field reference, read after install.
- Hand-written table plus claim check: the check needs the same registry, so the hand copy is a second source.
- Pair matrix from `enumerate.py d12-cells --pairs`: a combinatorial product the brief excludes.

## 5. Sibling sites and the D12 matrix
Enumerated by `python3 tools/audit/enumerate.py d12-cells` (levels) and the `when=` census `sorted({f.when for f in config_flow._OPTION_FIELDS if f.when})` (measured: 7 gates). Column → population axis: two-zone → `two_zone_mode`; control surface → `optional_entity` levels of `CONF_HEAT_PUMP_SWITCH_ENTITY`, `CONF_SPACE_SETPOINT_ENTITY`, `CONF_HEAT_CURVE_DISPLACE_ENTITY`, `CONF_COMPRESSOR_FREQ_ENTITY` plus `heat_curve_target_kind`; buffer → `mixing_valve_mode` with `CONF_BUFFER_TANK_TEMP_ENTITY`; indoor → `CONF_INDOOR_TEMP_ENTITY`. **No population axis** for DHW enabled, wood furnace enabled, cooling circuit, or the room list (measured, `enumerate.py d12-cells | grep -ciE 'dhw_enabled|wood_furnace|no_cooling|room_temperature'` prints 0: none of `dhw_enabled`, `wood_furnace_enabled`, `no_cooling_circuit`, `room_temperature_entities` among the d12-cells levels) — Carry 1. Matrix the fixer tests (each row its behaviour): per column, absent and present, on F and E; control surface per level; emitters and price source are not gating here (no row's gate reads them, asserted by the universe). Null control: the plan row is `yes` on E, F and every single-axis toggle (spike at base: `dhw_enabled_from_config`, `two_zone_from_config`, `wood_furnace_on` all false on the empty config, true on their key); unconfigured keys untouched, goldens byte-identical (no production file changes).

## 6. Evidence plan (fixer.md steps 2–4)
Failing test first: the doc_claims arm against a `docs/setup.md` with no block (red: anchor), then with one flipped cell (red), then the generated block (green). Finder's harness: this note's spike (owner report). Mutation targets: in the universe, the cell rule's `needs`/`not with` branch and the `F − A` toggle; in the arm, the comparison and checks (i)–(iv); each killed by a test that fails for that reason. Perturbation of production: make `wood_furnace_on` return True in a scratch copy → arm red on the wood column. Goldens: none move; no claim file touched (byte-identical). Run the round's vacuous probe (ROUND-NOTES) on the body.

## 7. Hot files, serial position, classification
Hot: `README.md`, `docs/setup.md` (shared with R11-SEAM-docs), `tests/doc_claims.py`, `tools/audit/enumerate.py`. Serial: after all eleven after-edges, before R11-SEAM-docs. New files: the registry JSON (read by enumerate.py, so it lands in doc_claims.py's and enumerate's self-test closures; record with `PREPR_RECORD_CLOSURES=1` or CI's closures-autofix, never a full derive off Linux). No new page, no INERT change. Re-measure `tests/structure.py` at the merge base; no budget raise is foreseen (no production code).
Carry 1: the population in `dev/audit/config/objective.json` lacks DHW-enabled, wood-furnace, cooling-circuit and room-list axes, so D12 finders never enumerate them; stage (b) adds them as declared levels in the same PR, since check (iii) depends on them. Carry: R11-DOCS-SUPPORTED-INSTALLS
Carry 2: the cooling-circuit gate is an unnamed lambda (`config_flow.py:1715`), so no registry can cite it; stage (b) cites the one cooling predicate R11-D12-cooling-writers merges (its PR #4114 is frozen, so nothing is sent there), else marks that field not user-facing with its reason. Carry: R11-DOCS-SUPPORTED-INSTALLS
Files beyond the roster's list that stage (b) touches: `tests/doc_claims.py`, `dev/audit/config/objective.json`, the new registry; `docs/configuration.md` is in the list and is not edited.
