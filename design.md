# Design: R12-NZONE-PHYSICS (Umbrella — Stage A `Zone groups` and Round 13 Stage B readiness, reconciled onto `d7de0b05fb`)

- **Scope:** Wave 1 umbrella architect note covering all 7 Stage A (`Zone groups`) groups (`R12-NZONE-SCHEMA`, `R12-NZONE-LEARNER`, `R12-NZONE-PHYSICS`, `R12-NZONE-SOLVER`, `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CONFIG-FLOW`, `R12-NZONE-CARD-DOCS`) and the zero-migration Round 13 Stage B (`One zone per room`) contract (`R13-PER-ROOM-SOLVER-ALLOC`, `R13-PER-ROOM-ACTUATION-CLIMATE`, `R13-PER-ROOM-FLOW-CARD`).
- **Revision:** r3 (reconciliation), rebasing approved `refs/heads/design/R12-NZONE-PHYSICS` (`bec77df6cb44d9af746b2c81748fa7a449d8167b`, approved at `refs/heads/design-verdict/R12-NZONE-PHYSICS` `f1b5c902051c025e961553958539a3c98843a9ee` against `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`) onto `origin/main` `d7de0b05fb22349f9b7c58a4119450266cc92116`. Incorporates carried constraints `dr2-1`..`dr2-6` from `f1b5c90205`, merged Process Flow PR 1 (`#4821`, `2f7dc0a1eb`), `R12-OWNER-PROCESS-FLOW-OVERHAUL` sequencing (`ADR-R12-037`), and all missing items and carries `dr-1`..`dr-6` from `refs/heads/design-verdict/r12-nzone-physics` (`825058509791bc8e3a107f830dae0f431fb12ffe`, reviewing alternate casing `refs/heads/design/r12-nzone-physics` `f8b4dfb71e0ba4fe89520fead8432fecc275e97e`).
- **Ref casing note:** this reconciled note supersedes both `bec77df6cb` (base `8178ae9f36`) and alternate-casing draft `f8b4dfb71e`; retire the superseded casing ref at orchestrator sync.
- **Base SHA (`origin/main`, `v11.0.3` + `#4826`):** `d7de0b05fb22349f9b7c58a4119450266cc92116`
- **Plan / roster refs:** `origin/plan/r12` `dd41518ab807d4b350b464bc223a22786fb45738` (Rev 10, `ADR-R12-032`..`037`); `origin/handoff/audit-r12-roster` `cb35fa51d0199f79e92864af3c9964f2b693801b` (`dev/programme/rosters/wave-r12-groups.json`).
- **Predecessors / relevant merges verified on `origin/main` (`d7de0b05fb`):**
  - `#4333` (`13ff53f9b9`, two-tank coupling COP) and `#4359` (`7cb371d3e1`, two-tank coupling p3 / process-view updates).
  - `#4821` (`2f7dc0a1eb`, **Process Flow Overhaul PR 1**: `process_plant.py` D-2 Option B `two_tank_4way` pipework + D-3 conditional `recirc_in` / `pump_dhw` gated on `CONF_VVC_PUMP_ENTITY`).
  - `#4807` (`a68c4768dc`, adds `mixing_valve.buffer_modelled(two_zone, mode)` and updates `optimizer.py` call sites).
  - `#4812` (`4072139c8c`, `fabric_learning.JointGainsMoments` / `JOINT_GAINS_*` and `sysid.py` updates).
  - `#4799` (`dab4530115`, Process Flow BETA badge), `#4805` (`31b63d0796`, card data), `#4806` (`954510d617`, card visual), `#4798` (`6edbafa14b`, rendered screenshot review rule for card/SVG setup combinations).
- **ADRs bound:** `ADR-R12-032`, `ADR-R12-033`, `ADR-R12-034`, `ADR-R12-035`, `ADR-R12-036`, and `ADR-R12-037` (sequencing interaction).
- **Owner rulings locked (2026-12-21):**
  1. `actuation_slot: ZoneActuationSlot | None = None` stays hidden from Stage A setup wizard and options forms; admitted and preserved losslessly in `entry.options` / `EntryConfig` (never in `.storage/` `store.DOMAINS`) and kept across settings reset via `entry_config.FACTORY_KEPT` for Round 13 Stage B.
  2. Conditional per-group temperature sensors for Stage A `K >= 3` set `entity_registry_enabled_default=True` up to 4 groups (when `sensor_entity` is configured), and `False` when `K > 4` / Stage B.
- **No finder harness:** owner ruling (2026-12-21); synthetic fixtures and acceptance tests are specified per group in Section 6.
- **Source contracts read:** `CLAUDE.md`, `dev/governance/roles/designer.md`, `dev/governance/roles/design-review.md`, `dev/governance/dimensions/D7.md`, `dev/governance/dimensions/D9.md`, `dev/governance/dimensions/criteria/D9-criteria.md`, and on `origin/plan/r12`: `dev/audit/rounds/round12/plan/ADRS.md`.

---

## 1. Module Boundaries, Dependency DAG, and LOC Caps

All new Stage A domain logic lives in four focused, pure modules under `custom_components/heatpump_optimizer/` with zero Home Assistant runtime imports and zero imports of `optimizer.py` or `coordinator.py` (`N-leaf-imports-solver` clean). Every new module sits well below `MODULE_LOC_LIMIT` (`2000` in `tests/structure.py:280`), adding zero to `module_excess_loc` while retiring inline two-zone branches.

| Module | Owner group | ADR | Hard cap | Expected gross LOC | Retired inline LOC (approx.) | Runtime imports allowed |
|---|---|---|---|---|---|---|
| `zone_groups.py` | `R12-NZONE-SCHEMA` | `ADR-R12-032` | `< 600` | `350-450` | `~0` (`entry_config.py` has 8 field lines + `FACTORY_PINNED` `:570-574,620` kept for legacy adapters; `services.py` belongs to `R12-NZONE-CYCLE-SURFACE`) | stdlib, `const.py` |
| `zone_physics.py` | `R12-NZONE-PHYSICS` | `ADR-R12-033` | `< 1,200` | `550-750` | `~300` (`thermal_model.py`, `valve_store.py`) | stdlib, `numpy`, `zone_groups`, `mixing_valve`, `valve_store` |
| `zone_learning.py` | `R12-NZONE-LEARNER` | `ADR-R12-034` | `< 700` | `350-450` | `~100` (`coordinator.py`, `fabric_learning.py`) | stdlib, `numpy`, `zone_groups`, `room_history`, `learning_freeze` |
| `zone_solver.py` | `R12-NZONE-SOLVER` | `ADR-R12-033` | `< 600` | `300-450` | `~150` (`optimizer.py`) | stdlib, `numpy`, `scipy` (Stage B hook only), `zone_groups`, `zone_physics`, `batchmath` |

- **Net new LOC target:** `~1,000-1,550` (`1,550-2,100` gross minus `~550` retired inline LOC across physics/learner/solver; `< 2,000` net new).
- **Ratchets and metric locations:**
  - `tests/structure_budgets.json` (21 metrics excluding `recorded_at`, including `const_modules_over_50 = 4`, `duplication_copies`, `in_function_copies`, `import_cycle_modules`, `unloaded_package_imports`): zero raises; re-measured at each fixer's merge base.
  - `tools/audit/archscore/weights.json` (`dup_pairs` at `:21`, `untyped_payload_keys` at `:28`, `coord_footprint` at `:40`) and `tests/ci_budgets.json` (`archscore.coord_footprint` at `:7`, `archscore.duplication_copies` at `:11`, `archscore.untyped_payload_keys` at `:25`): non-worsening. (`coord_footprint` and `untyped_payload_keys` are tracked in `archscore` / `tests/ci_budgets.json`, not in `tests/structure_budgets.json`.)
  - Card metrics (`tools/audit/archscore/metrics/card.py`): `card_clone_copies` and `card_rule_copies` non-worsening.
- **`services.py` `.const` ceiling:** `services.py` imports **exactly `50`** (`CONST_FANOUT_LIMIT`, `tests/structure.py:277`) distinct names from `.const` at `d7de0b05fb` (verified via AST; `const_modules_over_50 = 4` in `tests/structure_budgets.json`). `services.py` adds **+0** `.const` imports; zone-group schema validation delegates to `zone_groups.validate_zone_groups_payload(...)`.
- **`rooms.py` cycle guard:** `rooms.py` imports `payload.py` (`rooms.py:33`), and `rooms.py:40` (`ROOMS_MAX = 32`) carries a mutation pin and is read directly by `config_flow.py:2613`. `zone_groups.py` defines `ZONE_GROUPS_MAX = 32` without importing `rooms.py` (keeping `rooms.py:40` and `config_flow.py:2613` intact), and a test pins `ZONE_GROUPS_MAX == rooms.ROOMS_MAX`.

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
  bm["batchmath.py"] --> zs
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

Note: `valve_store.py:24-25` imports `thermal_model` only under `TYPE_CHECKING`, so `valve_store -> zone_physics -> thermal_model` is strictly acyclic at runtime. `store.py -> zone_groups.py -> const.py` is strictly acyclic at runtime.

---

## 2. Owning Seams and Single-Owner Rule

One owner per concern; no two-owner seams, and no write path into state another module owns:

