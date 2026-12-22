# Umbrella Design: `R12-NZONE-PHYSICS` (Stage A Zone Groups & Stage B One Zone per Room)

- **Role / Group:** `designer` / `R12-NZONE-PHYSICS` (umbrella for `ADR-R12-032..036`, all 7 `R12-NZONE-*` groups).
- **Source pins:** `origin/main` `d7de0b05fb22349f9b7c58a4119450266cc92116`; roster `origin/handoff/audit-r12-roster` `cb35fa51d0199f79e92864af3c9964f2b693801b` (`dev/programme/rosters/wave-r12-groups.json`; roster records `#4333` and `#4359` merged prior at `7cb371d3e1`).
- **Evidence note:** no finder harness (owner ruling, 2026-12-21 feature programme). Acceptance relies on synthetic fixtures, failing-first tests, null controls against existing `tests/golden/` fixtures, and explicit perturbations listed in §6.
- **Owning seams:** one owning module per group (no group splits ownership across two modules): `zone_groups.py` (`R12-NZONE-SCHEMA`), `zone_physics.py` (`R12-NZONE-PHYSICS`), `zone_learner.py` (`R12-NZONE-LEARNER`), `zone_solver.py` (`R12-NZONE-SOLVER`), cycle/coordinator wiring (`R12-NZONE-CYCLE-SURFACE`), `config_flow.py` (`R12-NZONE-CONFIG-FLOW`), and `www/heatpump-optimizer-card.js` (`R12-NZONE-CARD-DOCS`). Child designer notes owed by roster (`R12-NZONE-LEARNER`, `R12-NZONE-SOLVER`, `R12-NZONE-CYCLE-SURFACE`) inherit this contract verbatim.

## 1. Stage A / Round 13 Stage B Boundary & Schema Contract (`ADR-R12-032`)

One indexed schema serves both stages with zero entry or store migration:

| Axis | Stage A (Round 12: Zone groups) | Stage B (Round 13: One zone per room) |
|---|---|---|
| Cardinality `K` | `1 <= K <= ROOMS_MAX` (`32`, `custom_components/heatpump_optimizer/rooms.py`) | Singleton groups (`len(room_entities) == 1`), `K <= ROOMS_MAX` |
| Room partition | Disjoint tuples from `CONF_ROOM_TEMPERATURE_ENTITIES` | Same field; zero schema change |
| Actuation | Single heat pump (+ existing single valve/ECL110/switch) | Per-room climate / valve target via `actuation_slot` |
| `actuation_slot` | Schema-reserved, stored losslessly, `mode="inactive"`, hidden in wizard/options forms (owner ruling 2026-12-21) | Active & exposed in config flow |
| Online learning | Per-group UA ratio + thermal/solar response gated by `identifiability_report`; `inter_zone_transfer` topology-derived only | Same gating; live R12 diagnostics supply evidence |
| Sensors (`K >= 3`) | `entity_registry_enabled_default=True` for `K <= 4`, `False` for `K > 4` (owner ruling 2026-12-21) | `False` by default |

**Pure dataclasses in `custom_components/heatpump_optimizer/zone_groups.py` (<600 LOC, zero HA imports):**

