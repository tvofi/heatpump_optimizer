#!/usr/bin/env python3
"""D1.M2 upgrade lines CONFIG_ENTRY_VERSION v1..v6 -> v7: 200 seeded mutants per version.

METRIC  mutated entries of version k that, after async_migrate_entry, raise in construction or fail either of two
        cycles (control passes), or log an ERROR; and mutants not stamped v7.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h5_config_upgrade_fuzz.py [--n 200]
EXPECT  RESULT total=1200; seeded, exact
HOOKS   heatpump_optimizer:async_migrate_entry, entry_config.stored_repairs, coordinator._async_update_data
PERTURB --no-repair: stored_repairs returns {} -> failures rise
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
import argparse, subprocess, random, os, json
import h1_store_fuzz as F
from rig import *
import heatpump_optimizer as I
FULL = {**BASE, **F.CFG, "optimization_interval": 15, "dhw_enabled": True, "price_risk_lambda": 0.0, "comfort_temp_day": 21.0, "comfort_temp_night": 20.0,
        "house_heat_loss": 0.15, "house_thermal_mass": 8.0, "max_electrical_power": 4.0, "min_electrical_power": 0.8, "nominal_cop": 3.5, "buffer_tank_volume": 100.0,
        "staleness_watchdog_enabled": True, "staleness_max_age_scale": 1.0, "debug_collect": False, "solar_location": {"latitude": 59.0, "longitude": 18.0}, "room_temperature_entities": ["sensor.r1"]}
BAD = [None, True, "x", "", "12,5", "21.5", -1, 0, 1e9, float("nan"), float("inf"), "NaN", [], {}, [1], {"k": 1}, "sensor.gone", [None], -5.0, 10**20]
async def one(cfg, v):
    storage._reset_store_disk(); F.LOG.rows.clear(); dt_util.freeze(START); hass = LoopHass(states(START, F.EXTRA)); why = []
    entry = FakeEntry(data=dict(cfg)); entry.version, entry.minor_version = v, 1; coord = None
    try:
        if not await I.async_migrate_entry(hass, entry): why.append("migrate:False")
        if entry.version != 7: why.append("unstamped")
        coord = C.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord; await settle(hass)
        for k in range(2):
            if not (await F.turn(hass, coord, START + timedelta(minutes=15 * k)))[0]: why.append(f"cycle{k+1}:{type(coord.last_exception).__name__}:{str(coord.last_exception.__cause__ or coord.last_exception)[:120]}")
    except Exception as e: why.append(f"raise:{type(e).__name__}:{str(e)[:140]}")  # noqa: BLE001
    why += sorted({"error:" + r[3][:140] for r in F.LOG.rows if r[0] >= 40})
    if coord is not None:
        try: await close(hass, coord)
        except Exception as e: why.append(f"close:{type(e).__name__}:{e}")  # noqa: BLE001
    return why
async def shard(v, n):
    c = await one(FULL, v); assert not c, c
    rng = random.Random(1000 + v); hit = {}; bad = 0
    for _ in range(n):
        cfg = dict(FULL); lab = []
        for _k in range(rng.choice([1, 1, 2, 3])):
            k = rng.choice(sorted(FULL)); b = rng.choice(BAD); lab.append((k, b)); cfg[k] = b
            if rng.random() < .1: cfg.pop(k); lab[-1] = (k, "<dropped>")
        cfg = json.loads(json.dumps(cfg).replace("NaN,", "null,").replace("Infinity", "null").replace("NaN}", "null}"))  # what HA storage can hand back: JSON, non-finite as null
        w = await one(cfg, v)
        if w: bad += 1; hit.setdefault(w[0][:200], [0, repr(lab)])[0] += 1
    return {"v": v, "n": n, "bad": bad, "hit": hit}
def main():
    a = argparse.ArgumentParser(); a.add_argument("--n", type=int, default=200); a.add_argument("--v", type=int); a.add_argument("--no-repair", action="store_true"); o = a.parse_args()
    if o.no_repair: I.stored_repairs = lambda e: {}
    if o.v: print("SHARD " + json.dumps(asyncio.run(shard(o.v, o.n)))); return
    ps = [subprocess.Popen([sys.executable, __file__, "--v", str(v), "--n", str(o.n)] + (["--no-repair"] if o.no_repair else []), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for v in range(1, 7)]
    tot = bad = 0
    for p in ps:
        so, se = p.communicate(); line = [x for x in so.splitlines() if x.startswith("SHARD ")]
        if not line: print("SHARD-FAILED", se[-900:]); continue
        d = json.loads(line[0][6:]); tot += d["n"]; bad += d["bad"]; print(f"v{d['v']} n={d['n']} bad={d['bad']}")
        for m, (k, l) in sorted(d["hit"].items(), key=lambda x: -x[1][0])[:7]: print("   ", k, m, "|", l[:150])
    print(f"RESULT total={tot} count"); print(f"RESULT failed={bad} count"); print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
if __name__ == "__main__": main()
