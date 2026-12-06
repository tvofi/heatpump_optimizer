# Design: R11-D12-clamped-caps (P3-G3) — a per-step cap under p_min on a clamped install

Base 4ef23b9b357b33eca3eb6579e20842faab287f6d (dispatch); code read there and at origin/main 0718b3c629e8 —
`git diff 4ef23b9b..origin/main` is empty over optimizer.py, runs.py, thermal_model.py, silent_mode.py,
quiet_windows.py, coordinator.py and docs/configuration.md. No predecessor (`after: none`).
Finding: BODY.md P3-G3 at 66fcb7282b64 (handoff-body/r11-d12-survey-p3), harness `silent_cap_onoff.py` in its Appendix A.

## Ruling: the ceiling wins

On an install whose levels are clamped (`levels_clamped`), a step whose per-step cap
(`SolveLimits.power_caps_extra`) is below `min_electrical_power` is **off for both channels**, and the cost
is reported through the existing `power_cap_breach_c`. Why, in terms of the code:

1. The channel is shared and source-blind. `coordinator.py` composes the fuse guard, `_capacity_caps` and
   `quiet_windows.compose_with_silent` by elementwise minimum before `SolveLimits` is built, so the optimizer
   cannot tell a silent-window cap from a fuse cap. The fuse guard's cap is a hard limit: running over it
   trips the main fuse. A floor-wins rule applied to the composed array would break the fuse promise.
2. The duty-cycle branch already applies this rule: `_projection` sets `np.where(raised > hi, 0.0, raised)`,
   and `_run_plans`' docstring states "a cap under the floor [is] held by every mask". After this change the
   same rule holds whatever the modulation.
3. The cost gets reported. `_space_breach_due` already publishes `power_cap_breach_c` whenever a cap is in
   force; it reads 0.0 today only because the plan ignores the cap.

**The floor alternative lost**: it needs the cap's source carried as a new `SolveLimits` field through
`coordinator.py` and the optimizer. That is two owners for one concern (designer.md step 2). Inside the
optimizer alone it is wrong for the fuse guard. Where the floor is the right answer (a learned or user-chosen
soft ceiling), the fix belongs to the cap's producer, not to the projection: see Carry.

## Mechanism (measured at base, in-process probe: `_await_process` replaced by a direct call, `_resolved_runs` and `_realize_joint` wrapped)

- The commit stage clips every run to the box `hi` = cap. `_run_bounds` holds a level that is neither off
  nor at the floor "as it stands", so a 2.1 kW run survives `_resolved_runs` (sub-floor steps out: 66 with DHW, 56 without).
- With DHW, the arm's `_realize_joint` (`arm_through`) lifts space onto the band against the projected tank:
  `project_space_against` → `_onto_band` raises to `p_min` with `hi = p_max`. Result: 72/96 over the cap.
  The tank itself ships at `p_min` (3.0 kW) via `project_planned_levels`, over the 2.1 kW block cap
  `_dhw_build` handed the planner as `p_run_cap`.
- Without DHW nothing re-projects, so 2.1 kW ships on an on/off band (56 sub-floor steps). This is the brief's "one contract breaks either way".

So `_onto_band` and `_stage_box` are where the symptom appears. The cause is upstream: a cap
the clamped install cannot run under reaches the solve as a positive ceiling.

## Shape (owner: optimizer.py, with the predicate in runs.py; no other production file)

- **One predicate, a leaf.** A new function in runs.py (the module that owns `floor_kw` and the run rule)
  takes the Off mask, the composed caps and the duty floor. It returns the Off mask widened by
  `caps < floor - 1e-9`. It returns its first argument **unchanged, the same object**, when the floor is None,
  when the caps are None, or when no step is below the floor. That identity is the null control by construction.
- **One call site, zero net lines in the class.** `HeatPumpOptimizer.optimize` replaces the line
  `off_steps, quiet_actions = limits.off_steps, limits.quiet_actions` with the same assignment, `off_steps`
  passed through the predicate with `_duty_floor(self)`. `_duty_floor` is `p_min` on a clamped install and
  None otherwise, so the modulating branch cannot be reached.
- **What the widened Off door already does, unchanged.** `_build_space_power_caps` zeroes `power_caps` there.
  `_dhw_build` passes `off_steps` to the planner's per-step forced-off door, so the tank is re-bought outside
  the window. Without this, the scalar `p_run_cap = min(caps)` would block hot water across the whole horizon.
  `_space_breach_due` and `_publish_breach_reports` report the shortfall. `quiet_actions` is not touched, so
  no "quiet off" action is published for a cap.
- **Reason codes.** At those steps the spike publishes `idle`, not `idle_fuse`
  (`codes[caps <= threshold] = REASON_IDLE_FUSE`). The classifiers' `caps=` (the `IdleContext` in the DHW
  reasons and `classify_space_steps` in the space reasons) must read a sub-floor cap as 0 on a clamped
  install, so the step publishes `idle_fuse`. Add a test row for it.
