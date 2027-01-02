"""Null control: the same house in both trees, everything the coordinator holds written out flat, room_trust aside. Usage: null.py <kind> <days> <out.json>"""
import hashlib, json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import numpy as np
import m3_learner_freeze as M

kind, days, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
cfg = {"two_zone": M.VARIANTS["two_zone"][0]}.get(kind, {})
rng = np.random.default_rng(9); r = M.Rig(**cfg); L = r.co._learned; put = r.put; last = [None]


def sensor(t):
    put(t); two = r.truth.params.two_zone_enabled; v = r.state.upper_floor_temperature if two else r.state.room_temperature
    if kind == "whole": v = round(v)
    if kind == "tenth": v = round(v, 1)
    if kind == "hourly" and r.i % 2 and last[0] is not None: v = last[0]
    last[0] = v
    if kind == "silent" and 48 * 5 <= r.i < 48 * 7: r.co.hass.states.set("sensor.indoor", M.FakeState("unavailable", last_updated=t)); return
    r.co.hass.states.set("sensor.indoor", M.FakeState(f"{v:.3f}", last_updated=t, unit="°C"))


r.put = sensor
for d in range(days):
    order = np.argsort(rng.random(24))
    for h in range(48):
        r.cycle()
        if h % 2 == 0: p = float(np.clip(r.hold() * 2, 0, 5.0)) if order[h // 2] < 12 else 0.0
        events = (("window", 5, 20),) if kind == "airing" and h in (15, 37) else (("external_heat", 0, 30),) if kind == "stove" and d % 3 == 1 and 36 <= h < 42 else ()
        r.interval(p, events)
flat = {}; M.flat(r.co, "co", flat, frozenset())
pay = r.co._learner_snapshot_payloads(); pay.get("learned", {}).pop("room_trust", None)
for body in pay.values(): isinstance(body, dict) and body.pop("room_trust", None)
flat = {k: (v.hex() if isinstance(v, bytes) else v) for k, v in flat.items() if "room_trust" not in k}
json.dump({"flat": {k: repr(v) for k, v in flat.items()}, "pay": json.loads(json.dumps(pay, default=str))}, open(out, "w"), sort_keys=True)
t = getattr(L, "room_trust", None); got = t and t.readings.get("sensor.indoor")
print(kind, days, "days; scale", L.house_heat_loss_scale, "folds", L.house_heat_loss_samples, "facts", len(flat), "verdict", got and got.misplaced, "jump", got and got.jump(), "evidence", got and (len(got.rises), len(got.falls)))
