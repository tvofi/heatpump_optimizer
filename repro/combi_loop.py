"""Closed loop on one shared store: the tree's own solver and arbiter, a pump with its own thermostat, a two-layer store.

Run from the root of the tree under test. The house, the store and the pump are plain numbers here, the same for every tree.
usage: python3 combi_loop.py '<json: kind, zones, climate, prices, days, loss, arm, solve_min>'   (one JSON line out)
"""
import asyncio, json, os, sys, time, logging
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np
from harness import FakeEntry, FakeHass, FakeState
from profiles import house, prices, solve_inputs, weather
from heatpump_optimizer import const as C, pump_arbiter as pa, thermal_model as TM
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig

A = {"kind": "layered", "zones": 1, "climate": "winter_cold", "prices": "winter_typical", "days": 1, "loss": 1.0, "arm": "asis", "solve_min": 30,
     "fb": True, "sp": 45.0, "store_max": None, "trace": 0, "seed": 0, "jit": 0.0}
A.update(json.loads(sys.argv[1]) if len(sys.argv) > 1 else {})
KW = 1.163e-3
combi, two = A["kind"] != "separate", A["zones"] == 2
V_TOP, V_LOW = 150.0, 350.0

cfg = house(two_zone=two, dhw=True)
cfg.update({"heat_pump_max_power": 4.0, "heat_pump_min_power": 0.8, "dhw_setpoint": A["sp"], "dhw_min_temperature": 35.0, "dhw_daily_consumption": 180.0,
            "mixing_valve_mode": "manual", "buffer_tank_volume": V_TOP + V_LOW if combi else V_LOW, "dhw_tank_volume": V_TOP, "window_area": 8.0,
            "dhw_legionella_enabled": False, "legionella_enabled": False})
if two:
    cfg["two_zone_mode"] = True
if combi:
    cfg.update({"dhw_combi_tank_enabled": True, "dhw_combi_tank_type": {"tit": "tank_in_tank"}.get(A["kind"], "layered")})
if A["store_max"]:
    cfg["buffer_max_temperature"] = A["store_max"]
NEW = hasattr(TM, "store_as_two_tanks")
if NEW and combi:
    cfg = TM.store_as_two_tanks(cfg)
    if A["kind"] in ("layered", "uniform"):  # the owner answered the notice
        cfg["combi_store"] = {"layered": C.COMBI_STORE_LAYERED, "uniform": getattr(C, "COMBI_STORE_UNIFORM", "uniform")}[A["kind"]]
cfg.update({C.CONF_PUMP_DUTY_MODE: pa.DUTY_CONTROL, C.CONF_SPACE_SETPOINT_ENTITY: "number.flow", C.CONF_SPACE_SETPOINT_UNIT: "flow",
            C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply", C.CONF_POWER_ENTITY: "sensor.p", C.CONF_SPACE_SETPOINT_POWER_FEEDBACK: A["fb"],
            C.CONF_DHW_SETPOINT_ENTITY: "number.dhw"})
p = TM.ThermalParameters.from_config(cfg)
assert (p.one_store if NEW else p.dhw_combi_tank_enabled) == combi, "the house is not planned as asked"
model = TM.ThermalModel(p)
opt = HeatPumpOptimizer(model, OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=20.0, max_temp=23.0))

# --- arbiter arms on the joined tree
late_c = lambda out: max(p.dhw_setpoint, max(model.curve_flow_temp(out) or 0.0, pa.FLOW_HOLD_C))
if A["arm"] == "late":  # the late repairs' stop, at the write only
    pa._combi_heat_stop_c = lambda inp, *a: late_c(float(inp.state.outdoor_temperature)) if combi else None

day0 = datetime(2026, 1, 15)
t0 = datetime(2026, 1, 15, tzinfo=timezone.utc)
N = 96
W = [np.asarray(x, float) for x in weather(A["climate"], day0)]
PR = np.asarray(prices(A["prices"], day0), float)
rng = np.random.default_rng(A["seed"])
roll = lambda x, k: np.roll(x, -k)

