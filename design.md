# Design: R11-D12-clamped-caps (P3-G3) — a per-step cap under p_min on a clamped install (revise 2)

Base 0718b3c629e8df7da8167fb20d604ccd7ca593e5 (= origin/main at this revise; code read there). No predecessor (`after: none`).
Finding: BODY.md P3-G3 at 66fcb7282b64 (handoff-body/r11-d12-survey-p3), harness `silent_cap_onoff.py` in its Appendix A.
Answers design-verdict/r11-d12-clamped-caps at 632c90fd (revise 8bf47ddd class-open): point 1 → "D12 axes", point 2 → "Consequences",
the four fixer notes → "Matrix" (partial window), "Shape" (fuse docs, the extra repair line, ratchet) and "Hot files" (serial runs).
**Every figure depends on the wall clock**: `surfaces.py` builds prices and weather from `now`, so the same base gives 72/96 at 8bf47ddd's
run and 66/96 at this one. The fixer asserts the base > 0 and the head = 0, never a carried literal.

## Ruling: the ceiling wins (unchanged from 8bf47ddd, approved in step 1)

On a clamped install (`levels_clamped`), a step whose per-step cap is below `min_electrical_power` is **off for both channels**,
and the cost is reported through `power_cap_breach_c`. The composed cap is source-blind (fuse guard, `_capacity_caps`,
`quiet_windows.compose_with_silent` meet by minimum in `coordinator.py`), the fuse cap is hard, and the duty branch of
`_projection` already applies this rule. The floor alternative lost: it needs the cap's source as a new `SolveLimits` field, so two owners.

## Shape (owner optimizer.py, predicate in runs.py; no other production file)

1. **One predicate, a leaf in runs.py** beside `floor_kw`: (Off mask, caps, floor) → the Off mask widened by `caps < floor - 1e-9`;
   returns its first argument, the same object, when the floor or the caps are None or no step is under the floor.
2. **Call 1, `optimize`**: the line `off_steps, quiet_actions = limits.off_steps, limits.quiet_actions` passes `off_steps`
   through the predicate with `power_caps_extra` and `_duty_floor(self)` (None unless `clamp_planned_levels`).
3. **Call 2, new in this revise: `_tighten_buffer_caps`.** The throttled-buffer repair (`_repair_throttled_buffer_caps`, run when
   `mixing_valve.is_throttling`) lowers `power_caps[i]` to `max(0.0, allowed) * 0.999` **after** call 1 has read the caps, so it is a
   fourth cap source the predicate cannot see. Measured with no silent window (row V3 below): 13 repaired caps under p_min and 11 space steps
   shipped at p_min over them at base. The rule: a new cap under `_duty_floor(self)` is 0.0 (the predicate on a one-element array, or the same
   comparison). Spike: over-repair 11 → 0.
4. **Reason codes**: the classifiers' `caps=` at the `IdleContext` (DHW reasons) and `classify_space_steps` read a sub-floor cap as 0
   on a clamped install, so those steps publish `idle_fuse`, not `idle`.
5. **Unchanged**: `_onto_band`, `_stage_box`, `_projection`, `_realize_joint`: once no positive cap sits under p_min, raising to p_min stays under every cap.
6. **Docs, same PR**, docs/configuration.md: the silent-mode row ("never leave the house without heat"), the capacity-envelope row
   ("at least 60 % … stays available") and **the fuse-guard row**: on an on/off compressor whose minimum power is above that ceiling, the plan
   keeps the pump off at those steps and reports the shortfall.
7. **Ratchet**: `module_excess_loc` and `class_excess_loc` read zero headroom at base (`python3 tests/structure.py`). Calls 1 and 2 and the two
   classifier edits add lines in `HeatPumpOptimizer` and optimizer.py; pay in the same file before handoff, or stop and ask (CLAUDE.md rule 2).

Flow, before → after: coordinator composes caps → `SolveLimits` → `optimize`: off_steps **∪ (clamped & cap < p_min)** →
`_build_space_power_caps` (0 there) / `_dhw_build` (forced off there) → solve → **buffer repair (a sub-floor repaired cap → 0)** →
commit → `_realize_joint` (nothing to lift) → `_publish_breach_reports` (breach > 0).

## Consequences of the ruling (each moves with the widened Off door; stated, tested, none new code)