| Concern | Single owner | Callers (read / delegate only) |
|---|---|---|
| `ZoneGroupSpec`, `ZoneActuationSlot`, K=1/K=2 lossless adapters, slug/payload validation, topology-derived `G[K, K]` | `zone_groups.py` | `entry_config.py`, `store.py`, `services.py`, `config_flow.py`, `assistant.py`, `flow_meter.py`, `modbus_prefill.py`, `zone_physics.py`, `zone_learning.py`, `zone_solver.py`, `topology.py`, `process_plant.py`, `presets.py`, `sensor.py`, `room_source.py` |
| `[B, K, n+1]` air/slab transition integrator, `StepOperators`, legacy `K=2` explicit step | `zone_physics.py` | `thermal_model.py` (`_simulate_step_two_zone`, `simulate_trajectory_batch`), `zone_solver.py`, `slab_seed.py`, `diagnosis.py` |
| Compressor electrical power `P_elec -> (COP, Q_hp)` and K-circuit store/valve draw split `Q_group[B, K, n]` | `valve_store.py` (with `thermal_model.py` COP law and `mixing_valve.buffer_modelled`) | `zone_physics.py`, `thermal_model.py`, `process_plant.py` |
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
- `emitter_kind` and `bypasses_valve` are orthogonal: `emitter_kind` chooses the heated thermal node (`T_air[k]` for `"direct"`, `T_slab[k]` for `"slab"`), whereas `bypasses_valve` chooses whether the circuit bypasses the mixing-valve curve cap (`top_k = math.inf`, matching `thermal_model.py:428-436,2353,2446` and `valve_store.py:289` where `TOPOLOGY_VALVE_UPPER_DIRECT_SLAB` bypasses the **slab** circuit).
- Mutual exclusion with two-tank and series lift: mirroring `thermal_model.py:433-436` and `valve_store.py:510-514`, `validate_zone_groups_payload` and `topology_layout_valid` reject configurations where `any(g.bypasses_valve for g in groups)` is true together with `wood_tank_configured` (`two_tank_modelled`). Add a shared predicate `zone_bypasses_valve(p)` returning `any(g.bypasses_valve for g in p.zone_groups)` when `p.nzone_active` else `p.two_zone_enabled and p.slab_fed_direct`, reused by `valve_store.source_lifts` (`:510-514`), `valve_store.metered_step` (`:696`), and `flow_meter.house_meter_refusal` (`:254`).
- **Stage B zero-migration:** `len(rooms) == 1` is first-class in Stage A; Round 13 splits groups into one group per room without changing `EntryConfig`, `entry.options` key names, or `store.DOMAINS`.
- **Stability:** `group_id` is never derived from mutable `label` and never sorted alphabetically (`N-name-sort`); index order `0..K-1` defines matrix row/column order canonically (`N-unordered-tiebreak`).
- **Single top-level config key and hidden `actuation_slot` (owner ruling 2026-12-21):** `CONF_ZONE_GROUPS` is the sole top-level `entry.options` key holding each group's nested fields — including `adjacency` and hidden `actuation_slot` (there is no separate top-level `CONF_ZONE_ADJACENCY` key, so `FACTORY_KEPT` stays a flat top-level `CONF_*` mapping). `entry_config.DATA_ONLY` (`:545`) remains `frozenset({"name"})`, so `placed()` (`:548-552`) stores `CONF_ZONE_GROUPS` in `entry.options`, with fallback read from `entry.data` via `EntryConfig`. `config_flow.py` wizard and options schemas omit `actuation_slot` entirely. `deserialize_zone_groups` / `serialize_zone_groups` and `EntryConfig` admit and round-trip any existing `actuation_slot` payload without stripping or mutating it. **`actuation_slot` is never stored in `store.DOMAINS`**, which holds only `.storage/` runtime stores (`thermal_learning`, `room_history`, ..., `snapshots`, `debug`, `scenario_offer`).
- **Settings reset contract (`entry_config.py:496-536, 555-566, 609-622`):** `settings_of` / `with_settings` filter flat top-level keys by `k in FACTORY_KEPT`. Add top-level `const.CONF_ZONE_GROUPS` to `entry_config._WIRING` (hence `FACTORY_KEPT`, alongside `CONF_ROOM_TEMPERATURE_ENTITIES` and `CONF_TOPOLOGY_LAYOUT`) so `factory_settings` and `undo_point`/`undone_settings` preserve the entire `CONF_ZONE_GROUPS` payload — including `group_id`, `rooms`, `sensor_entity`, `emitter_kind`, `bypasses_valve`, `adjacency`, and `actuation_slot` — verbatim per `ADR-R12-032`. Update `_FR_LISTED` in `tests/features.py:15130` (asserted equal to `FACTORY_KEPT` via `_FR_OPTION_KEYS` / `_FR_ENTITY_KEYS` at `:15143-15145,15252-15255`).
- **Lossless unmigrated adapters:**
  - `CONF_ZONE_GROUPS` absent and `not two_zone_from_config(config)` -> synthetic `K=1` (`group_id="house"`, `emitter_kind="slab"`, `bypasses_valve=False`, `ThermalParameters.zone_groups=()`, `nzone_active=False`).
  - `CONF_ZONE_GROUPS` absent and `two_zone_from_config(config)` -> synthetic legacy `K=2` (`group_id="upper"` with `emitter_kind="direct"`, `bypasses_valve=False`, `exposure_factor=1.0`; `group_id="lower"` with `emitter_kind="slab"`, `bypasses_valve=p.slab_fed_direct`, `exposure_factor=0.5`; `adjacency=(("lower", inter_zone_transfer),)`; `ThermalParameters.zone_groups=()`, `nzone_active=False`). Stored config keys are untouched.
  - `CONF_ZONE_GROUPS` present (explicit `K=1..32`) -> `ThermalParameters.zone_groups` populated, `nzone_active=True`, selecting the implicit integrator.
- **Persisted runtime store (`store.py`, `DOMAINS["thermal_learning"]` at `:434-452`):**
  - `store._KINDS` (`store.py:248-257`) currently defines only `real`, `int`, `flag`, `text`, `choice`, `instant`, `day`, `month`; `~` is only the wildcard map-key trie slot, not a regex validator.
  - Add a `"slug"` kind to `_KINDS` in `store.py` delegating to `zone_groups.is_valid_group_id` (acyclic single source of truth: `store.py -> zone_groups.py -> const.py`; no `re` duplication in `store.py`).
  - Declare under `DOMAINS["thermal_learning"]`:
    - `"zone_loss_ratios/~": Domain("slug")`, `"zone_loss_ratios/*": Domain("real", c.LOWER_FLOOR_LOSS_RATIO_MIN, c.LOWER_FLOOR_LOSS_RATIO_MAX)` (bound specifically to `LOWER_FLOOR_LOSS_RATIO_MIN..MAX` at `const.py:1686-1687`, not `HOUSE_HEAT_LOSS_SCALE_MIN` at `:1667`).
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

For $k \in \{0, \dots, K-1\}$, air capacity $C_k > 0$, weather-adjusted envelope loss $U_{i,k} \ge 0$ (base `ua_share_k * U_total * loss_scale * zone_loss_ratio_k` multiplied by wind/rain weather factor scaled with `g.exposure_factor`), symmetric inter-zone conductance $G_{kj} = G_{jk} \ge 0$ ($G_{kk} = 0$), slab capacity $C_{s,k}$ and conductance $k_{s,k}$ (`0` when `emitter_kind == "direct"`):

$$C_k \frac{dT_{\text{air},k}}{dt} = -U_{i,k} (T_{\text{air},k} - T_{\text{out},i}) + \sum_{j=0}^{K-1} G_{kj} (T_{\text{air},j} - T_{\text{air},k}) + k_{s,k} (T_{\text{slab},k} - T_{\text{air},k}) + q_{\text{dir},k} + q_{\text{free},k}$$

$$C_{s,k} \frac{dT_{\text{slab},k}}{dt} = -k_{s,k} (T_{\text{slab},k} - T_{\text{air},k}) + q_{\text{slab\_in},k}$$

where $q_{\text{free},k} = q_{\text{solar},k} + q_{\text{int},k} + q_{\text{room},k}$, with `q_solar,k = solar_share_k * q_solar_total`, `q_int,k = area_share_k * q_int_total`, and `q_room,k` distributed by `room_source._zone_weights`. Per-group delivered heat $Q_{\text{group}}[b, k, i]$ enters $q_{\text{dir},k}$ (`"direct"`) or $q_{\text{slab\_in},k}$ (`"slab"`).

#### Schur-complement implicit Backward Euler (primary Stage A integrator)

With masked denominators `denom = np.where(is_slab, c_slab + dt * k_slab, 1.0)` so `is_slab[k] == False` (`C_{s,k} == 0, k_{s,k} == 0`) never triggers `0/0` `RuntimeWarning` or `NaN`:

$$\alpha_k = \begin{cases} \dfrac{\Delta t \, k_{s,k}}{C_{s,k} + \Delta t \, k_{s,k}} \in [0, 1) & \text{if } \text{is\_slab}_k \\ 0 & \text{otherwise} \end{cases}, \quad k_{s,k}^{\text{eff}} = \begin{cases} \dfrac{k_{s,k} C_{s,k}}{C_{s,k} + \Delta t \, k_{s,k}} \ge 0 & \text{if } \text{is\_slab}_k \\ 0 & \text{otherwise} \end{cases}, \quad \beta_k = \begin{cases} \dfrac{\Delta t}{C_{s,k} + \Delta t \, k_{s,k}} \ge 0 & \text{if } \text{is\_slab}_k \\ 0 & \text{otherwise} \end{cases}$$

Substituting $T_{\text{slab},k}^{+}$ into the air balance produces the $K \times K$ linear system $S_i \, T_{\text{air}}^{+} = r$:

$$(S_i)_{kk} = C_k + \Delta t \left(U_{i,k} + \sum_{j \ne k} G_{kj} + k_{s,k}^{\text{eff}}\right) > 0, \qquad (S_i)_{kj} = -\Delta t \, G_{kj} \le 0 \quad (j \ne k)$$

$$r_k = C_k T_{\text{air},k} + \Delta t \left(U_{i,k} T_{\text{out},i} + k_{s,k}^{\text{eff}} T_{\text{slab},k} + q_{\text{dir},k} + \alpha_k q_{\text{slab\_in},k} + q_{\text{free},k}\right)$$

followed by exact slab back-substitution:

$$T_{\text{slab},k}^{+} = \begin{cases} (1 - \alpha_k) T_{\text{slab},k} + \alpha_k T_{\text{air},k}^{+} + \beta_k q_{\text{slab\_in},k} & \text{if } \text{is\_slab}_k \\ T_{\text{slab},k} & \text{otherwise (inert slot)} \end{cases}$$

**Guaranteed mathematical properties (for all $\Delta t > 0$, $C_k > 0$, $U_{i,k} \ge 0$, symmetric $G_{kj} \ge 0$):**
1. **Unconditional monotonicity (M-matrix):** $S_i$ is symmetric positive-definite, $Z$-matrix, and strictly diagonally dominant ($(S_i)_{kk} - \sum_{j \ne k} |(S_i)_{kj}| = C_k + \Delta t (U_{i,k} + k_{s,k}^{\text{eff}}) > 0$). Hence $S_i^{-1} \ge 0$ entrywise, $S_i^{-1}\operatorname{diag}(C) \ge 0$ with row sums $\le 1$, and slab back-substitution is a convex combination plus non-negative heat input. Zero explicit-Euler oscillation or overshoot for arbitrarily small room masses and `K = 1..32`.
2. **Exact discrete energy conservation:** summing over $k$, symmetric $G_{kj}(T_{\text{air},j}^{+} - T_{\text{air},k}^{+})$ cancels identically:
   $$\sum_k C_k (T_{\text{air},k}^{+} - T_{\text{air},k}) + \sum_k C_{s,k} (T_{\text{slab},k}^{+} - T_{\text{slab},k}) = \Delta t \sum_k \left(Q_{\text{group},k} + q_{\text{free},k} - U_{i,k} (T_{\text{air},k}^{+} - T_{\text{out},i})\right)$$