# --- the physical house (no quantity of the tree in it but the nominal loss)
UA = (p.upper_floor_heat_loss + p.lower_floor_heat_loss if two else p.heat_loss_coefficient) * A["loss"]
frac = [0.4, 0.6] if two else [1.0]
ua = [UA * f for f in frac]
c_air = [(p.upper_floor_thermal_mass if two else p.room_thermal_mass) * (1 if two else 1.0), p.lower_floor_thermal_mass][: len(frac)]
c_slab, k_slab = p.slab_thermal_mass, p.slab_heat_transfer
# emitters sized for 48 C (radiators, two zones) and 38 C (floor) at 36 K over outdoors
k_rad, k_floor = ua[0] * 36.0 / 24.0, ua[-1] * 36.0 / 12.0
j0 = float(rng.uniform(-0.3, 0.3)) if A["seed"] else 0.0  # a repeat: the store starts a little elsewhere
S = NS(low=40.0 + j0, top=45.0 + j0, T=[21.0] * len(frac), slab=23.0, supply=40.0, P=0.0, on=False, dhw_on=False)
c_low, c_top = V_LOW * KW, V_TOP * KW
draw = np.zeros(1440); draw[390:450] = 1; draw[1080:1200] = 1
draw = draw / draw.sum() * 180.0 * KW * 28.0 * 60.0  # kW, 40 C at the tap from 12 C
cop = lambda out, ts: float(np.clip(3.4 + 0.06 * out - 0.045 * (ts - 40.0), 1.5, 5.5))
F = lambda v, **a: FakeState(f"{v:.2f}", attributes={"unit_of_measurement": "°C", **a}, last_updated=None) if False else FakeState(f"{v:.2f}", attributes={"unit_of_measurement": "°C", **a})
hass = FakeHass({"number.flow": F(35.0, min=20.0, max=65.0, step=0.5), "number.dhw": F(45.0, min=10.0, max=65.0, step=0.5), "sensor.supply": F(40.0),
                 "sensor.p": FakeState("0", attributes={"unit_of_measurement": "kW"})})
entry = FakeEntry(entry_id="loop", data=cfg)
coord = NS(hass=hass, entry=entry)
class Coord:
    def __init__(s):
        s.hass, s.entry, s.tasks = hass, entry, []
        s._config, s._mode, s._current_action = EntryConfig.from_mapping(cfg), C.MODE_AUTO, {}
        s._thermal_model, s._thermal_params, s._optimization_result, s._current_state = model, p, None, None
    def arbiter_inputs(s):
        return pa.ArbiterInputs(hass=hass, entry=entry, config=s._config, mode=s._mode, plan=s._optimization_result, plan_stale=False, entry_released=False,
                                state=s._current_state, thermal=model, params=p, action=s._current_action, measured_power_kw=round(S.P, 3), defrosting=False, disinfecting=False)
coord = Coord()
held = pa.state_for(coord); held.loaded = True

def state(out):
    mean = (S.low * V_LOW + S.top * V_TOP) / (V_LOW + V_TOP)
    low, top = (mean, mean) if combi and not NEW else (S.low, S.top)
    return TM.ThermalState(room_temperature=float(np.mean(S.T)), slab_temperature=S.slab, outdoor_temperature=out, dhw_temperature=top, dhw_hours_since_legionella=1.0,
                           upper_floor_temperature=S.T[0], lower_floor_temperature=S.T[-1], buffer_tank_temperature=low)