The widened mask enters every reader of `off_steps`, so on a clamped install with p_min above the cap these now apply **wherever the cap
comes from: a silent window, the fuse guard or the capacity envelope**, including installs with no quiet window configured:
- (a) **A manual DHW force-on pin is zeroed at those steps** (dhw_planner.py:1274-1281, "a manual force-on pin inside a window must not
  reopen what the schedule refuses to plan"). The user's pin loses to the ceiling; `manual_released_dhw` does not list it.
- (b) **The anti-legionella step moves out of them** (`_legionella_off_mask`, `_place_legionella_step`): to the cheapest free step before the
  deadline, else the earliest free step after it; **when no step remains, the plan places no cycle** (`dhw_legionella_due` false,
  `dhw_legionella_step_hour` None) and the report is the guard's existing `dhw_legionella_overdue` notice (`check_overdue`) once the
  interval has lapsed. Row L1: at base the cycle is placed (hour 15.25) and runs at 3.3 kW over a 2.1 kW cap; after, none is placed in an all-day window.
- (c) **The pin-safety release loop never frees them** (dhw_planner.py:1100-1107): a comfort or tank-floor shortfall at those steps is
  reported (`power_cap_breach_c`, `dhw_floor_breach_c`), never bought back over the cap.
- (d) `_build_space_power_caps` zeroes space there; `_dhw_build` re-buys the tank outside them (row P1).

## Matrix (A) — the brief's 36 rows, re-measured at 0718b3c6 (base | spike), probe at 8bf47ddd's Appendix, cap 2.1 kW all-day

modulation {on_off, modulating, auto = switch + flow set-point, no frequency → clamped} × p_min {1.2, 3.0} × source {silent 0.6, fuse 9.13 A × 1,
envelope floored} × DHW {absent, present}.
- **Clamped, p_min 3.0 (on_off and auto, 12 rows)**: DHW present over **66 | 0**; DHW absent sub-floor **59 | 0**, over 0 | 0;
  breach_c 0.0 | **3.717** in all 12. Silent, fuse and envelope give the same figures: the bypass reaches all three.
- **Clamped p_min 1.2 (12) and modulating (12)**: over 0, sub-floor 0, breach 0.0 at both ends.
- Harness at both ends (`RESULT over_cap_*`): onoff_hi 66 | **0**, onoff_2p2 67 | **0**, onoff_lo 0 | 0, mod_hi 0 | 0, nosilent 49 | 49;
  `--nodhw`: onoff_2p2 59 | **0**, the rest identical.

## Matrix (B) — D12 axes (verdict point 1), clamped on_off, p_min 3.0, p_max 3.5, silent 0.6 all-day, DHW present unless stated

Measured by the Appendix probe, base | spike. "over" = steps over the composed cap; breach = `power_cap_breach_c`.

| row | axis | over | sub-floor | breach_c | other |
|---|---|---|---|---|---|
| C0 | control (none of the axes below) | 66 \| 0 | 0 \| 0 | 0.0 \| 3.717 | DHW 6.75 \| 0 kWh |
| V1 | mixing valve `smart_write` (throttling) | 64 \| 0 | 0 \| 0 | 0.0 \| 3.663 | repair runs; over-repair 55 \| 0 |
| V2 | mixing valve + 200 L buffer | 63 \| 0 | 0 \| 0 | 0.0 \| 3.438 | over-repair 54 \| 0 |
| V3 | valve + 50 L buffer at 44.5 °C (max 45), **no cap** | 0 \| 0 | 0 \| 0 | – | repaired caps < p_min 13 \| 33 (now 0); **over-repair 11 \| 0** (call 2) |
| V4 | valve, valve + buffer, no cap, 40 °C buffer | 0 \| 0 | 0 \| 0 | – | null: no repaired cap under p_min; byte-identical |
| B1 | buffer 200 L, no valve | 66 \| 0 | 0 \| 0 | 0.0 \| 3.717 | |
| Z1 | two-zone (`two_zone_mode` on, lower-floor sensor) | 94 \| 0 | 0 \| 0 | 0.0 \| 4.825 | |
| X1 | secondary heat (`external_heat_detection_enabled` + flue sensor) | 67 \| 0 | 0 \| 0 | 0.0 \| 3.717 | `external_heat_kw` enters the objective only |
| S1 | optional sensors present (supply, return, humidity, house power) | 66 \| 0 | 0 \| 0 | 0.0 \| 3.717 | absent = C0 |
| E1 | emitters: building preset, floor/floor, concrete slab | 66 \| 0 | 0 \| 0 | 0.0 \| 3.717 | radiators = default params |
| K1 | combi DHW store (`dhw_combi_tank_enabled`) | 66 \| 0 | 0 \| 0 | 0.0 \| 3.717 | DHW 6.75 \| 0 kWh; `_avoid_priced_switches` returns early on combi either way |
| L1 | anti-legionella, deadline 8 h (`hours_since` = 160 h, interval 7 d) | 68 \| 0 | 0 \| 0 | 0.0 \| 3.717 | due True, hour 15.25 \| **due False, hour None** (consequence b) |
| L0 | L1 with no cap | 0 \| 0 | – | – | null: due True, hour 15.25 at both ends |
| F1 | DHW force-on pin steps 8–11 | 63 \| 0 | 0 \| 0 | 0.0 \| 3.717 | DHW at pin 0.0 \| 0.0 kWh, released 0 (see F-note) |
| P1 | partial window 22:00–06:00 (32 capped steps) | 20 \| 0 | 0 \| 0 | 0.0 \| 0.002 | DHW 6.75 kWh, all outside the window \| same; `dhw_floor_breach_c` None at both |
| P2 | P1, DHW absent | 20 \| 0 | 0 \| 0 | 0.0 \| 0.0 | |

**Unreachable, with the reason in code**: **cooling**: the optimizer plans heating power only; `no_cooling_circuit` is read by supply_hold.py
alone, which holds the supply after the plan, never a cap. **Control surface**: reaches the change only through `levels_clamped` (Matrix A's
on_off / modulating / auto); the heat-curve and set-point surfaces write after the plan.
**F-note**: the probe's pin (coordinator `_manual_pins` replaced) ships 0 kWh at its steps at base **with no cap**, on a clamped and on a
modulating plant (`manual_pins_active` True). The probe cannot show consequence (a), so the fixer's pin test is optimizer-level (`dhw_pins`
passed to `HeatPumpOptimizer.optimize`): not planned at a sub-floor cap step, `power_cap_breach_c` > 0, and planned at the same step with the
cap at p_min (the control). The coordinator-level drop is unverified (the injection may be the cause); not carried until measured.

