# Design: R12-NZONE-PHYSICS (Umbrella — Stage A `Zone groups` and Round 13 Stage B readiness)

- **Scope:** Wave 1 umbrella architect note covering all 7 Stage A (`Zone groups`) groups (`R12-NZONE-SCHEMA`, `R12-NZONE-LEARNER`, `R12-NZONE-PHYSICS`, `R12-NZONE-SOLVER`, `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CONFIG-FLOW`, `R12-NZONE-CARD-DOCS`) and the zero-migration Round 13 Stage B (`One zone per room`) contract (`R13-PER-ROOM-SOLVER-ALLOC`, `R13-PER-ROOM-ACTUATION-CLIMATE`, `R13-PER-ROOM-FLOW-CARD`).
- **Base SHA (`origin/main`, `v11.0.0`):** `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- **Plan ref (`origin/plan/r12`, Rev 7):** `19d54725f2ef1e3f1dcbcdb7019294dd63e68a5b`
- **Predecessors verified on `origin/main`:** `#4333` (`13ff53f9b9`, two-tank coupling COP), `#4359` (`7cb371d3e1`, two-tank coupling p3 / process-view updates; cited in `ADRS.md` alongside `R11-OWNER-SETUP-PROCESS-VIEW`).
- **ADRs bound:** `ADR-R12-032`, `ADR-R12-033`, `ADR-R12-034`, `ADR-R12-035`, `ADR-R12-036`.
- **Owner rulings locked (2026-12-21):**
  1. `actuation_slot: ZoneActuationSlot | None = None` stays hidden from Stage A setup wizard and options forms; admitted and preserved losslessly in `EntryConfig` and `store.DOMAINS` for Round 13 Stage B.
  2. Conditional per-group temperature sensors for Stage A `K >= 3` set `entity_registry_enabled_default=True` up to 4 groups, and `False` when `K > 4` / Stage B.
- **No finder harness:** owner ruling (2026-12-21); synthetic fixtures and acceptance tests are specified per group in Section 6.
- **Source contracts read:** `CLAUDE.md`, `dev/governance/roles/designer.md`, `dev/governance/dimensions/D7.md`, `dev/governance/dimensions/D9.md`, `dev/governance/dimensions/criteria/D9-criteria.md`, and on `origin/plan/r12`: `dev/audit/rounds/round12/plan/ADRS.md`, `PLAN.md`, `PLAN.json`, `dev/programme/round12/phases.json`.

---

## 1. Module Boundaries, Dependency DAG, and LOC Caps

All new Stage A domain logic lives in four focused, pure modules under `custom_components/heatpump_optimizer/` with zero Home Assistant runtime imports and zero imports of `optimizer.py` or `coordinator.py` (`N-leaf-imports-solver` clean). Every new module sits well below `MODULE_LOC_LIMIT` (`2000` in `tests/structure.py:280`), adding zero to `module_excess_loc` while retiring inline two-zone branches.

| Module | Owner group | ADR | Hard cap | Expected gross LOC | Retired inline LOC (approx.) | Runtime imports allowed |
|---|---|---|---|---|---|---|
| `zone_groups.py` | `R12-NZONE-SCHEMA` | `ADR-R12-032` | `< 600` | `350-450` | `~80` (`entry_config.py`, `services.py`) | stdlib, `const.py` |
| `zone_physics.py` | `R12-NZONE-PHYSICS` | `ADR-R12-033` | `< 1,200` | `550-750` | `~300` (`thermal_model.py`, `valve_store.py`) | stdlib, `numpy`, `zone_groups`, `mixing_valve`, `valve_store` |
| `zone_learning.py` | `R12-NZONE-LEARNER` | `ADR-R12-034` | `< 700` | `350-450` | `~100` (`coordinator.py`, `fabric_learning.py`) | stdlib, `numpy`, `zone_groups`, `room_history`, `learning_freeze` |
| `zone_solver.py` | `R12-NZONE-SOLVER` | `ADR-R12-033` | `< 600` | `300-450` | `~150` (`optimizer.py`) | stdlib, `numpy`, `scipy` (Stage B hook only), `zone_groups`, `zone_physics` |

