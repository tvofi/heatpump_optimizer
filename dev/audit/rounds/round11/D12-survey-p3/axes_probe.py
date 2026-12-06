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
