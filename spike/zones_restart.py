"""A two-zone house with the UPPER sensor misplaced, and a restart of the judgement in mid-evidence. COMMAND as learners.py's: zones_restart.py [near K]"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import numpy as np
import m3_learner_freeze as M
from heatpump_optimizer import room_trust as T

near = float(sys.argv[1]) if len(sys.argv) > 1 else 7.5
rng = np.random.default_rng(5); r = M.Rig(**M.VARIANTS["two_zone"][0]); L = r.co._learned; put, E = r.put, [0.0]


def misplaced(t):
    put(t); r.co.hass.states.set("sensor.indoor", M.FakeState(f"{round(r.state.upper_floor_temperature + near * E[0], 1):.1f}", last_updated=t, unit="°C"))


r.put = misplaced; first = None
for d in range(14):
    order = np.argsort(rng.random(24))
    for h in range(48):
        r.cycle()
        if h % 2 == 0: p = float(np.clip(2 * r.hold(), 0, 5)) if order[h // 2] < 12 else 0.0
        r.interval(p); E[0] = p / 5.0
    got = L.room_trust.readings["sensor.indoor"]
    if got.misplaced and first is None: first = d + 1
j = got.jump()
print(f"two zones, near {near}: upper verdict day {first}, jump {None if j is None else round(j, 4)}; house scale {L.house_heat_loss_scale:.3f}, folds {L.house_heat_loss_samples}; "
      f"indoor asks: {L._ports.frozen('indoor_temp_entity')}; lower alone asks: {L._ports.frozen('lower_floor_temp_entity')}")
seq = np.random.default_rng(1); a = T.RoomTrust(); b = None; heat = 0.0; out = []
for i in range(48 * 9):
    if i % 2 == 0: heat = 40.0 if seq.random() < .5 else 0.0
    temp = round(21 + .2 * heat + seq.normal(0, .03), 1)
    for x in (a, b):
        if x is not None: x.close({"s": (T.Look(.5, temp, heat, True), T.CEILING)})
    if i in (100,):
        b = T.RoomTrust({e: T.Reading(**v) for e, v in json.loads(json.dumps(a.as_dict())).items()})
    if i % 48 == 47: out.append((a.readings["s"].misplaced, b.readings["s"].misplaced if b else None))
print("restart at interval 100, (kept running, restarted) by day:", out)
