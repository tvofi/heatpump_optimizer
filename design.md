# Design: R12-NZONE-PHYSICS (Umbrella — Stage A `Zone groups` and Round 13 Stage B readiness)

- **Scope:** Wave 1 umbrella architect note covering all 7 Stage A (`Zone groups`) groups (`R12-NZONE-SCHEMA`, `R12-NZONE-LEARNER`, `R12-NZONE-PHYSICS`, `R12-NZONE-SOLVER`, `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CONFIG-FLOW`, `R12-NZONE-CARD-DOCS`) and the zero-migration Round 13 Stage B (`One zone per room`) contract (`R13-PER-ROOM-SOLVER-ALLOC`, `R13-PER-ROOM-ACTUATION-CLIMATE`, `R13-PER-ROOM-FLOW-CARD`).
- **Revision:** r2, addressing all 5 blocking defects and carried observations `dr-1`..`dr-6` from `design-verdict/R12-NZONE-PHYSICS` (`f5876eadb97b48053eadf5c53731709b80968c99`, reviewing `a9f6d19c91892fbe1c480b03d3a8e7d0ad9cb2d5`).
- **Base SHA (`origin/main`, `v11.0.0`):** `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
- **Plan ref (`origin/plan/r12`):** Rev 7 snapshot `19d54725f2ef1e3f1dcbcdb7019294dd63e68a5b` (`ADR-R12-032`..`036`, `PROJECTION-draft.json`); current tip `fddf19ade60ffe0bce7d6af1ea41a2488ede78e7` (Rev 9) only adds `ADR-R12-037` (`R12-OWNER-PROCESS-FLOW-OVERHAUL`) without altering `ADR-R12-032`..`036`.
- **Predecessors verified on `origin/main`:** `#4333` (`13ff53f9b9`, two-tank coupling COP), `#4359` (`7cb371d3e1`, two-tank coupling p3 / process-view updates; cited in `ADRS.md` alongside `R11-OWNER-SETUP-PROCESS-VIEW`).
- **ADRs bound:** `ADR-R12-032`, `ADR-R12-033`, `ADR-R12-034`, `ADR-R12-035`, `ADR-R12-036`.
- **Owner rulings locked (2026-12-21):**
  1. `actuation_slot: ZoneActuationSlot | None = None` stays hidden from Stage A setup wizard and options forms; admitted and preserved losslessly in `entry.options` / `EntryConfig` (never in `.storage/` `store.DOMAINS`) and kept across settings reset via `entry_config.FACTORY_KEPT` for Round 13 Stage B.
  2. Conditional per-group temperature sensors for Stage A `K >= 3` set `entity_registry_enabled_default=True` up to 4 groups (when `sensor_entity` is configured), and `False` when `K > 4` / Stage B.
- **No finder harness:** owner ruling (2026-12-21); synthetic fixtures and acceptance tests are specified per group in Section 6.
- **Source contracts read:** `CLAUDE.md`, `dev/governance/roles/designer.md`, `dev/governance/dimensions/D7.md`, `dev/governance/dimensions/D9.md`, `dev/governance/dimensions/criteria/D9-criteria.md`, and on `origin/plan/r12`: `dev/audit/rounds/round12/plan/ADRS.md`, `PLAN.md`, `PLAN.json`, `dev/programme/round12/phases.json`.

---

## 1. Module Boundaries, Dependency DAG, and LOC Caps

All new Stage A domain logic lives in four focused, pure modules under `custom_components/heatpump_optimizer/` with zero Home Assistant runtime imports and zero imports of `optimizer.py` or `coordinator.py` (`N-leaf-imports-solver` clean). Every new module sits well below `MODULE_LOC_LIMIT` (`2000` in `tests/structure.py:280`), adding zero to `module_excess_loc` while retiring inline two-zone branches.

| Module | Owner group | ADR | Hard cap | Expected gross LOC | Retired inline LOC (approx.) | Runtime imports allowed |
|---|---|---|---|---|---|---|
| `zone_groups.py` | `R12-NZONE-SCHEMA` | `ADR-R12-032` | `< 600` | `350-450` | `~0` (`entry_config.py` has 8 field lines `:165,314-317,327-329` + `FACTORY_PINNED` `:570-574,620` kept for legacy adapters; `services.py` belongs to `R12-NZONE-CYCLE-SURFACE`) | stdlib, `const.py` |
| `zone_physics.py` | `R12-NZONE-PHYSICS` | `ADR-R12-033` | `< 1,200` | `550-750` | `~300` (`thermal_model.py`, `valve_store.py`) | stdlib, `numpy`, `zone_groups`, `mixing_valve`, `valve_store` |
| `zone_learning.py` | `R12-NZONE-LEARNER` | `ADR-R12-034` | `< 700` | `350-450` | `~100` (`coordinator.py`, `fabric_learning.py`) | stdlib, `numpy`, `zone_groups`, `room_history`, `learning_freeze` |
| `zone_solver.py` | `R12-NZONE-SOLVER` | `ADR-R12-033` | `< 600` | `300-450` | `~150` (`optimizer.py`) | stdlib, `numpy`, `scipy` (Stage B hook only), `zone_groups`, `zone_physics` |

