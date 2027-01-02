"""What a misplaced sensor teaches the delivered learners, with and without the judgement. The finder's rig (D7-s2), the true house on
the product's own model, the pump in price blocks, the room held at 21 on the READING.
METRIC: the learned house-loss scale (the truth is 1.0), folds, the verdict's day. COMMAND (a tree's root): PYTHONPATH=tests/hastub python3 learners.py <K the reading stands over the room at full heat> [days] [move_day]"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import numpy as np
import m3_learner_freeze as M

near, days = float(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 21
move = int(sys.argv[3]) if len(sys.argv) > 3 else None
rng = np.random.default_rng(5); r = M.Rig(heat_loss_coefficient=.15) if near < -90 else M.Rig(); L = r.co._learned
put, E = r.put, [0.0]


def read():
    return r.state.room_temperature + (0.0 if move is not None and r.i >= 48 * move else near) * E[0]


def misplaced(t):
    put(t); r.co.hass.states.set("sensor.indoor", M.FakeState(f"{round(read(), 1):.1f}", last_updated=t, unit="°C"))


r.put = misplaced; first = None; trace = []
for d in range(days):
    order = np.argsort(rng.random(24))
    for h in range(48):
        r.cycle()
        if h % 2 == 0:                                   # the pump holds its power an hour; the controller sees the reading
            need = r.hold() + 1.0 * (r.state.room_temperature - read()); on = order[h // 2] < 12
            p = float(np.clip(need * 2, 0, 5.0)) if on else 0.0
        r.interval(p); E[0] = p / 5.0                        # the emitter's excess as a share of full heat
    t = getattr(L, "room_trust", None); got = t and t.readings.get("sensor.indoor")
    if got and got.misplaced and first is None: first = d + 1
    trace.append(round(L.house_heat_loss_scale, 3))
j = got.jump() if got else None
print(f"near {near} move {move}: scale by day 3/7/14/{days}: {trace[2]} {trace[min(6, days - 1)]} {trace[min(13, days - 1)]} {trace[-1]}; folds {L.house_heat_loss_samples}; true room {r.state.room_temperature:.2f}; "
      f"verdict first day {first}, at the end {got.misplaced if got else None}, jump {None if j is None else round(j, 4)}; frozen {L._ports.frozen('indoor_temp_entity')}")
