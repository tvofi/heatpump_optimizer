"""D17-s1 n_circ: building.space_circulation_pump_entity: is the pump paused in a provably idle, warm slot?

METRIC: over 24 cycles 30 min apart in a warm mild house, the cycles whose plan commands no space heat now or next (idle),
and in how many of them the circulation relay is off after the cycle.
KEY: the relay's written state (hass.services.calls), never the option or the reason text.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/n_circ.py
NULL CONTROL: cold_house (rooms at their floor): paused 0, as documented.
PERTURBATION (arm *_perturbed): pump_schedule:space_pump_follows is handed displace_value 0 in a house with no heat-curve
output configured (heat_curve.commanded false): paused rises from 0.
EXPECTED: warm_no_curve paused 0 of idle > 10; perturbed paused > 10. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from datetime import timedelta
from unittest import mock
from concurrent.futures import ProcessPoolExecutor
from ctx import METER as M_, METER_ST as MS, VALVE as V, VALVE_ST as VS
from heatpump_optimizer import pump_schedule as ps, heat_curve
import d_oracle as o
N = 24
def arm(opts, states, perturb=False):
    op = {**M_, "dhw_legionella_enabled": False, **opts}; st = {**MS, "sensor.dhw": "54", "sensor.outdoor": "8", "switch.circ": "on", **states}; rig.FLOW_STATES = st
    res, e = asyncio.run(rig.save_option("building", "space_circulation_pump_entity", "switch.circ", rig.BASE_DATA, op)); assert not res.get("errors"), res
    from homeassistant.helpers import storage; storage._reset_store_disk()
    h, c = rig.build_coord(e, st); o.PREP["mildswing"](c); idle = paused = 0; reasons = {}; disp = []
    real = ps.space_pump_follows
    def follows(result, action, *a, **k):
        if perturb and not heat_curve.commanded(c._config): action = {**action, "displace_value": 0.0}
        disp.append((bool(action.get("heat_pump_on")), action.get("displace_value"))); on, why = real(result, action, *a, **k); reasons[why] = reasons.get(why, 0) + 1; return on, why
    with mock.patch.object(ps, "space_pump_follows", follows):
        for i in range(N):
            t = rig.NOW + timedelta(minutes=30 * i); rig.dt_util.freeze(t)
            if i == N // 2:  # a restart half way
                h2, c = rig.build_coord(e, {**st, "switch.circ": h.states.get("switch.circ").state}, now=t); h = h2; o.PREP["mildswing"](c)
            c._prices = rig.prices(t); c._weather_forecast = [{**w, "datetime": (t + timedelta(hours=j)).isoformat(), "temperature": 8.0} for j, w in enumerate(c._weather_forecast)]
            for k, v in {**rig.BASE_STATES, **st}.items():
                if k.startswith("sensor."): h.states.set(k, rig.as_state(k, v, t))
            n = len(h.services.calls); d = rig.run_cycles(c, 1)
            for x in h.services.calls[n:]:
                if x[2].get("entity_id") in ("switch.circ", ["switch.circ"]): h.states.set("switch.circ", rig.as_state("switch.circ", x[1][5:], t))
            sp = d["horizon"]["space_power"]; quiet = max(sp[:2]) < 0.05; idle += quiet; paused += quiet and h.states.get("switch.circ").state == "off"
    return idle, paused, reasons, disp[:3]
WARM = {"sensor.indoor": "23.0"}
J = {"warm_no_curve": ({}, WARM), "warm_no_curve_perturbed": ({}, WARM, True), "warm_valve_buffer": (V, {**VS, **WARM, "sensor.dhw": "54"}), "cold_house": ({}, {"sensor.indoor": "19.1"}),
     "warm_curve_output": ({"heat_curve_displace_entity": "number.curve"}, {**WARM, "number.curve": "0"}), "warm_curve_perturbed": ({"heat_curve_displace_entity": "number.curve"}, {**WARM, "number.curve": "0"}, True)}
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: rs = [f.result() for f in [ex.submit(arm, *a) for a in J.values()]]
    for n, r in zip(J, rs): print(n, r); print(f"RESULT idle_{n}={r[0]} count"); print(f"RESULT paused_{n}={r[1]} count")
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