rows, solve_s, res = [], 0.0, None
tot = NS(cost=0.0, kwh=0.0, heat=0.0, cold=0.0, tap=0.0, starts=0)
reg = 35.0
flow_need = lambda out: 21.0 + (36.0 / 1.0) * 0  # replaced below
async def go():
    global res, solve_s, reg
    seen = 0
    for m in range(int(A["days"] * 1440)):
        now, k = t0 + timedelta(minutes=m), (m // 15) % N
        out, sol, price = float(W[0][k]), float(W[3][k]), float(PR[k])
        coord._current_state = state(out)
        if m % A["solve_min"] == 0:
            t = time.time()
            res = opt.optimize(inputs=solve_inputs(initial_state=state(out), prices=roll(PR, k), outdoor_temps=roll(W[0], k), solar_radiation=roll(W[3], k),
                                                   start_time=now))
            solve_s += time.time() - t; coord._optimization_result = res
        hass.states.get("sensor.supply").state = f"{S.supply:.2f}"
        await pa._arbitrate(coord, held, coord.arbiter_inputs(), "control", now)
        for _d, _s, data in hass.services.calls[seen:]:
            e = (data or {}).get("entity_id")
            if e in ("number.flow", "number.dhw"):
                hass.states.get(e).state = f"{float(data['value']):.1f}"
        seen = len(hass.services.calls)
        reg, dset = float(hass.states.get("number.flow").state), float(hass.states.get("number.dhw").state)
        # the pump: hot water first, else its supply thermostat with an inverter
        if S.top <= dset - 3.0: S.dhw_on = True
        if S.top >= dset: S.dhw_on = False
        was = S.P > 0
        if S.dhw_on:
            S.P, src = 3.0, S.top
        else:
            src = S.low
            if S.P == 0 and S.supply <= reg - 2.0: S.P = 1.5
            elif S.P > 0 and S.supply >= reg + 2.0: S.P = 0.0
            elif S.P > 0: S.P = min(max(S.P + 0.15 * (reg - S.supply), 0.8), 4.0)
        tot.starts += int(S.P > 0 and not was)
        ts = src + S.P * 3.0 / 1.0
        q = S.P * cop(out, ts); ts = src + q / 1.0
        S.supply += (ts - S.supply) * 0.5 if S.P > 0 else (S.low - S.supply) * 0.2
        dt = 1 / 60
        if S.dhw_on: S.top += q * dt / c_top
        else: S.low += q * dt / c_low
        # the valve: weather curve with room correction, never above the store
        room = float(np.mean(S.T)); design = (21.0 - out) / 36.0
        corr = min(max(1.0 + 1.5 * (21.0 - room), 0.0), 1.6)
        qe = 0.0; g = [0.0] * len(frac)
        if two:
            f1 = min(S.low, 21.0 + 24.0 * design * corr); q1 = k_rad * max(0.0, f1 - S.T[0]); g[0] = q1; qe += q1
        f2 = min(S.low, 21.0 + 17.0 * design * corr); q2 = k_floor * max(0.0, f2 - S.slab); qe += q2
        qs = k_slab * (S.slab - S.T[-1]); S.slab += (q2 - qs) * dt / c_slab
        g[-1] += qs
        for z, f in enumerate(frac):
            S.T[z] += (g[z] + (0.3 + sol * 8.0 * 2.5e-4) * f - ua[z] * (S.T[z] - out)) * dt / c_air[z]
        if two:
            x = 0.25 * (S.T[0] - S.T[1]) * dt; S.T[0] -= x / c_air[0]; S.T[1] += x / c_air[1]
        S.low -= (qe + 0.0025 * (S.low - 18)) * dt / c_low
        d = draw[m % 1440]
        if d and S.top < 42.0: tot.tap += dt * (42.0 - S.top)
        if combi:
            up = {"layered": 0.6, "uniform": 0.4, "tit": 0.5}[A["kind"]]
            S.top -= d * up * dt / c_top; S.low -= d * (1 - up) * dt / c_low
            mix = {"layered": 0.01, "uniform": 5.0, "tit": 0.1}[A["kind"]]  # kW/K between the layers
            if S.low > S.top: mix = 5.0
            x = min(mix * dt / c_top, 0.5) * (S.top - S.low); S.top -= x; S.low += x * c_top / c_low
        else:
            S.top -= d * dt / c_top
        S.top -= 0.0015 * (S.top - 18) * dt / c_top
        tot.cost += S.P * price * dt; tot.kwh += S.P * dt; tot.heat += q * dt
        tot.cold += dt * max(0.0, 20.5 - min(S.T))
        i = (m % A["solve_min"]) // 15; bt = list(res.buffer_temp_trajectory or [])
        rows.append((m, pa.step_duty(res, now), held.feedback is not None and held.feedback.running, float(res.power_schedule[i]), S.P, S.supply, reg, S.low, S.top,
                     bt[i + 1] if len(bt) > i + 1 else np.nan, max(bt[i:]) if bt else np.nan, float(model.curve_flow_temp(out) or 0), S.T[0], S.slab, out, dset, price))
asyncio.run(go())
R = np.array([[np.nan if v is None else (["space", "both", "dhw", "idle"].index(v) if isinstance(v, str) else float(v)) for v in r] for r in rows])
if A["trace"]:
    np.save(A["trace"], R)
loop = R[:, 2] == 1
need = max(A["sp"], 0); hot = loop & (R[:, 6] > np.maximum(need, R[:, 11]))
asked = R[:, 9] > R[:, 7]  # the plan's own store at the step's end is above the store now
peak = R[:, 10]
mean_p = float(PR.mean())
end = (S.low - 40) * c_low + (S.top - 45) * c_top + (S.slab - 23) * c_slab + sum((t - 21) * c for t, c in zip(S.T, c_air))
out = {**{k: A[k] for k in ("kind", "zones", "climate", "prices", "loss", "arm", "store_max", "days", "seed", "sp", "solve_min")}, "cost": round(tot.cost, 2), "kwh": round(tot.kwh, 2),
       "end_kwh": round(end, 2), "cost_adj": round(tot.cost - end / 3.0 * mean_p, 2), "cold_Kh": round(tot.cold, 2), "tap_Kh": round(tot.tap, 2), "starts": tot.starts,
       "loop_min": int(loop.sum()), "loop_hot_min": int(hot.sum()), "loop_hot_asked": int((hot & asked).sum()),
       "over_plan_peak": int((hot & (R[:, 6] > peak + 0.5)).sum()), "w_max_loop": float(R[loop, 6].max()) if loop.any() else None, "w_max": float(R[:, 6].max()),
       "low_max": round(float(R[:, 7].max()), 1), "sup_max": round(float(R[:, 5].max()), 1), "plan_peak": round(float(np.nanmax(peak)), 1) if np.isfinite(peak).any() else None,
       "solve_s": round(solve_s, 1), "dhw_max": p.dhw_max_temp, "sp_tank": getattr(p, "dhw_tank_setpoint", None)}
print(json.dumps(out))