3. **Nonlinear buffer/wood tank and valved `UA_k` decoupled from building stiffness:** behind a throttling mixing valve, keeping explicit valved `q_raw_k = ua_k * (min(T_tank, top_k) - zone_temp_k)` un-subdivided against a tiny `C_k` can overshoot `T_mix` (verdict `8250585097` reports `K=4`, `C_0=0.05` kWh/K, `dt=0.25` h, `UA_0=0.5` kW/K, `T_mix=45` °C, `T_0=20` °C overshooting to `65.92` °C when explicit in `r_k` at `n_sub=1`, vs `35.80` °C with implicit `UA_0`; isolated `U_0=0, G=0` gives `82.50` °C explicit vs `37.86` °C implicit). Therefore, in `zone_physics`, valved emitter draws are **either** evaluated with `UA_k` folded implicitly into the effective node conductance (`+ dt * ua_k` on the heated node diagonal when un-starved, capped at tank availability) **or** sub-stepped tightly with the tank-draw loop (`_tank_bounded_draw`, `buffer_max_temp`, `WOOD_TANK_MAX_TEMP`) whenever `(ua_k / C_eff_k) * dt > EULER_MONOTONE_MAX_RATIO` or tank stiffness `ratio > EULER_MONOTONE_MAX_RATIO` (`thermal_model.py:156`, `1.0`). When `tanks_coupled(p)` is true, note `thermal_model.py:4246` omits `two_tank_coupling_kw` from `buf_row` stiffness; in `zone_physics`, the tank sub-step stiffness guard includes the exact coupled two-tank eigenvalue `g * (1.0 / c_buf + 1.0 / C_w)` (where `g = phi * pump_heat_kw / spread` from `valve_store.py:70-73`, bounded above by `2 * g / min(c_buf, C_w)` rather than `g / min(c_buf, C_w)`). The linear air/slab Schur step runs `n_sub = 1` unconditionally when no un-capped valved `UA_k` exceeds `EULER_MONOTONE_MAX_RATIO`.
4. **RPi-class latency (`D9.md`, `D9-criteria.md`):** $S_i$ depends only on `(C, U_i, G, k_s^eff, dt)` — never on batch row `b` or power `P_elec`. Pre-factoring dense `s_inv[i]` once per horizon step (outside the `B` batch axis):
   - Memory at `K=32, n=96`: `s_inv` is `96 * 32 * 32 * 8 B` (`768 KiB`), well below `D9-criteria.md` B5 (`32 MB` `rss_attrib_mb`).
   - Step rollout work at `B=97, K=32, n=96`: `96` BLAS matmuls `[97, 32] @ [32, 32]` (`~9.5M` multiply-adds total per gradient batch; zero Python loops over `K`). Pre-measurement Pi scaling uses `D9-criteria.md`'s assumed `F = 5` (to be measured, not asserted, in `R12-NZONE-PHYSICS` Step 6).

#### Separation of Compressor Law `P_elec[B, n]` from Heat Allocation `Q_group[B, K, n]`

- **Stage A (`zone_physics` + `valve_store`):**
  1. `thermal_model` / `valve_store` compute compressor COP and thermal output from `P_elec[B, n]`, outdoor temperature, humidity, and tank temperature (plant laws unchanged).
  2. For each circuit `k in 0..K-1`:
     - `zone_temp_k = T_slab[k] if is_slab[k] else T_air[k]` (matching `valve_store.py:288-290`; `floor_temp = min_k zone_temp_k` is the minimum zone **state** temperature, never comfort target `T_target,k`, matching `valve_store.py:208,603` and `thermal_model.py:2370`).
     - `top_k = math.inf if bypasses_valve[k] else flow_set` (matching `valve_store.py:289` and `thermal_model.py:2353`, where `min(supply_temp, math.inf) == supply_temp`).
     - **Unthrottled:** `Q_group[b, k, i] = emitter_share[k] * thermal_power`.
     - **Throttled (single tank):** `q_raw_k = max(0.0, ua_k * (min(T_buf, top_k) - zone_temp_k)) * emitter_factor`, summed left-to-right via `_circuit_total` (`valve_store.py:517-524`), bounded by `_tank_bounded_draw` (`valve_store.py:202-215`) above `floor_temp = min(zone_temp_k)`, and scaled proportionally when `drawn > delivered` (or zeroed when `delivered <= 0.0`).
     - **Throttled (`TOPOLOGY_TWO_TANK_4WAY`, `#4333` `13ff53f9b9`):** `bypasses_valve` is excluded by validity predicate (`thermal_model.py:433-436`), so every circuit sees `t_mix = min(max(T_w, T_buf), flow_set)` (`thermal_model.py:2336-2341`). Using `floor_temp = min(zone_temp_k)`, `drawn = _circuit_total(q_raw_k)`, and `w = wood_share(T_w, T_buf, flow_set, floor_temp)` (`thermal_model.py:2811`, batch twin `_wood_share_vec` at `:2874`):
       - `avail_wood = ext - q_wood_loss + C_w * max(0.0, T_w - floor_temp) / max(dt_hours, 1e-6)`
       - `avail_hp = thermal_power - q_buf_loss + c_buf * max(0.0, T_buf - floor_temp) / max(dt_hours, 1e-6)`
       - `wood_draw = min(w * drawn, max(avail_wood, 0.0))`
       - `hp_draw = min(drawn - wood_draw, max(avail_hp, 0.0))`
       - `delivered = wood_draw + hp_draw` (division, never `* (1/dt)`, matching `thermal_model.py:2378-2392`); if `drawn > delivered > 0.0`, scale every `q_raw_k` by `delivered / drawn`, else zero when `delivered <= 0.0`.
       - When `tanks_coupled(p)` is true, `q_x = two_tank_coupling_kw(p, pump_heat_kw, T_buf, T_w, (c_buf, C_w), dt_hours)` (`valve_store.py:99-110`) enters `_two_tank_rates` (`thermal_model.py:2523-2543`) with `delivered` substituting for `q_rad + q_floor`, preserving `_step_wood_refused`, `_step_wood_draw_kw`, `_step_wood_loss_kw`, and `_step_buffer_refused` accounting (`thermal_model.py:3929-3974`).
     - **Hybrid series source:** when `source_active(source)` and `source_lifts(p, True, two_tank_active(p, state))` (using shared `zone_bypasses_valve(p)` so legacy `not p.nzone_active` preserves `p.two_zone_enabled and (two_tank or p.slab_fed_direct)` verbatim at `valve_store.py:510-514`), `series_lift` (`valve_store.py:527`) splits each of the `K` `(q_raw_k, zone_temp_k)` circuits between store and source.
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
  - **Complexity:** **`O(K^2 n)`** per trajectory (`O(B K^2 n)` batched) because dense `s_inv` (`[n, K, K]`) is the inverse of an irreducible SPD M-matrix and has 100% fill-in even when `G` is sparse. At `K <= 32, n = 96`, explicit `lam @ A_i` / `lam @ B_i` matmuls execute `96 * (4K^2 + 2K^2) = 589,824` (`~5.9e5`) MACs per trajectory sweep; factoring directly through `s_inv[i].T @ (lam_a + alpha * lam_s)` reduces this to `~9.8e4` MACs per sweep. (Both eliminate `O(K^3 n^2)` black-box `K*n` finite-difference L-BFGS-B rollouts.) Note for Round 13 Stage B: if step-dependent valved `UA_k` or saturation is folded implicitly into `S_i`, the adjoint must differentiate through `dS_i` and valve saturation as well.
- `allocate_group_heat_qp(q_total_kw, q_caps_kw, marginal_value_per_kw, min_flow_shares) -> np.ndarray`: Stage B Protocol/entry point (raises `NotImplementedError` while inactive in Stage A; Round 13 `R13-PER-ROOM-SOLVER-ALLOC` implements the convex QP/LP allocation).

#### `ThermalParameters` and `ThermalState` Field Contracts (`thermal_model.py`, Null Control)

- Declare on `ThermalParameters` (`thermal_model.py:199`, populated in `from_config` at `:1057`):
  - `zone_groups: tuple[ZoneGroupSpec, ...] = ()` — empty `()` for unmigrated legacy `K=1` / `K=2` entries; immutable tuple of frozen dataclasses so `_layout_cache` key hashing stays valid.
  - `zone_loss_ratios: tuple[float, ...] = ()` — aligned to `zone_groups` index `0..K-1`, defaulting to `(1.0,) * len(zone_groups)`, updated via `replace(...)`.
  - `@property def nzone_active(self) -> bool: return bool(self.zone_groups)` — single dispatch flag across `thermal_model.py`, `valve_store.py`, `optimizer.py`, `slab_seed.py`, `diagnosis.py`, `battery.py`, `flow_meter.py`, and `modbus_prefill.py`.
  - `clamp()` (`thermal_model.py:251`) enforces `THERMAL_MASS_FLOOR` on each `g.thermal_mass_kwh_per_k` (and `g.slab_mass_kwh_per_k` when `g.emitter_kind == "slab"`).
  - Note overlap with approved `R12-SEAM-solver-objective` (`a89032dab0`): `ThermalParameters.valve_write_configured: bool = False` (`#4586`) is orthogonal and unaffected.
- Declare on `ThermalState` (`thermal_model.py:2046`): two optional trailing fields defaulting to `None`:
  - `zone_temperatures: tuple[float, ...] | None = None` (`[K]`, °C air/zone state)
  - `zone_slab_temperatures: tuple[float, ...] | None = None` (`[K]`, °C slab state; inert slot value where `emitter_kind == "direct"`).
  - Legacy `K=1` / `K=2` leave both `None`.
- Dispatch:
  - `not p.two_zone_enabled and not p.nzone_active` (`K=1` legacy): existing `_simulate_step_single` (`thermal_model.py:3736`) and single-zone branch of `simulate_trajectory_batch` (`thermal_model.py:4616-4659`) untouched -> bitwise identical.
  - `p.two_zone_enabled and not p.nzone_active` (`K=2` legacy ungrouped): `_simulate_step_two_zone` (`thermal_model.py:3830`) delegates its body to `zone_physics.step_legacy_two_zone(...)` preserving exact original operation order (division, never reciprocal multiplication, matching `_valve_two_zone_delivery` at `:2304`, `_valve_two_zone_batch` at `:2420`, `_two_zone_rates` at `:4158`, `_substeps_and_loss` at `:4197`) -> bitwise identical.
  - `p.nzone_active` (`CONF_ZONE_GROUPS` configured, `K=1..32`): dispatches to `zone_physics.step_implicit_nzone` / `simulate_nzone_batch`.

### 3.4 Generalized K-Circuit `valve_store.py`, `mixing_valve.py`, `topology.py`, `process_plant.py`, `presets.py`, `slab_seed.py`, `diagnosis.py`

- **`valve_store.py`:** keep `single_valve_rates` (`:219`), `valve_hold_temperature` (`:299`), `valve_top_draw` (`:323`), `valve_top_equilibrium` (`:335`), `valve_charge_demand` (`:375`), `series_lift` (`:527`), and `metered_step` (`:677`) intact for legacy parity. Add K-circuit helpers:
  - `nzone_uas(groups, p)`
  - `nzone_draw_circuits(groups, p, state, flow_set)` returning `list[tuple[float, float, float]]` of `(ua_k, math.inf if g.bypasses_valve else flow_set, T_slab[k] if g.emitter_kind == "slab" else T_air[k])`
  - `nzone_flow_set(groups, p, ...)` — weighted steady-state curve over `K` groups generalizing `valve_flow_set` (`:150-199`), multiplying `p.internal_gains` by each group's normalized `area_share` (`sum(w_k * area_share_k) * p.internal_gains / w_sum`, matching `:187`) and using series slab conductance `ua_k * k_s / (ua_k + k_s)` for `"slab"` groups.
  - `nzone_valve_delivery(...)` reusing `series_lift`, `wood_share`, and `two_tank_coupling_kw`.
  - Generalize `valve_top_equilibrium` from `3x3` to the `(K + K_slab) x (K + K_slab)` linear solve over `StepOperators` / affine rates when `nzone_active`.
  - `source_lifts` (`:510-514`) and `metered_step` (`:696`) call shared `zone_bypasses_valve(p)` so legacy `not p.nzone_active` preserves `p.two_zone_enabled and (two_tank or p.slab_fed_direct)` / `p.two_zone_enabled and p.slab_fed_direct` verbatim.
