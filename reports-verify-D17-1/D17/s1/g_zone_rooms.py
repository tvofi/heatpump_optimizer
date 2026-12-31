"""D17-s1 g_zone_rooms: zone_group.zone_rooms, saved through the zone pages: does the room's reading reach the zone?

METRIC: number of plan/payload keys that differ when zone A's room thermometer reads 23.5 C instead of 17.0 C, with the
thermometer in zone A, in zone B, and in no zone; and when only the assignment of the two rooms is swapped.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/g_zone_rooms.py
NULL CONTROL: the house sensor moved by the same amount. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from b_sweep import observe, diff
from f_pages import step, opts
def saved(ra, rb):
    st = {"sensor.r1": "17.0", "sensor.r2": "21.0"}; rig.FLOW_STATES = st
    flow, e, h = rig.new_flow(rig.BASE_DATA, {"room_temperature_entities": ["sensor.r1", "sensor.r2"]})
    step(flow, "zone_groups"); step(flow, "zone_groups", {"zone_pick": "add"})
    step(flow, "zone_group", {"zone_label": "A", "zone_emitter": "slab", "zone_area_m2": 80, "zone_loss_factor": 1.0, "zone_rooms": ra})
    step(flow, "zone_groups", {"zone_pick": "add"})
    step(flow, "zone_group", {"zone_label": "B", "zone_emitter": "direct", "zone_area_m2": 60, "zone_loss_factor": 1.0, "zone_rooms": rb})
    r = step(flow, "zone_groups", {"zone_pick": "done", "after_save": "close"}); assert r["type"] == "create_entry", r
    e.options = opts(e, r); return e
def run(e, r1, r2="21.0", indoor="21.0"):
    return observe(e, {"sensor.r1": r1, "sensor.r2": r2, "sensor.indoor": indoor}, 1, cycles=2)[0]
from concurrent.futures import ProcessPoolExecutor
R1, R2 = ["sensor.r1"], ["sensor.r2"]
def job(a): return run(saved(a[0], a[1]), *a[2:])
J = {"A_cold": (R1, R2, "17.0"), "A_warm": (R1, R2, "23.5"), "swap_cold": (R2, R1, "17.0"), "none_cold": ([], [], "17.0"), "none_warm": ([], [], "23.5"), "house_warm": (R1, R2, "17.0", "21.0", "23.5")}
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: o = dict(zip(J, ex.map(job, J.values())))
    for n, a, b in (("reading_in_zone", "A_cold", "A_warm"), ("assignment_swapped", "A_cold", "swap_cold"), ("reading_in_no_zone", "none_cold", "none_warm"), ("null_house_sensor", "A_cold", "house_warm")):
        d = diff(o[a], o[b]); plan = [k for k in d if k.startswith(("data.horizon", "data.space_plan", "data.predicted"))]
        print(n, len(d), "plan", len(plan), [k for k in d][:14]); print(f"RESULT plan_keys_{n}={len(plan)} count"); print(f"RESULT keys_{n}={len(d)} count")
    print({k: v[:160] for k, v in o["A_cold"].items() if "zone" in k or "room" in k})
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