- `ActuationSlot` (frozen): `climate_entity: str | None = None`, `valve_entity: str | None = None`, `min_target_c: float | None = None`, `max_target_c: float | None = None`, `mode: Literal["inactive", "climate", "valve"] = "inactive"`. Stage A forces `"inactive"` at runtime while round-tripping stored fields losslessly.
- `ZoneGroupSpec` (frozen):
  - `group_id: str` — stable slug `^[a-z0-9][a-z0-9_-]{0,31}$` (legacy adapters emit `"house"` for `K=1`, `("upper", "lower")` for `K=2`).
  - `group_label: str = ""` — optional free-text label; redacted in `diagnostics.py` (dedicated key avoids blanking unrelated `"label"` fields).
  - `room_entities: tuple[str, ...] = ()` — disjoint subset of `CONF_ROOM_TEMPERATURE_ENTITIES`; duplicates rejected; total rooms `<= ROOMS_MAX`.
  - `thermal_mass_kwh_k: float` ($C_k > 0$, kWh/K); `ua_share: float` (dimensionless $\ge 0$, $\sum_k = 1$); `emitter_share: float` (dimensionless $\ge 0$, $\sum_k = 1$, generalizing `radiator_power_fraction`).
  - `emitter_kind: Literal["direct", "slab"]`; `slab_mass_kwh_k: float = 0.0` ($C_{s,k} > 0$ when `"slab"`); `slab_transfer_kw_k: float = 0.0` ($k_{s,k} > 0$ when `"slab"`).
  - `solar_share: float = 0.0` ($\sum_k = 1$, generalizing `solar_upper_fraction`); `floor_area_share: float = 0.0` ($\sum_k = 1$, generalizing `upper_floor_area_ratio`); `exposure_factor: float = 1.0` (wind/rain multiplier; legacy `K=2`: upper `1.0`, lower `0.5`, matching `ThermalModel._zone_loss`).
  - `temp_sensor_entity: str | None = None` (legacy `K=1`: `CONF_INDOOR_TEMP_ENTITY`; `K=2`: `CONF_INDOOR_TEMP_ENTITY`, `CONF_LOWER_FLOOR_TEMP_ENTITY`).
  - `comfort_min_c: float | None = None`, `comfort_max_c: float | None = None`, `comfort_target_c: float | None = None` (`None` inherits house schedule).
  - `actuation_slot: ActuationSlot | None = None` (Stage B reserved; preserved verbatim in store/options).
- `ZoneTopology` (frozen): `groups: tuple[ZoneGroupSpec, ...]`, `adjacency: tuple[tuple[int, int, float], ...]` (`i < j`, conductance $G_{ij} \ge 0$ kW/K, strictly topology-derived from declared adjacency and area shares, never fitted online), `mode: Literal["legacy_single", "legacy_two_zone", "grouped"]`.
- **Config & store persistence:** `entry_config.py` adds `zone_groups` and `zone_adjacency` parsed once in `EntryConfig.from_mapping`; structural wiring (`group_id`, `room_entities`, `emitter_kind`, `temp_sensor_entity`, `actuation_slot`) joins `FACTORY_KEPT`. `store.DOMAINS["thermal_learning"]` adds indexed `zone_groups/~`, `zone_groups/*/ua_ratio` (`[LOWER_FLOOR_LOSS_RATIO_MIN, LOWER_FLOOR_LOSS_RATIO_MAX]`), `zone_groups/*/ua_anchor` (`_POS`, `null=True`, `unread`), `zone_groups/*/ua_samples` (`_COUNT`), and `zone_groups/*/entity` (`text`, `null=True`, `unread`). Identifiability stays derived from `room_history.py`'s existing 14-day ring (never duplicated in `thermal_learning`). Legacy flat `lower_floor_loss_*` and `heat_loss_zone_entities` stay intact for `legacy_two_zone` with zero double-storage.

## 2. Pure-Module Layout, Import DAG & LOC Caps