- **`mixing_valve.py` (`:79-81`, added in `#4807`):** keep `buffer_modelled(two_zone: bool, mode: str | None) -> bool` unchanged (`bool(two_zone) or is_throttling(mode)`). Update callers in `optimizer.py:4242,6402,6406,6640,6642` to pass `p.two_zone_enabled or (p.nzone_active and len(p.zone_groups) > 1)` so explicit `K=1` `no_valve` groups do **not** falsely model the buffer tank.
- **`topology.py`:** `layout_edges` (`:929`) keeps legacy `"upper_zone"` / `"lower_zone"` place names when `not nzone_active`; accepts optional `zone_ids: Sequence[str] | None = None` emitting `("buffer_tank" | "mixing_valve", f"zone_{gid}")` for each group when `nzone_active`. `_zone_emitters` (`:1013`) maps each `zone_{gid}` to its `emitter_kind` (`"floor"` for `"slab"`, `"radiators"` for `"direct"`).
- **`process_plant.py` (post-PR-1 `#4821` `2f7dc0a1eb`):**
  - PR 1 added `pump_inlet` to `_Builder` (`:88,359`), D-3 conditional `recirc_in` port on `dhw_tank` and `pump_dhw` emission gated on `CONF_VVC_PUMP_ENTITY` in `_add_dhw` (`:193-210`), and D-2 Option B `two_tank_4way` non-zone edge builders (`_add_two_tank_hp_return` `:263`, `_add_two_tank_buf_return` `:275`, `_diverter_leg` `:290`, `_add_two_tank_edge` `:295-324`). Note `_add_two_tank_edge` returns `False` for zone edges, so `_add_pipes` (`:327-349`) handles all zone edges directly.
  - When `nzone_active`, generalize `_ZONES` (`:52`), `_sink_ports` (`:143`), `_add_hosted` (`:217-218`, mapping `room_heat_source` host across dynamic zone ids instead of hardcoded `"lower_zone"`/`"upper_zone"`), `_add_parts` (`:225-235`), and `_add_pipes` (`:327-349`, with `_add_parallel_zone` `:238-245` emitting one supply/return tee when `fed[src] > 1`). Leave `_add_dhw` (D-3) and all D-2 Option B non-zone edges/tees (`j_buf_mid`, `j_inlet`, `j_bottom_buf`, `j_c`, `j_ret_hp`, `j_hp_return`, `j_buf_bot`, `j_return_mixing_valve`) untouched. Legacy single-zone and two-zone outputs stay byte-identical (preserving all `64` pinned mutation files under `tests/mutation_ledger/killed_by/process_plant.py/`).
- **`presets.py`:** add `derive_zone_groups(preset, groups_layout)` distributing `fast_mass`, `slow_mass`, `loss`, `slab_mass`, and `slab_transfer` across `K` groups by `area_share` and `emitter_kind`, guaranteeing mass and UA sums equal the building total (zero double-counting of structural slow mass, preserving issue `#93` crawlspace subtraction). Legacy `derive(preset)` (`:176`) unchanged.
- **`slab_seed.py` (`:143`):** when `params.nzone_active` and `state.zone_temperatures is not None`, use the mean `state.zone_temperatures[k]` over groups with `emitter_kind == "slab"` (falling back to `state.room_temperature` if none); legacy `K=1`/`K=2` unchanged.
- **`diagnosis.py` (`:70-71`):** return `float(after.zone_temperatures[0])` when `model.params.nzone_active and after.zone_temperatures is not None`; legacy `K=1`/`K=2` unchanged.

### 3.5 Learner, Identifiability Diagnostics, and `coordinator.py` Touchpoints (`ADR-R12-034`)

`zone_learning.py` separates online UA-ratio fitting from ring-based identifiability diagnostics so `room_history.History` (`ROOM_FIELDS = ("t", "target", "call")`, `HOUSE_FIELDS = ("outdoor", "return", "power", "space")` at `room_history.py:44-45`) and `store.DOMAINS["room_history"]` (`store.py:715-721`) require **zero schema changes**:

1. **Online per-cycle UA-ratio fitting (`zone_learning.step_group_learners`):**
   - Takes `FabricInterval` (`coordinator.py:1120-1133`, supplying `ThermalState` including `outdoor_temperature`, `solar_radiation`, `zone_temperatures`, `dt_h`, `power`), weather (`wind_speed`, `precipitation`), `heat_kw`, `learning_freeze` facts, `groups`, and `identifiability` verdicts — matching `_async_learn_lower_floor_loss` (`coordinator.py:5823-5904`).
   - `house_heat_loss_scale` remains the overall level fitted on Zone 0 (`const.py:1667`); `zone_loss_ratios[gid]` fits the relative split for each group `k >= 1` (legacy `K=2` keeps Zone 1 synchronized with `lower_floor_loss_ratio`).
   - Dark gate (`is_sunlit_interval(previous_state.solar_radiation)` at `coordinator.py:5864`, `thermal_model.py:2033`), `delta_t >= HOUSE_LOSS_MIN_DELTA`, and weather-adjusted replay come from `FabricInterval.state` (never from `room_history.History`). Replay invokes a caller-passed replay callable (matching `_replay_fabric` at `coordinator.py:5868`), keeping `zone_learning.py` independent of `zone_physics` and `thermal_model` so `R12-NZONE-LEARNER` remains acyclic and parallel with `R12-NZONE-PHYSICS`.
   - Every group update is gated on:
     - real `sensor_entity` configured (including when `group.rooms == ()`; absent -> ratio stays at prior `1.0`);
     - `learning_freeze` clean (dark gate, space-only heat, away, defrost, external heat, room unread);
     - when `group.rooms` has mapped columns in `room_history.History`, that group's identifiability verdict is `"separable"` (`|r| < COLLINEAR_R` and `t >= MIN_T` and `pairs >= MIN_PAIRS`); when `group.rooms == ()` with a dedicated `sensor_entity` (outside `CONF_ROOM_TEMPERATURE_ENTITIES`, matching legacy `K=2`), collinearity is unobservable and the learner uses the `FabricInterval` + `learning_freeze` + dark-gate checks alone.
   - Changing one group's `sensor_entity` updates `zone_loss_entities[gid]` and voids only that group's anchor/samples.
