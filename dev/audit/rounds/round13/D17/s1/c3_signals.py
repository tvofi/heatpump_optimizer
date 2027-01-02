"""D17-s1 c3_signals: backup heater, capacity limited, DHW booster signals: does learning pause while on?

METRIC: per signal and state, over 14 metered cycles 15 min apart, the rise of published cop_samples, the
frequency map's samples and the immersion/rescue events after a restart.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/c3_signals.py
NULL CONTROL: no signal entity equals signal off. PERTURBATION: signal off instead of on -> cop samples rise.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from datetime import timedelta
from harness import FakeState
from ctx import METER, METER_ST
OPT = {**METER, "compressor_freq_entity": "number.hz", "compressor_freq_sensor": "sensor.hz", "freq_control_mode": "observe"}
ST = {**METER_ST, "sensor.outdoor": "9.0", "number.hz": "50", "sensor.hz": "50"}

def arm(field, state, cycles=14, extra=None, restart=True):
    opts = {**OPT, **(extra or {})}
    if field:
        res, e = asyncio.run(rig.save_option("entities_pump", field, "binary_sensor.sig", rig.BASE_DATA, opts))
        assert not res.get("errors"), res
        assert e.options.get(field) == "binary_sensor.sig", (field, e.options.get(field))
    else: _, e, _ = rig.new_flow(rig.BASE_DATA, opts)
    from homeassistant.helpers import storage; storage._reset_store_disk()
    h, c = rig.build_coord(e, ST)
    track = []
    for i in range(cycles):
        t = rig.NOW + timedelta(minutes=15 * i); rig.dt_util.freeze(t)
        if restart and i == cycles - 2:  # a restart half way: the pause and the count both have to outlive it
            h, c = rig.build_coord(e, ST, now=t)
        for eid, v in {**ST, "sensor.pw": str(2.0 + 0.1 * (i % 3)), **({"binary_sensor.sig": ("off" if state == "edge" and i % 2 else "on" if state != "off" else "off")} if field else {})}.items():
            h.states.set(eid, rig.as_state(eid, v, t))
        d = rig.run_cycles(c, 1)
        track.append((d["cop_samples"], sum(m["samples"] for m in d["freq_control"]["map"].values()), len(c._immersion_events or ())))
    return (d["cop_samples"], repr(d["freq_control"]["map"]), d["cop_refusal"], len(d["immersion_evidence"]),
            {k: d["heat_pump_signals"][k] for k in ("backup_heater", "dhw_booster", "capacity_limited", "compressor_draw_distorted")},
            d["cop_scale"], len(getattr(c, "_immersion_events", ()) or ()), track)

ARMS = [(None, "off"), *((f"heat_pump_{x}_entity", y) for x in ("backup_heater", "capacity_limited", "dhw_booster") for y in ("off", "on")),
        ("heat_pump_dhw_booster_entity", "edge")]
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: rs = list(ex.map(arm, *zip(*ARMS)))
    for (f, s), r in zip(ARMS, rs):
        tag = f"{(f or 'none').replace('heat_pump_', '').replace('_entity', '')}_{s}"
        print(tag, r); print(f"RESULT cop_samples_{tag}={r[0]} count"); print(f"RESULT rescue_events_{tag}={r[6]} count")
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