## Evidence plan (fixer.md steps 2–4, 8)

- **Harness**: `silent_cap_onoff.py` byte for byte under dev/audit/rounds/round11/D12-survey-p3/, citing 66fcb7282b64, run from the repo root
  with `PYTHONPATH=tests/hastub` at merge base and head; `over_cap_onoff_hi` and `onoff_2p2` reach 0. Commit the Appendix probe and the
  8bf47ddd matrix probe beside it (both replace `_await_process` with a direct call, so the optimizer runs in-process for the spies).
- **Failing tests first, tests/features.py**: every row of Matrix B as a test (C0, V1–V4, B1, Z1, X1, S1, E1, K1, L0/L1, F1 optimizer-level, P1, P2):
  space + DHW ≤ cap at every step, no step in (0, p_min), breach > 0 where capped; V3 asserts planned space ≤ the repaired cap; L1 asserts no
  placement inside the window and L0 the placement; P1 asserts `dhw_floor_breach_c` None. Plus one fuse-sourced and one envelope-sourced row,
  a reason row (`idle_fuse`), and the predicate's unit rows (identity object on None floor, None caps, no sub-floor step; union; length padding).
- **Null control**: no cap and no throttling valve → the predicate returns its argument and call 2 is not reached; the goldens must not move
  (`GOLDEN_MODE=drift`); nothing claimed. A golden with a throttling valve on a clamped install whose repair goes under p_min would move: the fixer
  runs the goldens first, and claims or stops by claim-files.md.
- **Mutation targets**: the predicate's `<` and `- 1e-9`; call 1's `_duty_floor` (swap for p_min unconditionally → the modulating rows fail);
  call 2's comparison (drop it → V3 fails); the reason-code zeroing.
- **Sibling sites** (`grep -n "power_caps_extra\|caps(" optimizer.py silent_mode.py`): `_dhw_build` (Off door), `_space_scope` and
  `_space_breach_due` (unchanged, 0 arrives via `power_caps`), the two classifiers (changed), the field declarations (unchanged),
  `_settlement_caps` (temperatures, out of scope), `optimize` / `_build_space_power_caps` (call 1), the buffer repair (call 2, was "unreached"
  in 8bf47ddd and is reached), silent_mode.py (producer, unchanged).

