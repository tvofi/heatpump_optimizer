"""Ordinary houses with a pump that has water, hysteresis, a shortest run and a pause: fair.py HOUSE cold|mild HOURS OUT [SEED]

The coordinator, arbiter and solver are the tree's; house_run.py feeds them. Unlike the eight-day house the supply sensor reads
the water the pump's own thermostat reads, the water has a heat capacity and the compressor starts and stops by hysteresis."""
import json, math, os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import house_run as h
from heatpump_optimizer import pump_arbiter as pa, pump_mode as pm
name, season, hours, log = sys.argv[1:5]; seed = int(sys.argv[5]) if len(sys.argv) > 5 else 3
MINKW, MAXKW = 0.6, 3.0
BASE = {**h.BASE, "heat_pump_min_power": MINKW, "heat_pump_max_power": MAXKW, "optimization_interval": 30,
        "heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_return_temp_entity": "sensor.ret"}
DUTY = {"pump_duty_mode": "control", "heat_pump_mode_entity": "select.mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow"}
FREQ = {"compressor_freq_entity": "number.freq", "freq_control_mode": "control", "compressor_freq_min_hz": 20.0, "compressor_freq_max_hz": 90.0}
HYST = {"space_hysteresis_entity": "sensor.hyst"}
RAD = {"upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators"}
SLAB = {"upper_floor_emitter": "floor", "lower_floor_emitter": "floor"}
NOHW = {"dhw_enabled": False}
HOUSES = {  # config, pump kind
    "rad-switch": ({**BASE, **RAD}, "fixed"),
    "slab-switch-nohw": ({**BASE, **SLAB, **NOHW}, "fixed"),
    "rad-flow": ({**BASE, **RAD, **DUTY}, "inverter"),
    "rad-flow-hyst": ({**BASE, **RAD, **DUTY, **HYST}, "inverter"),
    "slab-flow-hyst": ({**BASE, **SLAB, **DUTY, **HYST}, "inverter"),
    "rad-freq": ({**BASE, **RAD, **DUTY, **FREQ}, "freq"),
    "valve-curve": ({**BASE, **h.TANK, **h.VALVE, **RAD}, "inverter"),
    "valve-freq-nohw": ({**BASE, **h.TANK, **h.VALVE, **RAD, **DUTY, **FREQ, **HYST, **NOHW}, "freq"),
}
cfg, kind = HOUSES[name]
h.HOUSES[name] = cfg
_house = h.hp.House
h.hp.House = lambda c, p, s, t, *a, **k: _house(c, p, seed, 35.0, *a, **k)
mid, swing = {"cold": (-8.0, 3.0), "mild": (5.0, 3.0)}[season]
h.outdoor = lambda t: round(mid + swing * math.sin(2 * math.pi * (t.hour + t.minute / 60 - 9) / 24) + math.sin(2 * math.pi * t.timestamp() / 86400 / 2.7), 2)
slab_house = cfg["lower_floor_emitter"] == "floor"
START_K, STOP_K, REST, SHORT = (3.0, 3.0, 10, 6) if kind in ("fixed",) else (2.0, 2.0, 5, 3)  # K under and over the set-point, min, min
FLOW, VOLUME = 1.2, 0.25 if kind in ("fixed",) else 0.12 if slab_house else 0.15  # kW/K and kWh/K of the circuit
rows = []


class Pump:
    on = False; since = 99; kw = 0.0; duty = None; tw = 30.0; heat = 0.0


def pump(self):
    if not hasattr(self, "pump_"):
        self.pump_ = Pump()
    return self.pump_


def supply(self):
    q, s = pump(self), self.plant
    water = s.S[0][1] if s.store else q.tw
    return water + (q.heat / FLOW if q.on and q.duty == "space" else 0.0), water