- **Net new LOC target:** `~1,000-1,550` (`1,550-2,100` gross minus `~550` retired inline LOC across physics/learner/solver; `< 2,000` net new).
- **Ratchets:** zero raises in `tests/structure_budgets.json` (re-measured at each fixer's merge base; no metric counts pinned here). `import_cycle_modules` and `unloaded_package_imports` stay non-worsening. `card_clone_copies` and `card_rule_copies` stay non-worsening. `untyped_payload_keys` is non-worsening. Duplication metrics remain non-worsening: `dup_pairs` (in `tools/audit/archscore/weights.json`), `archscore.duplication_copies` (in `tests/ci_budgets.json`), and `duplication_copies` / `in_function_copies` (in `tests/structure_budgets.json`).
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

Note: `valve_store.py:24` imports `thermal_model` only under `TYPE_CHECKING`, so `valve_store -> zone_physics -> thermal_model` is strictly acyclic at runtime. `store.py -> zone_groups.py -> const.py` is strictly acyclic at runtime.

---

## 2. Owning Seams and Single-Owner Rule

One owner per concern; no two-owner seams, and no write path into state another module owns:

| Concern | Single owner | Callers (read / delegate only) |
|---|---|---|
| `ZoneGroupSpec`, `ZoneActuationSlot`, K=1/K=2 lossless adapters, slug/payload validation, topology-derived `G[K, K]` | `zone_groups.py` | `entry_config.py`, `store.py`, `services.py`, `config_flow.py`, `assistant.py`, `flow_meter.py`, `modbus_prefill.py`, `zone_physics.py`, `zone_learning.py`, `zone_solver.py`, `topology.py`, `process_plant.py`, `presets.py`, `sensor.py`, `room_source.py` |
| `[B, K, n+1]` air/slab transition integrator, `StepOperators`, legacy `K=2` explicit step | `zone_physics.py` | `thermal_model.py` (`_simulate_step_two_zone`, `simulate_trajectory_batch`), `zone_solver.py`, `slab_seed.py`, `diagnosis.py` |
| Compressor electrical power `P_elec -> (COP, Q_hp)` and K-circuit store/valve draw split `Q_group[B, K, n]` | `valve_store.py` (with `thermal_model.py` COP law) | `zone_physics.py`, `thermal_model.py`, `process_plant.py` |
| Per-group UA ratio fitting from `FabricInterval`, room-to-group identifiability & collinearity diagnostics from `room_history.History` | `zone_learning.py` | `fabric_learning.py`, `sysid.py`, `learner_progress.py`, `coordinator.py` (group 1 of 2), `diagnostics.py` |
| `[B, K, n]` comfort cost, terminal cost, stored energy, thermostat demand, settlement, Round 13 adjoint/QP hooks | `zone_solver.py` | `optimizer.py`, `rooms.py`, `ledger.py` |
| Typed `ZoneView` / `ZonesView` payload contract | `payload.py` | `coordinator.py` (group 2 of 2), `sensor.py`, `diagnostics.py`, `battery.py`, `pump_schedule.py` |
| Single static HA device, alias sensors, conditional `K >= 3` sensors | `sensor.py` | Home Assistant platform setup |
| Cycle wiring & actuation target parameterization (`early_cutoff.py`, `pump_arbiter.py`, `off_restore.py`) | Each respective module; `coordinator.py` only wires | Stage A writes exclusively to the heat pump |

---

## 3. Data Shapes, Contracts, and Mathematics

### 3.1 `ZoneGroupSpec` and `ZoneActuationSlot` (`zone_groups.py`, `ADR-R12-032`)

```python
GROUP_ID_PATTERN = r"^[a-z0-9][a-z0-9_-]{0,31}$"
GROUP_ID_RE = re.compile(GROUP_ID_PATTERN)

def is_valid_group_id(value: object) -> bool:
    return isinstance(value, str) and GROUP_ID_RE.fullmatch(value) is not None

@dataclass(frozen=True, slots=True)
class ZoneActuationSlot:
    """Schema-reserved Round 13 Stage B binding. Hidden from Stage A forms.
    Persists solely in entry.options / EntryConfig (CONF_ZONE_GROUPS), never in store.DOMAINS."""
    climate_entities: tuple[str, ...] = ()
    valve_entities: tuple[str, ...] = ()
    control_mode: Literal["monitor", "valve", "climate"] = "monitor"
    min_flow_share: float = 0.0  # [0.0, 1.0]

@dataclass(frozen=True, slots=True)
class ZoneGroupSpec:
    group_id: str                           # stable slug matching GROUP_ID_PATTERN
    label: str                              # free text; redacted via "label" in diagnostics.TO_REDACT
    rooms: tuple[str, ...] = ()             # entity_ids from CONF_ROOM_TEMPERATURE_ENTITIES
    thermal_mass_kwh_per_k: float = 2.0     # C_k > 0
    ua_share: float = 1.0                   # >= 0, normalized across K
    emitter_share: float = 1.0              # >= 0, normalized across K
    emitter_kind: Literal["direct", "slab"] = "direct"
    slab_mass_kwh_per_k: float = 0.0        # C_{s,k} > 0 iff emitter_kind == "slab"
    slab_transfer_kw_per_k: float = 0.0     # k_{s,k} > 0 iff emitter_kind == "slab"
    bypasses_valve: bool = False            # True => circuit drinks raw tank water (top_k = math.inf)
    solar_share: float = 1.0                # >= 0, normalized across K
    area_share: float = 1.0                 # > 0, normalized across K
    exposure_factor: float = 1.0            # wind/rain exposure multiplier (legacy lower = 0.5)
    sensor_entity: str | None = None        # optional dedicated group temperature entity
    comfort_day_c: float | None = None
    comfort_night_c: float | None = None
    comfort_min_c: float | None = None
    comfort_max_c: float | None = None
    adjacency: tuple[tuple[str, float], ...] = ()  # (peer_group_id, declared conductance kW/K >= 0)
    actuation_slot: ZoneActuationSlot | None = None  # hidden in Stage A; lossless in entry.options
```

Invariants:
- `1 <= len(groups) <= ZONE_GROUPS_MAX` (`32`). Total distinct `rooms` across all groups `<= 32`; each room entity belongs to at most one group.
- `emitter_kind` and `bypasses_valve` are orthogonal: `emitter_kind` chooses the heated thermal node (`T_air[k]` for `"direct"`, `T_slab[k]` for `"slab"`), whereas `bypasses_valve` chooses whether the circuit bypasses the mixing-valve curve cap (`top_k = math.inf`, matching `thermal_model.py:428-436` and `valve_store.py:289` where `TOPOLOGY_VALVE_UPPER_DIRECT_SLAB` bypasses the **slab** circuit).
- Mutual exclusion with two-tank and series lift: mirroring `thermal_model.py:433-436` and `valve_store.py:510-514`, `validate_zone_groups_payload` and `topology_layout_valid` reject configurations where `any(g.bypasses_valve for g in groups)` is true together with `wood_tank_configured` (`two_tank_modelled`). `source_lifts` returns `False` when either `two_tank` or `any(g.bypasses_valve for g in groups)` is true.
- **Stage B zero-migration:** `len(rooms) == 1` is first-class in Stage A; Round 13 splits groups into one group per room without changing `EntryConfig`, `entry.options` key names, or `store.DOMAINS`.
- **Stability:** `group_id` is never derived from mutable `label` and never sorted alphabetically (`N-name-sort`); index order `0..K-1` defines matrix row/column order canonically (`N-unordered-tiebreak`).
- **Config key placement and hidden `actuation_slot` (owner ruling 2026-12-21):** `CONF_ZONE_GROUPS` lives in `entry.options` (`entry_config.DATA_ONLY` at `:545` remains `frozenset({"name"})`, so `placed()` at `:548-552` stores it in `entry.options`, with fallback read from `entry.data` via `EntryConfig`). `config_flow.py` wizard and options schemas omit `actuation_slot` entirely. `deserialize_zone_groups` / `serialize_zone_groups` and `EntryConfig` admit and round-trip any existing `actuation_slot` payload without stripping or mutating it. **`actuation_slot` is never stored in `store.DOMAINS`**, which holds only `.storage/` runtime stores (`thermal_learning`, `room_history`, ..., `snapshots`, `debug`, `scenario_offer`).
- **Settings reset contract (`entry_config.py:496-536, 555-566, 609-622`):** `CONF_ZONE_GROUPS` does not end in `_entity`, so without an explicit entry `factory_settings` would drop it and destroy stored `actuation_slot` bindings. Add `const.CONF_ZONE_GROUPS` to `entry_config._WIRING` (hence `FACTORY_KEPT`, alongside `CONF_ROOM_TEMPERATURE_ENTITIES` and `CONF_TOPOLOGY_LAYOUT`) so `factory_settings` and `undo_point`/`undone_settings` preserve `CONF_ZONE_GROUPS` — including `group_id`, `rooms`, `sensor_entity`, `emitter_kind`, `bypasses_valve`, `adjacency`, and `actuation_slot` — verbatim per `ADR-R12-032`.
- **Lossless unmigrated adapters:**
  - `CONF_ZONE_GROUPS` absent and `not two_zone_from_config(config)` -> synthetic `K=1` (`group_id="house"`, `emitter_kind="slab"`, `bypasses_valve=False`, `ThermalParameters.zone_groups=()`, `nzone_active=False`).
  - `CONF_ZONE_GROUPS` absent and `two_zone_from_config(config)` -> synthetic legacy `K=2` (`group_id="upper"` with `emitter_kind="direct"`, `bypasses_valve=False`, `exposure_factor=1.0`; `group_id="lower"` with `emitter_kind="slab"`, `bypasses_valve=p.slab_fed_direct`, `exposure_factor=0.5`; `adjacency=(("lower", inter_zone_transfer),)`; `ThermalParameters.zone_groups=()`, `nzone_active=False`). Stored config keys are untouched.
  - `CONF_ZONE_GROUPS` present (explicit `K=1..32`) -> `ThermalParameters.zone_groups` populated, `nzone_active=True`, selecting the implicit integrator.
- **Persisted runtime store (`store.py`, `DOMAINS["thermal_learning"]` at `:433-452`):**
  - `store.Domain` / `_KINDS` (`store.py:195-257`) currently defines only `real`, `int`, `flag`, `text`, `choice`, `instant`, `day`, `month`; `~` (`store.py:814-815,878`) is only the wildcard map-key trie slot, not a regex validator.
  - Add a `"slug"` kind to `_KINDS` in `store.py` delegating to `zone_groups.is_valid_group_id` (acyclic single source of truth; no `re` duplication in `store.py`).
  - Declare under `DOMAINS["thermal_learning"]`:
    - `"zone_loss_ratios/~": Domain("slug")`, `"zone_loss_ratios/*": Domain("real", c.LOWER_FLOOR_LOSS_RATIO_MIN, c.LOWER_FLOOR_LOSS_RATIO_MAX)` (bound specifically to `LOWER_FLOOR_LOSS_RATIO_MIN..MAX` at `const.py:1691-1692`, not `HOUSE_HEAT_LOSS_SCALE_*`).
    - `"zone_loss_samples/~": Domain("slug")`, `"zone_loss_samples/*": _COUNT`.
    - `"zone_loss_anchors/~": Domain("slug")`, `"zone_loss_anchors/*": Domain("real", _POS, null=True, unread=...)`.
    - `"zone_loss_entities/~": Domain("slug")`, `"zone_loss_entities/*": Domain("text", null=True, unread=...)`.
  - Existing `lower_floor_loss_*` and `heat_loss_zone_entities` keys (`store.py:439-452`) remain readable and synchronized with Zone 1 on legacy `K=2`.
- **`hpo-suggest/1` (`assistant.py`, `assistant_flow.py`):** add optional `zone_groups` proposal field without `actuation_slot`.

### 3.2 Topology-Derived `inter_zone_transfer` (`G[K, K]`)

- `build_inter_zone_matrix(groups: Sequence[ZoneGroupSpec]) -> np.ndarray` returns symmetric `G` of shape `[K, K]` (`dtype=float64`) with `diag(G) == 0.0`, `G[i, j] == G[j, i] >= 0.0`.
- **Explicit input rejection (`ValueError`):** reject any `peer_id` not present in `{g.group_id for g in groups}` (unknown peer), any self-loop (`peer_id == group.group_id`), any duplicate `(group.group_id, peer_id)` entry on the same group, and any conductance `w` where `not math.isfinite(w) or w < 0.0` (negative or non-finite). `validate_zone_groups_payload` invokes the same checks.
- For each validated pair `(peer_id, w)` on group `i`, both `(i, j)` and `(j, i)` receive the symmetric average `0.5 * (w_ij + w_ji)` if declared on both sides, or `w` if declared on one side; undeclared pairs stay `0.0`. For the legacy `K == 2` adapter, `G[0, 1] = G[1, 0] = p.inter_zone_transfer`.
- **Never fitted online:** neither Stage A (`zone_learning.py`) nor Round 13 Stage B updates `G[K, K]`. Passive indoor trajectories under correlated comfort schedules cannot separate cross-conductance from envelope UA (`N-confounded-learner`).

### 3.3 Unconditionally Monotone `K`-State Integrator (`zone_physics.py`, `ADR-R12-033`)

#### Continuous-time system (per horizon step `i`, step duration $\Delta t > 0$)

For $k \in \{0, \dots, K-1\}$, air capacity $C_k > 0$, weather-adjusted envelope loss $U_k \ge 0$, symmetric inter-zone conductance $G_{kj} = G_{jk} \ge 0$ ($G_{kk} = 0$), slab capacity $C_{s,k}$ and conductance $k_{s,k}$ (`0` when `emitter_kind == "direct"`):

$$C_k \frac{dT_{\text{air},k}}{dt} = -U_k (T_{\text{air},k} - T_{\text{out}}) + \sum_{j=0}^{K-1} G_{kj} (T_{\text{air},j} - T_{\text{air},k}) + k_{s,k} (T_{\text{slab},k} - T_{\text{air},k}) + q_{\text{dir},k} + q_{\text{free},k}$$

$$C_{s,k} \frac{dT_{\text{slab},k}}{dt} = -k_{s,k} (T_{\text{slab},k} - T_{\text{air},k}) + q_{\text{slab\_in},k}$$

where $q_{\text{free},k} = q_{\text{solar},k} + q_{\text{int},k} + q_{\text{room},k}$, and per-group delivered heat $Q_{\text{group}}[b, k, i]$ enters $q_{\text{dir},k}$ (`"direct"`) or $q_{\text{slab\_in},k}$ (`"slab"`).

#### Schur-complement implicit Backward Euler (primary Stage A integrator)

With masked denominators `denom = np.where(is_slab, c_slab + dt * k_slab, 1.0)` so `is_slab[k] == False` (`C_{s,k} == 0, k_{s,k} == 0`) never triggers `0/0` `RuntimeWarning` or `NaN`:

$$\alpha_k = \begin{cases} \dfrac{\Delta t \, k_{s,k}}{C_{s,k} + \Delta t \, k_{s,k}} \in [0, 1) & \text{if } \text{is\_slab}_k \\ 0 & \text{otherwise} \end{cases}, \quad k_{s,k}^{\text{eff}} = \begin{cases} \dfrac{k_{s,k} C_{s,k}}{C_{s,k} + \Delta t \, k_{s,k}} \ge 0 & \text{if } \text{is\_slab}_k \\ 0 & \text{otherwise} \end{cases}, \quad \beta_k = \begin{cases} \dfrac{\Delta t}{C_{s,k} + \Delta t \, k_{s,k}} \ge 0 & \text{if } \text{is\_slab}_k \\ 0 & \text{otherwise} \end{cases}$$

Substituting $T_{\text{slab},k}^{+}$ into the air balance produces the $K \times K$ linear system $S_i \, T_{\text{air}}^{+} = r$:

$$(S_i)_{kk} = C_k + \Delta t \left(U_{i,k} + \sum_{j \ne k} G_{kj} + k_{s,k}^{\text{eff}}\right) > 0, \qquad (S_i)_{kj} = -\Delta t \, G_{kj} \le 0 \quad (j \ne k)$$

$$r_k = C_k T_{\text{air},k} + \Delta t \left(U_{i,k} T_{\text{out},i} + k_{s,k}^{\text{eff}} T_{\text{slab},k} + q_{\text{dir},k} + \alpha_k q_{\text{slab\_in},k} + q_{\text{free},k}\right)$$

followed by exact slab back-substitution:

$$T_{\text{slab},k}^{+} = \begin{cases} (1 - \alpha_k) T_{\text{slab},k} + \alpha_k T_{\text{air},k}^{+} + \beta_k q_{\text{slab\_in},k} & \text{if } \text{is\_slab}_k \\ T_{\text{slab},k} & \text{otherwise (inert slot)} \end{cases}$$

**Guaranteed mathematical properties (for all $\Delta t > 0$, $C_k > 0$, $U_k \ge 0$, symmetric $G_{kj} \ge 0$):**
1. **Unconditional monotonicity (M-matrix):** $S_i$ is symmetric positive-definite, $Z$-matrix, and strictly diagonally dominant ($(S_i)_{kk} - \sum_{j \ne k} |(S_i)_{kj}| = C_k + \Delta t (U_{i,k} + k_{s,k}^{\text{eff}}) > 0$). Hence $S_i^{-1} \ge 0$ entrywise, $S_i^{-1}\operatorname{diag}(C) \ge 0$ with row sums $\le 1$, and slab back-substitution is a convex combination plus non-negative heat input. Zero explicit-Euler oscillation or overshoot for arbitrarily small room masses and `K = 1..32`.
2. **Exact discrete energy conservation:** summing over $k$, symmetric $G_{kj}(T_{\text{air},j}^{+} - T_{\text{air},k}^{+})$ cancels identically:
   $$\sum_k C_k (T_{\text{air},k}^{+} - T_{\text{air},k}) + \sum_k C_{s,k} (T_{\text{slab},k}^{+} - T_{\text{slab},k}) = \Delta t \sum_k \left(Q_{\text{group},k} + q_{\text{free},k} - U_{i,k} (T_{\text{air},k}^{+} - T_{\text{out},i})\right)$$
3. **Nonlinear buffer/wood tank decoupled from building stiffness:** behind a throttling mixing valve, the tank (`buffer_tank_temperature`, optional `wood_tank_temperature`) remains governed by `valve_store` energy bounds (`_tank_bounded_draw`, `buffer_max_temp`, `WOOD_TANK_MAX_TEMP`). Note that `thermal_model.py:4246` omits `two_tank_coupling_kw` from `buf_row` stiffness when computing tank sub-steps; in `zone_physics`, when `tanks_coupled(p)` is true, the tank sub-step stiffness guard includes the linearized coupling term alongside `sum_k(ua_k) / c_buf` (matching `valve_store.py:70-73`: `phi * pump_heat_kw / spread` divided by `min(c_buf, C_w)`). When tank stiffness `ratio > EULER_MONOTONE_MAX_RATIO` (`thermal_model.py:156`, `1.0`), only the tank-draw loop sub-steps inside `zone_physics`; the linear building `[B, K]` Schur step runs `n_sub = 1` unconditionally.
4. **RPi-class latency (`D9.md`, `D9-criteria.md`):** $S_i$ depends only on `(C, U_i, G, k_s^eff, dt)` — never on batch row `b` or power `P_elec`. Pre-factoring dense `s_inv[i]` once per horizon step (outside the `B` batch axis):
   - Memory at `K=32, n=96`: `s_inv` is `96 * 32 * 32 * 8 B` (`768 KiB`), well below `D9-criteria.md` B5 (`32 MB` `rss_attrib_mb`).
   - Step rollout work at `B=97, K=32, n=96`: `96` BLAS matmuls `[97, 32] @ [32, 32]` (`~9.5M` multiply-adds total per gradient batch; zero Python loops over `K`). Pre-measurement Pi scaling uses `D9-criteria.md`'s assumed `F = 5` (to be measured, not asserted, in `R12-NZONE-PHYSICS` Step 6).

#### Separation of Compressor Law `P_elec[B, n]` from Heat Allocation `Q_group[B, K, n]`

- **Stage A (`zone_physics` + `valve_store`):**
  1. `thermal_model` / `valve_store` compute compressor COP and thermal output from `P_elec[B, n]`, outdoor temperature, humidity, and tank temperature (plant laws unchanged).
  2. For each circuit `k in 0..K-1`:
     - `zone_temp_k = T_slab[k] if is_slab[k] else T_air[k]` (matching `valve_store.py:288-290`).
     - `top_k = math.inf if bypasses_valve[k] else flow_set` (matching `valve_store.py:289` and `thermal_model.py:2353`, where `min(supply_temp, math.inf) == supply_temp`).
     - **Unthrottled:** `Q_group[b, k, i] = emitter_share[k] * thermal_power`.
     - **Throttled (single tank):** `q_raw_k = max(0.0, ua_k * (min(T_buf, top_k) - zone_temp_k)) * emitter_factor`, summed left-to-right via `_circuit_total` (`valve_store.py:517-524`), bounded by `_tank_bounded_draw` above `floor_temp = min(zone_temp_k)`, and scaled proportionally when `drawn > delivered` (or zeroed when `delivered <= 0.0`).
     - **Throttled (`TOPOLOGY_TWO_TANK_4WAY`, `#4333` `13ff53f9b9`):** `bypasses_valve` is excluded by validity predicate (`thermal_model.py:433-436`), so every circuit sees `t_mix = min(max(T_w, T_buf), flow_set)` (`thermal_model.py:2336-2341`). Using `floor_temp = min(zone_temp_k)`, `drawn = _circuit_total(q_raw_k)`, and `w = wood_share(T_w, T_buf, flow_set, floor_temp)` (`thermal_model.py:2811`, batch twin `_wood_share_vec` at `:2874`):
       - `avail_wood = ext - q_wood_loss + C_w * max(0.0, T_w - floor_temp) / max(dt_hours, 1e-6)`
       - `avail_hp = thermal_power - q_buf_loss + c_buf * max(0.0, T_buf - floor_temp) / max(dt_hours, 1e-6)`
       - `wood_draw = min(w * drawn, max(avail_wood, 0.0))`
       - `hp_draw = min(drawn - wood_draw, max(avail_hp, 0.0))`
       - `delivered = wood_draw + hp_draw` (division, never `* (1/dt)`, matching `thermal_model.py:2378-2392`); if `drawn > delivered > 0.0`, scale every `q_raw_k` by `delivered / drawn`, else zero when `delivered <= 0.0`.
       - When `tanks_coupled(p)` is true, `q_x = two_tank_coupling_kw(p, pump_heat_kw, T_buf, T_w, (c_buf, C_w), dt_hours)` (`valve_store.py:99-110`) enters `_two_tank_rates` (`thermal_model.py:2523-2543`) with `delivered` substituting for `q_rad + q_floor`, preserving `_step_wood_refused`, `_step_wood_draw_kw`, `_step_wood_loss_kw`, and `_step_buffer_refused` accounting (`thermal_model.py:3929-3974`).
     - **Hybrid series source:** when `source_active(source)` and `source_lifts(p, True, two_tank_active(p, state))` (generalized to `throttled and not (two_tank or any(g.bypasses_valve for g in groups))`, matching `valve_store.py:510-514`), `series_lift` (`valve_store.py:527`) splits each of the `K` `(q_raw_k, zone_temp_k)` circuits between store and source.
     - Invariant: `sum_k Q_group[b, k, i] == Q_delivered[b, i]`.
- **Round 13 Stage B:** `Q_group[B, K, n]` becomes the per-room valve/setpoint allocation decision (`0 <= Q_group <= Q_cap`, `sum_k Q_group <= Q_delivered`) without modifying COP, `P_elec`, or `StepOperators`.

#### Linear Operator & Analytic Adjoint Interface (Round 13 Stage B Boundary)

```python
@dataclass(frozen=True, slots=True)
class StepOperators:
    """Pre-factored per-step linear operators for x_{i+1} = A_i x_i + B_i q_i + d_i.
    x_i stacks [T_air (K), T_slab (K)] -> shape [2K]."""
    s_inv: np.ndarray        # [n, K, K], dense SPD M-matrix inverse S_i^{-1}
    alpha: np.ndarray        # [K], 0.0 where not is_slab
    k_slab_eff: np.ndarray   # [K], 0.0 where not is_slab
    beta: np.ndarray         # [K], 0.0 where not is_slab
    c_air: np.ndarray        # [K]
    u_eff: np.ndarray        # [n, K], weather-adjusted U_{i,k}
    is_slab: np.ndarray      # [K] bool
    dt_hours: float

    def step_matrices(
        self, i: int, t_out_i: float, q_free_i: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Materialize (A_i [2K, 2K], B_i [2K, K], d_i [2K]) for step i."""
        # M_aa = s_inv[i] @ diag(c_air), M_as = dt * s_inv[i] @ diag(k_slab_eff)
        # m_air = where(is_slab, alpha, 1.0); M_aq = dt * s_inv[i] @ diag(m_air)
        # d_a = dt * (s_inv[i] @ (u_eff[i] * t_out_i + q_free_i))  # q_free_i shape [K]
        # A_i = [[M_aa, M_as], [diag(alpha) @ M_aa, diag(1 - alpha) + diag(alpha) @ M_as]]
        # B_i = [[M_aq], [diag(alpha) @ M_aq + diag(beta * is_slab)]]
        # d_i = concat([d_a, alpha * d_a])
```

`zone_solver.py` exposes:
- `adjoint_q_gradients(ops: StepOperators, dJ_dx: np.ndarray) -> np.ndarray`:
  - `dJ_dx` shape is `[n + 1, 2K]` (`float64`, single trajectory) -> returns `dJ_dq` of shape `[n, K]`; optional batched input `[B, n + 1, 2K]` -> returns `[B, n, K]` (reusing step-invariant `A_i, B_i` across axis `B`).
  - Terminal initialization: `lam = dJ_dx[..., n, :].copy()`.
  - Backward sweep for `i = n - 1` down to `0`: `dJ_dq[..., i, :] = lam @ B_i`; `lam = lam @ A_i + dJ_dx[..., i, :]` (equivalent to `B_i.T @ lam[i + 1]` and `A_i.T @ lam[i + 1] + dJ_dx[i]` for unbatched vectors).
  - **Complexity:** **`O(K^2 n)`** per trajectory (`O(B K^2 n)` batched) because dense `s_inv` (`[n, K, K]`) is the inverse of an irreducible SPD M-matrix and has 100% fill-in even when `G` is sparse. At `K <= 32, n = 96`, dense BLAS costs `~9.8e4` multiply-adds per trajectory sweep (eliminating `O(K^3 n^2)` black-box `K*n` finite-difference L-BFGS-B rollouts). Sparse Cholesky/LU factorization would only be warranted if `K` exceeds `ROOMS_MAX = 32`.
- `allocate_group_heat_qp(q_total_kw, q_caps_kw, marginal_value_per_kw, min_flow_shares) -> np.ndarray`: Stage B Protocol/entry point (raises `NotImplementedError` while inactive in Stage A; Round 13 `R13-PER-ROOM-SOLVER-ALLOC` implements the convex QP/LP allocation).

#### `ThermalParameters` Declarations and Bitwise Parity Dispatch (`thermal_model.py`, Null Control)

- Declare on `ThermalParameters` (`thermal_model.py:199`, populated in `from_config` at `:1057`):
  - `zone_groups: tuple[ZoneGroupSpec, ...] = ()` (empty `()` for unmigrated legacy `K=1` / `K=2` entries; immutable tuple so `_layout_cache` key hashing stays valid).
  - `zone_loss_ratios: tuple[float, ...] = ()` (aligned to `zone_groups` index `0..K-1`, defaulting to `(1.0,) * len(zone_groups)`, updated via `replace(...)`).
  - `@property def nzone_active(self) -> bool: return bool(self.zone_groups)` — single dispatch flag across `thermal_model.py`, `valve_store.py`, `optimizer.py`, `slab_seed.py`, `diagnosis.py`, `battery.py`, `flow_meter.py`, and `modbus_prefill.py`.
  - `clamp()` (`thermal_model.py:251`) enforces `THERMAL_MASS_FLOOR` on each `g.thermal_mass_kwh_per_k` (and `g.slab_mass_kwh_per_k` when `g.emitter_kind == "slab"`).
- Dispatch:
  - `not p.two_zone_enabled and not p.nzone_active` (`K=1` legacy): existing `_simulate_step_single` (`thermal_model.py:3736`) and single-zone branch of `simulate_trajectory_batch` (`thermal_model.py:4616-4659`) untouched -> bitwise identical.
  - `p.two_zone_enabled and not p.nzone_active` (`K=2` legacy ungrouped): `_simulate_step_two_zone` (`thermal_model.py:3830`) delegates its body to `zone_physics.step_legacy_two_zone(...)` preserving exact original operation order (division, never reciprocal multiplication, matching `_valve_two_zone_delivery` at `:2304`, `_valve_two_zone_batch` at `:2420`, `_two_zone_rates` at `:4158`, `_substeps_and_loss` at `:4197`) -> bitwise identical.
  - `p.nzone_active` (`CONF_ZONE_GROUPS` configured, `K=1..32`): dispatches to `zone_physics.step_implicit_nzone` / `simulate_nzone_batch`.
- `ThermalState` (`thermal_model.py:2046`) gains two optional trailing fields defaulting to `None`: `zone_temperatures: tuple[float, ...] | None = None` and `zone_slab_temperatures: tuple[float, ...] | None = None`. Legacy `K=1`/`K=2` leave both `None`.

### 3.4 Generalized K-Circuit `valve_store.py`, `topology.py`, `process_plant.py`, `presets.py`, `slab_seed.py`, `diagnosis.py`

- **`valve_store.py`:** keep `single_valve_rates` (`:219`), `valve_hold_temperature` (`:299`), `valve_top_draw` (`:323`), `valve_top_equilibrium` (`:335`), `valve_charge_demand` (`:375`), `series_lift` (`:527`), and `metered_step` (`:677`) intact for legacy parity; add K-circuit helpers `nzone_uas(groups, p)`, `nzone_draw_circuits(groups, p, state, flow_set)` returning `list[tuple[float, float, float]]` of `(ua_k, math.inf if g.bypasses_valve else flow_set, T_slab[k] if g.emitter_kind == "slab" else T_air[k])`, `nzone_flow_set(groups, p, ...)` (weighted steady-state curve over `K` groups generalizing `:179-192`), and `nzone_valve_delivery(...)` reusing `series_lift`, `wood_share`, and `two_tank_coupling_kw`. Generalize `valve_top_equilibrium` from `3x3` to the `(K + K_slab) x (K + K_slab)` linear solve over `StepOperators` / affine rates when `nzone_active`. Update `source_lifts` (`:510-514`) to exclude `any(g.bypasses_valve for g in groups)` alongside `two_tank`.
- **`topology.py`:** `layout_edges` (`:929`) keeps legacy `"upper_zone"` / `"lower_zone"` place names when `not nzone_active`; accepts optional `zone_ids: Sequence[str] | None = None` emitting `("buffer_tank" | "mixing_valve", f"zone_{gid}")` for each group when `nzone_active`. `_zone_emitters` (`:1013`) maps each `zone_{gid}` to its `emitter_kind`.
- **`process_plant.py`:** generalize `_ZONES` (`:50`), `_sink_ports` (`:140`), `_add_parts` (`:219`), `_add_parallel_zone` (`:232`), and `_add_pipes` (`:257`) to accept dynamic zone place names derived from `groups` (one supply/return tee when `fed[src] > 1`). Single-zone and legacy two-zone outputs stay byte-identical.
- **`presets.py`:** add `derive_zone_groups(preset, groups_layout)` distributing `fast_mass`, `slow_mass`, `loss`, `slab_mass`, and `slab_transfer` across `K` groups by `area_share` and `emitter_kind`, guaranteeing mass and UA sums equal the building total (zero double-counting of structural slow mass, preserving issue `#93` crawlspace subtraction). Legacy `derive(preset)` (`:176`) unchanged.
- **`slab_seed.py` (`:143`):** when `params.nzone_active` and `state.zone_temperatures is not None`, use the mean `state.zone_temperatures[k]` over groups with `emitter_kind == "slab"` (falling back to `state.room_temperature` if none); legacy `K=1`/`K=2` unchanged.
- **`diagnosis.py` (`:70-71`):** return `float(after.zone_temperatures[0])` when `model.params.nzone_active and after.zone_temperatures is not None`; legacy `K=1`/`K=2` unchanged.

### 3.5 Learner, Identifiability Diagnostics, and `coordinator.py` Touchpoints (`ADR-R12-034`)

`zone_learning.py` separates online UA-ratio fitting from ring-based identifiability diagnostics so `room_history.History` (`ROOM_FIELDS = ("t", "target", "call")`, `HOUSE_FIELDS = ("outdoor", "return", "power", "space")` at `room_history.py:39-45`) and `store.DOMAINS["room_history"]` (`store.py:715-721`) require **zero schema changes**:

1. **Online per-cycle UA-ratio fitting (`zone_learning.step_group_learners`):**
   - Takes `FabricInterval` (`coordinator.py:1116-1130`, supplying `ThermalState` including `outdoor_temperature`, `solar_radiation`, `zone_temperatures`, `dt_h`, `power`), weather (`wind_speed`, `precipitation`), `heat_kw`, `learning_freeze` facts, `groups`, and `identifiability` verdicts — matching `_async_learn_lower_floor_loss` (`coordinator.py:5840-5921`).
   - `house_heat_loss_scale` remains the overall level fitted on Zone 0 (`const.py:1678-1685`); `zone_loss_ratios[gid]` fits the relative split for each group `k >= 1` (legacy `K=2` keeps Zone 1 synchronized with `lower_floor_loss_ratio`).
   - Dark gate (`is_sunlit_interval(previous_state.solar_radiation)` at `coordinator.py:5881`), `delta_t >= HOUSE_LOSS_MIN_DELTA`, and weather-adjusted replay come from `FabricInterval.state` (never from `room_history.History`).
   - Every group update is gated on:
     - real `sensor_entity` configured (including when `group.rooms == ()`; absent -> ratio stays at prior `1.0`);
     - `learning_freeze` clean (dark gate, space-only heat, away, defrost, external heat, room unread);
     - when `group.rooms` has mapped columns in `room_history.History`, that group's identifiability verdict is `"separable"` (`|r| < COLLINEAR_R` and `t >= MIN_T` and `pairs >= MIN_PAIRS`); when `group.rooms == ()` with a dedicated `sensor_entity` (outside `CONF_ROOM_TEMPERATURE_ENTITIES`, matching legacy `K=2`), collinearity is unobservable and the learner uses the `FabricInterval` + `learning_freeze` + dark-gate checks alone.
   - Changing one group's `sensor_entity` updates `zone_loss_entities[gid]` and voids only that group's anchor/samples.
2. **Room-to-group identifiability aggregation (`zone_learning.group_identifiability_report`):**
   - Leaves `room_history.identifiability_report(history)` (`room_history.py:369-378`) unchanged for existing per-room consumers.
   - Reuses `room_history`'s thresholds (`COLLINEAR_R = 0.9` at `:57`, `MIN_T = 3.0` at `:59`, `MIN_PAIRS = 144` at `:50`, `CALLING_SHARE`, `NEVER_FRACTION`, `ALWAYS_FRACTION`) and helpers (`_correlations`, `_step_pairs`, `_fit`, `_call_fractions`, `_scaled`, exposed cleanly without duplication, `N-duplicated-rule`).
   - For each `g` in `groups` (sequence order `0..K-1`, `N-unordered-tiebreak`):
     - If `g.rooms == ()` or no room in `g.rooms` appears in `history.rooms`: emit `verdict: "no_rooms"` (if `g.rooms == ()`) or `"no_history"`, `identifiability_source: "sensor_only" if g.sensor_entity else "none"`, `pairs: 0`, `call_share: None`, `max_collinear_r: None`, `collinear_with: None`, `a_per_h: None`, `b_k_per_h: None`, `t: None`.
     - Otherwise, aggregate across `mapped = [r for r in g.rooms if r in history.rooms]` per half-hour row `i`: `t_group[i]` = mean of non-`None` room `"t"` readings, `call_group[i]` = mean of non-`None` room `"call"` fractions; `call_share` = mean of non-NaN `call_group` (continuous duty `0..1`), while `calling_fraction` (share of periods `>= CALLING_SHARE / FULL_SHARE`) drives `NEVER_FRACTION`/`ALWAYS_FRACTION`.
     - Compute the group-level correlation matrix `R_group` across mapped groups' `call_group` vectors: `max_collinear_r` = max finite off-diagonal `R_group[k, j]` (`None` if `< 2` mapped groups), `collinear_with` = `group_id` reaching `max_collinear_r` when `>= COLLINEAR_R` else `None`.
     - Run step-pair regression `[outdoor - t_group, call_group, 1] -> dT/dt` for `a_per_h`, `b_k_per_h`, `t`, `pairs`, emitting existing verdict codes (`"no_action"`, `"short_history"`, `"never_calling"`, `"always_calling"`, `"collinear"`, `"no_response"`, `"separable"`).
     - Emit top-level `collinear_pairs`: list of `{"a": gid_a, "b": gid_b, "r": round(r, 3)}` for `k < j` with `r >= 0.7`, sorted descending by `r` (tie-break by `(k, j)`), capped at 32 pairs.
3. **Sibling learner modules (`R12-NZONE-LEARNER`):**
   - `fabric_learning.py` (`:109`, `:269`) and `sysid.py` (`:1311`, `:1874`, `:1900`, etc.) generalize re-anchoring and multi-zone refusal/arming predicates from `two_zone_enabled` to `K` groups (retaining legacy `K=2` re-anchor semantics).
   - `learner_progress.py` (`:47`): keep `SNAPSHOT_COUNT_PATHS["lower"] = ("lower_floor_loss_samples",)` for legacy `K=2` snapshots and add optional per-group lookup reading `("zone_loss_samples", gid)` from the `thermal_learning` snapshot payload (matching `coordinator.py:4753-4767`).
4. **Diagnostics & redaction (`diagnostics.py`):**
   - Add **`"label"`** to `TO_REDACT` (`diagnostics.py:116`, currently `{CONF_TIBBER_TOKEN, CONF_NAME, *LOCATION_KEYS, *AWAY_ENTITY_KEYS}`; `"label"` has zero collisions in `diagnostics.py`). Do **not** wrap labels in a `{"zone_labels": {group_id: label}}` dict, because `_private_values` (`diagnostics.py:143-156`) recurses with inner `group_id` keys as `under` and would not collect inner strings for global scrubbing by `_without_values` (`diagnostics.py:159-170`).
   - Emit `zone_identifiability` as a list of per-group records carrying `"group_id"`, `"label": g.label`, `"verdict"`, `"identifiability_source"`, `"a_per_h"`, `"b_k_per_h"`, `"t"`, `"pairs"`, `"call_share"`, `"max_collinear_r"`, `"collinear_with"`, plus top-level `"collinear_pairs"` (capped at 32). Every `entry.options[CONF_ZONE_GROUPS]` entry also stores its label under `"label"`, so both `async_redact_data` (`:180`) and `_private_values` scrub every free-text label at any depth. Diagnostics JSON is export-only (never recorded in HA recorder).
5. **`coordinator.py` touchpoints — strictly 2 groups, sequential:**
   1. `R12-NZONE-LEARNER` (1 of 2): retires `_async_learn_lower_floor_loss` (`coordinator.py:5840-5921`) into `zone_learning.py` and delegates learning ticks + `store` load/save keys -> strict reduction in `coordinator.py` LOC and `coord_footprint`.
   2. `R12-NZONE-CYCLE-SURFACE` (2 of 2, `after: ["R12-NZONE-LEARNER", ...]`): wires `payload.ZonesView`, `zone_groups` reads, `early_cutoff.py`, `room_source.py`, `battery.py`, `pump_schedule.py`, and `diagnostics.py` through pure helpers -> `coord_footprint` delta `<= 0`.
   - No other `R12-NZONE-*` group touches `coordinator.py`.

### 3.6 Solver, Payload, Entities, Actuation Parameterization, Config Flow, Card

- **`zone_solver.py` + `optimizer.py` + `rooms.py` + `ledger.py` (`R12-NZONE-SOLVER`):**
  - Vectorized `[B, K, n]` `_comfort_terms_batch` (replaces `:3825` two-zone branch when `nzone_active`, keeping `row_sums` exact order on legacy `K=1`/`K=2`), `_terminal_cost` / `_terminal_cost_batch` (`:3978`, `:4118`), `_stored_thermal_energy` (`:6592`), `_thermostat_demand` (`:1247`, `:1312`), `_settlement_schedule` (`:885`).
  - `OptimizationResult` (`optimizer.py:2719`) adds `zone_trajectories: dict[str, list[float]] = field(default_factory=dict)`. Legacy `upper_temp_trajectory` / `lower_temp_trajectory` remain populated identically for `K=2`.
  - `rooms.py` (`:94,102,104,108,110,127,133,143,147,151,155,157,256,269`): unblock `CONF_ROOM_LIFT_ENABLED` on multi-zone houses using per-group room readings and per-group comfort bounds / margins (legacy ungrouped `K=2` without `CONF_ZONE_GROUPS` preserves existing gate behavior unless Stage A groups are configured).
  - `ledger.py` (`:84`): `REFERENCE_BASIS = 5` unchanged for legacy `K=1`/`K=2`.
- **`payload.py`, `battery.py`, `pump_schedule.py` (`R12-NZONE-CYCLE-SURFACE`):**
  - `payload.py`: declare `ZoneView` and `ZonesView` `TypedDict(..., total=False)` (`group_id`, `label`, `temperature`, `target_c`, `emitter_kind`, `area_share`, `ua_ratio`, `loss_samples`, `identifiability_code`, `call_share`). Do not record unbounded `K`-length trajectory arrays in entity attributes (keep recorded entity attributes `<= 16,384 B`, `D9-criteria.md` B6).
  - `battery.py` (`:247-269`): when `params.nzone_active`, emit one `StorageComponent` per `ZoneGroupSpec` using `g.thermal_mass_kwh_per_k`, `state.zone_temperatures[k]`, group comfort bounds (falling back to house `comfort_min`/`comfort_max`), and `u_base_k * loss_scale * ratio_k` (replacing `upper_floor_thermal_mass`, `lower_floor_thermal_mass`, `upper_floor_heat_loss`, `lower_floor_heat_loss_learned` only when `nzone_active`).
  - `pump_schedule.py` (`:81-86`): `zone_temps` appends `state.zone_temperatures` when populated (else legacy `[room, upper, lower]` / `[room]`).
- **`sensor.py` (`R12-NZONE-CYCLE-SURFACE`):**
  - Preserve `UpperFloorTempSensor` (`:1097`, `_attr_entity_registry_enabled_default = False`, `unique_id` suffix `"upper_floor_temp"`) and `LowerFloorTempSensor` (`:1146`, `_ConfiguredInputMixin` from `entity.py:470-489` imported at `sensor.py:51`, `_input_slots = (CONF_LOWER_FLOOR_TEMP_ENTITY,)` at `:1166`, `unique_id` suffix `"lower_floor_temp"`) as Zone 0 and Zone 1 aliases.
  - When `nzone_active` and `K >= 3`, register `ZoneGroupTempSensor` for **all `K` groups** (`groups[0:]`, so custom/renamed `groups[0]`/`groups[1]` IDs never lack a canonical entity on Stage B splits) with `unique_id` suffix `f"zone_group_{group_id}_temp"`. (Explicit `K = 2` keeps using `Upper`/`Lower` aliases with zero new entities.)
  - **Enabled default and `sensor_entity is None`:** matching owner ruling 2026-12-21 and `ConfiguredInputMixin` (`entity.py:483-489`):
    - `entity_registry_enabled_default = (3 <= K <= 4) and (group.sensor_entity is not None)` (`True` for Stage A `3 <= K <= 4` when a dedicated sensor is configured; `False` when `K > 4` / Stage B or when `group.sensor_entity is None`).
    - `available = bool(super().available and group.sensor_entity is not None and reading_ok)` — returns unavailable rather than substituting another zone's reading.
    - Every entity declares `device_class=TEMPERATURE`, `state_class=MEASUREMENT`, `native_unit_of_measurement=CELSIUS` (`N-entity-metadata` clean), and attaches to the entry's **single static HA service device** (`README.md:330-333`).
- **`early_cutoff.py`, `room_source.py`, `pump_arbiter.py`, `off_restore.py` (`R12-NZONE-CYCLE-SURFACE`):**
  - `early_cutoff.py:294`: generalize `_second_zone_cold` to check all active groups against each group's own comfort target (holding with `"zone_cold"` when any active group is cold).
  - `room_source.py:350`: generalize `_zone_weights` to map `zone` (`"upper"`, `"lower"`, `"both"`, or `group_id`) across `K` groups using `area_share` fallback.
  - Parameterize actuation target descriptors in `pump_arbiter.py`, `off_restore.py`, and `early_cutoff.py` with `target_id: str = "heat_pump"` (default `"heat_pump"`, sole active writer in Stage A), keeping unload-restore and hold guarantees (`ADR-R12-008`, `N-unload-return`) intact when Round 13 attaches per-room `climate` / valve entities.
- **`config_flow.py`, `assistant.py`, `assistant_flow.py`, `flow_meter.py`, `modbus_prefill.py`, `strings.json`, `translations/*.json` (`R12-NZONE-CONFIG-FLOW`):**
  - Keep the 1-zone / 2-zone quick toggle unchanged; add indexed zone-group editor (rooms, `emitter_kind`, `bypasses_valve` when single-tank throttling, `area_share` / `ua_share`, `sensor_entity`, optional comfort bounds, adjacency pairs). **Keep `actuation_slot` hidden from Stage A wizard and options forms** (owner ruling 2026-12-21).
  - `config_flow.py:2406,3769` (`flow_target_needs_two_zone`) and `modbus_prefill.py:253`: accept `params.two_zone_enabled or (params.nzone_active and len(params.zone_groups) > 1)`.
  - `flow_meter.py:235` (`house_probe_suggestions`): return `None` for floor return when `params.two_zone_enabled or (params.nzone_active and len(params.zone_groups) > 1)`. `flow_meter.py:254` (`house_meter_refusal`): refuse when `(params.two_zone_enabled and params.slab_fed_direct) or any(g.bypasses_valve for g in params.zone_groups)`.
  - Re-record `tests/golden/config_flow.json`. Update `strings.json` and all 6 locales (`da`, `de`, `en`, `fi`, `nb`, `sv`).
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
  C->>ZL: step_group_learners(interval, weather, heat_kw, history, groups, freeze_facts)
  ZL-->>C: updated zone_loss_ratios + group_identifiability_report
  C->>OPT: optimize(state, weather, groups)
  OPT->>TM: simulate_trajectory_batch(P_elec[B,n], ...)
  TM->>ZP: build_step_operators(G, C, U, dt) & simulate_nzone_batch(Q_group[B,K,n])
  ZP-->>TM: T_air[B,K,n+1], T_slab[B,K,n+1], tank trajectories
  TM-->>OPT: trajectory dict
  OPT->>ZS: comfort_terms_batch / terminal_cost / settlement
  ZS-->>OPT: costs + OptimizationResult.zone_trajectories
  OPT-->>C: OptimizationResult
  C->>PAY: typed ZonesView + redacted zone_identifiability (label in TO_REDACT)
```

---

## 4. Alternatives Rejected (Code and Math Reasons)

| Alternative | Reason rejected |
|---|---|
| Adaptive explicit-Euler sub-stepping for `K=4..32` | Small single-room masses coupled through doorways make `h * a_ii > 1.0`, forcing dozens of sub-steps per 15-min slot across `B=97` batch rows and violating `D9` Pi CPU budget (`B1`). Schur-complement BE runs `n_sub = 1` unconditionally on air/slab. |
| `scipy.linalg.expm` on `2K x 2K` generator `M` | At `K=32`, `64 x 64` Padé scaling-and-squaring costs substantially more per step factor than a `32 x 32` SPD solve, while BE already provides unconditional M-matrix positivity, exact discrete energy conservation, and rational `(A_step, B_step)` operators. |
| Black-box `K * n` finite-difference L-BFGS-B in Round 13 | Needs `O(K * n)` trajectory evaluations per gradient (`O(K^3 n^2)` total vs `O(K^2 n)` dense Schur-complement analytic adjoint). |
| Sparse Cholesky/LU factors for `S_i` in Stage A | At `K <= 32, n = 96`, dense `s_inv` is `768 KiB` and runs `96` BLAS matmuls (`O(K^2 n)` reverse sweep), avoiding Python/CSR sparse triangular solve overhead below `ROOMS_MAX = 32`. |
| Online ridge-fitted `[K, K]` `inter_zone_transfer` | Correlated zone schedules confound cross-conductance against envelope UA and solar aperture (`N-confounded-learner`). |
| Extend `room_history.History` / `store.DOMAINS["room_history"]` for UA fitting | Adds solar, wind, precipitation, and unmapped `sensor_entity` columns to a fixed 14-day ring store even though `FabricInterval` already carries full `ThermalState` and dark-gate inputs. |
| Store `actuation_slot` in `store.DOMAINS` | `store.DOMAINS` holds only `.storage/` runtime stores; config/options belong in `entry.options` / `EntryConfig` (`FACTORY_KEPT`). |
| Fixed `zone_1..zone_4` option keys | Capped below `ROOMS_MAX = 32` and requires a breaking migration when Round 13 sets `1 room = 1 group`. |
| Per-zone or per-room HA devices | Violates the integration's single static service device contract (`README.md:330-333`). |
| Direct `.const` imports in `services.py` | `services.py` already sits at `CONST_FANOUT_LIMIT` (`50`, `tests/structure.py:277`); any extra `.const` import trips `const_modules_over_50`. |
| Merge N-Zone into `R12-SEAM-plant-laws` / `R12-SEAM-solver-objective` | Mixes intake defect fixes with `K`-zone generalization, obscures null controls, and creates XL pull requests. |
| Keep `_async_learn_lower_floor_loss` in `coordinator.py` | Grows `coordinator.py` and `coord_footprint`, creating two owners of zone UA learning. |

---

## 5. Sibling-Site Census and D12 Setup Matrix

Primary command on `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:
`grep -rn "upper_floor\|lower_floor\|inter_zone\|two_zone_enabled" custom_components/heatpump_optimizer/ | cut -d: -f1 | sort | uniq -c | sort -rn`

All **40** matching files have exactly one owning group (except `coordinator.py`, explicitly sequenced across 2 groups):

| File(s) (match count) | Single owner group / disposition |
|---|---|
| `entry_config.py` (8), `store.py` (3), `const.py` (12) | `R12-NZONE-SCHEMA` — `CONF_ZONE_GROUPS` in `options` & `_WIRING`/`FACTORY_KEPT`; `_KINDS["slug"]` + `zone_loss_*` in `DOMAINS["thermal_learning"]`; lossless legacy adapters. |
| `thermal_model.py` (68), `valve_store.py` (11), `topology.py` (13), `presets.py` (6), `slab_seed.py` (2), `diagnosis.py` (2) | `R12-NZONE-PHYSICS` — `ThermalParameters.zone_groups`/`nzone_active`; delegate to `zone_physics.py`; K-circuit `bypasses_valve` & `TOPOLOGY_TWO_TANK_4WAY` rules; `slab_seed.py:143` reads slab zone mean; `diagnosis.py:70-71` reads `zone_temperatures[0]`; legacy parity. |
| `optimizer.py` (46) | `R12-NZONE-SOLVER` — delegate `[B, K, n]` costs, settlement, demand, `zone_trajectories` to `zone_solver.py`. |
| `fabric_learning.py` (14), `sysid.py` (27), `learner_progress.py` (1) | `R12-NZONE-LEARNER` — generalize re-anchoring and multi-zone refusal/arming to `K` groups; `learner_progress.py:47` keeps `"lower_floor_loss_samples"` snapshot path and adds per-group `("zone_loss_samples", gid)` lookup. |
| `coordinator.py` (84) | `R12-NZONE-LEARNER` (1 of 2: retire `_async_learn_lower_floor_loss`), then `R12-NZONE-CYCLE-SURFACE` (2 of 2: wire pure helpers). |
| `payload.py` (6), `early_cutoff.py` (2), `room_source.py` (3), `services.py` (6), `services.yaml` (4), `sensor.py` (11), `battery.py` (12), `pump_schedule.py` (1) | `R12-NZONE-CYCLE-SURFACE` — `ZonesView`; multi-group hold; K-group source weights; delegated validation (`services.py` `.const <= 50`); alias + conditional `ZoneGroupTempSensor`; `battery.py:247-269` reads `g.thermal_mass_kwh_per_k`, `zone_temperatures[k]`, and learned loss `u_base_k * loss_scale * ratio_k` (replacing `upper_floor_thermal_mass`, `lower_floor_thermal_mass`, `upper_floor_heat_loss`, `lower_floor_heat_loss_learned` only when `nzone_active`); `pump_schedule.py:81-86` appends `zone_temperatures`. |
| `config_flow.py` (5), `assistant.py` (3), `assistant_flow.py` (1), `flow_meter.py` (2), `modbus_prefill.py` (1), `strings.json` (66), `translations/{da,de,en,fi,nb,sv}.json` (da:66, de:65, en:66, fi:66, nb:66, sv:65) | `R12-NZONE-CONFIG-FLOW` — zone-group editor (`actuation_slot` hidden); `hpo-suggest/1`; `flow_meter.py:235,254` & `modbus_prefill.py:253` accept `nzone_active` / `bypasses_valve`; 6 locales. |
| `www/heatpump-optimizer-card.js` (58) | `R12-NZONE-CARD-DOCS` — dynamic K-zone chart, topology boxes/pipes, learner rows. |
| `climate.py` (9), `binary_sensor.py` (3), `entity.py` (3), `icons.json` (2), `quick_setup.py` (1) | Out of scope for Stage A rewrite: Zone 0 (`upper_floor_temperature`) and Zone 1 (`lower_floor_temperature`) aliases stay populated, and `quick_setup.py` keeps its 1-/2-zone quick toggle intact (`:176` is a docstring). Per-room climate entities belong to Round 13 `R13-PER-ROOM-ACTUATION-CLIMATE`. |

Supplementary `two_zone` check (`comm -13` against primary regex):
- `rooms.py` (14 runtime lines: `:94,102,104,108,110,127,133,143,147,151,155,157,256,269`) -> **`R12-NZONE-SOLVER`**.
- `flow_lift.py:114` and `heat_price.py:45`: comment-only references to `_simulate_step_two_zone` (no runtime branch).

Non-regex hot files also assigned in Section 7: `process_plant.py` (`R12-NZONE-PHYSICS`), `room_history.py` (`R12-NZONE-LEARNER`), `ledger.py` (`R12-NZONE-SOLVER`), `diagnostics.py` / `pump_arbiter.py` / `off_restore.py` (`R12-NZONE-CYCLE-SURFACE`).

### D12 Setup Matrix (null control + optional feature interactions)

| Setup cell (absent / present) | Legacy `K=1` / ungrouped `K=2` (`CONF_ZONE_GROUPS` absent) | Stage A `K=1..32` (`CONF_ZONE_GROUPS` present) |
|---|---|---|
| Buffer (`absent` / `small` / `pass_through` / `store`) | Bitwise identical to `8178ae9f36` | Linear air/slab `n_sub=1`; nonlinear tank energy bound & tank sub-step on small tanks (`< 35 L`) |
| Mixing valve (`none` / throttling / `valve_upper_direct_slab`) | Bitwise identical | Unthrottled splits by `emitter_share`; throttled draws via K-circuit `ua_k` with `bypasses_valve` (orthogonal to `emitter_kind`) setting `top_k = math.inf` |
| Wood tank / two-tank (`absent` / separate / joined coupling `#4333`) | Bitwise identical | Mutually exclusive with `bypasses_valve`; `wood_share(T_w, T_buf, flow_set, min(zone_temp_k))`, per-tank energy bounds, proportional starvation across `K` circuits, and `two_tank_coupling_kw` in `_two_tank_rates` + tank sub-step stiffness guard |
| DHW (`absent` / separate / combi / wood coil) | Bitwise identical | `P_elec` DHW/space split unchanged; space `Q_delivered` feeds `Q_group` |
| Hybrid series source (`absent` / `present`) | Bitwise identical | `source_lifts` refuses `two_tank` or `any(bypasses_valve)`; otherwise `valve_store.series_lift` generalized over `K` circuits, `sum_k (store_k + source_k)` conserved |
| Room heat source (`absent` / `upper` / `lower` / `both` / `group_id`) | Bitwise identical | `room_source._zone_weights` maps to matching group(s) or `area_share` broadcast |
| Group temperature sensor (`absent` / `present`) | Existing `Upper`/`Lower` behaviour unchanged | Sensor present -> eligible for UA learning & `ZoneGroupTempSensor` (`enabled_default=True` for `3 <= K <= 4`, `False` for `K > 4`); absent -> prior UA, sensor disabled/unavailable, no fake reading |
| `CONF_ROOM_TEMPERATURE_ENTITIES` (`absent` / `present`, `<= 32`) | Existing `rooms.py` gate unchanged | Groups reference subset; `len(rooms) == 1` valid; `rooms == ()` with `sensor_entity` emits `"no_rooms"` (`sensor_only`) and fits from `FabricInterval` |
| `actuation_slot` (`None` / pre-seeded dict) | Ignored | Hidden from Stage A forms; persisted in `entry.options`, preserved across save/reload/options edit and `factory_settings` reset (`_WIRING` / `FACTORY_KEPT`) |

### Bugclass Check (`dev/audit/config/bugclasses.json`)

- `N-confounded-learner`: `G[K, K]` never fitted online; UA fit gated on `|r| < 0.9` and `t >= 3.0` whenever `group.rooms` maps into `room_history.History`.
- `N-silent-zero`: invalid/missing `zone_groups` payload raises validation error or falls back explicitly to legacy adapter with logged reason; never silently zeroes masses or drops `actuation_slot`.
- `N-vocabulary-drift`: one canonical `group_id` slug (`zone_groups.is_valid_group_id`), `emitter_kind` (`"direct" | "slab"`), and `bypasses_valve` owned by `zone_groups.py`.
- `N-entry-data-placement`: `CONF_ZONE_GROUPS` placed in `entry.options` (read via `EntryConfig`), kept in `FACTORY_KEPT`.
- `N-entity-metadata`: `ZoneGroupTempSensor` sets `TEMPERATURE`, `MEASUREMENT`, `CELSIUS`.
- `N-leaf-imports-solver`: strict DAG in Section 1; no pure module imports `optimizer` or `coordinator`.
- `N-duplicated-rule`: `zone_learning.py` reuses `room_history.COLLINEAR_R` / `MIN_T` / `MIN_PAIRS`; `store.py` reuses `zone_groups.is_valid_group_id`; `zone_physics.py` reuses `valve_store.series_lift`, `wood_share`, `two_tank_coupling_kw`, and `_tank_bounded_draw`.
- `N-unordered-tiebreak`: matrix row/col index and `collinear_pairs` tie-breaks follow `ZoneGroupSpec` sequence order, never dict/name sort.
- `N-unbounded-retention` / `D9` B4: `room_history` remains a fixed 14-day ring (`HISTORY_LENGTH = 672` at `room_history.py:31`); `diagnostics` `collinear_pairs` capped at top 32.
- `N-unload-return`: `off_restore.py` / `pump_arbiter.py` keep existing release semantics parameterized by `target_id="heat_pump"`.

---

## 6. Evidence Plan by Group and File

| Group | Failing test first | Harness / null control / goldens | Mutation proof targets |
|---|---|---|---|
| `R12-NZONE-SCHEMA` | `tests/validate.py` / `tests/features_inputs.py`: reject `K > 32`, duplicate room, unknown `peer_id`, self-loop, duplicate peer, negative/non-finite `w`, `bypasses_valve` + wood tank; prove `len(rooms) == 1` round-trip, `store.DOMAINS["thermal_learning"]` `_KINDS["slug"]` refusal, and hidden `actuation_slot` survival across `EntryConfig` and `entry_config.factory_settings`. | Null control: absent `CONF_ZONE_GROUPS` produces legacy `K=1`/`K=2` byte-identically. Goldens untouched. Pin `ZONE_GROUPS_MAX == rooms.ROOMS_MAX`. Register `zone_groups.py` in `tests/closures.json`. | `ZONE_GROUPS_MAX` bound, duplicate-room guard, `build_inter_zone_matrix` rejections, `bypasses_valve` + wood exclusion, `_KINDS["slug"]`, `CONF_ZONE_GROUPS` in `_WIRING`. |
| `R12-NZONE-PHYSICS` | `tests/features_model.py`: synthetic stiff `K=32` (`C_air = 0.01 kWh/K`, `G_ij = 5.0 kW/K`, `dt = 0.25 h`) asserts monotonicity, exact energy balance `< 1e-12 kWh`, `S_i` SPD M-matrix, zero `RuntimeWarning` for `emitter_kind="direct"` (`C_s=0, k_s=0`), `bypasses_valve` on slab circuit (`top_k = math.inf`), `TOPOLOGY_TWO_TANK_4WAY` K-circuit `wood_share` + per-tank bounds + `two_tank_coupling_kw` + tank sub-step stiffness, `StepOperators.step_matrices(i, t_out_i, q_free_i)` match, `slab_seed.py` & `diagnosis.py` `nzone_active` reads. | Null control: ALL `tests/golden/*.json` value-bearing fixtures (`winter_two_zone_*.json`, `shoulder_two_zone.json`, `tariff_plus_two_zone.json`, `valve_upper_direct_slab.json`, `wood_two_tank*.json`) stay byte-identical; `claimed_drift.txt` untouched. D9 benchmark (`tests/stress.py` / pinned 1-core BLAS) for `K=1,2,4,8,16,32`, reporting host CPU, `rss_attrib_mb`, and `F = 5` Pi extrapolation. | M-matrix `k_slab_eff` sign & mask, `G` symmetry cancelation, `bypasses_valve` vs `emitter_kind` orthogonality, tank coupling stiffness term, legacy vs implicit dispatch predicate. |
| `R12-NZONE-LEARNER` | `tests/features_model.py` / `tests/features_cycle.py`: collinear group pair (`|r| >= 0.9`) and low excitation (`t < 3.0`) refuse UA update; `rooms == ()` with `sensor_entity` fits from `FabricInterval` and emits `"no_rooms"` (`sensor_only`); `G[K, K]` invariant before/after 100 learning steps; changing one group's sensor voids only that group's anchor/samples; `learner_progress.py` reads per-group `zone_loss_samples`. | Null control: legacy `K=2` `lower_floor_loss_ratio` parity against pre-extraction `_async_learn_lower_floor_loss`; `room_history.identifiability_report` output unchanged. | Collinearity gate (`< COLLINEAR_R`), `t >= MIN_T` gate, `learning_freeze` check, `rooms == ()` branch, per-group sensor voiding. |
| `R12-NZONE-SOLVER` | `tests/features_plan.py`: `K=4` heterogeneous comfort bounds + `CONF_ROOM_LIFT_ENABLED` lifts only the cold group; `adjoint_q_gradients(ops, dJ_dx)` (unbatched `[n+1, 2K]` and batched `[B, n+1, 2K]`) matches central FD to `< 1e-7` at `K=8`; `OptimizationResult.zone_trajectories` keyed by `group_id`. | Null control: legacy `K=1`/`K=2` goldens and `ledger.py` `REFERENCE_BASIS = 5` unchanged; `claimed_drift.txt` untouched. | Per-group undershoot floor term, `lam[n] = dJ_dx[n]` init, `zone_trajectories` keying, room-lift multi-zone gate. |
| `R12-NZONE-CYCLE-SURFACE` | `tests/entities.py` / `tests/features_surface.py`: `K=3` and `K=4` `ZoneGroupTempSensor` register for `groups[0:]` with `enabled_default=True` iff `sensor_entity` set, `False` when `K=5` or `sensor_entity is None`; `Upper`/`Lower` `unique_id`s unchanged; single HA device count == 1; `early_cutoff` holds when any active group is cold; `diagnostics` scrubs inner `"label"` globally via `_private_values` and emits `zone_identifiability` + capped `collinear_pairs`; `battery.py` & `pump_schedule.py` `nzone_active` reads. | Null control: `services.py` distinct `.const` import count `<= 50`; `D9` B6 recorded attribute JSON `<= 16,384 B` at `K=32`; `card_claimed_drift.txt` untouched. | `K <= 4` and `sensor_entity is not None` enabled-default boundary, `"label"` in `TO_REDACT`, `any_group_cold` hold, `services.py` delegated validation refusal. |
| `R12-NZONE-CONFIG-FLOW` | `tests/config_flow_steps.py`: wizard & options flow edit `K=3`, keep 1/2-zone quick toggle, omit `actuation_slot` from every rendered form while preserving a pre-seeded `actuation_slot` across submit; `flow_meter.py` & `modbus_prefill.py` handle `nzone_active` and `bypasses_valve`. | Re-record `tests/golden/config_flow.json` (only golden updated in Stage A). `tests/assistant.py` pins `hpo-suggest/1`. | Absence of `actuation_slot` in schema fields, lossless carry on options submit, `K > 32` and `bypasses_valve` + wood rejection. |
| `R12-NZONE-CARD-DOCS` | `tests/card.mjs` / `tests/card_browser.mjs` / `tests/doc_claims.py`: K-zone chart series, process-topology boxes/pipes, learner health rows in all 6 locales. | `card_claimed_drift.txt` untouched unless claimed by card fixture change; `ROADMAP.md` retires Stage A and retains Stage B. | Dynamic `K` rendering loop, locale keys, zero `card_clone_copies` / `card_rule_copies` growth. |

New tracked modules (`zone_groups.py`, `zone_physics.py`, `zone_learning.py`, `zone_solver.py`) must be registered in `tests/closures.json` (via measured closure or `tests/closure.py` classification) so `tests/entities.py` does not fail on unclassified files.

---

## 7. Hot Files, Serial Position, and Round 13 Blueprint

Critical chain from `origin/plan/r12` Rev 7 (`PROJECTION-draft.json`, `--coordinator-cap 3`, depth 9: `306.98 h` critical path, `308.97 h` wall):

`R12-SEAM-kernel-time -> R12-SEAM-store -> R12-NZONE-SCHEMA -> R12-NZONE-PHYSICS -> R12-NZONE-SOLVER -> R12-NZONE-CYCLE-SURFACE -> R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV`

| Group | `after` dependencies | `coordinator.py` slot | Hot files |
|---|---|---|---|
| `R12-NZONE-SCHEMA` | `R12-SEAM-entry-config`, `R12-SEAM-store` | No | `entry_config.py`, `store.py`, `const.py` |
| `R12-NZONE-PHYSICS` | `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, `R12-SEAM-plant-laws` | No | `thermal_model.py`, `valve_store.py`, `topology.py`, `process_plant.py`, `presets.py`, `slab_seed.py`, `diagnosis.py` |
| `R12-NZONE-LEARNER` | `R12-NZONE-SCHEMA`, `R12-SEAM-learners-sysid`, `R12-SEAM-learners-admission` | **Yes (1 of 2)** | `coordinator.py`, `fabric_learning.py`, `sysid.py`, `room_history.py`, `learner_progress.py` |
| `R12-NZONE-SOLVER` | `R12-NZONE-PHYSICS`, `R12-SEAM-solver-objective`, `R12-SEAM-money-settlement`, `R12-SEAM-modes` | No | `optimizer.py`, `rooms.py`, `ledger.py` |
| `R12-NZONE-CYCLE-SURFACE` | `R12-NZONE-SOLVER`, `R12-NZONE-LEARNER`, `R12-SEAM-solver-publish`, `R12-SEAM-inputs-freshness`, `R12-SEAM-cycle`, `R12-SEAM-entity-metadata`, `R12-SEAM-services-repairs` | **Yes (2 of 2)** | `coordinator.py`, `payload.py`, `early_cutoff.py`, `room_source.py`, `services.py`, `services.yaml`, `diagnostics.py`, `sensor.py`, `pump_arbiter.py`, `off_restore.py`, `battery.py`, `pump_schedule.py` |
| `R12-NZONE-CONFIG-FLOW` | `R12-NZONE-SCHEMA`, `R12-SEAM-config-flow-input`, `R12-SEAM-config-validation` | No | `config_flow.py`, `assistant.py`, `assistant_flow.py`, `flow_meter.py`, `modbus_prefill.py`, `strings.json`, `translations/*.json` |
| `R12-NZONE-CARD-DOCS` | `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CONFIG-FLOW`, `R12-SEAM-card-data`, `R12-SEAM-card-visual` | No | `www/heatpump-optimizer-card.js`, `ROADMAP.md`, `README.md`, `docs/*.md` |

- **Coordinator concurrency:** peak Stage A concurrency is `1` under `--coordinator-cap 3` because `R12-NZONE-CYCLE-SURFACE` waits on `R12-NZONE-LEARNER`. None of the 7 newly assigned single-owner files (`slab_seed.py`, `diagnosis.py`, `learner_progress.py`, `battery.py`, `pump_schedule.py`, `flow_meter.py`, `modbus_prefill.py`) pulls `coordinator.py` into a third group.
- **Roster sync note:** on the next `origin/plan/r12` re-cut, append those 7 single-owner files (plus `services.yaml`, `translations/*.json`) to their matching `wave-r12-groups.draft.json` `files` lists; no `after` edges or coordinator slots change.
- **Carries owed downstream:** `R12-TEXT-product-strings`, `R12-TEXT-docs-setup`, and `R12-TEXT-comments-production` wait on `R12-NZONE-CONFIG-FLOW` and `R12-NZONE-CARD-DOCS`; `R12-TEXT-docs-mechanics` waits on `R12-NZONE-CARD-DOCS`; `R12-CLASS-CLOSE-PRODUCT` waits on all 7 `R12-NZONE-*` groups.
- **Revalidation before dispatch (`designer.md` step 9):** before `R12-NZONE-PHYSICS` fixer dispatches, re-read merged diffs of `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, and `R12-SEAM-plant-laws`; if any signature moved (e.g., `valve_store.py` or `ThermalParameters`), revise this note before dispatch.

### Round 13 Stage B (`One zone per room`) Zero-Migration Blueprint

1. **`R13-PER-ROOM-SOLVER-ALLOC`:** activates `Q_group[B, K, n]` allocation via `zone_solver.adjoint_q_gradients` and `allocate_group_heat_qp` on top of unchanged `StepOperators` and `P_elec` compressor law, gated on Round 12 live `zone_identifiability` evidence.
2. **`R13-PER-ROOM-ACTUATION-CLIMATE`:** activates `ZoneActuationSlot` (`climate_entities`, `valve_entities`, `control_mode`, `min_flow_share`) and parameterized `target_id` descriptors in `pump_arbiter.py`, `off_restore.py`, and `early_cutoff.py` with read-back, hold, and unload-restore guarantees.
3. **`R13-PER-ROOM-FLOW-CARD`:** exposes `ZoneActuationSlot` pickers in `config_flow.py` and per-room valve/setpoint status on `payload.ZoneView` in the dashboard card.

---

## 8. Notes for the Fixers (Carried Constraints)

- `Carry: R12-NZONE-SCHEMA (item nz-1)`: do not import `rooms.py` from `zone_groups.py`; assert `ZONE_GROUPS_MAX == rooms.ROOMS_MAX` in tests to keep `rooms.py:40`'s mutation pin intact and avoid a cycle through `payload.py`.
- `Carry: R12-NZONE-SCHEMA (item nz-7)`: put `CONF_ZONE_GROUPS` in `entry_config._WIRING` (`FACTORY_KEPT`), never in `store.DOMAINS`; add `_KINDS["slug"]` in `store.py` delegating to `zone_groups.is_valid_group_id` and bind `zone_loss_ratios` specifically to `LOWER_FLOOR_LOSS_RATIO_MIN..MAX` (`const.py:1691-1692`).
- `Carry: R12-NZONE-SCHEMA (item nz-8)`: in `build_inter_zone_matrix`, reject unknown `peer_id`, self-loop, duplicate peer, and negative/non-finite conductance `w` with `ValueError`.
- `Carry: R12-NZONE-PHYSICS (item nz-2)`: keep division rather than reciprocal multiplication (`* (1/dt)`) in `step_legacy_two_zone` and K-circuit `TOPOLOGY_TWO_TANK_4WAY` energy bounds so ungrouped `K=2` stays bit-identical to `8178ae9f36` (see `thermal_model.py:2378-2382`).
- `Carry: R12-NZONE-PHYSICS (item nz-3)`: sub-step only the nonlinear valve/tank draw when tank stiffness `> EULER_MONOTONE_MAX_RATIO`; include the linearized `two_tank_coupling_kw` term when `tanks_coupled(p)` (noting `thermal_model.py:4246` omits it), and never trigger sub-stepping from air/slab stiffness when `nzone_active`.
- `Carry: R12-NZONE-PHYSICS (item nz-9)`: mask denominators in `alpha_k`, `k_slab_eff`, and `beta_k` for `is_slab[k] == False` (`C_{s,k} == 0, k_{s,k} == 0`) to prevent `0/0` `RuntimeWarning`/`NaN`.
- `Carry: R12-NZONE-CYCLE-SURFACE (item nz-4)`: measure `services.py` `.const` imports before editing; add zero `.const` imports to `services.py`.
- `Carry: R12-NZONE-CYCLE-SURFACE (item nz-10)`: add `"label"` (not `"zone_labels"`) to `diagnostics.TO_REDACT` and keep per-group diagnostic labels under key `"label"` so `_private_values` (`diagnostics.py:143-156`) scrubs them globally.
- `Carry: R12-NZONE-CYCLE-SURFACE (item nz-11)`: register `ZoneGroupTempSensor` for all `groups[0:]` when `nzone_active` and `K >= 3`, with `entity_registry_enabled_default = (3 <= K <= 4) and (group.sensor_entity is not None)` and unavailable when `sensor_entity is None`.
- `Carry: R12-NZONE-CONFIG-FLOW (item nz-5)`: preserve an existing `actuation_slot` dict on options save even though no Stage A field renders it.
- `Carry: R12-NZONE-CARD-DOCS (item nz-6)`: re-run card clone/rule checks against merge base; keep zero growth on `card_clone_copies` and `card_rule_copies`.