All 4 new modules have zero Home Assistant imports, zero runtime import cycles, and sit well below `MODULE_LOC_LIMIT = 2000` (`tests/structure.py`), adding 0 to `module_excess_loc`. Each must be reached inside measured closures in `tests/closures.json` (never `tests/closure.py`'s `INERT` list).

| Module | Cap | Imports | Exports (key symbols) |
|---|---|---|---|
| `custom_components/heatpump_optimizer/zone_groups.py` | `< 600` LOC | stdlib, `const` (defines/owns `ROOMS_MAX = 32`; `rooms.py` re-exports it) | `ActuationSlot`, `ZoneGroupSpec`, `ZoneTopology`, `parse_zone_groups`, `resolve_topology`, `legacy_single_topology`, `legacy_two_zone_topology`, `inter_zone_matrix`, `validate_zone_groups`, `validate_zone_thermal_update` |
| `custom_components/heatpump_optimizer/zone_physics.py` | `< 1200` LOC | `numpy`, `zone_groups`, `mixing_valve`, `valve_store` (`thermal_model` `TYPE_CHECKING` only) | `ZoneState`, `ZoneCircuit`, `conductance_matrix`, `implicit_step_batch`, `valve_zone_circuits`, `valve_zone_flow_set`, `valve_zone_delivery`, `valve_zone_batch`, `zone_loss_vector`, `derive_zone_presets`, `describe_zone_parts_and_pipes` |
| `custom_components/heatpump_optimizer/zone_learner.py` | `< 700` LOC | `numpy`, `zone_groups`, `room_history`, `fabric_learning`, `learning_freeze` | `GroupFitGate`, `GroupFitResult`, `group_identifiability_report`, `fit_group_ua_ratios`, `fit_group_response`, `reanchor_group_learners`, `group_heat_loss_anchor`, `group_zone_entities`, `run_group_interval_fold` |
| `custom_components/heatpump_optimizer/zone_solver.py` | `< 700` LOC | `numpy`, `batchmath`, `zone_groups`, `zone_physics` | `comfort_terms_batch_k`, `terminal_cost_k`, `stored_thermal_energy_k`, `thermostat_demand_k`, `settlement_schedule_k`, `zone_floor_limits_k`, `StageBAdjointBoundary` |

```mermaid
sequenceDiagram
    participant C as coordinator.py
    participant ZG as zone_groups.py
    participant ZL as zone_learner.py
    participant ZP as zone_physics.py
    participant ZS as zone_solver.py
    C->>ZG: resolve_topology(entry_config)
    C->>ZL: run_group_interval_fold(history, freeze, params, obs)
    ZL->>ZP: implicit_step_batch(state, q_emit, weather, dt)
    ZL-->>C: GroupFitResult (ratios, anchors, identifiability)
    C->>ZS: solve(power_matrix [B,n], topology, comfort [K,n])
    ZS->>ZP: simulate_grouped_batch([B,K,n], [B,S,n], buffer [B,n])
    ZP-->>ZS: trajectories, refused [B,n], source [B,n], Cholesky factor
    ZS-->>C: OptimizationResult (zone_trajectories dict/tensor, legacy aliases)
```

## 3. Vectorized `[B, K, n]` Physics, Numerical & Unit Invariants

**Units:** temperatures °C; deltas K; electric power $P_e$ and thermal power $Q$ in kW (never mixed); conductances ($u_k, G_{ij}, k_{s,k}, UA_k$) in kW/K; masses ($C_k, C_{s,k}$) in kWh/K; $\Delta t$ in h; shares dimensionless in `[0, 1]`, normalized to `1.0 ± 1e-6`.

**Compressor vs. allocation separation:** $Q_{\text{hp}}(b,t) = \text{COP}(T_{\text{out}}(t), T_{\text{flow}}(b,t), h(t)) \cdot \text{heat\_per\_cop\_kw}(p, P_e(b,t))$ via `thermal_model.delivered_heat_kw` and `_batch_cop` stays a single plant-level quantity. Stage A maps it to `K` circuits via `emitter_share` (unvalved) or `ua_k = emitter_share_k * valve_ua(p)` (valved). Stage B swaps only the allocation rule $\mathbf{q}(b,t)$ with $\sum_k q_k = Q_{\text{delivered}}$ without rewriting plant laws.

**Valve circuits & series conductance (`valve_store.py` generalization):**
- For each group $k$: effective series conductance is $UA_{\text{eff},k} = UA_k$ if `"direct"`, else $(UA_k k_{s,k}) / (UA_k + k_{s,k})$ if `"slab"`.
- `valve_zone_flow_set` computes the steady-state area-weighted sensitivity $\mathbf{w} = (\mathbf{L}_{\text{eff}}^{-1})^\top \mathbf{r}$ (normalized to $\sum_k w_k = 1$, where $\mathbf{L}_{\text{eff}}$ has diagonal $u_k + \sum_{j \ne k} G_{kj} + UA_{\text{eff},k}$ and off-diagonal $-G_{kj}$), feeding $\mathbf{w}$-weighted $UA_{\text{eff}}$, $u$, internal gains, and room heat into `mixing_valve.flow_setpoint` (mathematically identical to `valve_store.valve_flow_set` at `K=2`).
- `_tank_bounded_draw` bounds tank energy above $T_{\text{floor}} = \min_k T_{\text{target},k}$ (`T_slab,k` for `"slab"`, `T_air,k` for `"direct"`), scaling starved circuits proportionally. `valve_store.series_lift` already accepts a list of `K` `(q_kw, zone_c)` circuits directly.

**Tensor layout & unconditionally monotone step (`grouped` mode, `K <= 32`):**
- State vector $\mathbf{x} \in \mathbb{R}^{B \times M}$ stacks `K` air nodes and `S <= K` slab nodes (`M = K + S <= 64`). Output arrays: `zones` `[B, K, n+1]`, `slabs` `[B, S, n+1]`, `buffer` `[B, n+1]`, optional `wood` `[B, n+1]`, `refused` `[B, n]`, `source` `[B, n]`. Peak live state memory for `B=97, M=64, n+1=97` float64 is ~4.8 MB.
- Linear ODE $\mathbf{C}\,\dot{\mathbf{x}} = -\mathbf{L}\,\mathbf{x} + \mathbf{f}(b, t)$ with diagonal $\mathbf{C} > 0$ (kWh/K) and symmetric positive-definite M-matrix $\mathbf{L}$: air-air off-diagonal $-G_{ij}$ (`inter_zone_matrix`), air-slab off-diagonal $-k_{s,k}$, air diagonal $u_k + \sum_{j \ne k} G_{kj} + (k_{s,k}\text{ if slab})$, slab diagonal $k_{s,k}$.
- **Backward Euler:** $(\mathbf{C} + \Delta t\,\mathbf{L})\,\mathbf{x}^{n+1} = \mathbf{C}\,\mathbf{x}^n + \Delta t\,\mathbf{f}$. Because $\mathbf{A} = \mathbf{C} + \Delta t\,\mathbf{L}$ is a strictly diagonally dominant SPD M-matrix, $\mathbf{A}^{-1} \ge 0$ entrywise for all $\Delta t > 0, C_k > 0$: unconditionally monotone (zero overshoot/oscillation, `n_sub = 1` on the house network even for small room masses at `K = 32`) and exactly energy-conserving:
  $$\sum_i C_i(x_i^{n+1} - x_i^n) = \Delta t\left(\sum_k (q_{\text{emit},k} + q_{\text{sol},k} + q_{\text{int},k} + q_{\text{room},k}) - \sum_k u_k(x_k^{n+1} - T_{\text{out}})\right).$$
- **Raspberry Pi cost (`dev/governance/dimensions/D9.md`):** $\mathbf{A}$ is independent of batch row $b$ and forcing $\mathbf{f}$. Factorize once per step (`np.linalg.cholesky` / solve for $\mathbf{A}^{-1}$), then step all $B$ rows via one `(B, M) @ (M, M)` matmul (`~0.4` MFLOPs/step at `B=97, M=64`, ~38 MFLOPs per 96-step solve).
- **Comfort, terminal cost, settlement & room lift (`zone_solver.py`):**
  - `comfort_terms_batch_k` over `[B, K, n]` uses `batchmath.row_sums` along the time axis `n` (cross-BLAS parity). For `grouped`, quadratic undershoot/overshoot and comfort pull (`_COMFORT_PULL_SINGLE_ZONE`) use normalized `floor_area_share` weights $\omega_k$ (total scale invariant in `K`); L1 floor violation uses per-step worst group $\text{row\_sums}(\max_k u_{b,k,t}) \cdot \text{L1}$ so a small cold room is never drowned by area weighting and `K=32` never inflates by `32x`.
  - `terminal_cost_k` and `stored_thermal_energy_k` sum across all $K$ air + $S$ slab + optional buffer/wood/DHW stores through the shared builtin `sum` `row_cost` closure (preserving `#948` scalar/batch bitwise parity).
  - `thermostat_demand_k` generalizes `optimizer._thermostat_demand_two_zone` to `K` direct/slab groups before `valve_charge_demand`. `settlement_schedule_k` telescopes uncapped `stored_thermal_energy_k`; `ledger.REFERENCE_BASIS` stays `5`.
  - `rooms.gate` unblocks `CONF_ROOM_LIFT_ENABLED` for any group with assigned `room_entities` and valid quorum, producing `[K, n]` `min_temp_margins`; ungrouped legacy `two_zone=True` keeps the `"two_zone"` gate verbatim.
- **Stage B derivative boundary (`StageBAdjointBoundary`):** never black-box `K*n` finite-difference L-BFGS-B (`3073` rollouts/grad at `K=32, n=96`). Backward Euler reuses the cached factor of $\mathbf{A}$ for closed-form step Jacobians $\mathbf{J}_x = \mathbf{A}^{-1}\mathbf{C}$, $\mathbf{J}_f = \Delta t\,\mathbf{A}^{-1}$, enabling either one reverse-mode adjoint sweep ($O(n M^2)$) or 1-D outer $P_e$ with an inner convex QP/LP heat-allocation subproblem per step.

## 4. Back-Compatibility, Alternatives & Metric Protection

**Null control (zero drift when unconfigured):** no `entry.version` bump. Absent `zone_groups` dispatches to `mode="legacy_single"` (`K=1`) or `mode="legacy_two_zone"` (`K=2`), executing the exact legacy explicit-Euler, substep, and arithmetic order (division, never reciprocal multiply) in `thermal_model.py` and `optimizer.py`. Every value-bearing golden fixture under `tests/golden/`, plus `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt`, remains byte-identical across all groups except `R12-NZONE-CONFIG-FLOW` updating `tests/golden/config_flow.json`. `UpperFloorTempSensor` (`unique_id` `_key="upper_floor_temp"`, disabled by default) and `LowerFloorTempSensor` (`_key="lower_floor_temp"`) stay Zone 0 and Zone 1 aliases on the single static service device (`custom_components/heatpump_optimizer/entity.py`, `README.md` "One service device, statically").

**Alternatives rejected (in code terms):**
1. *Explicit Euler + `_substeps_and_loss` for `K = 4..32`:* Gershgorin degree/mass ratio blows up `n_sub` on small rooms (`C_k ~ 0.1` kWh/K), multiplying `simulate_trajectory_batch` runtime >10× on RPi-class CPUs.
2. *Matrix exponential `expm(-dt C^{-1} L)`:* requires SciPy or custom Padé scaling-and-squaring plus $\Phi_1$ for forcing, without exact discrete energy balance on piecewise-constant forcing. Backward Euler uses numpy alone, conserves energy exactly, and exposes closed-form adjoints from one Cholesky factor.
3. *Online fitting of `inter_zone_transfer` ($G_{ij}$):* $K(K-1)/2$ edges (496 at `K=32`) vs `<= K` sensors causes severe collinearity (`COLLINEAR_R = 0.9` in `room_history.py`) and cross-conductance drift.
4. *Black-box `K*n` finite-difference L-BFGS-B in Stage B:* `O(Kn)` rollouts/gradient violates `dev/governance/dimensions/D9.md`.
5. *Separate Stage A/Stage B schemas with entry migration:* adds `entry.version` migration and breaks downgrade safety; hidden `actuation_slot` + `room_entities` tuple avoids migration.
6. *Zone validation constants imported directly into `services.py`:* `services.py` sits at exactly 50 `.const` imports on `d7de0b05fb`; adding one crosses `const_modules_over_50` (`4 -> 5` in `tests/structure_budgets.json`).

**Structural ratchets (zero raises in `tests/structure_budgets.json`):**
- `coord_footprint`: non-rising. `R12-NZONE-LEARNER` retires `_async_learn_lower_floor_loss` out of `coordinator.py`; `R12-NZONE-CYCLE-SURFACE` passes plain values (never `self`) to pure helpers. All other 5 fixers do **not** touch `coordinator.py`.
- `untyped_payload_keys`: non-worsening. `R12-NZONE-CYCLE-SURFACE` adds fully typed `ZoneGroupView` / `ZonesView` `TypedDict`s in `payload.py` (no `Any` / `object` spellings); `zones` is omitted in `legacy_single`.
- `const_modules_over_50`: `services.py` delegates validation to `zone_groups.py` (+0 `.const` imports).
- `card_clone_copies` / `card_rule_copies`: data-driven loops across all 6 card locales (`en`, `sv`, `de`, `fi`, `nb`, `da`).

## 5. Sibling Sites & D12 Setup Matrix

Survey command at `d7de0b05fb`: `git grep -n "ROOMS_MAX\|ROOM_SOURCE_ZONES\|two_zone\|lower_floor\|upper_floor\|inter_zone" custom_components/heatpump_optimizer/ | cut -d: -f1 | sort | uniq -c | sort -rn`.

- **In scope (by owning group):** `entry_config.py`, `store.py`, `const.py`, `rooms.py` (`SCHEMA`); `thermal_model.py`, `valve_store.py`, `topology.py`, `process_plant.py`, `presets.py` (`PHYSICS`); `fabric_learning.py`, `sysid.py`, `room_history.py`, `room_record.py`, `learning_freeze.py`, `coordinator.py` (`LEARNER`); `optimizer.py`, `rooms.py`, `ledger.py` (`SOLVER`); `coordinator.py`, `payload.py`, `early_cutoff.py`, `room_source.py`, `services.py`, `diagnostics.py`, `sensor.py`, `pump_arbiter.py`, `off_restore.py` (`CYCLE-SURFACE`); `config_flow.py`, `assistant.py`, `assistant_flow.py`, `strings.json`, `translations/{da,de,en,fi,nb,sv}.json` (`CONFIG-FLOW`); `www/heatpump-optimizer-card.js` (`CARD-DOCS`).
- **Out of scope / legacy-alias safe:** `battery.py`, `binary_sensor.py`, `climate.py`, `entity.py`, `icons.json`, `services.yaml`, `diagnosis.py`, `flow_lift.py`, `flow_meter.py`, `heat_price.py`, `learner_progress.py`, `mixing_valve.py` (`buffer_modelled` reads `two_zone_enabled`, true when `len(groups) >= 2`), `modbus_prefill.py`, `pump_schedule.py`, `quick_setup.py` (keeps 1/2-zone quick toggle), `slab_seed.py` (note: Stage A grouped slab seeding iterates slab groups; legacy unchanged).

| `enumerate.py d12-cells` level | Stage A (`grouped`) behaviour | Null control (`legacy_*`) |
|---|---|---|
| `two_zone_mode=off` / `auto` (no zone keys) | N/A (`legacy_single`, `K=1`) | Byte-identical |
| `two_zone_mode=on` / `auto` (zone keys, no `zone_groups`) | N/A (`legacy_two_zone`, `K=2`) | Byte-identical |
| `layout=no_valve` (`mixing_valve_mode=none`) | Heat split by `emitter_share`; Backward Euler house step; pass-through buffer | Exact legacy Euler |
| `layout=single_tank_valve` (`manual`/`smart_read`/`smart_write`) | `K` circuits on 3-way valve; series slab conductance in `valve_zone_flow_set` | Exact legacy |
| `layout=two_tank_4way` + `CONF_WOOD_TANK_*` | `K` circuits share `max(T_wood, T_buf)`; coupling unchanged; `source_lifts` False | Exact legacy |
| `layout=valve_upper_direct_slab` | `"direct"` behind curve, `"slab"` sees raw `T_buf`; energy bound on all `K` | Exact legacy |
| `layout=slab_shunt` | Shunted `"slab"` group(s); `process_plant.py` emits supply/return tees for all `K` | Exact legacy |
| `CONF_BUFFER_TANK_TEMP_ENTITY=present/absent` | Same `buffer_presence` predicate | Unchanged |
| `CONF_EXTERNAL_HEAT_ENTITY`, `CONF_ROOM_SOURCE_{A,B}_*` | `room_source.py` generalizes `ROOM_SOURCE_ZONES` to `K`-group share weights | Unchanged |
| `CONF_HYBRID_SOURCE_*=present/absent` | `valve_store.series_lift` takes all `K` circuits (except two-tank/direct-slab) | Unchanged |
| `CONF_DHW_TEMP_ENTITY`, `combi_tank=*` | DHW orthogonal to `K`-node matrix; combi sees total `sum_k q_emit,k` | Unchanged |
| `CONF_INDOOR_TEMP_ENTITY`, `CONF_LOWER_FLOOR_TEMP_ENTITY` | Missing group sensor uses group room mean (quorum) or model carry | Unchanged |
| `CONF_FLOOR_RETURN_TEMP_ENTITY`, `CONF_HEAT_ENERGY_ENTITY`, `CONF_FLOW_METER_ENTITY` | `metered_step` scales `emitter_factor` across all `K` circuits | Unchanged |
| `CONF_HEAT_PUMP_SWITCH_ENTITY=present/absent` | `early_cutoff.py` holds if any active group `< target_k` (no starvation) | Exact `_second_zone_cold` |

## 6. Sequencing & Acceptance Plan (All 7 `R12-NZONE-*` Fixers)

**Order (serial on hot files, parallel where disjoint):**
1. **Wave 1:** `R12-NZONE-SCHEMA` (after `R12-SEAM-entry-config`, `R12-SEAM-store`).
2. **Wave 2 (parallel):** `R12-NZONE-PHYSICS` (after `SCHEMA`, `plant-shape`, `plant-laws`), `R12-NZONE-LEARNER` (after `SCHEMA`, `learners-sysid`, `learners-admission`), `R12-NZONE-CONFIG-FLOW` (after `SCHEMA`, `config-flow-input`, `config-validation`).
3. **Wave 3:** `R12-NZONE-SOLVER` (after `PHYSICS`, `solver-objective`, `money-settlement`, `modes`).
4. **Wave 4:** `R12-NZONE-CYCLE-SURFACE` (after `SOLVER`, `LEARNER` [serial on `coordinator.py`], `solver-publish`, `inputs-freshness`, `cycle`, `entity-metadata`, `services-repairs`).
5. **Wave 5:** `R12-NZONE-CARD-DOCS` (after `CYCLE-SURFACE`, `CONFIG-FLOW`, `card-data`, `card-visual`, `R12-OWNER-PROCESS-FLOW-OVERHAUL`).

| Group | Failing-first synthetic test & evidence | Null control | Perturbation (must fail test) | Key mutation target |
|---|---|---|---|---|
| `R12-NZONE-SCHEMA` | `K=1,2,4,32` round-trip, duplicate room refusal, `actuation_slot` lossless passthrough, `store.DOMAINS` load/scrub | Absent `zone_groups` matches `EntryConfig` & legacy store | Drop `actuation_slot` or allow room in 2 groups or `K=33` | `zone_groups.py` validation & `store.DOMAINS` bounds |
| `R12-NZONE-PHYSICS` | `K=4,8,32` small-mass (`0.05` kWh/K) energy balance `<1e-10` & zero overshoot (`n_sub=1`); `valve_zone_flow_set` & `presets.derive` parity | All `tests/golden/` unchanged (bitwise `K=1,2`) | Swap Backward Euler for un-subdivided Euler, break symmetry `G_ij != G_ji`, or drop slab series term | `zone_physics.py` `conductance_matrix`, `implicit_step_batch`, `_tank_bounded_draw` |
| `R12-NZONE-LEARNER` | Synthetic `K=3` ring with 1 collinear pair (`|r|>=0.9`), 1 low-excitation (`t<3.0`), 1 separable; `learning_freeze` & `reanchor` | `legacy_two_zone` fits match pre-PR; `inter_zone_transfer` unchanged | Relax `|r|<0.9` or `t>=3.0`, or fit `G_ij` online | `zone_learner.py` gate predicates & `_async_learn_lower_floor_loss` removal |
| `R12-NZONE-SOLVER` | `K=4` `[B,K,n]` comfort parity scalar vs batch (`batchmath.row_sums`), cold 5%-area group protected, multi-zone `CONF_ROOM_LIFT_ENABLED` | `tests/golden/` & `REFERENCE_BASIS=5` unchanged | Replace `row_sums` with `np.sum(axis=1)`, drop `max_k` floor term, or omit slab in `stored_thermal_energy_k` | `zone_solver.py` `comfort_terms_batch_k`, `terminal_cost_k`, `zone_floor_limits_k` |
| `R12-NZONE-CYCLE-SURFACE` | `early_cutoff` holds on cold Group 2; `room_source` `K`-weights sum to 1; `diagnostics` redacts `group_label` & emits `identifiability_report`; `K=3..4` sensors enabled, `K=5` disabled; 1 static device | Unconfigured `payload` omits `zones`; `Upper/LowerFloorTempSensor` `unique_id` unchanged | Drop `group_label` from `TO_REDACT`, add `.const` import in `services.py`, or touch `coordinator.py` with `self`-helper | `early_cutoff.py`, `diagnostics.py`, `sensor.py`, `services.py` |
| `R12-NZONE-CONFIG-FLOW` | Wizard/options `K=3` editor, `hpo-suggest/1` extension, 6 translations, `actuation_slot` absent from form schema | 1/2-zone quick toggle unchanged; only `tests/golden/config_flow.json` moves | Expose `actuation_slot` field in Stage A form or exceed `ROOMS_MAX` | `config_flow.py` zone-group validator & `assistant.py` |
| `R12-NZONE-CARD-DOCS` | `tests/card_browser.mjs` dynamic `K=1,2,4` chart series, setup SVG pipes, learner rows across 6 locales; `ROADMAP.md` & docs updated | `K=1,2` renders cleanly; `card_clone_copies`/`card_rule_copies` flat | Omit locale key, draw dangling zone pipe, or copy per-zone block | `www/heatpump-optimizer-card.js` loops & SVG builder |
