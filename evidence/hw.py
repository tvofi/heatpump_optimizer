"""hw.py NAME HOURS LOG: the reviewer's whole houses in frost, the tree's own solver; my weather, sizes, draws and orders."""
import json, math, sys
import house_run as h
from heatpump_optimizer import pump_arbiter as pa
from homeassistant.util import dt as dt_util
CTL = h.CONTROL
LEAK = {"upper_floor_heat_loss": 0.09, "lower_floor_heat_loss": 0.09}
H = {
    # name: (config, base outdoor, swing, start, room at start, draw kWh morning/evening, restarts at cycle)
    "plain_m2": ({**h.HOUSES["controlplain"], "optimization_interval": 15}, -2.0, 4.0, "2026-12-02T00:06", 21.0, 3.0),
    "plain_m20": ({**h.HOUSES["controlplain"], **LEAK, "min_temperature": 18.0}, -20.0, 2.0, "2026-12-02T00:06", 19.2, 5.0),
    "zones2_m20": ({**h.HOUSES["control"], **LEAK}, -20.0, 2.0, "2026-12-02T00:06", 19.5, 5.0),
    "zones2_0": ({**h.HOUSES["control"]}, 0.0, 3.0, "2026-12-02T00:06", 21.0, 4.0),
    "combi_m3": ({**h.HOUSES["combi"], **CTL}, -3.0, 3.0, "2026-12-02T00:06", 21.0, 3.0),
    "groups_m3": ({**h.HOUSES["groups"], **CTL}, -3.0, 3.0, "2026-12-02T00:06", 21.0, 3.0),
    "wood_m3": ({**h.HOUSES["wood"], **CTL}, -3.0, 3.0, "2026-12-02T00:06", 21.0, 3.0),
    "mild_dhw": ({**h.HOUSES["controlplain"], "upper_floor_heat_loss": 0.04, "lower_floor_heat_loss": 0.04, "optimization_interval": 15}, 0.5, 0.5, "2026-12-02T00:06", 23.0, 6.0),
    "warm_null": ({**h.HOUSES["controlplain"]}, 8.0, 2.0, "2026-12-02T00:06", 21.0, 4.0),
}
name, hours, log = sys.argv[1:4]
cfg, base, swing, start, room, draw = H[name]
h.HOUSES["rv"] = dict(cfg)
h.outdoor = lambda t: round(base + swing * math.sin(2 * math.pi * (t.hour + t.minute / 60 - 9) / 24), 2)
rows = []
init = h.Rig.__init__
def rig(self, *a):
    init(self, *a); self.plant.T = [room] * self.plant.n; self.plant.slab = room + 1.0
h.Rig.__init__ = rig
real = h.Rig.minute
def minute(self, coord, now):
    plan = coord._optimization_result
    d = pa.step_duty(plan, now) if plan else None
    real(self, coord, now)
    p = self.plant
    if not p.combi and p.has_dhw and ((now.hour == 7 and now.minute < 30) or (now.hour == 19 and now.minute < 30)): p.dhw -= draw / 30 / p.c_dhw
    rows.append([now.isoformat()[5:16], d, self.entities["select.mode"][0], self.entities["switch.hp"][0], round(self.kw, 2), pa.state_for(coord).frost_holding,
                 [round(x, 2) for x in p.T], round(p.S[0][0] if p.combi else p.dhw, 2), round(float(p.S[0][1]), 2), self.entities["number.water_set"][0], self.entities["number.dhw_set"][0]])
h.Rig.minute = minute
told, put = {}, h.Rig.states
def states(self, now):
    put(self, now)
    for key, (value, attrs) in self.entities.items():
        if told.get(key, (None,))[0] != value: told[key] = (value, now if key in told else now - h.timedelta(hours=2))
        st = self.hass.states.get(key); st.last_changed = st.last_updated = st.last_reported = told[key][1]
        if key in ("number.water_set", "number.dhw_set"): attrs["unit_of_measurement"] = "°C"
h.Rig.states = states
sys.argv = ["x", "--house", "rv", "--start", start, "--hours", hours, "--save", log + ".st", "--log", log + ".lg"]
h.main()
json.dump(rows, open(log, "w"))
runs = [r[4] > 0 for r in rows]
heat = lambda r: "Heating" == r[2] and not r[5]
print(name, json.dumps({"out_of_frost_heat_in_dhw_step_min": sum(r[1] == "dhw" and heat(r) for r in rows), "kwh_there": round(sum(r[4] for r in rows if r[1] == "dhw" and r[2] == "Heating") / 60, 2), "hold_min": sum(r[5] for r in rows),
      "kwh": round(sum(r[4] for r in rows) / 60, 1), "starts": sum(b and not a for a, b in zip(runs, runs[1:])), "mode_writes": sum(a[2] != b[2] for a, b in zip(rows, rows[1:])), "off_min": sum(r[3] == "off" for r in rows),
      "room_min": min(min(r[6]) for r in rows), "room_end": rows[-1][6], "room_mean": round(sum(min(r[6]) for r in rows) / len(rows), 2), "below19_min": sum(min(r[6]) < 19 for r in rows), "tank_min": min(r[7] for r in rows), "tank_mean": round(sum(r[7] for r in rows) / len(rows), 2), "water_min": min(r[8] for r in rows)}))
