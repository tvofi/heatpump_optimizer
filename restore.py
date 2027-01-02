"""After a false verdict: what the product's own restore service gives back. The weekly ring runs as in the product (its own heartbeat each day).
COMMAND: restore.py <days of a standing verdict>"""
import asyncio, sys
sys.path.insert(0, "dev/audit/rounds/round13/D7/s2")
import numpy as np
import m3_learner_freeze as M
from heatpump_optimizer import room_trust as T
import homeassistant.util.dt as dt_mod

stand = int(sys.argv[1]); rng = np.random.default_rng(5); r = M.Rig(); L = r.co._learned; r.truth.params.heat_loss_coefficient *= 1.35; co = r.co


async def nothing(*a, **k): return None


co._async_save_snapshots = nothing; co.async_request_refresh = nothing


def day():
    order = np.argsort(rng.random(24))
    for h in range(48):
        r.cycle(); asyncio.run(co._async_watch_learning_drift())
        if h % 2 == 0: p = float(np.clip(r.hold() * 2, 0, 5.0)) if order[h // 2] < 12 else 0.0
        r.interval(p)


_sum = co._accuracy.summary
co._accuracy.summary = lambda: dict(_sum(), temperature_bias=0.1)        # a house whose day errors were in band, as the history keeps them


def ring():
    return [(s["taken_at"][5:10], s["healthy"], round(s["learners"]["thermal_learning"]["house_heat_loss_scale"], 3), (s["accuracy"] or {}).get("temperature_bias")) for s in co._snapshot_ring.snapshots]


for _ in range(23): day()
print("before: scale", round(L.house_heat_loss_scale, 3), "| ring (day, healthy, scale, bias):", ring(), flush=True)
T.CEILING = -1.0
for _ in range(stand): day()
print(f"verdict stood {stand} days: scale", L.house_heat_loss_scale, "| ring:", ring(), flush=True)
T.CEILING = 9.0
for x in L.room_trust.readings.values(): x.misplaced = False
snap = co._snapshot_ring.undo_target(); print("the restore service would give back:", snap and (snap["taken_at"][5:10], snap["learners"]["thermal_learning"]["house_heat_loss_scale"], "samples", snap["learners"]["thermal_learning"]["house_heat_loss_samples"]))
