## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r13-nzone-proto-p6a model=pro
- Role/Topic: `fixer` / `r13-nzone-proto-p6a`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182`
- Expected return ref(s): `refs/heads/handoff/r13-nzone-proto-p6a`, `refs/heads/handoff-body/r13-nzone-proto-p6a`

---

CLOUD PROTOTYPE BUILD — Round 13 True N-Zone / Per-Room Model (Phase 2 Parallel Track: R13-NZONE-P6a Pure Actuation & Safety Seam).
Base ref: origin/handoff/r12-batch-r-plus-combi-layered @ bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182
Return ref: refs/heads/handoff/r13-nzone-p6a-v1 (DO NOT open a PR yet — R12 v12.0.0 closes first!)

Goal: Implement R13-NZONE-P6a from our Design-review-approved Revision 2 design (§2, §6.1–§6.4, §7, §9):
1. Pure `custom_components/heatpump_optimizer/zone_actuation.py` implementing:
   - Single `current_temperature`-anchored TRV setpoint mapping (`climate_setpoint`), `valve_position` (0-100%), and `switch_duty` wax actuators, with battery-saving dwell (>=30 min), deadband (>=0.5 K), bounded adaptive thermistor offset `bias_k`, C3-C7 + `rooms.py:largest_shortfall` self-feedback guard, and user manual-override latch (120 min).
   - Physics-derived hydraulic min-flow floor `rho_min_flow = min(1.0, max(0.25, Q_min_th / (UA_total * max(T_out_max - T_air_ref, 5.0))))` reconciled jointly with C9 (`min_flow_share`) and C14 (`shift_in_force` / `FlowCurveBias` measured water less `shift_in_force`), plus `FLOW_SUPPLY_MAX_C` pre-shift check!
   - `store_schema.DOMAINS["zone_actuation"]` registration, synchronous load-before-first-write hydration on HA reload, `async_unload_entry` cleanup, and unified release via `pump_arbiter.run_writers` + `off_restore.Restorer`.
   - Zero `coordinator.py` attribute bloat (`+0` `coordinator_attrs`, `WeakKeyDictionary` side table, `<= +2` LOC hook, paid down via `mixing_valve.py` helper extraction if needed so 0 `structure_budgets.json` raises!).
2. Add comprehensive standalone tests covering C9+C14 joint invariant, hydraulic min-flow clamp, override latch, HA reload hydration before first write, shadow-first E7 mode, strict mypy 0 errors, and 0 `structure_budgets.json` raises!
Commit as tvofi <70032254+tvofi@users.noreply.github.com> and push to refs/heads/handoff/r13-nzone-p6a-v1.

=== APPROVED REVISION 2 DESIGN SPEC ===
# Round 13 Design Note: True N-Zone / Per-Room Thermal, Learning & Optimization Model (Stage B) — Revision 2

- **Status**: Revision 2 (revises initial draft after `b0615071` adversarial design review `Design review: revise r13-nzone-design.md architecture-unsound`; read-only, zero production code written)
- **Contract**: `dev/governance/roles/designer.md` (decision 0014), `design-review.md`, `D7.md`, `D9.md` (`criteria/D9-criteria.md`), `D12.md`
- **Baseline SHAs read**:
  - `origin/main` (`d3641977329` / `5058e9d1086f` — post-R12 `v11.3.x`, including `dev/audit/rounds/round12/design-nzone-r13/{RECONCILIATION.md, r13-per-room/*}`)
  - `origin/design/r13-per-room-r5` (`50a19362678f`, approved `design-verdict/r13-per-room` `6cd951234694`)
  - `origin/handoff/r12-batch-r-r5-over-r9g` (`d0c21d0327e` — `R12-ONE-ENGINE` exact matrix-exponential `zone_physics.py`, `_zone_spans`, `zone_solver.py`, `#4952 r9g`)
  - `origin/handoff/r12-batch-r-plus-combi-layered` (`bd31cd4bf8b` — `Batch R r5` + `R12-OWNER-COMBI-LAYERED` two-tank `one_store` & `valve_store.buffer_charged`)
  - `origin/handoff/r12-batch-e-r6-over-r9g` (`6255bc3510d` — `R12-OWNER-EMITTER-CONDUCTANCE` `emitters.py`, `emitter_learning.py`, `store_schema.py`)
  - `origin/design/r12-nzone-physics-r2` (`b41ce49608`) & `origin/design/r12-one-engine` (`819eae91ebd7`)

### Summary of Revision 2 Changes (Closing All 6 Blocking Review Findings)

| Review Point | Resolution in Revision 2 | Section |
|---|---|---|
| **1. Energy conservation & double-damping** | Removed isolated scalar self-damping $\kappa_{k,i}$ completely; retained `zone_physics.py`'s exact `n_sub` sub-stepping + `valve_store.tank_bounded_draw` so $q_{\text{removed\_from\_loop},i} + q_{\text{second\_source},i} \equiv \sum_k q_{k,\text{room},i}$ to $< 10^{-12}\text{ kWh}$ with zero double-damping against $\Gamma_i$. | §3.2 |
| **2. Discrete adjoint consistency & completeness** | Enforced single consistent smooth objective $(\tilde{J}, \nabla \tilde{J})$ for L-BFGS-B Wolfe conditions (sharp $J$ used only outside L-BFGS-B for candidate ranking); added `BENT_MIN_K` softplus floor on $\Delta T^{0.3}$; specified exact two-level reverse tape over `n_sub` inner loop + outer `store_below_kw` / `buffer_charged` + `tank_bounded_draw` / `WOOD_TANK_MAX_TEMP` / `min_electrical_power`; stated `StepOperators` LTI-invariance precondition explicitly. | §5.1–§5.3 |
| **3. `Batch E` `emitter_learning.py` prior corruption** | Refactored `EmitterLearner` to persist **data precision only** (`A_data`, `B_data`), recomputing $A = A_0 + A_{\text{data}}$ on solve so `_fade` (`*= w`) and `_reset_changed_zones` (zero row/col `i` of `A_data`) never corrupt off-diagonal prior precision; calibrated $\sigma_h = \sqrt{0.70^2 - 0.25^2}$ for exact $K=1$ parity; added PSD-projected `Batch E` snapshot migration. | §4.2 |
| **4. TRV inversion, hydraulic lockout & `store_schema.DOMAINS`** | Replaced contradictory TRV formula with one consistent `current_temperature`-anchored ceiling mapping (preserving `r13-per-room` C3–C6 + onboard thermistor offset handling); derived $\rho_{\text{min\_flow}}$ physically from $Q_{\text{min,th}} / (UA_{\text{total}}(T_{\text{out,max}} - T_{\text{air,ref}}))$ reconciled with C9; fixed `store_schema.DOMAINS` + `off_restore.Restorer` + synchronous load-before-first-write hydration and `async_unload_entry` cleanup. | §6.1–§6.4 |
| **5. Reconciliation with `r13-per-room/`** | Added dedicated reconciliation section explicitly layering over `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/` and preserving **E8 (`throttled_valve`)**, **C14 (`FlowCurveBias` measured water less `shift_in_force`)**, **C9 + C14** joint test invariant, and `rooms.py:largest_shortfall` self-feedback guard. | §2 |
| **6. `D12` matrix, `P6a`/`P6b` split, UI preview & zero-headroom budget payment** | Split `P6` into **`P6a`** (backend actuation) and **`P6b`** (config flow + card + mandatory Playwright rendered preview across light/dark, desktop/mobile, 1 & 32 rooms); added complete 13-row `D12` setup matrix; added concrete `structure_budgets.json` payment plan for `optimizer.py` and `coordinator.py` (`<= 0` net delta). | §7, §9, §10 |

---

## 1. Executive Summary & Post-R12 Starting Position

Round 12 shipped the complete **Stage A (Passive Zone Groups)** substrate:
1. **Unified Zone List (`zone_groups.py`, `R12-ONE-ENGINE`)**: Every house ($K=1$, legacy $K=2$, or configured zone groups $K \in [1, 32]$, `ZONE_GROUPS_MAX = ROOMS_MAX = 32`) runs through `ThermalParameters.zones`, with `legacy_zone_groups(p)` adapting $K \in \{1, 2\}$ losslessly.
2. **Exact Generalized Integrator (`zone_physics.py`)**: Exact matrix exponential via symmetric eigendecomposition of $C^{-1/2} G C^{-1/2}$ over $N = K + K_{\text{slab}} \le 2K$ nodes (`StepOperators`), unconditionally monotone at any $\Delta t$ and any room mass, plus span-prefix batching (`_zone_spans`, `_SPAN_STEPS = 8`).
3. **Generalized Multi-Zone Solver & Learners (`zone_solver.py`, `zone_learning.py`, `emitter_learning.py`)**: Per-zone comfort bands, per-zone heat-loss ratios gated on `room_history.identifiability_report` ($|r|<0.9, t\ge 3.0$), and an $N \times N$ Bayesian ridge `EmitterLearner` combining 1–6 h store-balance windows and 24 h per-zone energy-balance windows.
4. **Unified Storage Coupling (`valve_store.py`, `bd31cd4bf8b`)**: Single buffer, layered/uniform/tank-in-tank combi (`one_store`, `dhw_charge_below`, `buffer_charged`), two-tank wood+buffer, and series second-source lift (`SecondSource`) all execute inside `simulate_nzone`.

**What Round 13 Stage B Adds:**
- Per-zone controllable valve / TRV ceiling modulation $u_{k,i} \in [0, 1]$ co-optimized with compressor power $P_{\text{space},i}$ via an **exact reverse-mode discrete adjoint** (`zone_adjoint.py`) — keeping Raspberry Pi 4 solve times well within `D9` budgets (`~1.1 Pi s` at $K=8$, `~2.0 Pi s` at $K=12$, `~9.5 Pi s` at $K=32$) while preserving **0 ULP bitwise parity** when no zone is actuated.
- Hierarchical partial-pooling emitter conductance learning (`A_data`/`B_data` split + Sherman-Morrison prior $A_0$) so partially sensed houses pool cleanly without biasing sensed rooms, forming the exact substrate needed by `R13-VALVE-UA-LEARN` to eventually lift **E8 (`throttled_valve`)**.
- Pure per-zone actuation, override respect, C9 hydraulic minimum-flow protection, C14 `FlowCurveBias` de-biasing, and crash-safe `off_restore.Restorer` teardown in `zone_actuation.py`, with **zero `structure_budgets.json` raises**.

---

## 2. Reconciliation with `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/`

`origin/main` already carries the Round 12 reconciled Round 13 per-room design (`dev/audit/rounds/round12/design-nzone-r13/RECONCILIATION.md` at `5058e9d1086f` and `r13-per-room/{design,answers,part-1-solver,part-2-actuation,part-3-flow-card,recut-valve}.md` from `origin/design/r13-per-room-r5` `50a19362678f`, approved at `design-verdict/r13-per-room` `6cd951234694`).

**Layering & Supersession Relationship**:
`r13-nzone-design.md` **unifies and extends `r13-per-room/`** onto the post-R12 `R12-ONE-ENGINE` (`d0c21d0327e`) + `Batch E` (`6255bc3510d`) + `Combi-Layered` (`bd31cd4bf8b`) architecture:
- It replaces `r13-per-room/` Part 1's heuristic ceiling-search loop with the exact continuous reverse-mode discrete adjoint (`zone_adjoint.py`) over `(P_space, u)`, enabling true coupled multi-room thermal preheating and storage co-optimization at $K=1..32$ within `D9` Pi budgets.
- It **preserves verbatim every class-closing invariant and coordinator ruling** established in `r13-per-room-r5`:

| `r13-per-room` Invariant | Preserved Contract in This Design | Owning Group |
|---|---|---|
| **E8 (`throttled_valve` gate)** | `not mixing_valve.is_throttling(p.mixing_valve_mode)` (matching `zone_physics.py:299`, regardless of `buffer_tank_volume` — so small-buffer `<100 L` valved installs also read `T throttled_valve`). Throttling-valve houses stay **gated off from Stage B live actuation** until `R13-VALVE-UA-LEARN` commits its buffer-residual harness and clears all 5 round-3 wrong-model cells (`equal rooms \| leaky light`, `one room wanted at 17 \| leaky light`, `one small emitter \| at wanted \| leaky light`, etc.) across the full weather set at 30 min. | `P4`, `P5`, `P6a` (gate), `R13-VALVE-UA-LEARN` (lift) |
| **C14 (`FlowCurveBias` shift de-biasing)** | Universal rule: **measured water less `shift_in_force`** before any comparison with today's curve or map across `pump_arbiter._map_inputs`, `flow_anchor.note` (`space_inlet`), `coordinator._fold_flow_lift` (using closing interval's `pending["shift_in_force"]`, checking physical `supply > FLOW_SUPPLY_MAX_C` (`75.0 °C`) *before* subtracting shift), `_hold_sweep`/`sweep_band_k`, and displacement clip scoped to plan step only (never inside the clip shared by boost, manual plan, and climate entity). Unmoved sibling readers (`_full_draw_c`, `_feedback`, `_pass_record`, `_report_write`, `fold_coupling`, `_watch_lift`, `_cop_reference_curve`, `draw_range.py`, `flow_lift.fold_charge`) remain untouched per `part-2-actuation.md`. | `P6a` |
| **C9 + C14 joint test invariant** | `tests/room_plant.py` MUST run minimum-flow lift (**C9**, `floor > 0`) **together in the same call** with a water-commanding pump (**C14**), because C9's common ceiling lift changes C14's `shift_in_force` in the same step. | `P4`, `P6a` |
| **C3 (Safe lower ceiling bound)** | Lower bound of any commanded TRV ceiling is the room's highest wanted temperature over the day (`zone_configs`, excluding away/holiday) plus half the TRV band — so no room is held cold for another room's sake, and if HA stops, the room stays warm at every later hour. `"valve"` mode stays stored-as-monitor until fail-open hardware is confirmed (Owner Decision D1). | `P1`, `P4`, `P6a` |
| **C4–C7 (Write cadence, read-back, person override, silence)** | Rises written immediately; drops rate-limited to 4 blocks/day + deadband. Opening is always computed from **reported** setpoint (C5). User manual change wins immediately until next day/night boundary and $\ge 2$ h (C6). Silent/stale thermostat pauses writes, plans at last reported setpoint (`room_history.py`), and counts as `0` in C9 minimum flow (C7). | `P6a` |
| **E7 (Shadow gate)** | Newly enabled rooms stay in `watching` (shadow) mode until `7 of 10` days confirm ceiling gain (C13) before live writes activate. | `P6a`, `P6b` |
| **`rooms.py:largest_shortfall` trap** | Once `zone_actuation.py` commands a room's thermostat setpoint, `rooms.py:largest_shortfall` MUST ignore that commanded setpoint (reading the group's configured wanted target instead) so the optimizer never chases its own written setpoint! | `P6a` |
| **Repo drift (`68cabfb91f`)** | Restore `ZoneActuationSlot` in `zone_groups.py` (`P1`) and preserve any stored `"valve"` slot byte-for-byte on options save (`P6b`). | `P1`, `P6b` |

---

## 3. Generalized $N$-Zone Thermal Physics & Storage Coupling

### 3.1 Continuous-Time $N$-Node Coupled State-Space Model (Exact `StepOperators`)

For $K \in \{1, \dots, 32\}$ thermal zones and $K_{\text{slab}} \le K$ slab-equipped zones, let $x = (T_{\text{air}} \in \mathbb{R}^K,\; T_{\text{slab}} \in \mathbb{R}^{K_{\text{slab}}}) \in \mathbb{R}^N$ ($N = K + K_{\text{slab}}$). Across sub-step duration $\Delta t = \Delta t_{\text{step}} / n_{\text{sub}} > 0$ with weather-adjusted losses $U_{\text{eff},i} \in \mathbb{R}_{>0}^K$, symmetric topology-derived inter-zone conductance $G_{\text{iz}} \in \mathbb{R}_{\ge 0}^{K \times K}$ (never fitted online, `ADR-R12-034`), slab-to-air conductances $k_s \in \mathbb{R}_{>0}^{K_{\text{slab}}}$, and capacitances $C = \operatorname{diag}(C_{\text{air}}, C_{\text{slab}})$:

$$C \dot{x}(t) = -G_i\,x(t) + q_{\text{env},i} + B_{\text{em}}\,q_{\text{em},i}$$

$$x_{i,s+1} = \Phi_i\,x_{i,s} + \Gamma_i\,\big(q_{\text{env},i} + B_{\text{em}}\,q_{\text{em},i,s}\big)$$

where $\Phi_i \ge 0$ and $\Gamma_i \ge 0$ are computed once per horizon step via `zone_physics.py:_operators` (symmetric eigendecomposition of $C^{-1/2} G_i C^{-1/2}$).

**Hard LTI-Invariance Precondition (`StepOperators`)**:
`StepOperators` ($\Phi_i, \Gamma_i$) MUST remain independent of the per-zone opening decision $u_{k,i}$: emitter heat $q_{\text{em},i,s}(u_{k,i})$ enters **strictly as an explicit piecewise-constant input** (`driven[n_nodes:]` at `zone_physics.py:397`), NEVER folded into the conductance matrix $G_i$. This guarantees:
1. `_operators` is factored **once per solve** (not once per L-BFGS-B evaluation), preserving `D9` Pi performance.
2. Exact discrete M-matrix positivity ($\Phi_i \ge 0, \Gamma_i \ge 0$) and exact node-level energy conservation hold unconditionally.

### 3.2 Controllable Per-Zone Valve Law, Exact Energy Conservation & `n_sub` Sub-Stepping

Each zone $k$ has a normalized opening factor $u_{k,i} \in [u_{k,\min}, 1]$ (`u_{k,i} \equiv 1` when `actuation_slot is None`):
$$UA_k(u_{k,i}) = UA_k^{\text{open}} \cdot \big(\epsilon_k + (1 - \epsilon_k)\,u_{k,i}\big)$$
where $UA_k^{\text{open}}$ comes strictly from the single emitter owner (`emitters.py`), and $\epsilon_k \in [0, 1)$ is the closed-thermostat leakage fraction (`CLOSED_THERMOSTAT_PART = 0.1` for passive thermostatic heads with exposed risers, `0.0` for isolated manifold circuits).

**No Scalar Self-Damping — Exact `n_sub` Energy Conservation**:
Revision 2 **explicitly rejects** any isolated scalar self-damping multiplier $\frac{1-e^{-\kappa \Delta t}}{\kappa \Delta t}$ (which double-damps against `StepOperators`'s $\Gamma_i$ and risks loop-to-room energy discrepancy). Instead:
- Stiffness of both tank-to-circuit and circuit-to-small-room explicit flows is handled solely by `zone_physics.py:nzone_substeps`, which evaluates `worst = max(tanks, float((ua_max / zones.c_node).max()))` and chooses $n_{\text{sub}} = \max(1, \lceil \text{worst} \cdot \Delta t_{\text{step}} / \text{EULER\_MONOTONE\_MAX\_RATIO} \rceil)$ (for a tiny $0.04\text{ kWh/K}$ bathroom behind a $0.25\text{ kW/K}$ valved circuit at $\Delta t_{\text{step}} = 0.25\text{ h}$, $n_{\text{sub}} = 2$, adding `< 0.2 ms` to a $B=1$ forward+adjoint pass!).
- **Exact Conservation Law (Mandatory Assertion)**: In every sub-step $s \in \{0, \dots, n_{\text{sub}}-1\}$:
  - **Unvalved direct plant (`not throttled`)**:
    $$w_{k,i}(u_i) = \frac{UA_k(u_{k,i})}{\sum_{j=1}^K UA_j(u_{j,i})}, \qquad q_{k,i,s}^{\text{raw}} = w_{k,i}(u_i)\,(Q_{\text{pump},i,s} + Q_{\text{ext},i}), \qquad q_{k,i,s} = q_{k,i,s}^{\text{raw}} - q_{\text{over},k,i,s}$$
    where $q_{\text{over},k,i,s}$ is `direct_excess_kw` evaluated with active conductance $UA_k(u_{k,i})$, and `refused` $= \sum_k q_{\text{over},k,i,s}$. Thus:
    $$\sum_{k=1}^K q_{k,i,s} + q_{\text{refused},i,s} \equiv Q_{\text{pump},i,s} + Q_{\text{ext},i} \qquad (\text{exact to } < 10^{-12}\text{ kWh}).$$
  - **Valved plant (`throttled`, gated behind E8 until `R13-VALVE-UA-LEARN` lands)**:
    `valve_store.nzone_valve_delivery` computes raw bent circuit deliveries $q_{k,i,s}^{\text{raw}} = UA_k(u_{k,i})\,\Delta T_{k,i,s}\,(\Delta T_{k,i,s}/30)^{\beta_k}$, applies `tank_bounded_draw` (producing `got.stores` and optional `got.source`), deducts `drawn = sum_circuits(got.stores)` from `buffer`, and passes the **identical** vector `flows.emitter_kw = got.stores + got.source` into `step_nodes(ops.laws[i], driven, rise[i])`! Thus:
    $$\sum_{k=1}^K q_{k,\text{room},i,s} \equiv q_{\text{removed\_from\_loop},i,s} + q_{\text{second\_source},i,s} \qquad (\text{exact to } < 10^{-12}\text{ kWh}).$$
- **Outer Combi-Layered Step (`bd31cd4bf8b:zone_physics.py:405-410`)**: After the `n_sub` inner loop completes for outer step $i$, if `store_below_kw is not None`, `buffer, below_over = valve_store.buffer_charged(p, buffer, store_below_kw[i], dt * n_sub)` applies once per outer step, conserving `below_kw == buffer_gain + below_over` to $< 10^{-12}\text{ kWh}$.

### 3.3 Exact Reduction Proof ($N=1$ and $N=2$ Parity)

1. When `all(g.actuation_slot is None for g in p.zones)` (no active Stage B zones), `zone_open` is `None`: `zone_physics.py` executes the exact post-R12 `bd31cd4bf8b` code path, `optimizer.py` runs Stage A untouched, and `zone_actuation.py` is a no-op -> **0 ULP bitwise parity** at $N=1$ and $N=2$ across all golden fixtures.
2. When `zone_open = np.ones((n, K))`, $UA_k(1) = UA_k^{\text{open}}(\epsilon_k + 1 - \epsilon_k) = UA_k^{\text{open}}$, reducing every equation algebraically to post-R12 (`< 1e-12` K parity test).

---

## 4. Per-Zone Emitter Conductance & Loss Learning (Generalizing `Batch E`)

### 4.1 Hierarchical Partial-Pooling Prior (Sherman-Morrison)

To prevent unpooled shrinkage drift when $M < N$ rooms are sensed (where `Batch E`'s diagonal prior $A_0 = \sigma_0^{-2} I$ pulls unsensed rooms toward `1.0` and forces store-balance windows to bias sensed rooms in the opposite direction), model zone scales hierarchically:
$$x_k = x_{\text{prior},k} + \delta_{\text{house}} + \eta_k, \qquad \delta_{\text{house}} \sim \mathcal{N}(0, \sigma_h^2), \qquad \eta_k \stackrel{\text{iid}}{\sim} \mathcal{N}(0, \sigma_z^2)$$
with $\sigma_z = 0.25$ and $\sigma_h = \sqrt{\text{PRIOR\_REL\_SD}^2 - \sigma_z^2} = \sqrt{0.70^2 - 0.25^2} \approx 0.653835$.

By Sherman-Morrison, the exact prior precision matrix is strictly SPD for all $K \ge 1$:
$$A_0 = \Sigma_0^{-1} = \frac{1}{\sigma_z^2}\left(I_K - \frac{\sigma_h^2}{\sigma_z^2 + K\sigma_h^2}\,\mathbf{1}\mathbf{1}^T\right), \qquad b_0 = A_0\,\mathbf{x}_{\text{prior}}.$$
- **Exact $K=1$ parity**: $A_0 = (\sigma_h^2 + \sigma_z^2)^{-1} = 1 / 0.70^2 = 2.040816$ (bit-close to `Batch E`'s `1 / PRIOR_REL_SD**2`).
- **Heterogeneous `prior_override` semantics**: Setting $b_0 = A_0 \mathbf{x}_{\text{prior}}$ intentionally shrinks *deviations* $(x_k - x_{\text{prior},k})$ toward the house-mean deviation $\bar{\delta}$, preserving known per-zone sizing ratios from `seed_scales_from_evidence` while pooling house-wide calibration shifts to unsensed rooms.

### 4.2 Safe `Batch E` Refactor: Separating `A_data`/`B_data` & Snapshot Migration

In `6255bc3510d:emitter_learning.py:385-434`, `EmitterLearner` persisted total `A = A_0 + A_data` and `B = B_0 + B_data`, which corrupts `_fade` and `_reset_changed_zones` if $A_0$ becomes dense/correlated. **`R13-NZONE-P5` refactors `EmitterLearner` cleanly**:
1. **Store data precision only**: `lr.A_data: np.ndarray` (symmetric PSD, zero-initialized) and `lr.B_data: np.ndarray` (zero-initialized).
2. **Solve**: Compute `a0, b0 = _prior_mats(lr._prior_scales)` on demand; solve `lr.scales = solve_bounded(a0 + lr.A_data, b0 + lr.B_data)` (guaranteed strictly SPD since $A_0 \succ 0$ and $A_{\text{data}} \succeq 0$).
3. **`_fade(lr, now_h)`**: `lr.A_data *= w; lr.B_data *= w` (never mixes $A_0$ into the exponential decay!).
4. **`_reset_changed_zones(lr, specs, changed)`**: Zero row `i` and col `i` of `lr.A_data` and set `lr.B_data[i] = 0.0` — leaving the dense correlated $A_0$ completely intact and guaranteeing SPD!
5. **One-time `Batch E` v1 -> v2 load migration**:
   - Bump `emitter_learning` payload field `"prior_split": True` (`schema_version: 2`) in `store_schema.DOMAINS`.
   - On loading a legacy `Batch E` snapshot (`"A"`/`"B"` without `"A_data"`):
     - Subtract legacy diagonal prior: `A_raw = 0.5 * (A_stored + A_stored.T) - np.diag(1.0 / PRIOR_REL_SD**2)`, `B_raw = B_stored - (1.0 / PRIOR_REL_SD**2) * prior_scales`.
     - Eigendecompose `w, V = np.linalg.eigh(A_raw)`. If `w.min() < -1e-4` (corrupted/incompatible), cleanly reset `A_data = zeros, B_data = zeros`; else project `A_data = (V * np.maximum(w, 0.0)) @ V.T` and `B_data = B_raw`.
6. **Confounding & Telemetry Guards**:
   - **Realized valve opening (`N12-delivered-not-booked`, C5)**: `Sample.thermostat_open[k]` reads observed valve position or `climate` `hvac_action` / confirmed reported setpoint, never an unconfirmed command.
   - **Open-door Huber guard**: Daily residuals exceeding $3.5 \sigma_{\text{day},k}$ are Huber down-weighted ($w = \min(1, 2.5\sigma / |r|)$) alongside `EXCHANGE_ERR_FRAC = 0.7`.
   - **Status**: Per-zone status reports `"learned"` (posterior SD $\le 0.30$ & count $\ge 3$), `"pooled"` (shrunk to house scale via $A_0$), or `"prior"`.

---

## 5. Solver Algorithm, Exact Reverse-Mode Adjoint (`zone_adjoint.py`) & `D9` Scaling

### 5.1 Consistent Smooth Objective $(\tilde{J}, \nabla \tilde{J})$ for L-BFGS-B

**Hard Rule (Wolfe Condition Integrity)**:
`scipy.optimize.minimize(..., method="L-BFGS-B", jac=True)` MUST receive a **single consistent** $C^1$-smooth pair $(\tilde{J}(x), \nabla \tilde{J}(x))$ where $\nabla \tilde{J}(x)$ is the **exact discrete reverse-mode adjoint of $\tilde{J}(x)$** (verified against central finite differences of $\tilde{J}$ to `max_rel_err < 1e-6`!). The exact sharp-physics objective $J(x)$ is evaluated **only outside L-BFGS-B** for final candidate selection and strict monotonicity acceptance ($J(P^*, u^*) \le J(P^{(0)}, \mathbf{1})$).

**Exact Smooth Primitives Shared by Forward $\tilde{J}$ and Reverse $\nabla \tilde{J}$**:
1. **Comfort band penalty**: `batchmath.rounded_hinge` (already $C^1$!).
2. **Bent radiator law ($\beta_k = 0.3$, removing the $\Delta T = 0$ singularity)**:
   Using `delta_e = emitters.BENT_MIN_K = 0.1` K, replace `max(excess, 0)` with softplus $\tilde{e}(\Delta T) = \delta_e \ln(1 + e^{\Delta T / \delta_e}) > 0$:
   $$\tilde{q}_k(\Delta T, u) = UA_k(u)\,\tilde{e}(\Delta T)\,\left(\frac{\tilde{e}(\Delta T)}{30\text{ K}}\right)^{\beta_k}$$
   Its derivative is $C^\infty$, strictly non-negative, and bounded everywhere (including $\Delta T = 0$):
   $$\frac{\partial \tilde{q}_k}{\partial \Delta T} = (1 + \beta_k)\,UA_k(u)\,\left(\frac{\tilde{e}(\Delta T)}{30\text{ K}}\right)^{\beta_k}\,\sigma\!\left(\frac{\Delta T}{\delta_e}\right), \qquad \frac{\partial \tilde{q}_k}{\partial u_k} = UA_k^{\text{open}}(1 - \epsilon_k)\,\tilde{e}(\Delta T)\,\left(\frac{\tilde{e}(\Delta T)}{30\text{ K}}\right)^{\beta_k}.$$
3. **Valve saturation & capacity-tariff peak**: Smooth soft-min $\tilde{T}_{\text{sup}} = -\delta_s \ln(e^{-T_{\text{buf}}/\delta_s} + e^{-T_{\text{flow}}/\delta_s})$ ($\delta_s = 0.05\text{ K}$) and smooth log-sum-exp peak $\tilde{P}_{\text{peak}} = \tau \ln \sum_i e^{P_i / \tau}$ ($\tau = 0.02\text{ kW}$) are used in **both** $\tilde{J}$ and $\nabla \tilde{J}$.
4. **Compressor `min_electrical_power` / `clamp_planned_levels` deadband**:
   Matches Stage A (`optimizer.py`): L-BFGS-B optimizes continuous $P_{\text{space},i} \in [0, P_{\max,i}]$ (respecting DHW blocks, power caps, and manual pins). After convergence, apply `clamp_planned_levels` (snapping sub-minimum steps to `0` or `P_min`), run one short polish pass over $u$ with $P$ fixed (10 iters, `< 50 ms`), and judge the resulting discrete candidate on the **exact sharp objective $J$**.

### 5.2 Complete Two-Level Forward & Reverse Tape (`zone_adjoint.py`)

Matches `bd31cd4bf8b:zone_physics.py:391-410` step-for-step:

#### Forward Pass ($B = 1$, $n$ outer steps $\times$ $n_{\text{sub}}$ inner sub-steps)
- Precompute cached `StepOperators` ($\Phi_i, \Gamma_i, \text{laws}[i]$) at `dt = dt_hours / n_sub` and `held_rise`.
- For outer step $i = 0, \dots, n-1$:
  - Expand blocked valve control $u_{k,b(i)} \mapsto u_{k,i}$ (`dt_valve = max(dt_step, 30 min)` -> $n_{\text{ctrl}} \le 48$).
  - **Inner loop** $s = 0, \dots, n_{\text{sub}}-1$:
    1. Evaluate $Q_{\text{pump},i,s}(P_i, T_{\text{buf},i,s})$ and store $(\partial Q_{\text{pump}}/\partial P_i,\; \partial Q_{\text{pump}}/\partial T_{\text{buf}})$.
    2. Evaluate circuit deliveries $\tilde{q}_{i,s}$ (`_unvalved_flows` with active $UA_k(u_i)$ + `direct_excess_kw`, or `_valved_flows` with `tank_bounded_draw`, `two_tank_rates`, `WOOD_TANK_MAX_TEMP`, `tank_charge_rate`, and `SecondSource` lift) and record tape tuple:
       `(x_pre, T_buf_pre, T_wood_pre, q_raw, q_stores, q_src, draw_scale_active, buf_cap_branch, wood_cap_active, direct_over_mask)`.
    3. Advance building nodes $x_{i,s+1} = \Phi_i x_{i,s} + \Gamma_{\text{em},i} q_{\text{em},i,s} + r_{\text{held},i}$ and tanks $(T_{\text{buf},i,s+1}, T_{\text{wood},i,s+1})$.
  - **Outer combi post-step** (`zone_physics.py:405-410`):
    If `store_below_kw is not None`: apply `T_buf_out, below_over = buffer_charged(p, T_buf_in, store_below_kw[i], dt_step)` and record `below_clamped` indicator (active when `buffer_max_temp` or `pump_max_outlet_c` binds).
  - Accumulate outer stage cost $\tilde{L}_i$ (energy/PV/grid/wear/cycling/fuel, per-zone `rounded_hinge` comfort, refused-heat penalty, C9/hydraulic minimum-flow barrier, valve move-rate regularization $\lambda_{\Delta u} \sum_k (u_{k,b} - u_{k,b-1})^2$).

#### Reverse Sweep ($i = n-1$ down to $0$)
Initialize $(\lambda_x, \lambda_{\text{buf}}, \lambda_{\text{wood}}) = \nabla \tilde{\Psi}(x_n, T_{\text{buf},n}, T_{\text{wood},n})$ from terminal stored-energy credit.
For outer step $i = n-1, \dots, 0$:
1. Add outer stage cost partials to $(\lambda_x, \lambda_{\text{buf}}, \lambda_{\text{wood}})$ and accumulate direct cost terms into $(\bar{g}_{P,i}, \bar{g}_{u,i})$.
2. **Outer `store_below_kw` / `buffer_charged` adjoint**:
   - Let $\lambda_{\text{below\_ref}} = \partial \tilde{L}_i / \partial q_{\text{below\_over},i}$.
   - If unclamped: $\lambda_{\text{buf}} \leftarrow \lambda_{\text{buf}}$ (slope 1; `below_over = 0`).
   - If clamped at `buffer_max_temp` or `pump_max_outlet_c`: $\lambda_{\text{buf}} \leftarrow \lambda_{\text{below\_ref}} \cdot (c_{\text{buf}} / \Delta t_{\text{step}})$ (since $T_{\text{buf}}^{\text{out}} = T_{\text{cap}}$ has slope 0 w.r.t. $T_{\text{buf}}^{\text{in}}$, while every extra K in $T_{\text{buf}}^{\text{in}}$ forces $c_{\text{buf}}/\Delta t_{\text{step}}$ kW more combi below-charge refusal!).
3. **Inner sub-step reverse loop** ($s = n_{\text{sub}}-1$ down to $0$):
   - **Exact linear node step adjoint**:
     $$\lambda_{q,\text{em}} = \Gamma_{\text{em},i}^T \lambda_x, \qquad \lambda_{x,\text{prev}} = \Phi_i^T \lambda_x$$
   - **Tank cap adjoints**:
     - `tank_charge_rate`: if unclamped, propagate $\lambda_{\text{buf}}$ linearly through `rate * dt`; if `buffer_max_temp` or `pump_max_outlet_c` binds, transfer $\lambda_{\text{refused}}$ through `rate` and zero $T_{\text{buf}}$-pass-through as exact piecewise derivative.
     - `WOOD_TANK_MAX_TEMP`: if clamped, transfer $\lambda_{\text{wood\_refused}}$ through `wood_rate` and set $\lambda_{\text{wood}}$ pass-through to 0.
   - **`tank_bounded_draw` & `SecondSource` adjoint**:
     - If `draw_scale_active` (`drawn > bounded`): backpropagate through $q_{\text{stores},k} = q_{\text{raw},k} \cdot \frac{\text{bounded}}{\text{drawn}}$ (exact quotient rule: $\frac{\partial q_j}{\partial q_{\text{raw},k}} = \frac{\text{bounded}}{\text{drawn}}(\delta_{jk} - \frac{q_{\text{raw},j}}{\text{drawn}})$, plus $\frac{\partial \text{bounded}}{\partial (T_{\text{buf}}, \text{charge})}$).
     - Unvalved `direct_excess_kw`: backpropagate through $w_{k,i}(u_i)$ (exact quotient rule over $\sum_j UA_j(u_j)$!) and active `direct_excess_kw` mask.
   - **Accumulate control & node partials**:
     $$\lambda_{x,\text{prev}}[\text{heated}] \mathrel{+}= \lambda_{q,\text{raw}} \odot \frac{\partial \tilde{q}}{\partial T_{\text{node}}}, \qquad g_{u,k,i} \mathrel{+}= \lambda_{q,\text{raw},k} \frac{\partial \tilde{q}_k}{\partial u_k}, \qquad g_{P,i} \mathrel{+}= \lambda_{Q_{\text{pump}}} \frac{\partial Q_{\text{pump}}}{\partial P_i}$$
     and update $\lambda_x \leftarrow \lambda_{x,\text{prev}}$, $\lambda_{\text{buf}} \leftarrow \lambda_{\text{buf,prev}}$, $\lambda_{\text{wood}} \leftarrow \lambda_{\text{wood,prev}}$.
4. **Control-block reduction**: $g_{u,k,b} = \sum_{i \in \text{block } b} g_{u,k,i}$.

### 5.3 Warm-Start Monotonicity, Slow-Device Envelope & `D9` Pi 4 Scaling

- **Warm-start & monotonicity**: Start 1 begins at Stage A's solution $(P^{(0)}, \mathbf{1})$; Start 2 begins at $(P^{(0)}, u_{\text{comfort\_init}})$. Accept Stage B iff sharp $J(P^*, u^*) < J(P^{(0)}, \mathbf{1})$.
- **Slow-device budget guard (`work.py`, `R12-OWNER-SLOW-DEVICE-FALLBACK`)**: Pass `maxfun` and wall-clock deadline from `work.py`'s slow-device budget envelope into L-BFGS-B; if a constrained host hits the budget ceiling, return the best feasible iterate (or degrade cleanly to Stage A $(P^{(0)}, \mathbf{1})$) without ever breaching `B1 <= 60 s` or `B2 <= 100 ms` GIL hold!
- **Estimated Raspberry Pi 4 ($F=5$, $n=96$, $n_{\text{ctrl}}=48$, $n_{\text{sub}}=1..2$, `OMP_NUM_THREADS=1`)**:

| Zones $K$ | Nodes $N$ (50% slab) | Decision vars $d$ | 1 Fwd+Adj Grad MACs | Est. Pi 4 Grad Time ($F=5$) | Est. Pi 4 Solve (2×60 iters) | Tape RAM ($n_{\text{sub}}=2$) | D9 Budgets (`B1<=60s`, `B5<=32MB`, `B7<=96`) |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 2 | 96 | 1.1 k | ~0.6 ms | ~0.15 s | 16 KiB | **PASS** |
| 2 | 3 | 192 | 2.6 k | ~0.9 ms | ~0.22 s | 28 KiB | **PASS** |
| 3 | 5 | 240 | 6.8 k | ~1.3 ms | ~0.35 s | 48 KiB | **PASS** |
| 5 | 8 | 336 | 16 k | ~2.1 ms | ~0.60 s | 84 KiB | **PASS** |
| 8 | 12 | 480 | 35 k | ~3.6 ms | ~1.1 s | 144 KiB | **PASS** (54× margin under B1) |
| 12 | 18 | 672 | 78 k | ~6.5 ms | ~2.0 s | 250 KiB | **PASS** (30× margin under B1) |
| 32 | 48 | 1,632 | 530 k | ~32 ms | ~9.5 s | 900 KiB | **PASS** (6× margin under B1) |

*(Every 25 L-BFGS iterations at $K \ge 8$ inserts a 2 ms `time.sleep(0.002)` GIL yield in the executor wrapper, keeping `B2` max GIL hold `< 40 ms <= 100 ms`. Per-zone trajectories live in `_unrecorded_attributes`, keeping `B6` recorded JSON `< 2 KiB <= 16,384 B`.)*

---

## 6. Per-Zone TRV / Valve Actuation, Hydraulic Safety & Persistence (`zone_actuation.py`)

### 6.1 Schema (`zone_groups.py`, Restoring `ZoneActuationSlot`)

```python
@dataclass(frozen=True, slots=True)
class ZoneActuationSlot:
    """Optional Stage B actuator binding on ZoneGroupSpec (None = passive Stage A)."""
    climate_entity: str | None = None                       # climate.* (preferred per C3)
    valve_entity: str | None = None                         # number.*/switch.* (stored-as-monitor under C3 until fail-open)
    control_mode: Literal["monitor", "climate", "valve"] = "monitor"
    min_flow_share: float = 0.0                             # [0, 1]; C9 share of pump minimum flow
    min_setpoint_c: float = 15.0                            # thermostat hardware lower limit
    max_setpoint_c: float = 25.0                            # thermostat hardware upper limit
    step_c: float = 0.5                                     # thermostat quantization step
    deadband_c: float = 0.5                                 # drop write deadband
    override_hold_minutes: int = 120                        # C6 minimum override hold (>= 2 h & next day/night boundary)
    trv_proportional_band_k: float = 2.0                    # TRV opening band width
```

- Preserves backward compatibility with `r13-per-room`'s `"monitor" | "climate" | "valve"` modes and `min_flow_share` (`0..1`), omitting `actuation_slot` when `None` in `serialize_zone_groups`.

### 6.2 Single Consistent TRV Ceiling Mapping & Onboard Thermistor Offset

No contradictory dual formulas. For every `climate` TRV, let $T^{\text{trv}}_{k,0}$ be the TRV's **own** temperature reading:
- When the `climate` entity exposes a finite `current_temperature` attribute, $T^{\text{trv}}_{k,0} = \text{current\_temperature}$ (eliminating radiator self-heating offset directly!).
- When a remote room sensor is paired and `current_temperature` is absent, $T^{\text{trv}}_{k,0} = T_{k,0} + \hat{b}_k$, where $\hat{b}_k \in [-1.0, +4.0]\text{ K}$ is an EMA of `(current_temperature - T_room)` estimated whenever both read (default `0.0` K if never observed).

The single algebraic forward law (used identically in the solver and in C9!) and its exact inverse command are:
$$u_k(T^{\text{ceil}}_k, T^{\text{trv}}_k) = \operatorname{clip}\!\left(\frac{T^{\text{ceil}}_k - T^{\text{trv}}_k}{\Delta T_{\text{TRV}}} + 0.5,\; 0,\; 1\right)$$
$$T^{\text{cmd}}_k = \operatorname{quant}_{\text{step}}\!\left(\operatorname{clip}\!\left(T^{\text{trv}}_{k,0} + (u_{k,0} - 0.5)\,\Delta T_{\text{TRV}},\; T_{\text{lo},k},\; T_{\text{hi},k}\right)\right)$$
where by **C3**:
- $T_{\text{lo},k} = \max\big(T_{\min,\text{hw}},\; \max_{\text{day/night}} T_{\text{want},k} + \frac{1}{2}\Delta T_{\text{TRV}}\big)$ (never holds a room cold for another room; safe if HA crashes), and
- $T_{\text{hi},k} = \min(T_{\max,\text{hw}}, T_{\max,k})$ (except C9 emergency lift, which may reach $T_{\max,\text{hw}}$).

**Write cadence (C4–C7)**:
- **Rise** ($T^{\text{cmd}}_k > T^{\text{reported}}_k$): written immediately (safe direction: more flow/heat).
- **Drop** ($T^{\text{cmd}}_k < T^{\text{reported}}_k$): written at most once per 6-hour block (4/day) and only if $T^{\text{reported}}_k - T^{\text{cmd}}_k \ge \text{deadband}_c$.
- **Read-back (C5) & Person Override (C6)**: Opening always reads reported setpoint. A reported setpoint matching neither `last_commanded` nor `prior_value` latches `override_until = max(now + 120 min, next_day_night_boundary)` and pauses writes for that room.
- **`rooms.py:largest_shortfall` guard**: Controlled `climate` entities supply their configured wanted target (not the optimizer's written ceiling!) to `rooms.py`, eliminating self-feedback.

### 6.3 Physics-Derived Hydraulic Minimum-Flow Floor (Reconciled with C9 & C14)

On any unvalved plant (`not buffer_is_store`, i.e., compressor water flows directly through room emitters), flat `0.25` risks high-return-temperature lockout and short-cycling whenever $Q_{\text{min,th}}$ exceeds $0.25\,UA_{\text{total}}(T_{\text{out,max}} - T_{\text{air,ref}})$. Instead, enforce **both** physical heat rejection and user-declared C9 hydraulic shares:
$$\rho_{\text{min\_flow}} = \min\!\left(1.0,\; \max\!\left(0.25,\; \frac{Q_{\text{min,th}}}{UA_{\text{total}}\,\max(T_{\text{out,max}} - T_{\text{air,ref}},\; 5.0)}\right)\right)$$
where $Q_{\text{min,th}} = P_{\min,\text{elec}} \cdot \text{COP}_{\text{nom}}$, $T_{\text{out,max}} = \text{pump\_max\_outlet\_c}$ (or `55.0 °C`), and $T_{\text{air,ref}} = \max_k T_{k,0}$.
- **Joint C9 + Physical Enforcement**: At every step in both the plan and live actuation:
  1. $\sum_k \text{min\_flow\_share}_k \cdot u_k \ge 1.0$ (C9 user hydraulic flow floor; silent/off rooms count as `0` per C7), AND
  2. $\sum_k UA_k(u_k) \ge \rho_{\text{min\_flow}}\,UA_{\text{total}}$ (thermal rejection floor, unless a dedicated bypass loop is configured).
- **Single Remedy (C9)**: When either bound falls short, lift all controlled rooms' ceilings by the smallest common $\Delta T_{\text{lift}} > 0$ (up to $T_{\max,\text{hw}}$) that satisfies both inequalities, written immediately (C4). If C9 lifts ceilings, C14 updates `shift_in_force` in the same step!

### 6.4 Persistence (`store_schema.DOMAINS`), `off_restore.Restorer` & Reload Hydration

- **Store Seam**: Register `"zone_actuation"` in **`store_schema.DOMAINS`** (NOT `store.DOMAINS`, which does not exist — `6255bc3510d:store_schema.py`). Fields: per-entity `pre_opt_baseline_c`, `last_commanded_c`, `prior_value_c`, `last_drop_block`, `override_until`, `bias_k`, `shadow_days`, `shadow_gain_days` (all bounded with `Domain(...)` declarations).
- **Synchronous Hydration Before First Write**: During coordinator setup / config-entry reload, `await zone_actuation.async_load(coordinator, store)` hydrates the `WeakKeyDictionary` side table **synchronously before the first `pump_arbiter.run_writers` call** — preventing loss of `last_commanded`, `pre_opt_baseline`, or `override_until` across reloads!
- **Unload Cleanup**: `zone_actuation.clear(coordinator)` runs inside `async_unload_entry` so reloads never read stale memory.
- **Unified Release Path (`pump_arbiter` + `off_restore.Restorer`)**:
  - Wire `zone_actuation.async_write_all` as one writer inside `pump_arbiter.run_writers` (`pump_arbiter.py:2012`), guarded by `_arm_step` / `_in_step` (`R12-N-stale-step-actuation`).
  - Register a `zone_actuation` restorer using **`off_restore.Restorer`** (matching `_supply_restorer` / `_restorer` at `pump_arbiter.py:2323-2347`) so `MODE_OFF`, `_space_let_go`, open-window hold, fault hold, and teardown share ONE release path that restores every modified TRV to `pre_opt_baseline_c`.

---

## 7. `D12` Setup Matrix (`enumerate.py d12-cells`)

Every supported installation class and optional sensor state is classified as **`R`** (Stage B active), **`T`** (throttled/gated to Stage A with explicit reason code), or **`Null`** (bitwise identical to post-R12 `v12.0.0`):

| # | D12 Setup Cell | Stage B Status | Behavior & Guard | Owning Groups |
|---:|---|---|---|---|
| 1 | `single_zone` ($K=1$, no `zone_groups`) | **`Null`** | `actuation_slot=None`; 0 ULP bitwise parity with R12. | `P1`–`P6a` |
| 2 | `legacy_two_zone` ($K=2$, no `zone_groups`) | **`Null`** | `actuation_slot=None`; 0 ULP bitwise parity with R12. | `P1`–`P6a` |
| 3 | `N_zone_unvalved` (`direct`, `mixing_valve_mode=none`, $K \ge 2$, `climate` slots) | **`R`** | Adjoint $(P, u)$ active; C9 + physical $\rho_{\text{min\_flow}}$ + C14 `FlowCurveBias` enforced; E7 shadow 7/10 days first. | `P1`–`P6b` |
| 4 | `throttled_valve` (any `mixing_valve.is_throttling`, incl. small buffer `<100 L` & `buffer_store` $\ge 100$ L) | **`T throttled_valve`** | **E8 gate**: stays on Stage A passive (`u=1`) until `R13-VALVE-UA-LEARN` clears all 5 wrong-model cells; physics & adjoint support valved paths (`P2`, `P3`) and `P5` builds hierarchical emitter substrate. | `P2`, `P3`, `P5`, `R13-VALVE-UA-LEARN` |
| 5 | `combi_layered` / `uniform` / `tank_in_tank` (`one_store=True`, unvalved) | **`R`** | `store_below_kw` / `buffer_charged` wired through outer adjoint tape (`P3`); valved combi gated under E8 (`T throttled_valve`). | `P2`, `P3`, `P4` |
| 6 | `wood_boiler` (two-tank `two_tank_active`) | **`T throttled_valve`** | Two-tank wood requires throttling valve -> gated under E8 until `R13-VALVE-UA-LEARN`; adjoint handles `WOOD_TANK_MAX_TEMP` & `two_tank_rates` (`P3`). | `P3`, `R13-VALVE-UA-LEARN` |
| 7 | `hybrid_second_source` (`SecondSource`) | **`T throttled_valve`** | Series second source requires throttling valve (`source_lifts`) -> gated under E8; adjoint differentiates `lift_delivery` (`P3`). | `P3`, `R13-VALVE-UA-LEARN` |
| 8 | `cooling` mode active | **`T cooling`** | Stage B ceiling control pauses cleanly (C11/reason `cooling`); heating-only ceilings never write in cooling mode. | `P6a`, `P6b` |
| 9 | Multi-room group ($>1$ room in one `ZoneGroupSpec`) | **`T multi_room_group`** | Form prompts to split group (`P6b`, keeping first group's id/history); passive Stage A until 1 room = 1 group. | `P1`, `P6b` |
| 10 | Missing `min_flow_share` on unvalved house | **`T no_flow_share`** | C9 refuses live control until user configures shares (or bypass loop). | `P6a`, `P6b` |
| 11 | Partial room sensors ($M < N$ sensed) | **`R`** (sensed) / **`pooled`** (unsensed) | Unsensed rooms stay uncontrolled ($u=1$, C8) and inherit $\hat{x}_{\text{house}}$ via hierarchical $A_0$ (`P5`). | `P5`, `P6a` |
| 12 | Stale/offline TRV or room sensor | **`T silent`** (per room) | C7: writes paused on that room, planned at last `room_history` setpoint, counted as `0` in C9 minimum flow; other rooms continue. | `P6a` |
| 13 | `"valve"` slot (`number`/`switch`, no climate) | **`T monitor_only`** | C3: stored intact byte-for-byte, displayed/run as `"monitor"` until fail-open hardware policy is approved (Decision D1). | `P1`, `P6a`, `P6b` |

---

## 8. Alternatives Rejected (Code & Math Reasons)

| Alternative | Why Rejected |
|---|---|
| **Isolated scalar self-damping $\frac{1-e^{-\kappa\Delta t}}{\kappa\Delta t}$** | Double-damps against `StepOperators`'s $\Gamma_i$ (which already integrates $U_{\text{eff}}$ and $G_{\text{iz}}$), risks silent loop-to-room energy discrepancy vs `tank_bounded_draw`, and introduces $\Delta T^{-0.7}$ derivative blowup at $\Delta T \to 0^+$. Exact `n_sub` sub-stepping is already exact, energy-conserving, and costs `< 0.2 ms` in a $B=1$ pass. |
| **Sharp $J$ value paired with smoothed $\nabla \tilde{J}$ inside L-BFGS-B** | Violates Wolfe sufficient-decrease and curvature conditions, triggering `ABNORMAL_TERMINATION_IN_LNSRCH`. Always pass consistent $(\tilde{J}, \nabla \tilde{J})$ to L-BFGS-B and reserve sharp $J$ for outer candidate ranking. |
| **Dense correlated $A_0$ inside `Batch E`'s total-precision `lr.A`** | Corrupts `_fade` by $(1-w)(A_{0,\text{corr}} - A_{0,\text{diag}})$ on legacy snapshots and breaks SPD in `_reset_changed_zones`. Storing `A_data`/`B_data` separately fixes both permanently. |
| **Flat $\rho_{\text{min\_flow}} = 0.25$ on unvalved heat pumps** | Causes high-return-temp lockout / compressor short-cycling when $Q_{\text{min,th}} > 0.25\,UA_{\text{total}}(T_{\text{out,max}} - T_{\text{air,ref}})$. Physics-derived lower bound + C9 guarantees safe heat rejection. |
| **Batched FD L-BFGS-B (`fd_gradient.py`) for $(P, u)$** | Requires $B = (1 + K_{\text{ctrl}})n_{\text{ctrl}} + 1$ walks/grad ($B=481$ at $K=8$, $1633$ at $K=32$): violates `D9` `B1`, `B5`, and `B7`. |
| **Single monolithic `P6` touching actuation + wizard + card** | Too large to review safely and conflates backend safety/C14 invariants with frontend visual review. Split cleanly into `P6a` and `P6b`. |

---

## 9. Concrete Staged PR Cut Plan & Zero-Headroom Budget Payment Plan

### 9.1 Staged Group Cut Plan (`R13-NZONE-P1` .. `P6b`)

| Group | Size | Depends On | Owning Seam / Files | Deliverable, Null Control & Closures |
|---|---|---|---|---|
| **`R13-NZONE-P1`** Schema & 1-Room Builder | S | R12 `v12.0.0` | `zone_groups.py`, `entry_config.py`, `store_schema.py` | Restore `ZoneActuationSlot` (`monitor`/`climate`/`valve`, `min_flow_share`), add `rooms_to_zone_groups()`, register `store_schema.DOMAINS["zone_actuation"]`. **Null**: `actuation_slot=None` -> 0 diff. |
| **`R13-NZONE-P2`** Controllable $u_{k,i}$ Physics | M | `P1` | `zone_physics.py`, `valve_store.py` | Optional `zone_open` in `simulate_nzone`, `_unvalved_flows`, `_valved_flows`, `SecondSource` lift, exact `n_sub` energy conservation (`< 1e-12 kWh`), forward tape export. **Null**: `zone_open=None` -> **0 ULP**; `zone_open=ones` -> `< 1e-12` K. |
| **`R13-NZONE-P3`** Exact Discrete Adjoint | L | `P2` | **`zone_adjoint.py`** (new, `<= 450` LOC), `zone_solver.py` | Consistent $(\tilde{J}, \nabla \tilde{J})$ reverse-mode adjoint with `BENT_MIN_K` softplus floor, `n_sub` inner tape + outer `store_below_kw`/`buffer_charged` + `tank_bounded_draw`/`WOOD_TANK_MAX_TEMP`, `work.py` slow-device envelope fallback. **Proof**: central-FD parity `< 1e-6` across all D12 topologies + Pi 4 `D9` benchmark (`N=1..32`). Classify in `tests/closures.json`. |
| **`R13-NZONE-P4`** Joint $(P, u)$ Optimizer & C9/E8 Gates | L | `P3` | `optimizer.py`, `zone_solver.py` | Joint L-BFGS-B warm-started from $u\equiv 1$, 30-min control blocking, C3 bounds, C9 + physical $\rho_{\text{min\_flow}}$ lift, **E8 `throttled_valve` gate**, `clamp_planned_levels` polish, strict monotonicity gate on sharp $J$, `OptimizationResult.zone_valve_schedule`. **Null**: unactuated houses 0 ULP unchanged. |
| **`R13-NZONE-P5`** Hierarchical Emitter & Zone Learning | M | `P1`, `P2` | `emitter_learning.py`, `zone_learning.py`, `room_history.py`, `store_schema.py` | `A_data`/`B_data` refactor + Sherman-Morrison $A_0$ ($\sigma_z=0.25, \sigma_h=\sqrt{0.7^2-0.25^2}$) + PSD v1->v2 migration, Huber outlier guard, C5 realized opening telemetry, `"pooled"` status & `"stage_b_ready"` report. **Runs in parallel with `P3`/`P4`!** **Null**: $K=1$ prior matches `Batch E`. |
| **`R13-NZONE-P6a`** Backend Actuation, C14 & Restorer | M | `P4`, `P5` | **`zone_actuation.py`** (new, `<= 400` LOC), `pump_arbiter.py`, `coordinator.py`, `rooms.py`, `sensor.py`, `flow_anchor.py`, `store_schema.py` | C3–C8 TRV command synthesis (`current_temperature`-anchored), C14 `FlowCurveBias` de-biasing (`measured_water - shift_in_force`), `pump_arbiter.run_writers` + `off_restore.Restorer`, synchronous reload hydration + `async_unload_entry` clear, `rooms.py:largest_shortfall` self-feedback guard, E7 shadow tracker, `ZoneView.control` unrecorded attributes (`B6`). Classify in `tests/closures.json`. **Null**: no active slot -> 0 service calls. |
| **`R13-NZONE-P6b`** Config Flow Wizard, Card, Docs & Preview | M | `P6a` | `config_flow.py`, `strings.json`, `translations/{da,de,en,fi,nb,sv}.json`, `www/`, `docs/` | 1-room opt-in wizard (shadow-first, C9 share prompt on unvalved only, `"valve"` preserved byte-for-byte), card per-room state/reason rows + stepped ceiling line on plan chart, 6 languages + code-set check, **mandatory Playwright rendered preview** (light & dark, desktop & mobile, 1 & 32 rooms, all 4 states + reason codes, zero growth on `card_clone_copies`/`card_rule_copies`), docs updates. |

*(Sequencing note: `R13-VALVE-UA-LEARN` runs after `P5` to validate all 5 round-3 wrong-model cells and lift the E8 `throttled_valve` gate in its own dedicated PR.)*

### 9.2 `structure_budgets.json` Zero-Headroom Payment Plan (`D7`)

Post-R12 baseline (`bd31cd4bf8b`): `class_excess_loc = 14077`, `max_class_loc = 5557` (`HeatPumpOptimizerCoordinator`), `module_excess_loc = 16770`, `seam_cut_total = 306`, `const_modules_over_50 = 4`, `services.py` `.const` count `= 50`. **Every PR keeps net delta `<= 0` (zero budget raises)**:

1. **`optimizer.py` (`P4`, `HeatPumpOptimizer = 2730` LOC)**:
   - Keep `HeatPumpOptimizer`'s Stage B dispatch hook to `<= 15` LOC (all joint L-BFGS-B setup, control-block mapping, C9 lift projection, and monotonicity gate live in `zone_solver.py` + `zone_adjoint.py`).
   - **Payment**: Move existing `_zone_walk` and `zone_trajectories` formatting helpers (`~28` LOC) from `HeatPumpOptimizer` into `zone_solver.py` -> **net `<= -13` LOC** on `HeatPumpOptimizer` and `class_excess_loc`.
2. **`coordinator.py` (`P6a`, `HeatPumpOptimizerCoordinator = 5557` LOC, `seam_cut_total = 306`)**:
   - All actuation state lives in `zone_actuation.py` (`WeakKeyDictionary`, `+0` `coordinator_attrs`).
   - Add `<= 8` LOC total (startup synchronous `async_load`, 1-line lambda in `pump_arbiter.run_writers`, `async_unload_entry` `clear`, C14 `pending["shift_in_force"]` pass-through in `_fold_flow_lift`).
   - **Payment**: Move `_mixing_valve_view` and `_command_valve_target` payload-formatting helper (`~22` LOC) from `HeatPumpOptimizerCoordinator` into `mixing_valve.py` (which already owns valve modes and target validation) -> **net `<= -14` LOC** on `max_class_loc` & `class_excess_loc`, `+0` `coordinator_attrs`, `+0` `seam_cut_total`!
3. **`services.py` & `tests/closures.json`**:
   - `+0` `.const` imports in `services.py` (`50 <= 50`).
   - Classify every new tracked module and test (`zone_adjoint.py`, `zone_actuation.py`, `tests/room_plant.py`, `dev/audit/harnesses/r13_nzone_bench.py`) in `tests/closures.json` (`closure.orphan_files() == []`).

---

## 10. Decisions Routed (Pending Confirmation) & Phase 2 Verification Spec

### 10.1 Decisions Routed (Not Revise Points)
- **`decision: owner` — D1 (Actuation opt-in & `"valve"` mode)**: Confirm opt-in default (`control_mode = "monitor"` until user enables `"climate"` per room), E7 shadow gate (`7 of 10` days), override hold (`>= 120 min` & next day/night boundary), `MODE_OFF` restore-to-baseline, and keeping `"valve"` mode stored-as-monitor under C3 until fail-open valves are specified.
- **`decision: owner` — D2 (Maximum room count cap)**: Confirm whether `N_max = 12` is a soft cap in the wizard with `13..32` falling back to Stage A passive optimization (or active up to `ROOMS_MAX = 32` under `work.py`'s slow-device budget).
- **`decision: owner` — D3 (Minimum-flow bypass policy)**: Confirm user-entered `min_flow_share` (C9) paired with automatic physics-derived $\rho_{\text{min\_flow}}$ lift vs designating explicit bypass-protected rooms.
- **`decision: owner` — D4 (Supersession of `r13-per-room/`)**: Confirm that this design supersedes `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/`'s heuristic solver while preserving **E8 (`throttled_valve`)**, **C3–C14**, and **E7** verbatim.
- **`decision: orchestrator` — Sequencing**: Confirm `R13-NZONE-P1..P6b` sequencing against `R13-VALVE-UA-LEARN` (with `P5` running in parallel with `P3`/`P4`), and whether `P3` waits on `P1` Pi-4 benchmark measurements before locking `dt_valve = 30 min`.

### 10.2 Phase 2 Verification, Perturbation & Benchmark Harness (`dev/audit/harnesses/r13_nzone_bench.py` + `tests/room_plant.py`)
1. **Bitwise Null Control ($N=1, N=2$)**: `actuation_slot=None` -> **0 ULP** diff on all R12 goldens; `zone_open=ones` -> `< 1e-12` K parity.
2. **Exact Loop-to-Room Energy Conservation**: Across all `n_sub` sub-steps + outer `store_below_kw`/`buffer_charged`, assert $|q_{\text{removed\_from\_loop}} + q_{\text{second\_source}} - \sum_k q_{k,\text{room}}| < 10^{-12}\text{ kWh}$ on every D12 setup cell (including a `0.04 kWh/K` bathroom coupled to a hallway!).
3. **Analytic Adjoint Gradient Parity**: Central-FD check of $(\tilde{J}, \nabla \tilde{J})$ (`max_rel_err < 1e-6`) across all 8 topologies (unvalved, single-buffer valved, `smart_write`, combi-layered `store_below_kw > 0`, two-tank wood burn with `WOOD_TANK_MAX_TEMP`, `SecondSource` lift, mixed direct+slab with `bypasses_valve=True`, partial-sensor 8-zone house) AND at $\Delta T = 0.0\text{ K}$ (verifying finite bounded derivative under `BENT_MIN_K` softplus!).
4. **C9 + C14 Joint Plant Test (`tests/room_plant.py`)**: Run C9 minimum-flow ceiling lift (`floor > 0`) together with a water-commanding pump (C14) in the same call; verify `FlowCurveBias` sees `measured_water - shift_in_force` and does not double-count shift.
5. **Closed-Loop 30 s Reference-Plant Duel (`N = 2, 3, 5, 8, 12`)**: Heterogeneous houses (north bedrooms, south UFH living room, `0.04 kWh/K` bathroom) vs homogeneous null house (verifying $u \to \mathbf{1}$ when rooms are equal — paired null noise floor per `r13-per-room` Note 5).
6. **Hierarchical `EmitterLearner` & Migration Proof**: 8-zone house with 5 sensed / 3 unsensed rooms -> unsensed rooms shrink to `[0.50, 0.62]` (true `0.55`); legacy `Batch E` v1 snapshot loads cleanly into v2 `A_data`/`B_data` and survives `_fade` + `_reset_changed_zones` with strictly SPD `A_0 + A_data`.
7. **Reload Hydration, Override & `rooms.py` Self-Feedback Proof**: Reload coordinator mid-override -> `override_until`, `last_commanded`, and `pre_opt_baseline` survive synchronously before first write; `MODE_OFF` restores all TRVs via `off_restore.Restorer`; `rooms.py:largest_shortfall` ignores optimizer-written ceilings.
8. **`D9` Raspberry Pi 4 Scaling Benchmark ($N \in \{1, 2, 3, 5, 8, 12, 32\}$)**: Single-core (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1`, `thread_factor == 1.0`), real `asyncio` 1 ms heartbeat loop verifying `B1 <= 60 s`, `B2 <= 100 ms`, `B5 <= 32 MB / 128 MB`, `B6 <= 16,384 B`, `B7 <= n`.
9. **Rendered UI Preview (`P6b`)**: Playwright screenshots (light & dark, desktop & mobile, 1 room & 32 rooms, all 4 states + reason codes) verified visually (`fix-review.md` step 17) with zero growth on `card_clone_copies`/`card_rule_copies`.