- **Unchanged and why:** `_onto_band`, `_stage_box`, `_projection`, `_realize_joint`. Once no positive cap
  sits under `p_min`, raising to `p_min` stays at or under every cap (cap ≥ `p_min`). The matrix rows with
  `p_min` 1.2 under a 2.1 kW cap measure that invariant at 0 (below). `_run_plans`' docstring becomes true and stays as it is.
- **Docs, same PR.** docs/configuration.md, the "Power kept in silent mode" row, which states "never leave the house without heat":
  add that on an on/off compressor whose minimum power is above that share, the plan keeps the pump off in
  those hours and reports the shortfall. The capacity-envelope row's "at least 60 % … stays available" gets the same sentence.

Flow, before → after: coordinator composes caps → `SolveLimits` → optimize: off_steps **∪ (clamped & cap < p_min)** →
`_build_space_power_caps` (0 there) / `_dhw_build` (forced off there) → solve → commit (nothing sub-floor
to clip) → `_realize_joint` (nothing to lift) → `_publish_breach_reports` (breach > 0).

## Spike (scratch worktree at base, never pushed): the predicate inline in optimizer.py, line as above

| | over_cap onoff_hi | onoff_2p2 | onoff_lo | mod_hi | nosilent | breach_c onoff_hi |
|---|---|---|---|---|---|---|
| base, DHW | 72 | 67 | 0 | 0 | 45 | 0.0 |
| spike, DHW | **0** | **0** | 0 | 0 | 45 | 3.692 |
| base, --nodhw | 0 (56 sub-floor) | 56 | 0 | 0 | 39 | 0.0 |
| spike, --nodhw | **0** (0 sub-floor) | **0** | 0 | 0 | 39 | 3.692 |

Null control: the sha256 of `power_schedule` + `dhw_power_schedule` + `predictive_info` for onoff_lo, mod_hi and
onoff_hi_nosilent is identical between base and spike, with and without DHW.
`tests/structure.py` at base: `module_excess_loc` and `class_excess_loc` both at zero headroom. optimizer.py
is past `MODULE_LOC_LIMIT`, so the predicate goes in runs.py (284 lines) and the call replaces a line.
Count every reason-code line you add, or pay for it in the same file.

## D12 combination matrix (36 rows, measured at base and spike by the Appendix probe; every row is a fixer test)

modulation {on_off, modulating, auto = switch + flow set-point, no frequency → clamped} × p_min {1.2, 3.0}
× cap source {silent 0.6, fuse 9.13 A × 1 phase, envelope: every bucket 0.1 kW thermal, 10 samples → floored 2.1}
× DHW {absent, present}; cap 2.1 kW in every source.
- **Clamped, p_min 3.0 (8 rows):** at base, DHW present: over 72 (silent), 64 (fuse), 72 (envelope);
  DHW absent: 56 sub-floor steps, over 0. Spike: over 0, sub-floor 0, breach 3.692 in all 8.
  **This measures the READ-only claim: the bypass reaches the fuse guard and the envelope.**
- **Clamped, p_min 1.2 (8 rows) and modulating (12 rows):** over 0, sub-floor 0, breach 0.0, at base and spike alike.
- **No cap (goldens):** the predicate returns its argument; the goldens must not move (`GOLDEN_MODE=drift`). Nothing to claim.

Other D12 axes the change reaches: buffer, mixing valve and two-zone ride `power_caps` and the commit stage.
Add one clamped p_min 3.0 silent row each for buffer and two-zone (over 0), or record why a row is unreachable.

## Evidence plan (fixer.md steps 2–4, 8)

- **Harness:** commit `silent_cap_onoff.py` byte for byte under dev/audit/rounds/round11/D12-survey-p3/,
  citing 66fcb7282b64. Run it from the repo root with `PYTHONPATH=tests/hastub` at the merge base and at the head.
  Metric: `RESULT over_cap_onoff_hi` reaches 0, and so does onoff_2p2. Commit the Appendix probe beside it as the matrix harness.
- **Failing test first, in tests/features.py:** a clamped `HeatPumpOptimizer` with p_min 3.0, p_max 3.5 and
  `power_caps_extra` 2.1 kW over a window, DHW present and absent. Assert space + DHW ≤ cap at every step,
  no step in (0, p_min), and `power_cap_breach_c` > 0. Add a fuse-sourced row and a reason row
  (`idle_fuse`). Unit rows for the runs.py predicate: identity object on None floor, None caps and no
  sub-floor step; union with an existing Off mask; padding when the lengths differ.
- **Mutation targets:** the predicate's `<` comparison and its `- 1e-9` margin. The `is None` / `any()` identity returns are guarded by the null rows.
  The `_duty_floor` argument at the call: swapping it for `p_min` unconditionally must fail the modulating row.
  Also the reason-code zeroing.