## Hot files and serial position

optimizer.py, runs.py, tests/features.py, docs/configuration.md. No `after` edges. runs.py is also R11-OUTSIDE-START-APPROACH's hot file
(fix/r11-outside-start-approach open, unmerged at base): its received-draw function can lift a run's first steps; re-run the harness and
Matrix A/B after whichever merges second. Run prepr scoped only (round note).

## Carry (outside this group's owner)

- Carry: R11-D12-clamped-caps→coordinator `_capacity_caps`: the floor `CAPACITY_FLOOR_FRACTION × p_max` can sit under p_min on a clamped
  install, and now takes the pump away there, against its docstring's "can never take the pump away"; max(floor, p_min). Measured: Matrix A envelope rows.
- Carry: config_flow.py silent-mode step: a fraction whose cap is under p_min on an on/off compressor now plans the window off; refuse or warn.
- Carry: `_dhw_build`'s scalar `p_run_cap = min(caps)` blocks hot water across the horizon once any fuse cap is 0; not a change from today, READ only.

## Appendix: the D12 axes probe (axes_probe.py; repo root, `PYTHONPATH=tests/hastub`; args select rows)

```python
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c, quiet_windows as Q, optimizer as OPT, coordinator as CO
from heatpump_optimizer.thermal_model import levels_clamped
import numpy as np
async def _direct(hass, fn, *args):
    return fn(*args)
CO._await_process = _direct
logging.disable(logging.CRITICAL)
PMAX, PMIN = 3.5, 3.0
SEEN = {}
_orig = Q.compose_with_silent
def _spy(caps, *a, **k):
    out = _orig(caps, *a, **k); SEEN["caps"] = None if out.caps is None else np.array(out.caps, dtype=float); return out
Q.compose_with_silent = _spy
_rep = OPT.HeatPumpOptimizer._repair_throttled_buffer_caps
def _rspy(self, weather, init, result, power_caps, *a, **k):
    out = _rep(self, weather, init, result, power_caps, *a, **k)
    SEEN["repair"] = np.array(power_caps, dtype=float); return out
OPT.HeatPumpOptimizer._repair_throttled_buffer_caps = _rspy

def row(name, extra=None, states_extra=None, dhw=True, window="00:00-23:59", pin=None, legion_hours=None, src="silent"):
    base = dict(S.GEN_BASE)
    if not dhw:
        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
        base[c.CONF_DHW_ENABLED] = False
    cfg = {**base, **S.METERED_FREQ, c.CONF_COMPRESSOR_MODULATION: "on_off",
           c.CONF_HEAT_PUMP_MIN_POWER: PMIN, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
    if src == "silent":
        cfg[c.CONF_SILENT_MODE_WINDOWS] = window; cfg[c.CONF_SILENT_MODE_FRACTION] = 0.6
    cfg.update(extra or {})
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in S.METERED_STATES.items()}}
    states.update(states_extra or {})
    if not dhw:
        states.pop("sensor.dhw", None)
    hass, coord = S.build(cfg, states, entry_id=f"ax_{name}")
    if pin is not None:
        coord._manual_pins = lambda now, n: (None, pin(n))
    if legion_hours is not None:
        async def _obs(t, r): return legion_hours
        coord._legionella.async_observe = _obs
    SEEN.clear()
    asyncio.run(coord._async_update_data())
    r = coord._optimization_result
    sp = np.asarray(r.power_schedule, dtype=float)
    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
    tot = sp + dh
    cap = SEEN.get("caps")
    capv = np.full(sp.size, np.inf) if cap is None else np.pad(cap[: sp.size], (0, max(0, sp.size - cap.size)), constant_values=np.inf)
    incap = capv < PMAX - 1e-6
    over = int(np.sum(tot > capv + 1e-3)); sub = int(np.sum((tot > 1e-6) & (tot < PMIN - 1e-3)))
    pi = r.predictive_info or {}
    rep, rep_s = SEEN.get("repair"), "-"
    if rep is not None:
        rv = np.pad(rep[: sp.size], (0, max(0, sp.size - rep.size)), constant_values=np.inf)
        rep_s = f"repair_under_pmin={int(np.sum(rv < PMIN - 1e-9))} over_repair={int(np.sum(sp > rv + 1e-3))}"
    x = ""
    if pin is not None:
        on = np.where(np.asarray(pin(sp.size)) >= 0.5)[0]
        x += f" pins_active={r.manual_pins_active} dhw_at_pin={round(float(dh[on].sum()), 3)} released_dhw={len(r.manual_released_dhw or [])}"
    if legion_hours is not None:
        x += f" legion_due={pi.get('dhw_legionella_due')} legion_hour={pi.get('dhw_legionella_step_hour')}"
    print(f"ROW {name} clamped={levels_clamped(cfg)} incap={int(incap.sum())}/{sp.size}\tover={over}\tmax_kw={round(float(tot.max(initial=0.0)),3)}"
          f"\tsub_floor={sub}\tbreach_c={pi.get('power_cap_breach_c')}\tdhw_floor_breach_c={pi.get('dhw_floor_breach_c')}"
          f"\tdhw_kwh={round(float(dh.sum())*0.25,3)}\tdhw_kwh_outside={round(float(dh[~incap].sum())*0.25,3)}\t{rep_s}{x}", flush=True)

def pin_on(n):
    p = np.full(n, np.nan); p[8:12] = 1.0; return p
VALVE = {c.CONF_MIXING_VALVE_MODE: "smart_write", c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve", c.CONF_MIXING_VALVE_TARGET: 22.0}
VST = {"number.valve": S.T(21, min=15, max=30, step=0.5)}
BUF = {c.CONF_BUFFER_TANK_VOLUME: 200.0, c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"}
LEG = {c.CONF_DHW_LEGIONELLA_ENABLED: True, c.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7}
ROWS = {
  "C0": dict(),
  "V1": dict(extra=VALVE, states_extra=VST),
  "V2": dict(extra={**VALVE, **BUF}, states_extra={**VST, "sensor.buf": S.T(40.0)}),
  "V3": dict(src="none", extra={**VALVE, **BUF, c.CONF_BUFFER_TANK_VOLUME: 50.0, c.CONF_BUFFER_MAX_TEMP: 45.0},
             states_extra={**VST, "sensor.buf": S.T(44.5), "sensor.outdoor": S.T(10.0)}),
  "V4a": dict(src="none", extra=VALVE, states_extra=VST),
  "V4b": dict(src="none", extra={**VALVE, **BUF}, states_extra={**VST, "sensor.buf": S.T(40.0)}),
  "B1": dict(extra=BUF, states_extra={"sensor.buf": S.T(40.0)}),
  "Z1": dict(extra={c.CONF_TWO_ZONE_MODE: "on", c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}, states_extra={"sensor.lower": S.T(20.0)}),
  "X1": dict(extra={c.CONF_EXTERNAL_HEAT_ENABLED: True, c.CONF_EXTERNAL_HEAT_ENTITY: "sensor.flue"}, states_extra={"sensor.flue": S.T(120.0)}),
  "S1": dict(extra={c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply", c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.return",
                    c.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.rh", c.CONF_HOUSE_POWER_ENTITY: "sensor.house_power"},
             states_extra={k: S.REF_STATES[k] for k in ("sensor.supply", "sensor.return", "sensor.rh", "sensor.house_power")}),
  "E1": dict(extra={c.CONF_BUILDING_PRESET_ENABLED: True, c.CONF_BUILDING_STRUCTURE: "concrete_slab", c.CONF_BUILDING_ERA: "1980_2005",
                    c.CONF_BUILDING_FOUNDATION: "none", c.CONF_UPPER_EMITTER: "floor", c.CONF_LOWER_EMITTER: "floor"}),
  "K1": dict(extra={c.CONF_DHW_COMBI_TANK_ENABLED: True}),
  "L1": dict(extra=LEG, legion_hours=7 * 24 - 8.0),
  "L0": dict(extra=LEG, legion_hours=7 * 24 - 8.0, src="none"),
  "F1": dict(pin=pin_on),
  "P1": dict(window="22:00-06:00"),
  "P2": dict(window="22:00-06:00", dhw=False),
}
for name, kw in ROWS.items():
    if sys.argv[1:] and name not in sys.argv[1:]:
        continue
    try:
        row(name, **kw)
    except Exception as e:  # a row that cannot be built is reported, never dropped
        print(f"ROW {name} ERROR {type(e).__name__}: {e}", flush=True)
```
