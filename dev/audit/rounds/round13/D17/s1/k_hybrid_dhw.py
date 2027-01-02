"""D17-s1 k_hybrid_dhw: building.hybrid_source_owns_dhw: with the source making the hot water, does the pump's plan stop?

METRIC: electricity (kWh) the published 24 h plan gives the heat pump for hot water, option on, source available.
KEY: horizon.dhw_power and the pump's written operating mode, never the stored option.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/k_hybrid_dhw.py
NULL CONTROL: option off (the pump makes it): same kWh; source unavailable: the pump keeps the hot water.
PERTURBATION (arm on_perturbed): the coordinator's ThermalParameters.dhw_enabled set False while hybrid_source:offered
holds, the source is available and owns the hot water: to zero.
EXPECTED: on > 0 (5.59 +- 0.3); on_perturbed 0. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
MACHINE: 4-core linux container
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from datetime import timedelta
from concurrent.futures import ProcessPoolExecutor
from ctx import CTX, DUTY, DUTY_ST
from heatpump_optimizer import hybrid_source
O = {**DUTY, **CTX["hybrid"]["options"], "hybrid_source_availability_entity": "binary_sensor.avail"}
S = {**DUTY_ST, **CTX["hybrid"]["states"], "sensor.dhw": "41.0"}
def arm(owns, avail="on", flat=False, perturb=False, temp=41.0, long=False):
    rig.FLOW_STATES = {**S, "binary_sensor.avail": avail}
    res, e = asyncio.run(rig.save_option("building", "hybrid_source_owns_dhw", owns, rig.BASE_DATA, O)); assert not res.get("errors"), res
    assert e.options["hybrid_source_owns_dhw"] is owns
    for _ in range(2):  # the second coordinator is the restart
        h, c = rig.build_coord(e, {**S, "binary_sensor.avail": avail, "sensor.dhw": str(temp)}, flat=flat)
        if perturb and hybrid_source.offered(e.options) and e.options["hybrid_source_owns_dhw"] and avail == "on":
            c._thermal_params.dhw_enabled = False
        d = rig.run_cycles(c, 1)
    first = d
    for i in range(1, 6 if long else 1):
        t = rig.NOW + timedelta(minutes=30 * i); rig.dt_util.freeze(t)
        for k, v in {**rig.BASE_STATES, **S, 'sensor.dhw': str(temp)}.items():
            if k.startswith('sensor.'): h.states.set(k, rig.as_state(k, v, t))
        rig.run_cycles(c, 1)
    w = [x[2].get("option") for x in h.services.calls if x[1] == "select_option"]
    cost = sum((p or 0) * q / 4 for p, q in zip(d["horizon"]["dhw_power"], d["horizon"]["price"]))
    return round(sum(x or 0 for x in d["horizon"]["dhw_power"]) / 4, 2), round(cost, 2), w, d["hybrid_source"]["status"], d["hybrid_source"]["available"]
J = {"off": (False, "on", False, False, 41.0, True), "on": (True, "on", False, False, 41.0, True), "on_flat_price": (True, "on", True), "on_source_unavailable": (True, "off"), "on_perturbed": (True, "on", False, True, 41.0, True),
     **{f"on_tank{t}": (True, "on", False, False, t) for t in (35, 45, 50, 54)}}
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: rs = [f.result() for f in [ex.submit(arm, *a) for a in J.values()]]
    for n, r in zip(J, rs): print(n, r); print(f"RESULT pump_dhw_kwh_{n}={r[0]} kWh"); print(f"RESULT hot_water_mode_writes_{n}={sum('water' in str(x) for x in r[2])} count"); print(f"RESULT pump_dhw_cost_{n}={r[1]} SEK")
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
