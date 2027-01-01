"""D17-s1 h_lift: rooms.room_lift_enabled: a room at its own target, in a house at its own target, asks for no lift.

METRIC: published rooms.lift.size (C) per half-hour cycle from 08:00 (day comfort 21) with house sensor 21.0, room 21.0, room target 21.0.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/h_lift.py
NULL CONTROL: the same room in a house without zones. PERTURBATION: zone B's stored sensor_entity set to its own room thermometer (no form writes it): to zero.
KEY: the published rooms.lift.size and horizon, never the stored option.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from datetime import datetime, timedelta, timezone
from concurrent.futures import ProcessPoolExecutor
from harness import FakeState
from f_pages import step, opts
T0 = datetime(2026, 1, 15, 8, 0, tzinfo=timezone.utc)
def arm(zones, on, cur, tgt, probe=False):
    mk = lambda t: FakeState("heat", attributes={"current_temperature": cur, "temperature": tgt, "hvac_action": "idle"}, last_updated=t)
    rig.FLOW_STATES = {"climate.r2": mk(T0)}
    flow, e, h = rig.new_flow(rig.BASE_DATA, {"room_temperature_entities": ["climate.r2"], "room_lift_enabled": on})
    if zones:
        for z in ({"zone_label": "A", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0}, {"zone_label": "B", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": ["climate.r2"]}):
            step(flow, "zone_groups", {"zone_pick": "add"}); r = step(flow, "zone_group", z)
        r = step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"}); e.options = opts(e, r)
        if probe: e.options["zone_groups"][1]["sensor_entity"] = "climate.r2"  # the thermometer the page was given, as the zone's own
    from homeassistant.helpers import storage; storage._reset_store_disk()
    h, c = rig.build_coord(e, {"climate.r2": mk(T0)}, now=T0); out = []
    for i in range(8):
        t = T0 + timedelta(minutes=30 * i); rig.dt_util.freeze(t)
        for k, v in rig.BASE_STATES.items(): h.states.set(k, rig.as_state(k, v, t))
        h.states.set("climate.r2", mk(t)); d = rig.run_cycles(c, 1); zt = getattr(c._current_state, "zone_temperatures", None)
        out.append((d["rooms"]["lift"]["size"], tuple(round(x, 2) for x in zt) if zt else None, round(sum(d['horizon']['space_power']) / 4, 1)))
    return out
J = {"zoned_measured": (True, True, 21.0, 21.0, True), "zoned": (True, True, 21.0, 21.0), "unzoned": (False, True, 21.0, 21.0), "zoned_off": (True, False, 21.0, 21.0), "unzoned_cold_room": (False, True, 19.5, 21.0)}
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: rs = [f.result() for f in [ex.submit(arm, *a) for a in J.values()]]
    for n, r in zip(J, rs): print(n, r); print(f"RESULT lift_max_{n}={max(x[0] or 0 for x in r)} C")
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