- **Sibling sites** (the brief's grep, `grep -n "power_caps_extra\|caps(" optimizer.py silent_mode.py`):
  - :440 `_dhw_build`: covered, via the Off door.
  - :608/:613 `_space_scope`: the composed cap is still applied, and 0 there comes from `power_caps`.
  - :754/:766 `_space_breach_due`: unchanged, and it reports.
  - :2584 and :4098, the reason classifiers: changed (above).
  - :3072 and :3172, the field declarations: unchanged.
  - :3828, :6013 and :6437, `_settlement_caps`: a different "caps" (temperatures), out of scope.
  - :4526–:4653, `optimize` and `_build_space_power_caps`: the call site.
  - :4803 and :5248–:5328, the buffer-cap repair: the shape does not reach it, so the matrix gets a buffer row.
  - silent_mode.py:16, :58, :88–:116: the producer, unchanged (Carry).
- **Hot files / serial position:** optimizer.py and runs.py; tests/features.py. No `after` edges. Run
  prepr scoped only (round note).

## Carry (outside this group's owner; never dropped)

- Carry: the capacity envelope's floor `CAPACITY_FLOOR_FRACTION × p_max` in `_capacity_caps` can sit under
  `p_min` on a clamped install. After this group, that takes the pump away for those steps, against its
  docstring's "can never take the pump away". The floor should be max(floor, p_min) there. Owner: coordinator
  `_capacity_caps`. Measured: matrix envelope rows, p_min 3.0.
- Carry: the options page accepts a silent fraction whose cap is below `p_min` on an on/off compressor. That
  configuration now plans the window off. Refuse it, or warn, at the config flow. Owner: config_flow.py, silent-mode step.
- Carry: with the fuse guard, the scalar `p_run_cap = min(caps)` in `_dhw_build` blocks hot water across the
  whole horizon once any step's cap reaches 0. This is not a change from today, and is READ only.

## Appendix: the matrix probe (clamped_caps_matrix.py; run from the repo root with PYTHONPATH=tests/hastub, ~3 min)

```python
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c, quiet_windows as Q
from heatpump_optimizer.thermal_model import levels_clamped
import numpy as np
logging.disable(logging.CRITICAL)
PMAX = 3.5
SEEN = {}
_orig = Q.compose_with_silent
def _spy(caps, *a, **k):
    out = _orig(caps, *a, **k); SEEN["caps"] = None if out.caps is None else np.array(out.caps, dtype=float); return out
Q.compose_with_silent = _spy

def run(mod, pmin, src, dhw):
    base = dict(S.GEN_BASE)
    if not dhw:
        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
        base[c.CONF_DHW_ENABLED] = False
    surf = dict(S.METERED_FREQ); states_s = dict(S.METERED_STATES)
    if mod == "auto":
        surf.pop(c.CONF_COMPRESSOR_FREQ_SENSOR); states_s.pop("sensor.hz")
    cfg = {**base, **surf, c.CONF_COMPRESSOR_MODULATION: mod,
           c.CONF_HEAT_PUMP_MIN_POWER: pmin, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
    if src == "silent":
        cfg[c.CONF_SILENT_MODE_WINDOWS] = "00:00-23:59"; cfg[c.CONF_SILENT_MODE_FRACTION] = 0.6
    elif src == "fuse":
        cfg[c.CONF_FUSE_GUARD_ENABLED] = True; cfg[c.CONF_MAIN_FUSE_A] = 9.13; cfg[c.CONF_MAIN_FUSE_PHASES] = 1
    elif src == "envelope":
        cfg[c.CONF_CAPACITY_CURVE_ENABLED] = True
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in states_s.items()}}
    if not dhw:
        states.pop("sensor.dhw", None)
    hass, coord = S.build(cfg, states, entry_id=f"m_{mod}_{pmin}_{src}_{dhw}")
    if src == "envelope":
        coord._capacity_envelope = {b: [0.1, 10] for b in range(-20, 20)}
    SEEN.clear()
    asyncio.run(coord._async_update_data())
    r = coord._optimization_result
    sp = np.asarray(r.power_schedule, dtype=float)
    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
    tot = sp + dh
    cap = SEEN.get("caps")
    capv = np.full(sp.size, np.inf) if cap is None else np.pad(cap[: sp.size], (0, max(0, sp.size - cap.size)), constant_values=np.inf)
    over = int(np.sum(tot > capv + 1e-3))
    clamped = levels_clamped(cfg)
    sub = int(np.sum((tot > 1e-6) & (tot < pmin - 1e-3))) if clamped else 0
    breach = (r.predictive_info or {}).get("power_cap_breach_c")
    return clamped, None if cap is None else round(float(np.min(cap)), 3), over, sp.size, round(float(tot.max(initial=0.0)), 3), sub, breach

for mod in ("on_off", "modulating", "auto"):
    for pmin in (1.2, 3.0):
        for src in ("silent", "fuse", "envelope"):
            for dhw in (False, True):
                cl, mincap, over, n, mx, sub, br = run(mod, pmin, src, dhw)
                print(f"ROW mod={mod} clamped={cl} p_min={pmin} src={src} dhw={dhw}\tmin_cap={mincap}\tover={over}/{n}\tmax_kw={mx}\tsub_floor={sub}\tbreach_c={br}")
```