def minute(self, coord, now):
    q, s = pump(self), self.plant
    out, so = h.outdoor(now), h.sun(now)
    plan = coord._optimization_result
    d = pa.step_duty(plan, now) if plan else None
    flow, water = supply(self)
    if cfg.get("pump_duty_mode") == "control":
        mode = pm.capability(self.entities["select.mode"][0]).key
        want_w, want_t = float(self.entities["number.water_set"][0]), float(self.entities["number.dhw_set"][0])
    else:
        mode, want_t = "own", 50.0
        want_w = 24.0 + 0.4 * (20.0 - out) if slab_house else 21.0 + 0.9 * (21.0 - out)
    flow = water if kind in ("fixed",) else flow  # an on/off pump reads its return
    powered = self.entities["switch.hp"][0] == "on"
    dhw_ok, space_ok = s.has_dhw and mode != pm.MODE_HEAT, mode != pm.MODE_DHW
    hot = dhw_ok and (s.dhw < want_t - 5.0 or (q.on and q.duty == "dhw" and s.dhw < want_t))
    if q.on and q.duty == "space":
        warm = space_ok and (flow < want_w + STOP_K or q.since < SHORT)
    else:
        warm = space_ok and flow < want_w - START_K
    duty = None if not powered else "dhw" if hot else "space" if warm else None
    q.since += 1
    if duty and not q.on:
        if q.since > REST:
            q.on, q.since, q.kw = True, 0, 2.0 if kind == "fixed" else 1.2
        else:
            duty = None
    elif not duty and q.on:
        q.on, q.since = False, 0
    q.duty = duty
    if q.on:
        if kind == "freq":
            hz = float(self.entities["number.freq"][0])
            goal = MINKW + (MAXKW - MINKW) * min(1.0, max(0.0, (hz - 20.0) / 70.0))
        elif kind == "fixed":
            goal = 2.0
        else:
            goal = 2.4 if duty == "dhw" else q.kw + 0.08 * (want_w - flow)
        if q.since >= SHORT or duty == "dhw":
            q.kw += min(0.4, max(-0.4, goal - q.kw))
        q.kw = min(MAXKW, max(MINKW, q.kw))
    kw = q.kw if q.on else 0.0
    space, dhw = (kw if duty == "space" else 0.0), (kw if duty == "dhw" else 0.0)
    q.heat = space * s.cop(out, flow) + dhw * s.cop(out, s.dhw)
    hour = now.hour + now.minute / 60.0
    set_t = float(self.entities["number.valve"][0]) if cfg.get("mixing_valve_mode") == "smart_write" else 21.0
    if s.store:
        s.minute(space, dhw, 0.0, out, so, hour, set_t)
        warmest = max(s.T)
        self.valve_c = min(max(x[0] for x in s.S), warmest + 12.0 * (set_t - warmest) + 2.0)
    else:  # the circuit's water, then the radiators or the slab, then the room
        dt = 1 / 60.0
        if slab_house:
            give = 1.2 * max(0.0, q.tw - s.slab)
            s.slab += give * dt / s.c_slab
        else:
            give = 2.0 * s.ua_out[0] * max(0.0, q.tw - s.T[0])
            s.T[0] += give * dt / s.c_air[0]
            s.slab = s.T[0]
        q.tw += (space * s.cop(out, flow) - give) * dt / VOLUME
        s.minute(0.0, dhw, 0.0, out, so, hour, set_t)
        self.valve_c = flow
    self.kw = kw
    self.energy += kw / 60.0
    self.heat += q.heat / 60.0
    e, act = self.entities, coord._current_action or {}
    rows.append([now.isoformat()[:16], d, e["select.mode"][0], e["switch.hp"][0], round(kw, 2), q.duty, round(s.T[0], 3), round(s.dhw, 2),
                 e["number.water_set"][0], e["number.dhw_set"][0], e["number.freq"][0], round(flow, 1), round(water, 1), h.price(now), out, round(s.slab, 2),
                 round(act.get("power") or 0.0, 2), round(act.get("dhw_power") or 0.0, 2)])


told, put = {}, h.Rig.states


def states(self, now):
    put(self, now)
    flow, water = supply(self)
    for key, v, unit in (("sensor.supply", flow, "°C"), ("sensor.ret", water, "°C"), ("sensor.hyst", START_K, "K")):
        self.hass.states.set(key, h.H.FakeState(f"{v:.1f}", last_updated=now, attributes={"unit_of_measurement": unit}))
    for key, (value, attrs) in self.entities.items():
        if told.get(key, (None,))[0] != value:
            told[key] = (value, now if key in told else now - h.timedelta(hours=2))
        st = self.hass.states.get(key)
        st.last_changed = st.last_updated = st.last_reported = told[key][1]
        if key in ("number.water_set", "number.dhw_set"):
            attrs["unit_of_measurement"] = "°C"


def summary(r):
    """Starts of the compressor, runs under ten minutes, commands, energy, cost and degrees."""
    runs, n = [], 0
    for x in r:
        if x[4] > 0:
            n += 1
        elif n:
            runs.append(n)
            n = 0
    ch = lambda i: sum(a[i] != b[i] for a, b in zip(r, r[1:]))
    room, tank = [x[6] for x in r], [x[7] for x in r]
    idle = (None, "idle")
    return {"starts": sum(a[4] <= 0 < b[4] for a, b in zip(r, r[1:])), "under10": sum(k < 10 for k in runs), "on_min": sum(x[4] > 0 for x in r),
            "switch": ch(3), "mode": ch(2), "water": ch(8), "hz": ch(10), "plan_starts": sum(a[1] in idle and b[1] not in idle for a, b in zip(r, r[1:])),
            "kwh": round(sum(x[4] for x in r) / 60, 2), "cost": round(sum(x[4] * x[13] for x in r) / 60, 2),
            "room_mean": round(sum(room) / len(room), 2), "room_min": round(min(room), 2), "room_end": round(room[-1], 2), "under20_h": round(sum(t < 20 for t in room) / 60, 1),
            "slab_end": r[-1][15], "tank_mean": round(sum(tank) / len(tank), 1), "tank_min": min(tank), "tank_end": tank[-1]}


if __name__ == "__main__":
    h.Rig.minute, h.Rig.states = minute, states
    sys.argv = ["x", "--house", name, "--start", "2026-12-02T00:00", "--hours", hours, "--save", log + ".st", "--log", log + ".lg"]
    h.main()
    json.dump(rows, open(log, "w"))
    print(json.dumps(summary(rows)))