- **Net new LOC target:** `~920-1,470` (`< 2,000` net new across all four modules after retiring inline branches).
- **Ratchets:** zero raises in `tests/structure_budgets.json` (re-measured at each fixer's merge base; no metric counts pinned here). `import_cycle_modules` and `unloaded_package_imports` stay non-worsening (no new cycles or unloaded package imports). `card_clone_copies` and `card_rule_copies` stay non-worsening. `untyped_payload_keys` is non-worsening. `dup_pairs` is non-worsening as inline two-zone checks leave `entry_config.py`.
- **`services.py` `.const` ceiling:** `services.py` imports exactly `CONST_FANOUT_LIMIT` (`50`, `tests/structure.py:277`) distinct names from `.const` at base `8178ae9f36` (zero headroom). `services.py` adds zero `.const` imports; zone-group schema validation routes through `zone_groups.validate_zone_groups_payload(...)` so `const_modules_over_50` does not worsen.
- **`rooms.py` cycle guard:** `rooms.py` imports `payload.py` (`rooms.py:33`), and `rooms.py:40` (`ROOMS_MAX = 32`) carries a mutation pin. `zone_groups.py` defines `ZONE_GROUPS_MAX = 32` without importing `rooms.py`, and a test pins `ZONE_GROUPS_MAX == rooms.ROOMS_MAX`.

```mermaid
flowchart LR
  const["const.py"] --> zg["zone_groups.py"]
  zg --> vs["valve_store.py"]
  zg --> zp["zone_physics.py"]
  mv["mixing_valve.py"] --> zp
  vs --> zp
  zg --> zl["zone_learning.py"]
  rh["room_history.py"] --> zl
  lf["learning_freeze.py"] --> zl
  zp --> tm["thermal_model.py"]
  zg --> tm
  zg --> zs["zone_solver.py"]
  zp --> zs
  zs --> opt["optimizer.py"]
  tm --> opt
  zg --> ec["entry_config.py"]
  zg --> st["store.py"]
  zg --> svc["services.py"]
  zl --> coord["coordinator.py"]
  zs --> coord
  pay["payload.py"] --> coord
  ecut["early_cutoff.py"] --> coord
  diag["diagnostics.py"] --> coord
```

Note: `valve_store.py:24` imports `thermal_model` only under `TYPE_CHECKING`, so `valve_store -> zone_physics -> thermal_model` is strictly acyclic at runtime.

---

## 2. Owning Seams and Single-Owner Rule

One owner per concern; no two-owner seams, and no write path into state another module owns:

| Concern | Single owner | Callers (read / delegate only) |
|---|---|---|
| `ZoneGroupSpec`, `ZoneActuationSlot`, K=1/K=2 lossless adapters, slug/payload validation, topology-derived `G[K, K]` | `zone_groups.py` | `entry_config.py`, `store.py`, `services.py`, `config_flow.py`, `assistant.py`, `zone_physics.py`, `zone_learning.py`, `zone_solver.py`, `topology.py`, `process_plant.py`, `presets.py`, `sensor.py`, `room_source.py` |
| `[B, K, n+1]` air/slab transition integrator, `(A_step, B_step, d_step)` operators, legacy `K=2` explicit step | `zone_physics.py` | `thermal_model.py` (`_simulate_step_two_zone`, `simulate_trajectory_batch`), `zone_solver.py` |
| Compressor electrical power `P_elec -> (COP, Q_hp)` and K-circuit store/valve draw split `Q_group[B, K, n]` | `valve_store.py` (with `thermal_model.py` COP law) | `zone_physics.py`, `thermal_model.py`, `process_plant.py` |
| Per-group UA ratio / thermal & solar response fitting, identifiability & collinearity diagnostics | `zone_learning.py` | `fabric_learning.py`, `sysid.py`, `coordinator.py` (group 1 of 2), `diagnostics.py` |
| `[B, K, n]` comfort cost, terminal cost, stored energy, thermostat demand, settlement, Round 13 adjoint/QP hooks | `zone_solver.py` | `optimizer.py`, `rooms.py`, `ledger.py` |
| Typed `ZoneView` / `ZonesView` payload contract | `payload.py` | `coordinator.py` (group 2 of 2), `sensor.py`, `diagnostics.py` |
| Single static HA device, alias sensors, conditional `K >= 3` sensors | `sensor.py` | Home Assistant platform setup |
| Cycle wiring & actuation target parameterization (`early_cutoff.py`, `pump_arbiter.py`, `off_restore.py`) | Each respective module; `coordinator.py` only wires | Stage A writes exclusively to the heat pump |

---

## 3. Data Shapes, Contracts, and Mathematics

### 3.1 `ZoneGroupSpec` and `ZoneActuationSlot` (`zone_groups.py`, `ADR-R12-032`)

```python
@dataclass(frozen=True, slots=True)
class ZoneActuationSlot:
    """Schema-reserved Round 13 Stage B binding. Hidden from Stage A forms."""
    climate_entities: tuple[str, ...] = ()
    valve_entities: tuple[str, ...] = ()
    control_mode: Literal["monitor", "valve", "climate"] = "monitor"
    min_flow_share: float = 0.0  # [0.0, 1.0]

@dataclass(frozen=True, slots=True)
class ZoneGroupSpec:
    group_id: str                           # stable slug ^[a-z0-9][a-z0-9_-]{0,31}$
    label: str                              # free text; redacted by diagnostics.TO_REDACT
    rooms: tuple[str, ...] = ()             # entity_ids from CONF_ROOM_TEMPERATURE_ENTITIES
    thermal_mass_kwh_per_k: float = 2.0     # C_k > 0
    ua_share: float = 1.0                   # >= 0, normalized across K
    emitter_share: float = 1.0              # >= 0, normalized across K
    emitter_kind: Literal["direct", "slab"] = "direct"
    slab_mass_kwh_per_k: float = 0.0        # C_{s,k} > 0 iff emitter_kind == "slab"
    slab_transfer_kw_per_k: float = 0.0     # k_{s,k} > 0 iff emitter_kind == "slab"
    solar_share: float = 1.0                # >= 0, normalized across K
    area_share: float = 1.0                 # > 0, normalized across K
    exposure_factor: float = 1.0            # wind/rain exposure multiplier (legacy lower = 0.5)
    sensor_entity: str | None = None        # optional dedicated group temperature entity
    comfort_day_c: float | None = None
    comfort_night_c: float | None = None
    comfort_min_c: float | None = None
    comfort_max_c: float | None = None
    adjacency: tuple[tuple[str, float], ...] = ()  # (peer_group_id, declared conductance kW/K >= 0)
    actuation_slot: ZoneActuationSlot | None = None  # hidden in Stage A; lossless in store
```

Invariants:
- `1 <= len(groups) <= ZONE_GROUPS_MAX` (`32`). Total distinct `rooms` across all groups `<= 32`; each room entity belongs to at most one group.
- **Stage B zero-migration:** `len(rooms) == 1` is first-class in Stage A; Round 13 splits groups into one group per room without changing `EntryConfig`, `store.DOMAINS`, or persisted key names.
- **Stability:** `group_id` is never derived from mutable `label` and never sorted alphabetically (`N-name-sort`); index order `0..K-1` defines matrix row/column order canonically (`N-unordered-tiebreak`).
- **Hidden `actuation_slot` (owner ruling 2026-12-21):** `config_flow.py` wizard and options schemas omit `actuation_slot` entirely. `deserialize_zone_groups` / `serialize_zone_groups` and `EntryConfig` admit and round-trip any existing `actuation_slot` payload without stripping or mutating it.
- **Lossless unmigrated adapters:**
  - `CONF_ZONE_GROUPS` absent and `not two_zone_from_config(config)` -> synthetic `K=1` (`group_id="house"`, `nzone_active=False`).
  - `CONF_ZONE_GROUPS` absent and `two_zone_from_config(config)` -> synthetic legacy `K=2` (`group_id="upper"` / `"lower"`, `nzone_active=False`, preserving `upper_floor_*` / `lower_floor_*` parameters, `exposure_factor=(1.0, 0.5)`, `adjacency=(("lower", inter_zone_transfer),)`). Stored config keys are untouched.
  - `CONF_ZONE_GROUPS` present (explicit `K=1..32`) -> `nzone_active=True`, selecting the implicit integrator.
- **Persisted store (`store.py`, `DOMAINS["thermal_learning"]`):** add `zone_loss_ratios`, `zone_loss_samples`, `zone_loss_anchors`, and `zone_loss_entities` keyed by `group_id` (`~` slug validator, bounded ranges matching `HOUSE_HEAT_LOSS_SCALE_*` / `LOWER_FLOOR_LOSS_RATIO_*` and `null=True` on anchors/entities). Existing `lower_floor_loss_*` keys remain readable and synchronized with Zone 1 on legacy `K=2`.
- **Config key placement (`N-entry-data-placement`):** `CONF_ZONE_GROUPS` lives in `entry.options` (with fallback read from `entry.data` via `EntryConfig`), editable by options flow and `apply_topology` / `set_thermal_params` (via `zone_groups.validate_zone_groups_payload`).
- **`hpo-suggest/1` (`assistant.py`, `assistant_flow.py`):** add optional `zone_groups` proposal field without `actuation_slot`.

### 3.2 Topology-Derived `inter_zone_transfer` (`G[K, K]`)

- `build_inter_zone_matrix(groups: Sequence[ZoneGroupSpec]) -> np.ndarray` returns symmetric `G` of shape `[K, K]` (`dtype=float64`) with `diag(G) == 0.0`, `G[i, j] == G[j, i] >= 0.0`.
- For each declared pair `(peer_id, w)` on group `i`, both entries receive the symmetric average if declared on both sides, or `w` if declared on one side; undeclared pairs stay `0.0`. If a group has `K == 2` legacy adapter, `G[0, 1] = G[1, 0] = p.inter_zone_transfer`.
- **Never fitted online:** neither Stage A (`zone_learning.py`) nor Round 13 Stage B updates `G[K, K]`. Passive indoor trajectories under correlated comfort schedules cannot separate cross-conductance from envelope UA (`N-confounded-learner`).

### 3.3 Unconditionally Monotone `K`-State Integrator (`zone_physics.py`, `ADR-R12-033`)

#### Continuous-time system (per horizon step `i`, step duration $\Delta t > 0$)

For $k \in \{0, \dots, K-1\}$, air capacity $C_k > 0$, weather-adjusted envelope loss $U_k \ge 0$, symmetric inter-zone conductance $G_{kj} = G_{jk} \ge 0$ ($G_{kk} = 0$), slab capacity $C_{s,k}$ and conductance $k_{s,k}$ (`0` when `emitter_kind == "direct"`):

$$C_k \frac{dT_{\text{air},k}}{dt} = -U_k (T_{\text{air},k} - T_{\text{out}}) + \sum_{j=0}^{K-1} G_{kj} (T_{\text{air},j} - T_{\text{air},k}) + k_{s,k} (T_{\text{slab},k} - T_{\text{air},k}) + q_{\text{dir},k} + q_{\text{free},k}$$

$$C_{s,k} \frac{dT_{\text{slab},k}}{dt} = -k_{s,k} (T_{\text{slab},k} - T_{\text{air},k}) + q_{\text{slab\_in},k}$$

where $q_{\text{free},k} = q_{\text{solar},k} + q_{\text{int},k} + q_{\text{room},k}$, and per-group delivered heat $Q_{\text{group}}[b, k, i]$ enters $q_{\text{dir},k}$ (`"direct"`) or $q_{\text{slab\_in},k}$ (`"slab"`).

#### Schur-complement implicit Backward Euler (primary Stage A integrator)

For slab zones (`is_slab[k] == True`), implicit slab elimination gives:

$$\alpha_k = \frac{\Delta t \, k_{s,k}}{C_{s,k} + \Delta t \, k_{s,k}} \in [0, 1), \qquad k_{s,k}^{\text{eff}} = k_{s,k}(1 - \alpha_k) = \frac{k_{s,k} C_{s,k}}{C_{s,k} + \Delta t \, k_{s,k}} \ge 0, \qquad \beta_k = \frac{\Delta t}{C_{s,k} + \Delta t \, k_{s,k}} \ge 0$$

(For `"direct"` zones, $\alpha_k = k_{s,k}^{\text{eff}} = \beta_k = 0$.) Substituting $T_{\text{slab},k}^{+}$ into the air balance produces the $K \times K$ linear system $S_i \, T_{\text{air}}^{+} = r$:

$$(S_i)_{kk} = C_k + \Delta t \left(U_{i,k} + \sum_{j \ne k} G_{kj} + k_{s,k}^{\text{eff}}\right) > 0, \qquad (S_i)_{kj} = -\Delta t \, G_{kj} \le 0 \quad (j \ne k)$$

$$r_k = C_k T_{\text{air},k} + \Delta t \left(U_{i,k} T_{\text{out},i} + k_{s,k}^{\text{eff}} T_{\text{slab},k} + q_{\text{dir},k} + \alpha_k q_{\text{slab\_in},k} + q_{\text{free},k}\right)$$

followed by exact slab back-substitution:

$$T_{\text{slab},k}^{+} = (1 - \alpha_k) T_{\text{slab},k} + \alpha_k T_{\text{air},k}^{+} + \beta_k q_{\text{slab\_in},k}$$

**Guaranteed mathematical properties (for all $\Delta t > 0$, $C_k > 0$, $U_k \ge 0$, symmetric $G_{kj} \ge 0$):**
1. **Unconditional monotonicity (M-matrix):** $S_i$ is symmetric positive-definite, $Z$-matrix, and strictly diagonally dominant ($(S_i)_{kk} - \sum_{j \ne k} |(S_i)_{kj}| = C_k + \Delta t (U_{i,k} + k_{s,k}^{\text{eff}}) > 0$). Hence $S_i^{-1} \ge 0$ entrywise, $S_i^{-1}\operatorname{diag}(C) \ge 0$ with row sums $\le 1$, and slab back-substitution is a convex combination plus non-negative heat input. Zero explicit-Euler oscillation or overshoot for arbitrarily small room masses and `K = 1..32`.
2. **Exact discrete energy conservation:** summing over $k$, symmetric $G_{kj}(T_{\text{air},j}^{+} - T_{\text{air},k}^{+})$ cancels identically:
   $$\sum_k C_k (T_{\text{air},k}^{+} - T_{\text{air},k}) + \sum_k C_{s,k} (T_{\text{slab},k}^{+} - T_{\text{slab},k}) = \Delta t \sum_k \left(Q_{\text{group},k} + q_{\text{free},k} - U_{i,k} (T_{\text{air},k}^{+} - T_{\text{out},i})\right)$$
3. **Nonlinear buffer/wood tank decoupled from building stiffness:** behind a throttling mixing valve, the tank (`buffer_tank_temperature`, optional `wood_tank_temperature`) remains governed by `valve_store` energy bounds (`_tank_bounded_draw`, `buffer_max_temp`, `WOOD_TANK_MAX_TEMP`). When `ua_valve * dt / C_buf > EULER_MONOTONE_MAX_RATIO` (`thermal_model.py:156`, `1.0`), only the tank-draw loop sub-steps inside `zone_physics`; the linear building `[B, K]` Schur step runs `n_sub = 1` unconditionally.
4. **RPi-class latency (`D9.md`, `D9-criteria.md`):** $S_i$ depends only on `(C, U_i, G, k_s^eff, dt)` — never on batch row `b` or power `P_elec`. Pre-factoring `S_inv[i]` once per horizon step (outside the `B` batch axis):
   - Memory at `K=32, n=96`: `S_inv` is `96 * 32 * 32 * 8 B` (`~768 KiB`), well below `D9-criteria.md` B5 (`32 MB` `rss_attrib_mb`).
   - Step rollout work at `B=97, K=32, n=96`: `96` BLAS matmuls `[97, 32] @ [32, 32]` (`~9.5M` multiply-adds total per gradient batch; zero Python loops over `K`). Pre-measurement Pi scaling uses `D9-criteria.md`'s assumed `F = 5` (to be measured, not asserted, in `R12-NZONE-PHYSICS` Step 6).

#### Separation of Compressor Law `P_elec[B, n]` from Heat Allocation `Q_group[B, K, n]`

- **Stage A:**
  1. `thermal_model` / `valve_store` compute compressor COP and thermal output from `P_elec[B, n]`, outdoor temperature, humidity, and tank temperature (plant laws unchanged).
  2. Generalized K-circuit `valve_store` helpers compute `Q_group[B, K, n]` from the `K` circuit descriptors `(ua_k, top_k, zone_temp_k, is_direct_k)` — unthrottled: `emitter_share[k] * thermal_power`; throttled: `max(0, ua_k * (min(supply, top_k) - zone_temp_k))`, scaled proportionally by `_tank_bounded_draw` (and generalized `series_lift` over `K` circuits when hybrid source is active). Invariant: `sum_k Q_group[b, k, i] == Q_delivered[b, i]`.
- **Round 13 Stage B:** `Q_group[B, K, n]` becomes the per-room valve/setpoint allocation decision (`0 <= Q_group <= Q_cap`, `sum_k Q_group <= Q_delivered`) without modifying COP, `P_elec`, or `StepOperators`.

#### Linear Operator & Analytic Adjoint Interface (Round 13 Stage B Boundary)

```python
@dataclass(frozen=True, slots=True)
class StepOperators:
    """Pre-factored per-step linear operators for x_{i+1} = A_i x_i + B_i q_i + d_i.
    x_i stacks [T_air (K), T_slab (K)] -> shape [2K]."""
    s_inv: np.ndarray        # [n, K, K], S_i^{-1}
    alpha: np.ndarray        # [K]
    k_slab_eff: np.ndarray   # [K]
    beta: np.ndarray         # [K]
    c_air: np.ndarray        # [K]
    u_eff: np.ndarray        # [n, K], weather-adjusted U_{i,k}
    is_slab: np.ndarray      # [K] bool
    dt_hours: float
    # Materialized on demand via .step_matrices(i) -> (A_i [2K, 2K], B_i [2K, K], d_i [2K])
```

`zone_solver.py` exposes:
- `adjoint_q_gradients(ops: StepOperators, dJ_dx: np.ndarray) -> np.ndarray`: reverse-mode sweep `lam[i] = A_i.T @ lam[i+1] + dJ_dx[i]`, `dJ_dq[i] = B_i.T @ lam[i+1]` (exact for Schur-complement BE, `O(K^2 n)` dense / `O(K n)` when sparse doorway adjacency has `O(1)` degree; eliminates `O(K^3 n^2)` black-box `K*n` finite-difference L-BFGS-B rollouts).
- `allocate_group_heat_qp(q_total_kw, q_caps_kw, marginal_value_per_kw, min_flow_shares) -> np.ndarray`: Stage B Protocol/entry point (raises `NotImplementedError` or returns Stage A fixed share stub while inactive in Stage A; Round 13 `R13-PER-ROOM-SOLVER-ALLOC` implements the convex QP/LP allocation).

#### Bitwise Parity Dispatch (`thermal_model.py`, Null Control)

- `not p.two_zone_enabled and not p.nzone_active` (`K=1` legacy): existing `_simulate_step_single` (`thermal_model.py:3736`) and single-zone branch of `simulate_trajectory_batch` (`thermal_model.py:4616-4659`) untouched -> bitwise identical.
- `p.two_zone_enabled and not p.nzone_active` (`K=2` legacy ungrouped): `_simulate_step_two_zone` (`thermal_model.py:3830`) delegates its body to `zone_physics.step_legacy_two_zone(...)` preserving exact original operation order (division, never reciprocal multiplication, matching `_valve_two_zone_delivery` at `2304`, `_valve_two_zone_batch` at `2420`, `_two_zone_rates` at `4158`, `_substeps_and_loss` at `4197`) -> bitwise identical.
- `p.nzone_active` (`CONF_ZONE_GROUPS` configured, `K=1..32`): dispatches to `zone_physics.step_implicit_nzone` / `simulate_nzone_batch`.
- `ThermalState` (`thermal_model.py:2046`) gains two optional trailing fields defaulting to `None`: `zone_temperatures: tuple[float, ...] | None = None` and `zone_slab_temperatures: tuple[float, ...] | None = None`. Legacy `K=1`/`K=2` leave both `None`.

### 3.4 Generalized K-Circuit `valve_store.py`, `topology.py`, `process_plant.py`, `presets.py`

- **`valve_store.py`:** keep `single_valve_rates` (`:219`), `valve_hold_temperature` (`:299`), `valve_top_draw` (`:323`), `valve_top_equilibrium` (`:335`), `valve_charge_demand` (`:375`), `series_lift` (`:527`), and `metered_step` (`:677`) intact for legacy parity; add K-circuit helpers `nzone_uas(groups, p)`, `nzone_draw_circuits(groups, p, state, flow_set)`, `nzone_flow_set(groups, p, ...)`, and `nzone_valve_delivery(...)` reusing `series_lift` (which already takes an arbitrary `list[tuple[Any, Any]]`!). Generalize `valve_top_equilibrium` from `3x3` to the `(K + K_slab) x (K + K_slab)` linear solve over `StepOperators` / affine rates when `nzone_active`.
- **`topology.py`:** `layout_edges` (`:929`) keeps legacy `"upper_zone"` / `"lower_zone"` place names when `not nzone_active`; accepts optional `zone_ids: Sequence[str] | None = None` emitting `("buffer_tank" | "mixing_valve", f"zone_{gid}")` for each group when `nzone_active`. `_zone_emitters` (`:1013`) maps each `zone_{gid}` to its `emitter_kind`.
- **`process_plant.py`:** generalize `_ZONES` (`:50`), `_sink_ports` (`:140`), `_add_parts` (`:219`), `_add_parallel_zone` (`:232`), and `_add_pipes` (`:257`) to accept dynamic zone place names derived from `groups` (one supply/return tee when `fed[src] > 1`). Single-zone and legacy two-zone outputs stay byte-identical.
- **`presets.py`:** add `derive_zone_groups(preset, groups_layout)` distributing `fast_mass`, `slow_mass`, `loss`, `slab_mass`, and `slab_transfer` across `K` groups by `area_share` and `emitter_kind`, guaranteeing mass and UA sums equal the building total (zero double-counting of structural slow mass, preserving issue `#93` crawlspace subtraction). Legacy `derive(preset)` (`:176`) unchanged.

### 3.5 Learner, Identifiability Diagnostics, and `coordinator.py` Touchpoints (`ADR-R12-034`)

- `zone_learning.py` fits per-group UA ratios (`zone_loss_ratios[gid]`) and solar/thermal response from `room_history.History` ring buffer (`room_history.py:81`), using `learning_freeze` predicates and `room_history`'s own constants (`COLLINEAR_R = 0.9` at `:57`, `MIN_T = 3.0` at `:59`, `MIN_PAIRS = 144` at `:50`, `N-duplicated-rule` clean).
- Every group update is gated on:
  1. real `sensor_entity` present (or whole group room list when configured);
  2. `learning_freeze` clean (dark gate, space-only heat, away, defrost, external heat, room unread);
  3. `identifiability_report` verdict for that group passing `|r| < 0.9` pairwise regressor collinearity and excitation `t >= 3.0`.
- `fabric_learning.py` (`:109`, `:269`) and `sysid.py` (`:1311`, `:1874`, `:1900`, etc.) generalize re-anchoring and multi-zone refusal/arming predicates from `two_zone_enabled` to `K` groups (retaining legacy `K=2` re-anchor semantics).
- **Diagnostics (`diagnostics.py`):** add free-text group `label` key (`"label"` / `"zone_labels"`) to `TO_REDACT` (`diagnostics.py:116`) — note `"name"` is already redacted. Emit `zone_identifiability` containing per-group verdict, `a_per_h`, `b_k_per_h`, `t`, `pairs`, `call_share`, `max_collinear_r`, `collinear_with`, and bounded `collinear_pairs` (pairs with `|r| >= 0.7`, capped at top 32 pairs) so live Round 12 bundles supply empirical Round 13 entry evidence without exceeding `D9-criteria.md` B6 on recorded entity attributes (diagnostics JSON is export-only, never recorded in HA recorder).
- **`coordinator.py` touchpoints — strictly 2 groups, sequential:**
  1. `R12-NZONE-LEARNER` (1 of 2): retires `_async_learn_lower_floor_loss` (`coordinator.py:5840-5921`) into `zone_learning.py` and delegates learning ticks + `store` load/save keys -> strict reduction in `coordinator.py` LOC and `coord_footprint`.
  2. `R12-NZONE-CYCLE-SURFACE` (2 of 2, `after: ["R12-NZONE-LEARNER", ...]`): wires `payload.ZonesView`, `zone_groups` reads, `early_cutoff.py`, `room_source.py`, and `diagnostics.py` through pure helpers -> `coord_footprint` delta `<= 0`.
  - No other `R12-NZONE-*` group touches `coordinator.py`.

### 3.6 Solver, Payload, Entities, Actuation Parameterization, Config Flow, Card

- **`zone_solver.py` + `optimizer.py` + `rooms.py` + `ledger.py` (`R12-NZONE-SOLVER`):**
  - Vectorized `[B, K, n]` `_comfort_terms_batch` (replaces `:3825` two-zone branch when `nzone_active`, keeping `row_sums` exact order on legacy `K=1`/`K=2`), `_terminal_cost` / `_terminal_cost_batch` (`:3978`, `:4118`), `_stored_thermal_energy` (`:6592`), `_thermostat_demand` (`:1247`, `:1312`), `_settlement_schedule` (`:885`).
  - `OptimizationResult` (`optimizer.py:2719`) adds `zone_trajectories: dict[str, list[float]] = field(default_factory=dict)`. Legacy `upper_temp_trajectory` / `lower_temp_trajectory` remain populated identically for `K=2`.
  - `rooms.py` (`:94-157`, `:256-377`): unblock `CONF_ROOM_LIFT_ENABLED` on multi-zone houses using per-group room readings and per-group comfort bounds / margins (legacy ungrouped `K=2` without `CONF_ZONE_GROUPS` preserves existing gate behavior unless Stage A groups are configured).
  - `ledger.py` (`:84`): `REFERENCE_BASIS = 5` unchanged for legacy `K=1`/`K=2`.
- **`payload.py` (`R12-NZONE-CYCLE-SURFACE`):** declare `ZoneView` and `ZonesView` `TypedDict(..., total=False)` (`group_id`, `label`, `temperature`, `target_c`, `emitter_kind`, `area_share`, `ua_ratio`, `loss_samples`, `identifiability_code`, `call_share`). Do not record unbounded `K`-length trajectory arrays in entity attributes (keep recorded entity attributes `<= 16,384 B`, `D9-criteria.md` B6).
- **`sensor.py` (`R12-NZONE-CYCLE-SURFACE`):**
  - Preserve `UpperFloorTempSensor` (`:1097`, `_attr_entity_registry_enabled_default = False`, `unique_id` suffix `"upper_floor_temp"`) and `LowerFloorTempSensor` (`:1146`, `unique_id` suffix `"lower_floor_temp"`) as Zone 0 and Zone 1 aliases.
  - Register optional conditional `ZoneGroupTempSensor` entities on entry reload for `K >= 3` groups with unique id suffix `f"zone_group_{group_id}_temp"`: **`entity_registry_enabled_default=True` for Stage A when `3 <= K <= 4`, and `False` when `K > 4` / Stage B** (owner ruling 2026-12-21). Note: every entity declares `device_class=TEMPERATURE`, `state_class=MEASUREMENT`, `native_unit_of_measurement=CELSIUS` (`N-entity-metadata` clean), and attaches to the entry's **single static HA service device** (`README.md:330-333`).
- **`early_cutoff.py`, `room_source.py`, `pump_arbiter.py`, `off_restore.py` (`R12-NZONE-CYCLE-SURFACE`):**
  - `early_cutoff.py:294`: generalize `_second_zone_cold` to check all active groups against each group's own comfort target (holding with `"zone_cold"` when any active group is cold).
  - `room_source.py:350`: generalize `_zone_weights` to map `zone` (`"upper"`, `"lower"`, `"both"`, or `group_id`) across `K` groups using `area_share` fallback.
  - Parameterize actuation target descriptors in `pump_arbiter.py`, `off_restore.py`, and `early_cutoff.py` with `target_id: str = "heat_pump"` (default `"heat_pump"`, sole active writer in Stage A), keeping unload-restore and hold guarantees (`ADR-R12-008`, `N-unload-return`) intact when Round 13 attaches per-room `climate` / valve entities.
- **`config_flow.py`, `assistant.py`, `assistant_flow.py`, `strings.json`, `translations/*.json` (`R12-NZONE-CONFIG-FLOW`):**
  - Keep the 1-zone / 2-zone quick toggle unchanged; add indexed zone-group editor (rooms, `emitter_kind`, `area_share` / `ua_share`, `sensor_entity`, optional comfort bounds, adjacency pairs). **Keep `actuation_slot` hidden from Stage A wizard and options forms** (owner ruling 2026-12-21). Re-record `tests/golden/config_flow.json`. Update `strings.json` and all 6 locales (`da`, `de`, `en`, `fi`, `nb`, `sv`).
- **`www/heatpump-optimizer-card.js`, docs (`R12-NZONE-CARD-DOCS`):**
  - Dynamic K-zone temperature chart series, setup-tab process-topology zone boxes/pipes (driven by `process_plant.py`), and per-group learner health / identifiability rows across all 6 locales with zero `card_clone_copies` / `card_rule_copies` growth. Update `ROADMAP.md` (retiring Stage A from future work, leaving Stage B), `README.md`, `docs/{architecture,configuration,dashboard-card,how-it-works,setup}.md`, and `docs/img/card/`.

### 3.7 Cross-Module Data Flow (Stage A Cycle)

```mermaid
sequenceDiagram
  participant C as coordinator.py
  participant ZG as zone_groups.py
  participant ZL as zone_learning.py
  participant TM as thermal_model.py
  participant ZP as zone_physics.py
  participant ZS as zone_solver.py
  participant OPT as optimizer.py
  participant PAY as payload.py / diagnostics.py

  C->>ZG: groups_from_config(effective_config)
  ZG-->>C: tuple[ZoneGroupSpec, ...] + G[K,K]
  C->>ZL: step_group_learners(history, groups, freeze_facts)
  ZL-->>C: updated zone_loss_ratios + identifiability_report
  C->>OPT: optimize(state, weather, groups)
  OPT->>TM: simulate_trajectory_batch(P_elec[B,n], ...)
  TM->>ZP: build_step_operators(G, C, U, dt) & simulate_nzone_batch(Q_group[B,K,n])
  ZP-->>TM: T_air[B,K,n+1], T_slab[B,K,n+1], tank trajectories
  TM-->>OPT: trajectory dict
  OPT->>ZS: comfort_terms_batch / terminal_cost / settlement
  ZS-->>OPT: costs + OptimizationResult.zone_trajectories
  OPT-->>C: OptimizationResult
  C->>PAY: typed ZonesView + redacted zone_identifiability
```

---

## 4. Alternatives Rejected (Code and Math Reasons)

| Alternative | Reason rejected |
|---|---|
| Adaptive explicit-Euler sub-stepping for `K=4..32` | Small single-room masses coupled through doorways make `h * a_ii > 1.0`, forcing dozens of sub-steps per 15-min slot across `B=97` batch rows and violating `D9` Pi CPU budget (`B1`). Schur-complement BE runs `n_sub = 1` unconditionally on air/slab. |
| `scipy.linalg.expm` on `2K x 2K` generator `M` | At `K=32`, `64 x 64` Padé scaling-and-squaring costs substantially more per step factor than a `32 x 32` SPD solve, while BE already provides unconditional M-matrix positivity, exact discrete energy conservation, and rational `(A_step, B_step)` operators. |
| Black-box `K * n` finite-difference L-BFGS-B in Round 13 | Needs `O(K * n)` trajectory evaluations per gradient (`O(K^3 n^2)` total vs `O(K^2 n)` dense / `O(K n)` sparse analytic adjoint). |
| Online ridge-fitted `[K, K]` `inter_zone_transfer` | Correlated zone schedules confound cross-conductance against envelope UA and solar aperture (`N-confounded-learner`). |
| Fixed `zone_1..zone_4` option keys | Capped below `ROOMS_MAX = 32` and requires a breaking migration when Round 13 sets `1 room = 1 group`. |
| Per-zone or per-room HA devices | Violates the integration's single static service device contract (`README.md:330-333`). |
| Direct `.const` imports in `services.py` | `services.py` already sits at `CONST_FANOUT_LIMIT` (`50`, `tests/structure.py:277`); any extra `.const` import trips `const_modules_over_50`. |
| Merge N-Zone into `R12-SEAM-plant-laws` / `R12-SEAM-solver-objective` | Mixes intake defect fixes with `K`-zone generalization, obscures null controls, and creates XL pull requests. |
| Keep `_async_learn_lower_floor_loss` in `coordinator.py` | Grows `coordinator.py` and `coord_footprint`, creating two owners of zone UA learning. |
| Defer `ZoneActuationSlot` until Round 13 | Forces a second `EntryConfig` and `store.DOMAINS` migration across installed Round 12 entries. |

---

## 5. Sibling-Site Census and D12 Setup Matrix

Command used on `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:
`grep -rn "upper_floor\|lower_floor\|inter_zone" custom_components/heatpump_optimizer/ | cut -d: -f1 | sort | uniq -c | sort -rn`

All 36 matching files are accounted for:

| File(s) | Owner group / disposition |
|---|---|
| `entry_config.py` (8), `store.py` (3), `const.py` (12) | `R12-NZONE-SCHEMA` — wire `ZoneGroupSpec`, `DOMAINS`, lossless adapters; retire inline two-zone checks. |
| `thermal_model.py` (53), `valve_store.py` (7), `topology.py` (5), `presets.py` (5) | `R12-NZONE-PHYSICS` — delegate to `zone_physics.py`; generalize K-circuits and presets; preserve legacy parity. |
| `optimizer.py` (23) | `R12-NZONE-SOLVER` — delegate `[B, K, n]` costs, settlement, demand, `zone_trajectories` to `zone_solver.py`. |
| `fabric_learning.py` (10), `sysid.py` (20) | `R12-NZONE-LEARNER` — generalize re-anchoring and multi-zone refusal/arming to `K` groups. |
| `coordinator.py` (61) | `R12-NZONE-LEARNER` (retire `_async_learn_lower_floor_loss`), then `R12-NZONE-CYCLE-SURFACE` (wire pure helpers). |
| `payload.py` (5), `early_cutoff.py` (1), `room_source.py` (1), `services.py` (5), `services.yaml` (4), `sensor.py` (10) | `R12-NZONE-CYCLE-SURFACE` — `ZonesView`, multi-group hold, K-group source weights, delegated validation (`services.py` `.const <= 50`), alias + conditional sensors. |
| `assistant.py` (3), `strings.json` (66), `translations/{da,de,en,fi,nb,sv}.json` (65-66 each) | `R12-NZONE-CONFIG-FLOW` — zone-group editor, `hpo-suggest/1`, 6 locales (`actuation_slot` hidden). |
| `www/heatpump-optimizer-card.js` (58) | `R12-NZONE-CARD-DOCS` — dynamic K-zone chart, topology boxes/pipes, learner rows. |
| `battery.py` (11), `pump_schedule.py` (1), `slab_seed.py` (2), `diagnosis.py` (1), `learner_progress.py` (1) | `R12-NZONE-SOLVER` / `R12-NZONE-LEARNER` / `R12-NZONE-CYCLE-SURFACE` — read `zone_temperatures` tuple when `nzone_active`, falling back to legacy `upper_floor_*` / `lower_floor_*` unchanged (no drift for `K=1`/`K=2`). |
| `climate.py` (7), `binary_sensor.py` (2), `entity.py` (3), `icons.json` (2), `quick_setup.py` (1) | Out of scope for Stage A rewrite: alias Zone 0 (`upper_floor_temperature`) and Zone 1 (`lower_floor_temperature`) remain populated, and `quick_setup.py` keeps its 1-/2-zone quick toggle intact. Per-room climate entities belong to Round 13 `R13-PER-ROOM-ACTUATION-CLIMATE`. |

### D12 Setup Matrix (null control + optional feature interactions)

| Setup cell (absent / present) | Legacy `K=1` / ungrouped `K=2` (`CONF_ZONE_GROUPS` absent) | Stage A `K=1..32` (`CONF_ZONE_GROUPS` present) |
|---|---|---|
| Buffer (`absent` / `small` / `pass_through` / `store`) | Bitwise identical to `8178ae9f36` | Linear air/slab `n_sub=1`; nonlinear tank energy bound & tank sub-step on small tanks (`< 35 L`) |
| Mixing valve (`none` / throttling / `valve_upper_direct_slab`) | Bitwise identical | Unthrottled splits by `emitter_share`; throttled draws via K-circuit `ua_k` with `is_direct_k` bypassing curve cap |
| Wood tank / two-tank (`absent` / separate / joined coupling `#4333`) | Bitwise identical | Two-tank coupling charges/draws buffer side; `Q_group[B, K, n]` receives delivered sum after wood+HP energy bound |
| DHW (`absent` / separate / combi / wood coil) | Bitwise identical | `P_elec` DHW/space split unchanged; space `Q_delivered` feeds `Q_group` |
| Hybrid series source (`absent` / `present`) | Bitwise identical | `valve_store.series_lift` generalized over `K` circuits; `sum_k (store_k + source_k)` conserved |
| Room heat source (`absent` / `upper` / `lower` / `both` / `group_id`) | Bitwise identical | `room_source._zone_weights` maps to matching group(s) or `area_share` broadcast |
| Group temperature sensor (`absent` / `present`) | Existing `Upper`/`Lower` behaviour unchanged | Sensor present -> eligible for UA learning & `ZoneGroupTempSensor`; absent -> prior UA, no fake reading |
| `CONF_ROOM_TEMPERATURE_ENTITIES` (`absent` / `present`, `<= 32`) | Existing `rooms.py` gate unchanged | Groups reference subset; `len(rooms) == 1` valid; `identifiability_report` emits per-group stats |
| `actuation_slot` (`None` / pre-seeded dict) | Ignored | Hidden from Stage A forms; preserved losslessly through save/reload/options edit |

### Bugclass Check (`dev/audit/config/bugclasses.json`)

- `N-confounded-learner`: `G[K, K]` never fitted online; UA fit gated on `|r| < 0.9` and `t >= 3.0`.
- `N-silent-zero`: invalid/missing `zone_groups` payload raises validation error or falls back explicitly to legacy adapter with logged reason; never silently zeroes masses or drops `actuation_slot`.
- `N-vocabulary-drift`: one canonical `group_id` slug and `emitter_kind` (`"direct" | "slab"`) owned by `zone_groups.py`.
- `N-entry-data-placement`: `CONF_ZONE_GROUPS` placed in options (read via `EntryConfig`).
- `N-entity-metadata`: `ZoneGroupTempSensor` sets `TEMPERATURE`, `MEASUREMENT`, `CELSIUS`.
- `N-leaf-imports-solver`: strict DAG in Section 1; no pure module imports `optimizer` or `coordinator`.
- `N-duplicated-rule`: `zone_learning.py` imports `room_history.COLLINEAR_R` / `MIN_T` / `MIN_PAIRS`; `zone_physics.py` reuses `valve_store.series_lift` and `_tank_bounded_draw`.
- `N-unordered-tiebreak`: matrix row/col index follows `ZoneGroupSpec` sequence order, never dict/name sort.
- `N-unbounded-retention` / `D9` B4: `room_history` remains a fixed 14-day ring (`HISTORY_LENGTH = 672`); `diagnostics` collinear pair list capped at top 32.
- `N-unload-return`: `off_restore.py` / `pump_arbiter.py` keep existing release semantics parameterized by `target_id="heat_pump"`.

---

## 6. Evidence Plan by Group and File

| Group | Failing test first | Harness / null control / goldens | Mutation proof targets |
|---|---|---|---|
| `R12-NZONE-SCHEMA` | `tests/validate.py` / `tests/features_inputs.py`: reject `K > 32`, duplicate room across groups, asymmetric/negative `G`; prove `len(rooms) == 1` round-trip and hidden `actuation_slot` lossless survival through `EntryConfig` + `store.DOMAINS`. | Null control: absent `CONF_ZONE_GROUPS` produces legacy `K=1`/`K=2` byte-identically. Goldens untouched. Pin `ZONE_GROUPS_MAX == rooms.ROOMS_MAX`. Register `zone_groups.py` in `tests/closures.json` (never unclassified). | `ZONE_GROUPS_MAX` bound, duplicate-room guard, symmetric `G` averaging, `actuation_slot` preservation branch. |
| `R12-NZONE-PHYSICS` | `tests/features_model.py`: synthetic stiff `K=32` (`C_air = 0.01 kWh/K`, `G_ij = 5.0 kW/K`, `dt = 0.25 h`) asserts monotonicity (no overshoot outside convex hull of neighbours + forcing), exact energy balance `< 1e-12 kWh`, `S_i` SPD M-matrix, `sum_k Q_group == Q_delivered`, and `StepOperators` adjoint finite-difference agreement `< 1e-8`. | Null control: ALL `tests/golden/*.json` value-bearing fixtures (especially `winter_two_zone_*.json`, `shoulder_two_zone.json`, `tariff_plus_two_zone.json`, `valve_upper_direct_slab.json`, `wood_two_tank*.json`) stay byte-identical; `claimed_drift.txt` untouched. D9 benchmark (`tests/stress.py` / pinned 1-core BLAS) for `K=1,2,4,8,16,32`, reporting host CPU, `rss_attrib_mb`, and `F = 5` Pi extrapolation. | M-matrix `k_slab_eff` sign, `G` symmetry cancelation, tank sub-step guard, legacy vs implicit dispatch predicate. |
| `R12-NZONE-LEARNER` | `tests/features_model.py` / `tests/features_cycle.py`: collinear group pair (`|r| >= 0.9`) and low excitation (`t < 3.0`) refuse UA update; `G[K, K]` invariant before/after 100 learning steps; changing one group's sensor voids only that group's anchor/samples. | Null control: legacy `K=2` `lower_floor_loss_ratio` parity against pre-extraction `_async_learn_lower_floor_loss`. | Collinearity gate (`< COLLINEAR_R`), `t >= MIN_T` gate, `learning_freeze` check, per-group sensor voiding. |
| `R12-NZONE-SOLVER` | `tests/features_plan.py`: `K=4` heterogeneous comfort bounds + `CONF_ROOM_LIFT_ENABLED` lifts only the cold group; `adjoint_q_gradients` matches central FD to `< 1e-7` at `K=8`; `OptimizationResult.zone_trajectories` keyed by `group_id`. | Null control: legacy `K=1`/`K=2` goldens and `ledger.py` `REFERENCE_BASIS = 5` unchanged; `claimed_drift.txt` untouched. | Per-group undershoot floor term, `zone_trajectories` keying, room-lift multi-zone gate. |
| `R12-NZONE-CYCLE-SURFACE` | `tests/entities.py` / `tests/features_surface.py`: `K=3` and `K=4` `ZoneGroupTempSensor` have `entity_registry_enabled_default=True`, `K=5` has `False`; `Upper`/`Lower` `unique_id`s unchanged; single HA device count == 1; `early_cutoff` holds when any active group is cold; `diagnostics` redacts group `label` and emits `zone_identifiability`. | Null control: `services.py` distinct `.const` import count `<= 50`; `D9` B6 recorded attribute JSON `<= 16,384 B` at `K=32`; `card_claimed_drift.txt` untouched. | `K <= 4` enabled-default boundary, `TO_REDACT` label removal, `any_group_cold` hold, `services.py` delegated validation refusal. |
| `R12-NZONE-CONFIG-FLOW` | `tests/config_flow_steps.py`: wizard & options flow edit `K=3`, keep 1/2-zone quick toggle, omit `actuation_slot` from every rendered form while preserving a pre-seeded `actuation_slot` across submit. | Re-record `tests/golden/config_flow.json` (only golden updated in Stage A). `tests/assistant.py` pins `hpo-suggest/1`. | Absence of `actuation_slot` in schema fields, lossless carry on options submit, `K > 32` rejection. |
| `R12-NZONE-CARD-DOCS` | `tests/card.mjs` / `tests/card_browser.mjs` / `tests/doc_claims.py`: K-zone chart series, process-topology boxes/pipes, learner health rows in all 6 locales. | `card_claimed_drift.txt` untouched unless claimed by card fixture change; `ROADMAP.md` retires Stage A and retains Stage B. | Dynamic `K` rendering loop, locale keys, zero `card_clone_copies` / `card_rule_copies` growth. |

New tracked modules (`zone_groups.py`, `zone_physics.py`, `zone_learning.py`, `zone_solver.py`) must be registered in `tests/closures.json` (via measured closure or `tests/closure.py` classification) so `tests/entities.py` does not fail on unclassified files.

---

## 7. Hot Files, Serial Position, and Round 13 Blueprint

Critical chain from `origin/plan/r12` Rev 7 (`PROJECTION-draft.json`, `--coordinator-cap 3`, depth 9: `306.98 h` critical path, `308.97 h` wall):

`R12-SEAM-kernel-time -> R12-SEAM-store -> R12-NZONE-SCHEMA -> R12-NZONE-PHYSICS -> R12-NZONE-SOLVER -> R12-NZONE-CYCLE-SURFACE -> R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV`

| Group | `after` dependencies | `coordinator.py` slot | Hot files |
|---|---|---|---|
| `R12-NZONE-SCHEMA` | `R12-SEAM-entry-config`, `R12-SEAM-store` | No | `entry_config.py`, `store.py`, `const.py` |
| `R12-NZONE-PHYSICS` | `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, `R12-SEAM-plant-laws` | No | `thermal_model.py`, `valve_store.py`, `topology.py`, `process_plant.py`, `presets.py` |
| `R12-NZONE-LEARNER` | `R12-NZONE-SCHEMA`, `R12-SEAM-learners-sysid`, `R12-SEAM-learners-admission` | **Yes (1 of 2)** | `coordinator.py`, `fabric_learning.py`, `sysid.py`, `room_history.py` |
| `R12-NZONE-SOLVER` | `R12-NZONE-PHYSICS`, `R12-SEAM-solver-objective`, `R12-SEAM-money-settlement`, `R12-SEAM-modes` | No | `optimizer.py`, `rooms.py`, `ledger.py` |
| `R12-NZONE-CYCLE-SURFACE` | `R12-NZONE-SOLVER`, `R12-NZONE-LEARNER`, `R12-SEAM-solver-publish`, `R12-SEAM-inputs-freshness`, `R12-SEAM-cycle`, `R12-SEAM-entity-metadata`, `R12-SEAM-services-repairs` | **Yes (2 of 2)** | `coordinator.py`, `payload.py`, `early_cutoff.py`, `room_source.py`, `services.py`, `diagnostics.py`, `sensor.py`, `pump_arbiter.py`, `off_restore.py` |
| `R12-NZONE-CONFIG-FLOW` | `R12-NZONE-SCHEMA`, `R12-SEAM-config-flow-input`, `R12-SEAM-config-validation` | No | `config_flow.py`, `assistant.py`, `assistant_flow.py`, `strings.json` |
| `R12-NZONE-CARD-DOCS` | `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CONFIG-FLOW`, `R12-SEAM-card-data`, `R12-SEAM-card-visual` | No | `www/heatpump-optimizer-card.js`, `ROADMAP.md`, `README.md`, `docs/*.md` |

- **Coordinator concurrency:** peak Stage A concurrency is `1` under `--coordinator-cap 3` because `R12-NZONE-CYCLE-SURFACE` waits on `R12-NZONE-LEARNER`.
- **Carries owed downstream:** `R12-TEXT-product-strings`, `R12-TEXT-docs-setup`, and `R12-TEXT-comments-production` wait on `R12-NZONE-CONFIG-FLOW` and `R12-NZONE-CARD-DOCS`; `R12-TEXT-docs-mechanics` waits on `R12-NZONE-CARD-DOCS`; `R12-CLASS-CLOSE-PRODUCT` waits on all 7 `R12-NZONE-*` groups.
- **Revalidation before dispatch (`designer.md` step 9):** before `R12-NZONE-PHYSICS` fixer dispatches, re-read merged diffs of `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, and `R12-SEAM-plant-laws`; if any signature moved (e.g., `valve_store.py` or `ThermalParameters`), revise this note before dispatch.

### Round 13 Stage B (`One zone per room`) Zero-Migration Blueprint

1. **`R13-PER-ROOM-SOLVER-ALLOC`:** activates `Q_group[B, K, n]` allocation via `zone_solver.adjoint_q_gradients` and `allocate_group_heat_qp` on top of unchanged `StepOperators` and `P_elec` compressor law, gated on Round 12 live `zone_identifiability` evidence.
2. **`R13-PER-ROOM-ACTUATION-CLIMATE`:** activates `ZoneActuationSlot` (`climate_entities`, `valve_entities`, `control_mode`, `min_flow_share`) and parameterized `target_id` descriptors in `pump_arbiter.py`, `off_restore.py`, and `early_cutoff.py` with read-back, hold, and unload-restore guarantees.
3. **`R13-PER-ROOM-FLOW-CARD`:** exposes `ZoneActuationSlot` pickers in `config_flow.py` and per-room valve/setpoint status on `payload.ZoneView` in the dashboard card.

---

## 8. Notes for the Fixers (Carried Constraints)

- `Carry: R12-NZONE-SCHEMA (item nz-1)`: do not import `rooms.py` from `zone_groups.py`; assert `ZONE_GROUPS_MAX == rooms.ROOMS_MAX` in tests to keep `rooms.py:40`'s mutation pin intact and avoid a cycle through `payload.py`.
- `Carry: R12-NZONE-PHYSICS (item nz-2)`: keep division rather than reciprocal multiplication (`* (1/dt)`) in `step_legacy_two_zone` so ungrouped `K=2` stays bit-identical to `8178ae9f36` (see `thermal_model.py:2378-2382`).
- `Carry: R12-NZONE-PHYSICS (item nz-3)`: sub-step only the nonlinear valve/tank draw when `ua_valve * dt / C_buf > EULER_MONOTONE_MAX_RATIO`; never trigger sub-stepping from air/slab stiffness when `nzone_active`.
- `Carry: R12-NZONE-CYCLE-SURFACE (item nz-4)`: measure `services.py` `.const` imports before editing; add zero `.const` imports to `services.py`.
- `Carry: R12-NZONE-CONFIG-FLOW (item nz-5)`: preserve an existing `actuation_slot` dict on options save even though no Stage A field renders it.
- `Carry: R12-NZONE-CARD-DOCS (item nz-6)`: re-run card clone/rule checks against merge base; keep zero growth on `card_clone_copies` and `card_rule_copies`.