2. **Room-to-group identifiability aggregation (`zone_learning.group_identifiability_report`):**
   - Leaves `room_history.identifiability_report(history)` (`room_history.py:372-381`) unchanged for existing per-room consumers.
   - Reuses `room_history`'s thresholds (`COLLINEAR_R = 0.9` at `:57`, `MIN_T = 3.0` at `:59`, `MIN_PAIRS = 144` at `:50`, `CALLING_SHARE`, `FULL_SHARE`, `NEVER_FRACTION`, `ALWAYS_FRACTION`) and helpers (`_correlations` at `:292` with `#4360` empty-dict guard, `_step_pairs` at `:263`, `_fit` at `:272`, `_call_fractions` at `:282`, `_scaled` at `:287`, exposed cleanly without duplication, `N-duplicated-rule`).
   - For each `g` in `groups` (sequence order `0..K-1`, `N-unordered-tiebreak`):
     - If `g.rooms == ()` or no room in `g.rooms` appears in `history.rooms`: emit `verdict: "no_rooms"` (if `g.rooms == ()`) or `"no_history"`, `identifiability_source: "sensor_only" if g.sensor_entity else "none"`, `pairs: 0`, `call_share: None`, `max_collinear_r: None`, `collinear_with: None`, `a_per_h: None`, `b_k_per_h: None`, `t: None`.
     - Otherwise, aggregate across `mapped = [r for r in g.rooms if r in history.rooms]` per half-hour row `i`: `t_group[i]` = mean of non-`None` room `"t"` readings, `call_group[i]` = mean of non-`None` room `"call"` fractions; `call_share` = mean of non-NaN `call_group` (continuous duty `0..1`), while `calling_fraction` (share of periods `>= CALLING_SHARE / FULL_SHARE`) drives `NEVER_FRACTION`/`ALWAYS_FRACTION`.
     - Compute the group-level correlation matrix `R_group` across mapped groups' `call_group` vectors: `max_collinear_r` = max finite off-diagonal `R_group[k, j]` (`None` if `< 2` mapped groups), `collinear_with` = `group_id` reaching `max_collinear_r` when `>= COLLINEAR_R` else `None`.
     - Filter out rows where `np.isnan(call_group[i])` when reusing `room_history._step_pairs` (`:263`, matching `room_history.py:325`'s `columns["call"][i] is not None`) before running step-pair regression `[outdoor - t_group, call_group, 1] -> dT/dt` for `a_per_h`, `b_k_per_h`, `t`, `pairs`, emitting existing verdict codes (`"no_action"`, `"short_history"`, `"never_calling"`, `"always_calling"`, `"collinear"`, `"no_response"`, `"separable"`).
     - Emit top-level `collinear_pairs`: list of `{"a": gid_a, "b": gid_b, "r": round(r, 3)}` for `k < j` with `r >= 0.7`, sorted descending by `r` (tie-break by `(k, j)`), capped at 32 pairs.
3. **Sibling learner modules (`R12-NZONE-LEARNER`):**
   - `fabric_learning.py` (`:109`, `:118`, `:381-394` `house_heat_loss_anchor`; note `#4812`'s `JointGainsMoments` / `JOINT_GAINS_*` at `:268+` stays Zone-0/house-level) and `sysid.py` (`:1307`, `:1872`, `:1896-1900`, etc.) generalize re-anchoring and multi-zone refusal/arming predicates from `two_zone_enabled` to `K` groups (retaining legacy `K=2` re-anchor semantics).
   - `room_record.py`: zero `two_zone`/`lower_floor` hits at `d7de0b05fb`; **untouched**.
   - `learner_progress.py` (`:47`): keep `SNAPSHOT_COUNT_PATHS["lower"] = ("lower_floor_loss_samples",)` for legacy `K=2` snapshots and add optional per-group lookup reading `("zone_loss_samples", gid)` from the `thermal_learning` snapshot payload (matching `coordinator.py:4753-4767`).
4. **Diagnostics & redaction (`diagnostics.py`):**
   - Add **`"label"`** to `TO_REDACT` (`diagnostics.py:116`, currently `{CONF_TIBBER_TOKEN, CONF_NAME, *LOCATION_KEYS, *AWAY_ENTITY_KEYS}`; `"label"` has zero collisions in `diagnostics.py`). Do **not** wrap labels in a `{"zone_labels": {group_id: label}}` dict, because `_private_values` (`diagnostics.py:143-156`) recurses with inner `group_id` keys as `under` and would not collect inner strings for global scrubbing by `_without_values` (`diagnostics.py:159-170`).
   - Emit `zone_identifiability` as a list of per-group records carrying `"group_id"`, `"label": g.label`, `"verdict"`, `"identifiability_source"`, `"a_per_h"`, `"b_k_per_h"`, `"t"`, `"pairs"`, `"call_share"`, `"max_collinear_r"`, `"collinear_with"`, plus top-level `"collinear_pairs"` (capped at 32). Every `entry.options[CONF_ZONE_GROUPS]` entry also stores its label under `"label"`, so both `async_redact_data` (`:180`) and `_private_values` scrub every free-text label at any depth. Diagnostics JSON is export-only (never recorded in HA recorder).
5. **`coordinator.py` touchpoints — strictly 2 groups, sequential:**
   1. `R12-NZONE-LEARNER` (1 of 2): retires `_async_learn_lower_floor_loss` (`coordinator.py:5823-5904`) into `zone_learning.py` and delegates learning ticks + `store` load/save keys -> strict reduction in `coordinator.py` LOC and `coord_footprint`.
   2. `R12-NZONE-CYCLE-SURFACE` (2 of 2, `after: ["R12-NZONE-LEARNER", ...]`): wires `payload.ZonesView`, `zone_groups` reads, `early_cutoff.py`, `room_source.py`, `battery.py`, `pump_schedule.py`, and `diagnostics.py` through pure helpers -> `coord_footprint` delta `<= 0`.
   - No other `R12-NZONE-*` group touches `coordinator.py`.

### 3.6 Solver, Payload, Entities, Actuation Parameterization, Config Flow, Card

- **`zone_solver.py` + `optimizer.py` + `rooms.py` + `ledger.py` (`R12-NZONE-SOLVER`):**
  - **`batchmath.row_sums` 2D shape contract (`batchmath.py:30-68`):** `row_sums` reads `n = rows.shape[1]` (`:46`) and requires **2D `(B, n)`** input, never 3D `[B, K, n]`. Slice per group `k` (`arr[:, k, :]`) or reshape `(B * K, n)` before calling `row_sums`, then reshape back to `(B, K)` for cross-group combination.
  - Vectorized `[B, K, n]` `_comfort_terms_batch` (replaces `:3849-3873` two-zone branch when `nzone_active`, keeping `row_sums` exact order on legacy `K=1`/`K=2`). Reconcile with approved `R12-SEAM-solver-objective` (`a89032dab0`): inherit `#4450` symmetric ceiling pricing (`overshoot` quadratic `5.0 -> 10.0` + L1 ceiling penalty scaled by `self._floor_l1_scale`, `:3718,5815,5822`), inherit `#4451` optional trailing `setback_mask: np.ndarray | None = None`, and explicitly reconcile `0.5 * weight` vs normalized `area_share` weighting (`optimizer.py:3858-3873`) so `K`-group comfort cost scale stays invariant in `K` while L1 floor/ceiling violations do not dilute small cold rooms.
  - `_terminal_cost` / `_terminal_cost_batch` (`:3980`, `:4120`): inherit `#4658`'s optional `tail_floor` / `plan_price_fn`, computing `room_end = min_k zone_temp_k(end)` across active groups when `nzone_active`. `_stored_thermal_energy` (`:6597`, using `mixing_valve.buffer_modelled(p.two_zone_enabled or (p.nzone_active and len(p.zone_groups) > 1), p.mixing_valve_mode)` at `:6640,6642`), `_thermostat_demand` (`:1248`, `:1313`), `_settlement_schedule` (`:886`).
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
  - **Enabled default and `sensor_entity is None`:** matching owner ruling 2026-12-21 and `ConfiguredInputMixin` (`entity.py:470-489`):
    - `entity_registry_enabled_default = (3 <= K <= 4) and (group.sensor_entity is not None)` (`True` for Stage A `3 <= K <= 4` when a dedicated sensor is configured; `False` when `K > 4` / Stage B or when `group.sensor_entity is None`).
    - `available = bool(super().available and group.sensor_entity is not None and reading_ok)` — returns unavailable rather than substituting another zone's reading.
    - Every entity declares `device_class=TEMPERATURE`, `state_class=MEASUREMENT`, `native_unit_of_measurement=CELSIUS` (`N-entity-metadata` clean), and attaches to the entry's **single static HA service device** (`README.md:330`).
- **`early_cutoff.py`, `room_source.py`, `pump_arbiter.py`, `off_restore.py`, `services.yaml`, `icons.json` (`R12-NZONE-CYCLE-SURFACE`):**
  - `early_cutoff.py:294`: generalize `_second_zone_cold` to check all active groups against each group's own comfort target (holding with `"zone_cold"` when any active group is cold).
  - `room_source.py:350`: generalize `_zone_weights` to map `zone` (`"upper"`, `"lower"`, `"both"`, or `group_id`) across `K` groups using `area_share` fallback.
  - Parameterize actuation target descriptors in `pump_arbiter.py`, `off_restore.py`, and `early_cutoff.py` with `target_id: str = "heat_pump"` (default `"heat_pump"`, sole active writer in Stage A), keeping unload-restore and hold guarantees (`ADR-R12-008`, `N-unload-return`) intact when Round 13 attaches per-room `climate` / valve entities.
  - `services.yaml` (`:125,135,145,612`) and `icons.json` (`:171,287`): legacy Zone 0/1 parameter names and icon keys remain valid aliases in Stage A; `ZoneGroupTempSensor` uses `device_class=TEMPERATURE` with no custom icon key required.
- **`config_flow.py`, `assistant.py`, `assistant_flow.py`, `flow_meter.py`, `modbus_prefill.py`, `strings.json`, `translations/*.json` (`R12-NZONE-CONFIG-FLOW`):**
  - Keep the 1-zone / 2-zone quick toggle unchanged; add indexed zone-group editor (rooms, `emitter_kind`, `bypasses_valve` when single-tank throttling, `area_share` / `ua_share`, `sensor_entity`, optional comfort bounds, adjacency pairs). **Keep `actuation_slot` hidden from Stage A wizard and options forms** (owner ruling 2026-12-21).
  - `config_flow.py:2408,3759` (`flow_target_needs_two_zone`) and `modbus_prefill.py:253`: accept `params.two_zone_enabled or (params.nzone_active and len(params.zone_groups) > 1)`. Keep `config_flow.py:2613` reading `rooms.ROOMS_MAX`.
  - `flow_meter.py:235` (`house_probe_suggestions`): return `None` for floor return when `params.two_zone_enabled or (params.nzone_active and len(params.zone_groups) > 1)`. `flow_meter.py:254` (`house_meter_refusal`): refuse via shared `zone_bypasses_valve(params)`.
  - Re-record `tests/golden/config_flow.json`. Update `strings.json` and all 6 locales (`da`, `de`, `en`, `fi`, `nb`, `sv`).
- **`www/heatpump-optimizer-card.js`, docs, and screenshots (`R12-NZONE-CARD-DOCS`):**
  - Sequenced **after** `R12-OWNER-PROCESS-FLOW-OVERHAUL` PR 2 (port-and-channel router) and PR 3 (BETA removal).
  - Dynamic K-zone temperature chart series, setup-tab process-topology zone boxes/pipes (driven by `process_plant.py`), and per-group learner health / identifiability rows across all 6 locales with zero `card_clone_copies` / `card_rule_copies` growth.
  - Update `ROADMAP.md` (retiring Stage A from future work, leaving Stage B), `README.md`, `docs/{architecture,configuration,dashboard-card,how-it-works,setup}.md`, and **re-render affected `docs/img/card/` screenshots** (`docs/img/card/make_card_figures.mjs`, complying with `#4798` `6edbafa14b` rendered PNG review across supported setup combinations).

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
| Leaving valved `UA_k` purely in explicit forcing `r_k` | Small room mass (`C_0 = 0.05` kWh/K) behind a `0.5` kW/K valve overshoots `T_mix = 45` °C (`65.92` °C explicit vs `35.80` °C implicit at `n_sub = 1` in verdict `8250585097`; `82.50` vs `37.86` °C isolated). |
| `scipy.linalg.expm` on `2K x 2K` generator `M` | At `K=32`, `64 x 64` Padé scaling-and-squaring costs substantially more per step factor than a `32 x 32` SPD solve, while BE already provides unconditional M-matrix positivity, exact discrete energy conservation, and rational `(A_step, B_step)` operators. |
| Black-box `K * n` finite-difference L-BFGS-B in Round 13 | Needs `O(K * n)` trajectory evaluations per gradient (`O(K^3 n^2)` total vs `O(K^2 n)` dense Schur-complement analytic adjoint). |
| Sparse Cholesky/LU factors for `S_i` in Stage A | At `K <= 32, n = 96`, dense `s_inv` is `768 KiB` and runs `96` BLAS matmuls (`O(K^2 n)` reverse sweep), avoiding Python/CSR sparse triangular solve overhead below `ROOMS_MAX = 32`. |
| Online ridge-fitted `[K, K]` `inter_zone_transfer` | Correlated zone schedules confound cross-conductance against envelope UA and solar aperture (`N-confounded-learner`). |
| Extend `room_history.History` / `store.DOMAINS["room_history"]` for UA fitting | Adds solar, wind, precipitation, and unmapped `sensor_entity` columns to a fixed 14-day ring store even though `FabricInterval` already carries full `ThermalState` and dark-gate inputs. |
| Store `actuation_slot` in `store.DOMAINS` or nested fields in `FACTORY_KEPT` | `store.DOMAINS` holds only `.storage/` runtime stores; `FACTORY_KEPT` filters flat top-level `CONF_*` keys (`settings_of` / `with_settings`), so `CONF_ZONE_GROUPS` belongs as one top-level key in `entry.options` / `_WIRING`. |
| Fixed `zone_1..zone_4` option keys | Capped below `ROOMS_MAX = 32` and requires a breaking migration when Round 13 sets `1 room = 1 group`. |
| Per-zone or per-room HA devices | Violates the integration's single static service device contract (`README.md:330`). |
| Direct `.const` imports in `services.py` | `services.py` sits at exactly `50` (`CONST_FANOUT_LIMIT`, `tests/structure.py:277`); any extra `.const` import trips `const_modules_over_50`. |
| Pass 3D `[B, K, n]` directly into `batchmath.row_sums` | `batchmath.py:46` indexes `rows.shape[1]` and requires 2D `(B, n)` input. |
| Merge N-Zone into `R12-SEAM-plant-laws` / `R12-SEAM-solver-objective` | Mixes intake defect fixes with `K`-zone generalization, obscures null controls, and creates XL pull requests. |
| Keep `_async_learn_lower_floor_loss` in `coordinator.py` | Grows `coordinator.py` and `coord_footprint`, creating two owners of zone UA learning. |

---

## 5. Sibling-Site Census and D12 Setup Matrix

Primary command on `d7de0b05fb22349f9b7c58a4119450266cc92116`:
`git grep -n "upper_floor\|lower_floor\|inter_zone\|two_zone_enabled" -- custom_components/heatpump_optimizer/ | cut -d: -f1 | sort | uniq -c | sort -rn`

All **40** matching files have exactly one owning group (except `coordinator.py`, explicitly sequenced across 2 groups):

| File(s) (match count at `d7de0b05fb`) | Single owner group / disposition |
|---|---|
| `entry_config.py` (8), `store.py` (3), `const.py` (12) | `R12-NZONE-SCHEMA` — `CONF_ZONE_GROUPS` in `options` & `_WIRING`/`FACTORY_KEPT`; `_KINDS["slug"]` + `zone_loss_*` in `DOMAINS["thermal_learning"]`; lossless legacy adapters. |
| `thermal_model.py` (68), `valve_store.py` (11), `topology.py` (13), `presets.py` (6), `slab_seed.py` (2), `diagnosis.py` (2) | `R12-NZONE-PHYSICS` — `ThermalParameters.zone_groups`/`zone_loss_ratios`/`nzone_active`/`clamp()` & `ThermalState.zone_*`; delegate to `zone_physics.py`; K-circuit `bypasses_valve` (via `zone_bypasses_valve`) & `TOPOLOGY_TWO_TANK_4WAY` rules; `slab_seed.py:143` reads slab zone mean; `diagnosis.py:70-71` reads `zone_temperatures[0]`; legacy parity. |
| `optimizer.py` (48) | `R12-NZONE-SOLVER` — delegate `[B, K, n]` costs (via 2D `batchmath.row_sums`), settlement, demand, `zone_trajectories` to `zone_solver.py`; update `mixing_valve.buffer_modelled` callers (`:4242,6402,6406,6640,6642`). |
| `fabric_learning.py` (14), `sysid.py` (26), `learner_progress.py` (1) | `R12-NZONE-LEARNER` — generalize re-anchoring (`fabric_learning.py:109,118,381-394`) and multi-zone refusal/arming (`sysid.py:1307,1872,1896-1900`) to `K` groups; `learner_progress.py:47` keeps `"lower_floor_loss_samples"` snapshot path and adds per-group `("zone_loss_samples", gid)` lookup. |
| `coordinator.py` (84) | `R12-NZONE-LEARNER` (1 of 2: retire `_async_learn_lower_floor_loss` `:5823-5904`), then `R12-NZONE-CYCLE-SURFACE` (2 of 2: wire pure helpers). |
| `payload.py` (6), `early_cutoff.py` (2), `room_source.py` (3), `services.py` (6), `services.yaml` (4), `sensor.py` (11), `battery.py` (12), `pump_schedule.py` (1) | `R12-NZONE-CYCLE-SURFACE` — `ZonesView`; multi-group hold; K-group source weights; delegated validation (`services.py` `.const == 50`, `+0`); alias + conditional `ZoneGroupTempSensor`; `battery.py:247-269` emits one `StorageComponent` per group when `nzone_active`; `pump_schedule.py:81-86` appends `zone_temperatures`; `services.yaml` (`:125,135,145,612`) stays legacy-alias compatible. |
| `config_flow.py` (5), `assistant.py` (3), `assistant_flow.py` (1), `flow_meter.py` (2), `modbus_prefill.py` (1), `strings.json` (66), `translations/{da,de,en,fi,nb,sv}.json` (da:66, de:65, en:66, fi:66, nb:66, sv:65) | `R12-NZONE-CONFIG-FLOW` — zone-group editor (`actuation_slot` hidden); `hpo-suggest/1`; `flow_meter.py:235,254` & `modbus_prefill.py:253` accept `nzone_active` / `zone_bypasses_valve`; 6 locales. |
| `www/heatpump-optimizer-card.js` (58) | `R12-NZONE-CARD-DOCS` — dynamic K-zone chart, topology boxes/pipes, learner rows, `docs/img/card/` re-renders. |
| `climate.py` (9), `binary_sensor.py` (3), `entity.py` (3), `icons.json` (2), `quick_setup.py` (1) | Out of scope / legacy-alias safe: Zone 0 (`upper_floor_temperature`) and Zone 1 (`lower_floor_temperature`) aliases stay populated; `icons.json` (`:171,287`) stays legacy-alias safe (`ZoneGroupTempSensor` uses `device_class=TEMPERATURE`); `quick_setup.py` keeps its 1-/2-zone quick toggle intact. Per-room climate entities belong to Round 13 `R13-PER-ROOM-ACTUATION-CLIMATE`. |

Supplementary `two_zone` check (`comm -13` against primary regex on `d7de0b05fb`):
- `rooms.py` (14 runtime lines: `:94,102,104,108,110,127,133,143,147,151,155,157,256,269`) -> **`R12-NZONE-SOLVER`**.
- `mixing_valve.py` (`:79-81`, `buffer_modelled`, **new since `8178ae9f36` via `#4807`**) -> **`R12-NZONE-PHYSICS`** (helper unchanged; `optimizer.py` callers updated by `R12-NZONE-SOLVER` to pass `p.two_zone_enabled or (p.nzone_active and len(p.zone_groups) > 1)`).
- `flow_lift.py:114` and `heat_price.py:45`: comment-only references to `_simulate_step_two_zone` (no runtime branch).
- `room_record.py`: `0` `two_zone`/`lower_floor` hits at `d7de0b05fb` (**untouched**).

Non-regex hot files also assigned in Section 7: `process_plant.py` (`R12-NZONE-PHYSICS`), `room_history.py` (`R12-NZONE-LEARNER`), `ledger.py` (`R12-NZONE-SOLVER`), `diagnostics.py` / `pump_arbiter.py` / `off_restore.py` (`R12-NZONE-CYCLE-SURFACE`).

### D12 Setup Matrix (`tools/audit/enumerate.py d12-cells`, null control + optional feature interactions)

| Setup cell (absent / present) | Legacy `K=1` / ungrouped `K=2` (`CONF_ZONE_GROUPS` absent) | Stage A `K=1..32` (`CONF_ZONE_GROUPS` present) |
|---|---|---|
| Buffer (`absent` / `small` / `pass_through` / `store`) | Bitwise identical to `d7de0b05fb` | Linear air/slab `n_sub=1`; nonlinear tank energy bound & tank/valved-`UA_k` sub-step guard on small tanks (`< 35 L`); `buffer_modelled` false for explicit `K=1` `no_valve` |
| Mixing valve (`none` / `manual` / `smart_read` / `smart_write` / `valve_upper_direct_slab` / `slab_shunt`) | Bitwise identical | Unthrottled splits by `emitter_share`; throttled draws via K-circuit `ua_k` with `bypasses_valve` (orthogonal to `emitter_kind`) setting `top_k = math.inf`; `valve_write_configured` (`#4586`) honored |
| Wood tank / two-tank (`absent` / separate / joined coupling `#4333`) | Bitwise identical | Mutually exclusive with `bypasses_valve`; `wood_share(T_w, T_buf, flow_set, min(zone_temp_k))`, per-tank energy bounds, proportional starvation across `K` circuits, and `two_tank_coupling_kw` with exact `g * (1/c_buf + 1/C_w)` stiffness guard |
| `CONF_WOOD_TANK_TOP_ENTITY=absent` / `CONF_WOOD_TANK_BOTTOM_ENTITY=absent` | Bitwise identical | Stale-probe fallback via `valve_store.two_tank_active` (`:616-621`) collapses two-tank step to single-tank energy bound across all `K` circuits |
| DHW (`absent` / separate / combi / wood coil / VVC `CONF_VVC_PUMP_ENTITY`) | Bitwise identical | `P_elec` DHW/space split unchanged; space `Q_delivered` feeds `Q_group`; `process_plant.py` PR 1 D-3 `recirc_in`/`pump_dhw` gating preserved |
| Hybrid series source (`absent` / `present`) | Bitwise identical | `source_lifts` refuses `two_tank` or `zone_bypasses_valve(p)`; otherwise `valve_store.series_lift` takes all `K` circuits, `sum_k (store_k + source_k)` conserved |
| Room heat source (`absent` / `upper` / `lower` / `both` / `group_id`) | Bitwise identical | `room_source._zone_weights` maps to matching group(s) or `area_share` broadcast; `process_plant._add_hosted` (`:217-218`) maps host cleanly |
| `CONF_SOLAR_RADIATION_ENTITY=absent|present` / `solar_source=open_meteo|weather` | Bitwise identical | Sunlit dark gate `is_sunlit_interval(previous_state.solar_radiation)` (`thermal_model.py:2033`, `coordinator.py:5864`) gates all `K` group UA learners; solar gains split by `solar_share` |
| `compressor_modulation=on_off|modulating|auto` | Bitwise identical | Plant-level `P_elec -> (COP, Q_hp)` law unchanged; resulting `Q_delivered` splits across `K` groups |
| `operation_mode=auto|boost|comfort|economy|off` / `CONF_AWAY_PRESENCE_ENTITY=absent|present` | Bitwise identical | Mode comfort targets & setback mask (`#4451`) apply per group; away state in `learning_freeze` freezes all `K` group UA learners |
| `emitter=floor|radiators` | Bitwise identical | Maps to `emitter_kind="slab" | "direct"` per group; `process_plant.py` emits `"floor"` / `"radiators"` per `zone_{gid}` matching PR 1/PR 2 card check |
| `language=da|de|en|fi|nb|sv` | Unchanged | `strings.json` + all 6 `translations/*.json` and all 6 card locales updated via data-driven loops (`card_clone_copies` / `card_rule_copies` non-worsening) |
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
- `N-duplicated-rule`: `zone_learning.py` reuses `room_history.COLLINEAR_R` / `MIN_T` / `MIN_PAIRS`; `store.py` reuses `zone_groups.is_valid_group_id`; `zone_physics.py` reuses `valve_store.series_lift`, `wood_share`, `two_tank_coupling_kw`, and `_tank_bounded_draw`; `source_lifts`, `metered_step`, and `house_meter_refusal` share `zone_bypasses_valve(p)`.
- `N-unordered-tiebreak`: matrix row/col index and `collinear_pairs` tie-breaks follow `ZoneGroupSpec` sequence order, never dict/name sort.
- `N-unbounded-retention` / `D9` B4: `room_history` remains a fixed 14-day ring (`HISTORY_LENGTH = 672` at `room_history.py:31`); `diagnostics` `collinear_pairs` capped at top 32.
- `N-unload-return`: `off_restore.py` / `pump_arbiter.py` keep existing release semantics parameterized by `target_id="heat_pump"`.

---

## 6. Evidence Plan by Group and File

| Group | Failing test first | Harness / null control / goldens | Mutation proof targets |
|---|---|---|---|
| `R12-NZONE-SCHEMA` | `tests/validate.py` / `tests/features_inputs.py`: reject `K > 32`, duplicate room, unknown `peer_id`, self-loop, duplicate peer, negative/non-finite `w`, `bypasses_valve` + wood tank; prove `len(rooms) == 1` round-trip, `store.DOMAINS["thermal_learning"]` `_KINDS["slug"]` refusal, and hidden `actuation_slot` + `adjacency` survival across `EntryConfig` and `entry_config.factory_settings` (updating `_FR_LISTED` in `tests/features.py:15130,15252-15255`). | Null control: absent `CONF_ZONE_GROUPS` produces legacy `K=1`/`K=2` byte-identically. Goldens untouched. Pin `ZONE_GROUPS_MAX == rooms.ROOMS_MAX`. Register `zone_groups.py` in `tests/closures.json`. | `ZONE_GROUPS_MAX` bound, duplicate-room guard, `build_inter_zone_matrix` rejections, `bypasses_valve` + wood exclusion, `_KINDS["slug"]`, `CONF_ZONE_GROUPS` in `_WIRING`. |
| `R12-NZONE-PHYSICS` | `tests/features_model.py`: synthetic stiff `K=32` (`C_air = 0.01 kWh/K`, `G_ij = 5.0 kW/K`, `dt = 0.25 h`) asserts monotonicity, exact energy balance `< 1e-12 kWh`, `S_i` SPD M-matrix, zero `RuntimeWarning` for `emitter_kind="direct"` (`C_s=0, k_s=0`), valved small-mass (`C_0 = 0.05`, `UA_0 = 0.5`, `T_mix = 45`) zero overshoot, `bypasses_valve` on slab circuit (`top_k = math.inf`), `TOPOLOGY_TWO_TANK_4WAY` K-circuit `wood_share` + per-tank bounds + `two_tank_coupling_kw` + `g * (1/c_buf + 1/C_w)` tank sub-step stiffness + wood stale-probe fallback, `StepOperators.step_matrices(i, t_out_i, q_free_i)` match, `process_plant.py` PR 1 D-2/D-3 preservation, `slab_seed.py` & `diagnosis.py` `nzone_active` reads. | Null control: ALL `tests/golden/*.json` value-bearing fixtures (`winter_two_zone_*.json`, `shoulder_two_zone.json`, `tariff_plus_two_zone.json`, `valve_upper_direct_slab.json`, `wood_two_tank*.json`) stay byte-identical; `claimed_drift.txt` untouched. D9 benchmark (`tests/stress.py` / pinned 1-core BLAS) for `K=1,2,4,8,16,32`, reporting host CPU, `rss_attrib_mb`, and `F = 5` Pi extrapolation. | M-matrix `k_slab_eff` sign & mask, `G` symmetry cancelation, `bypasses_valve` vs `emitter_kind` orthogonality, `zone_bypasses_valve` legacy guard, tank coupling `g * (1/c_buf + 1/C_w)` stiffness term, legacy vs implicit dispatch predicate. |
| `R12-NZONE-LEARNER` | `tests/features_model.py` / `tests/features_cycle.py`: collinear group pair (`|r| >= 0.9`) and low excitation (`t < 3.0`) refuse UA update; `np.isnan(call_group[i])` rows filtered in `_step_pairs`; `rooms == ()` with `sensor_entity` fits from `FabricInterval` and emits `"no_rooms"` (`sensor_only`); `G[K, K]` invariant before/after 100 learning steps; changing one group's sensor voids only that group's anchor/samples; `learner_progress.py` reads per-group `zone_loss_samples`. | Null control: legacy `K=2` `lower_floor_loss_ratio` parity against pre-extraction `_async_learn_lower_floor_loss`; `room_history.identifiability_report` output unchanged. | Collinearity gate (`< COLLINEAR_R`), `t >= MIN_T` gate, `np.isnan(call_group[i])` filter, `learning_freeze` check, `rooms == ()` branch, per-group sensor voiding. |
| `R12-NZONE-SOLVER` | `tests/features_plan.py`: `K=4` heterogeneous comfort bounds + `CONF_ROOM_LIFT_ENABLED` lifts only the cold group; 2D `batchmath.row_sums` parity scalar vs batch; `#4450` overshoot L1/quad (`10.0`) + `#4451` `setback_mask` + `#4658` `plan_price_fn` on `min_k T_zone,k(end)`; `buffer_modelled` false on explicit `K=1` `no_valve`; `adjoint_q_gradients(ops, dJ_dx)` (unbatched `[n+1, 2K]` and batched `[B, n+1, 2K]`) matches central FD to `< 1e-7` at `K=8`; `OptimizationResult.zone_trajectories` keyed by `group_id`. | Null control: legacy `K=1`/`K=2` goldens and `ledger.py` `REFERENCE_BASIS = 5` unchanged; `claimed_drift.txt` untouched. | Per-group undershoot floor term, `setback_mask` forwarding, `buffer_modelled` `len(zone_groups) > 1` guard, `lam[n] = dJ_dx[n]` init, `zone_trajectories` keying, room-lift multi-zone gate. |
| `R12-NZONE-CYCLE-SURFACE` | `tests/entities.py` / `tests/features_surface.py`: `K=3` and `K=4` `ZoneGroupTempSensor` register for `groups[0:]` with `enabled_default=True` iff `sensor_entity` set, `False` when `K=5` or `sensor_entity is None`; `Upper`/`Lower` `unique_id`s unchanged; single HA device count == 1; `early_cutoff` holds when any active group is cold; `diagnostics` scrubs inner `"label"` globally via `_private_values` and emits `zone_identifiability` + capped `collinear_pairs`; `battery.py` & `pump_schedule.py` `nzone_active` reads. | Null control: `services.py` distinct `.const` import count `== 50` (`+0`); `D9` B6 recorded attribute JSON `<= 16,384 B` at `K=32`; `card_claimed_drift.txt` untouched. | `K <= 4` and `sensor_entity is not None` enabled-default boundary, `"label"` in `TO_REDACT`, `any_group_cold` hold, `services.py` delegated validation refusal. |
| `R12-NZONE-CONFIG-FLOW` | `tests/config_flow_steps.py`: wizard & options flow edit `K=3`, keep 1/2-zone quick toggle, omit `actuation_slot` from every rendered form while preserving a pre-seeded `actuation_slot` across submit; `flow_meter.py` & `modbus_prefill.py` handle `nzone_active` and `zone_bypasses_valve`. | Re-record `tests/golden/config_flow.json` (only golden updated in Stage A). `tests/assistant.py` pins `hpo-suggest/1`. | Absence of `actuation_slot` in schema fields, lossless carry on options submit, `K > 32` and `bypasses_valve` + wood rejection. |
| `R12-NZONE-CARD-DOCS` | `tests/card.mjs` / `tests/card_browser.mjs` / `tests/doc_claims.py`: K-zone chart series, process-topology boxes/pipes (over `R12-OWNER-PROCESS-FLOW-OVERHAUL`'s port-and-channel router), learner health rows in all 6 locales; **re-rendered `docs/img/card/` PNGs** (`docs/img/card/make_card_figures.mjs`) + step 17 `HPO_PROCESS_MATRIX_OUT` visual check (`#4798`). | `card_claimed_drift.txt` updated only for intentional card/fixture moves; `ROADMAP.md` retires Stage A and retains Stage B. | Dynamic `K` rendering loop, locale keys, zero `card_clone_copies` / `card_rule_copies` growth. |

New tracked modules (`zone_groups.py`, `zone_physics.py`, `zone_learning.py`, `zone_solver.py`) must be registered in `tests/closures.json` (via measured closure or `tests/closure.py` classification) so `tests/entities.py` does not fail on unclassified files.

---

## 7. Hot Files, Serial Position, Sibling Design Overlaps, and Round 13 Blueprint

Critical chain from `origin/plan/r12` Rev 10 (`dd41518ab8`, `ADR-R12-032`..`037`):

`R12-SEAM-kernel-time -> R12-SEAM-store -> R12-NZONE-SCHEMA -> R12-NZONE-PHYSICS -> R12-NZONE-SOLVER -> R12-NZONE-CYCLE-SURFACE -> R12-NZONE-CARD-DOCS -> R12-TEXT-product-strings -> R12-CLASS-CLOSE-GOV`

| Group | `after` dependencies | `coordinator.py` slot | Hot files |
|---|---|---|---|
| `R12-NZONE-SCHEMA` | `R12-SEAM-entry-config`, `R12-SEAM-store` | No | `entry_config.py`, `store.py`, `const.py` |
| `R12-NZONE-PHYSICS` | `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, `R12-SEAM-plant-laws` *(PR 1 `#4821` of `R12-OWNER-PROCESS-FLOW-OVERHAUL` already merged on `d7de0b05fb`)* | No | `thermal_model.py`, `valve_store.py`, `mixing_valve.py` (read), `topology.py`, `process_plant.py`, `presets.py`, `slab_seed.py`, `diagnosis.py` |
| `R12-NZONE-LEARNER` | `R12-NZONE-SCHEMA`, `R12-SEAM-learners-sysid`, `R12-SEAM-learners-admission` | **Yes (1 of 2)** | `coordinator.py`, `fabric_learning.py`, `sysid.py`, `room_history.py`, `learner_progress.py` |
| `R12-NZONE-SOLVER` | `R12-NZONE-PHYSICS`, `R12-SEAM-solver-objective`, `R12-SEAM-money-settlement`, `R12-SEAM-modes` | No | `optimizer.py`, `rooms.py`, `ledger.py` |
| `R12-NZONE-CYCLE-SURFACE` | `R12-NZONE-SOLVER`, `R12-NZONE-LEARNER`, `R12-SEAM-solver-publish`, `R12-SEAM-inputs-freshness`, `R12-SEAM-cycle`, `R12-SEAM-entity-metadata`, `R12-SEAM-services-repairs` *(coordinate ordering with `R12-SEAM-actuation-release`, below)* | **Yes (2 of 2)** | `coordinator.py`, `payload.py`, `early_cutoff.py`, `room_source.py`, `services.py`, `services.yaml`, `diagnostics.py`, `sensor.py`, `pump_arbiter.py`, `off_restore.py`, `battery.py`, `pump_schedule.py` |
| `R12-NZONE-CONFIG-FLOW` | `R12-NZONE-SCHEMA`, `R12-SEAM-config-flow-input`, `R12-SEAM-config-validation` | No | `config_flow.py`, `assistant.py`, `assistant_flow.py`, `flow_meter.py`, `modbus_prefill.py`, `strings.json`, `translations/*.json` |
| `R12-NZONE-CARD-DOCS` | `R12-NZONE-CYCLE-SURFACE`, `R12-NZONE-CONFIG-FLOW`, `R12-SEAM-card-data`, `R12-SEAM-card-visual`, `R12-OWNER-PROCESS-FLOW-OVERHAUL` | No | `www/heatpump-optimizer-card.js`, `ROADMAP.md`, `README.md`, `docs/*.md`, `docs/img/card/*` |

### Open Sibling `design/*` Overlap & `after` Interaction Check (`design-review.md` step 5)

| Sibling ref (status) | Overlapping files | Owning-seam interaction & ordering |
|---|---|---|
| `origin/design/r12-owner-process-flow-overhaul-r3` (`5c0b8f785f`, approved `b8b6ca04bd`) | `process_plant.py` (PR 1 **merged** at `2f7dc0a1eb`), `www/heatpump-optimizer-card.js`, `tests/card.mjs`, `tests/card_browser.mjs`, `docs/dashboard-card.md` (PR 2 & PR 3 pending) | `R12-NZONE-PHYSICS` builds directly on PR 1's `process_plant.py` (`_Builder.pump_inlet`, D-3 `recirc_in`/`pump_dhw`, D-2 Option B non-zone tees untouched); `R12-NZONE-CARD-DOCS` already lists `R12-OWNER-PROCESS-FLOW-OVERHAUL` in `after` (`ADR-R12-037`, carry `dr2-6`) and renders dynamic `K` zones on the port-and-channel router with `#4798` PNG review. |
| `origin/design/r12-seam-actuation-release-r2` (`b756ba1997`, approved `92691d53d1`) | `coordinator.py`, `pump_arbiter.py`, `off_restore.py`, `sensor.py` | No owning-seam conflict: Stage 0 reliability/availability hardening (`#4400`, `#4409`, `#4499`, `#4589`) vs Stage A `target_id="heat_pump"` descriptor + `ZoneGroupTempSensor`. **`R12-SEAM-actuation-release` is absent from `R12-NZONE-CYCLE-SURFACE`'s `after` list in `wave-r12-groups.json`** — `decision: orchestrator` to add that `after` edge (or merge `actuation-release` first) before dispatching `CYCLE-SURFACE` to avoid rebase churn. |
| `origin/design/r12-seam-solver-objective` (`a89032dab0`, approved `ea23688a2d`) | `optimizer.py`, `thermal_model.py` (`valve_write_configured`) | Already in `R12-NZONE-SOLVER` `after`. `zone_solver.py` inherits `#4450` (`_comfort_terms_batch` overshoot `5.0 -> 10.0` + L1 ceiling penalty scaled by `_floor_l1_scale`), `#4451` (optional `setback_mask`), `#4658` (`_terminal_cost` / `_terminal_cost_batch` `tail_floor` / `plan_price_fn` reading `min_k T_zone,k(end)`), `#4690` (5-tuple `_shipped_and_received`), `#4590` (`rp_cache`), and `#4586` (`valve_write_configured`). |
| `origin/design/r12-seam-inputs-freshness-r3` (`9cbd4e89a7`), `origin/design/design-r12-seam-entity-metadata` (`cdc0068ede`) | `coordinator.py`, `sensor.py` | Both already listed in `R12-NZONE-CYCLE-SURFACE` `after`. |
| `origin/design/r12-seam-test-gates` (`fc1903ca90`), `origin/design/r12-eval-regret-installs` (`5559d8414a`) | None on Stage A owning seams | Disjoint (`test-gates` touches test harnesses/rules; `eval-regret-installs` touches evaluation scripts). |

- **Coordinator concurrency:** peak Stage A concurrency is `1` under `--coordinator-cap 3` because `R12-NZONE-CYCLE-SURFACE` waits on `R12-NZONE-LEARNER`. None of the newly assigned single-owner files (`slab_seed.py`, `diagnosis.py`, `learner_progress.py`, `battery.py`, `pump_schedule.py`, `flow_meter.py`, `modbus_prefill.py`) pulls `coordinator.py` into a third group.
- **Roster sync note:** on the next `origin/plan/r12` re-cut, append those 7 single-owner files (plus `services.yaml`, `translations/*.json`, and `docs/img/card/`) to their matching `wave-r12-groups.json` `files` lists, and confirm `R12-SEAM-actuation-release` ordering before `R12-NZONE-CYCLE-SURFACE`.
- **Carries owed downstream:** `R12-TEXT-product-strings`, `R12-TEXT-docs-setup`, and `R12-TEXT-comments-production` wait on `R12-NZONE-CONFIG-FLOW` and `R12-NZONE-CARD-DOCS`; `R12-TEXT-docs-mechanics` waits on `R12-NZONE-CARD-DOCS`; `R12-CLASS-CLOSE-PRODUCT` waits on all 7 `R12-NZONE-*` groups.
- **Revalidation before dispatch (`designer.md` step 9):** before `R12-NZONE-PHYSICS` fixer dispatches, re-read merged diffs of `R12-NZONE-SCHEMA`, `R12-SEAM-plant-shape`, and `R12-SEAM-plant-laws`; if any signature moved (e.g., `valve_store.py` or `ThermalParameters`), revise this note before dispatch.

### Round 13 Stage B (`One zone per room`) Zero-Migration Blueprint

1. **`R13-PER-ROOM-SOLVER-ALLOC`:** activates `Q_group[B, K, n]` allocation via `zone_solver.adjoint_q_gradients` and `allocate_group_heat_qp` on top of unchanged `StepOperators` and `P_elec` compressor law, gated on Round 12 live `zone_identifiability` evidence.
2. **`R13-PER-ROOM-ACTUATION-CLIMATE`:** activates `ZoneActuationSlot` (`climate_entities`, `valve_entities`, `control_mode`, `min_flow_share`) and parameterized `target_id` descriptors in `pump_arbiter.py`, `off_restore.py`, and `early_cutoff.py` with read-back, hold, and unload-restore guarantees.
3. **`R13-PER-ROOM-FLOW-CARD`:** exposes `ZoneActuationSlot` pickers in `config_flow.py` and per-room valve/setpoint status on `payload.ZoneView` in the dashboard card.

---

## 8. Notes for the Fixers (Carried Constraints)

- `Carry: R12-NZONE-SCHEMA (item nz-1)`: do not import `rooms.py` from `zone_groups.py`; keep `config_flow.py:2613` reading `rooms.ROOMS_MAX` and assert `ZONE_GROUPS_MAX == rooms.ROOMS_MAX` in tests to keep `rooms.py:40`'s mutation pin intact and avoid a cycle through `payload.py`.
- `Carry: R12-NZONE-SCHEMA (item nz-7)`: put top-level `CONF_ZONE_GROUPS` (carrying nested `adjacency` and hidden `actuation_slot`) in `entry_config._WIRING` (`FACTORY_KEPT`), never in `store.DOMAINS`; add `_KINDS["slug"]` in `store.py` delegating to `zone_groups.is_valid_group_id` and bind `zone_loss_ratios` specifically to `LOWER_FLOOR_LOSS_RATIO_MIN..MAX` (`const.py:1686-1687`).
- `Carry: R12-NZONE-SCHEMA (item nz-8)`: in `build_inter_zone_matrix`, reject unknown `peer_id`, self-loop, duplicate peer, and negative/non-finite conductance `w` with `ValueError`.
- `Carry: R12-NZONE-SCHEMA (item dr2-4)`: adding `CONF_ZONE_GROUPS` to `entry_config._WIRING` / `FACTORY_KEPT` requires updating `_FR_LISTED` in `tests/features.py:15130` (asserted against `_FR_OPTION_KEYS` / `_FR_ENTITY_KEYS` at `:15252-15255`).
- `Carry: R12-NZONE-PHYSICS (item nz-2)`: keep division rather than reciprocal multiplication (`* (1/dt)`) in `step_legacy_two_zone` and K-circuit `TOPOLOGY_TWO_TANK_4WAY` energy bounds so ungrouped `K=2` stays bit-identical to `d7de0b05fb` (see `thermal_model.py:2378-2382`).
- `Carry: R12-NZONE-PHYSICS (item nz-3)`: sub-step only the nonlinear valve/tank draw (or fold `UA_k` implicitly into the heated node) when valved `UA_k / C_eff_k * dt > EULER_MONOTONE_MAX_RATIO` or tank stiffness `> EULER_MONOTONE_MAX_RATIO`; never trigger sub-stepping from linear air/slab stiffness when `nzone_active`.
- `Carry: R12-NZONE-PHYSICS (item nz-9)`: mask denominators in `alpha_k`, `k_slab_eff`, and `beta_k` for `is_slab[k] == False` (`C_{s,k} == 0, k_{s,k} == 0`) to prevent `0/0` `RuntimeWarning`/`NaN`.
- `Carry: R12-NZONE-PHYSICS (item dr2-1)`: in `valve_store.source_lifts` (`:510-514`), `metered_step` (`:696`), and `flow_meter.house_meter_refusal` (`:254`), use shared `zone_bypasses_valve(p)` so legacy `not p.nzone_active` preserves `p.two_zone_enabled and (two_tank or p.slab_fed_direct)` / `p.two_zone_enabled and p.slab_fed_direct` verbatim.
- `Carry: R12-NZONE-PHYSICS (item dr2-2)`: in the tank sub-step stiffness guard, use the exact coupled two-tank eigenvalue `g * (1.0 / c_buf + 1.0 / C_w)` (bounded above by `2 * g / min(c_buf, C_w)` rather than `g / min(c_buf, C_w)`).
- `Carry: R12-NZONE-PHYSICS (item dr-2)`: keep `floor_temp = min_k zone_temp_k` (zone state temperature, never comfort target `T_target,k`) and multiply `p.internal_gains` by each group's `area_share` inside `nzone_flow_set` (matching `valve_store.py:187`).
- `Carry: R12-NZONE-PHYSICS (item pr1-sync)`: preserve PR 1 (`2f7dc0a1eb`) `_Builder.pump_inlet`, D-3 conditional `recirc_in`/`pump_dhw` (`process_plant.py:193-210`), and D-2 Option B non-zone edge builders (`:263-324`), generalizing only dynamic zone place names (`:52,:143,:217-218,:225-235,:238-245,:327-349`).
- `Carry: R12-NZONE-LEARNER (item dr2-5)`: when reusing `room_history._step_pairs` (`:263`) for aggregated `t_group` / `call_group` arrays, filter out rows where `np.isnan(call_group[i])` (matching `room_history.py:325`'s `columns["call"][i] is not None`); `room_record.py` is untouched (0 hits at `d7de0b05fb`).
- `Carry: R12-NZONE-SOLVER (item dr2-3)`: explicit `lam @ A_i` / `lam @ B_i` executes `~5.9e5` MACs at `K=32, n=96` (or `~9.8e4` MACs if factored through `s_inv[i].T @ (lam_a + alpha * lam_s)`); differentiate through step-dependent `UA_k` and valve saturation if Round 13 folds `UA_k` into `S_i` implicitly.
- `Carry: R12-NZONE-SOLVER (item dr-3)`: `batchmath.row_sums` (`batchmath.py:30-68`) requires 2D `(B, n)` input (`:46`), never 3D `[B, K, n]`; slice per `k` or reshape `(B * K, n)`. Reconcile `0.5 * weight` vs normalized `area_share` weighting with `optimizer.py:3858-3888,5815` (`_floor_l1_scale`) and `#4450`/`#4451`/`#4658` from `R12-SEAM-solver-objective`.
- `Carry: R12-NZONE-SOLVER (item bm-1)`: update `mixing_valve.buffer_modelled` callers (`optimizer.py:4242,6402,6406,6640,6642`) to pass `p.two_zone_enabled or (p.nzone_active and len(p.zone_groups) > 1)` so explicit `K=1` `no_valve` does not falsely model a buffer tank.
- `Carry: R12-NZONE-CYCLE-SURFACE (item nz-4)`: `services.py` sits at exactly `50` distinct `.const` names on `d7de0b05fb` (`const_modules_over_50 = 4` in `tests/structure_budgets.json`); add `+0` `.const` imports.
- `Carry: R12-NZONE-CYCLE-SURFACE (item nz-10)`: add `"label"` (not `"zone_labels"`) to `diagnostics.TO_REDACT` (`diagnostics.py:116`) and keep per-group diagnostic labels under key `"label"` so `_private_values` (`:143-156`) scrubs them globally.
- `Carry: R12-NZONE-CYCLE-SURFACE (item nz-11)`: register `ZoneGroupTempSensor` for all `groups[0:]` when `nzone_active` and `K >= 3`, with `entity_registry_enabled_default = (3 <= K <= 4) and (group.sensor_entity is not None)` and unavailable when `sensor_entity is None`.
- `Carry: R12-NZONE-CONFIG-FLOW (item nz-5)`: preserve an existing `actuation_slot` dict on options save even though no Stage A field renders it.
- `Carry: R12-NZONE-CARD-DOCS (item dr2-6)`: rebase onto `R12-OWNER-PROCESS-FLOW-OVERHAUL` PR 2/PR 3 when dispatched, re-render affected `docs/img/card/` screenshots (`make_card_figures.mjs`), comply with `#4798` (`fix-review.md` step 17) rendered PNG review, and keep zero growth on `card_clone_copies` and `card_rule_copies` (item `nz-6`).
