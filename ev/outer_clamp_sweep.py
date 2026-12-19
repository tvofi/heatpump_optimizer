# Reviewer-built: does _fold_tau's outer clamp ever bind from a reachable start?
import random, math, sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "custom_components"); sys.path.insert(0, "tests/hastub")
from heatpump_optimizer import room_source as rs
from heatpump_optimizer import const as c
print("TAU_RANGE_H", rs.TAU_RANGE_H, "TAU_ALPHA", rs.TAU_ALPHA, "TAU_MIN_EXCESS_K", rs.TAU_MIN_EXCESS_K)
stored = {k: p.tau_h for k, p in rs._PRESETS.items() if p.stored}
print("stored preset tau_h", stored, "all in range:", all(rs.TAU_RANGE_H[0] <= v <= rs.TAU_RANGE_H[1] for v in stored.values()))
cfg = {c.CONF_ROOM_SOURCE_A_KIND: "masonry", c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.s", c.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.f"}
spec = rs.specs(cfg)[0]; print("spec tau_learned", spec.tau_learned, "decay", spec.decay_hours)
T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
rnd = random.Random(4349); n = binds = 0; lo, hi = rs.TAU_RANGE_H
starts = list(stored.values()) + [lo, hi]
for i in range(200000):
    tau0 = rnd.choice(starts) if i % 4 == 0 else rnd.uniform(lo, hi)
    x0 = rnd.uniform(rs.TAU_MIN_EXCESS_K, 300.0); x1 = rnd.uniform(rs.TAU_MIN_EXCESS_K, x0)
    if x1 >= x0: continue
    dt = rnd.choice([1e-4, 0.01, 0.25, 0.5, 4.0, rnd.uniform(1e-4, 24)])
    prev = rs.SlotState(last_at=T0, excess_k=x0, tau_h=tau0)
    nxt = replace(prev, excess_k=x1, last_at=T0 + timedelta(hours=dt))
    got = rs._fold_tau(spec, prev, nxt, dt).tau_h
    unclamped = tau0 + rs.TAU_ALPHA * (rs._clamp(dt / math.log(x0 / x1), rs.TAU_RANGE_H) - tau0)
    n += 1; binds += got != unclamped or not (lo <= got <= hi)
print(f"samples {n}: outer clamp binds at {binds}")
# null control: an out-of-range start the store cannot produce
prev = rs.SlotState(last_at=T0, excess_k=20.0, tau_h=100.0); nxt = replace(prev, excess_k=19.0, last_at=T0 + timedelta(minutes=15))
print("control tau0=100 (unreachable):", rs._fold_tau(spec, prev, nxt, 0.25).tau_h, "vs unclamped", 100 + rs.TAU_ALPHA * (rs._clamp(0.25 / math.log(20 / 19), rs.TAU_RANGE_H) - 100))
print("restore drops out-of-range decay_hours:", rs._restore_learned({"decay_hours": 100.0, "tau_samples": 3}), rs._restore_learned({"decay_hours": 0.1}), rs._restore_learned({"decay_hours": 12.0, "tau_samples": 3}))
