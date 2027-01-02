"""What one false verdict costs: a good sensor in a house whose true loss is <ratio> of the entered one; <learn> days of learning, a forced verdict that stands <stand> days, then Ignore.
METRIC: the scale the plan stands on, the room after a day on a plan made with it, days until within 5 % again, what the verdict voids against what a replaced sensor voids."""
import copy, json, sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import numpy as np
import m3_learner_freeze as M
from heatpump_optimizer import fabric_learning as F, thermal_learning as TL

ratio, learn, stand, more = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
rng = np.random.default_rng(5); r = M.Rig(); L = r.co._learned; tp = r.truth.params
tp.heat_loss_coefficient *= ratio


def day(d):
    order = np.argsort(rng.random(24))
    for h in range(48):
        r.cycle()
        if h % 2 == 0: p = float(np.clip(r.hold() * 2, 0, 5.0)) if order[h // 2] < 12 else 0.0
        r.interval(p)


def next_day(scale, out):
    """The heat a plan made on ``scale`` gives to hold 21, put into the true house for a day."""
    want = (tp.heat_loss_coefficient / ratio * scale) * (21.0 - out) - tp.internal_gains
    st = copy.deepcopy(r.state); cop = float(r.truth.compute_cop(out)); seen = []
    st.room_temperature = 21.0; st.outdoor_temperature = out
    for m in range(24 * 12):
        st = r.truth.simulate_step(st, max(want, 0) / cop, out, wind_speed=0.0, dt_hours=1 / 12, external_heat_kw=0.0, solar_radiation=0.0, humidity=90.0, measured_heat_kw=max(want, 0.0)); seen.append(st.room_temperature)
    return round(seen[71], 2), round(seen[143], 2), round(seen[-1], 2)


trace = []
for d in range(learn): day(d); trace.append(round(L.house_heat_loss_scale, 3))
print(f"true loss {ratio} of the entered one, {learn} days: scale by day 1 2 3 7 14 {learn}: {[trace[i] for i in (0, 1, 2, 6, min(13, learn - 1), learn - 1)]}, folds {L.house_heat_loss_samples}, verdict {[x.misplaced for x in L.room_trust.readings.values()]}", flush=True)
good = L.house_heat_loss_scale; before = json.loads(json.dumps(r.co._learner_snapshot_payloads(), default=str))
acc = lambda p: {f"{s}.{k}": v for s, b in p.items() if isinstance(b, dict) for k, v in b.items()}
from heatpump_optimizer import room_trust as T
T.CEILING = -1.0                                    # every judged step is over it: the verdict begins on the product's own path
n = 0
while not L.room_trust.readings["sensor.indoor"].misplaced: day(0); n += 1
print("verdict began within", n, "day(s)")
after = json.loads(json.dumps(r.co._learner_snapshot_payloads(), default=str)); a, b = acc(before), acc(after)
print("keys the verdict's void changed:", sorted(k for k in a if a[k] != b.get(k)))
was = {k: v for k, v in (r.co._learned.payload().get("sensor_ids") or {}).items()}
for row in F.LEARNERS:
    if "indoor_temp_entity" in str(row): print("   fitted on the room sensor:", row.keys)
print("   stored keys that hold something else than a fresh install's:")
fresh = acc(json.loads(json.dumps(M.Rig().co._learner_snapshot_payloads(), default=str)))
for row in F.LEARNERS:
    if "indoor_temp_entity" in str(row):
        for k in row.keys:
            hit = [q for q in b if q.endswith("." + k)]
            for q in hit: print("     ", q, "taught before" if a[q] != fresh.get(q) else "as new", "| after the void:", "AS TAUGHT" if b[q] == a[q] and a[q] != fresh.get(q) else "changed" if b[q] != a[q] else "as new")
for out in (-1.0, -10.0): print(f"outdoors {out}: room after 6, 12, 24 h of the heat planned on the learned scale {good:.3f}: {next_day(good, out)}; on the scale after the void {L.house_heat_loss_scale}: {next_day(L.house_heat_loss_scale, out)}", flush=True)
froz = []
for d in range(stand):
    day(d); froz.append(round(L.house_heat_loss_scale, 3))
print(f"verdict stands {stand} days: scale {froz[-1] if froz else '-'}, folds {L.house_heat_loss_samples}", flush=True)
T.CEILING = 9.0
for x in L.room_trust.readings.values(): x.misplaced = False
back = []
for d in range(more): day(d); back.append(round(L.house_heat_loss_scale, 3))
near = next((i + 1 for i, v in enumerate(back) if abs(v / good - 1) < .05), None)
print(f"Ignore: scale by day 1 2 3 7 14 {more}: {[back[i] for i in (0, 1, 2, 6, min(13, more - 1), more - 1)]}; within 5 % of what it had learned after {near} days", flush=True)
