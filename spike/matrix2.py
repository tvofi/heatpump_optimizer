"""The golden scenarios with hot water and houses of 1, 3 and 5 zone groups, each with a tank 8 K under what is asked: 45 C at the tap (or the pump's reach) for 19:00,
asked at 07:00 and at 17:30. First the same house without the wish, which must miss. Run from a patched tree: PYTHONPATH=tests:tests/hastub python3 matrix2.py JOBS"""
import os, sys
JOBS = int(sys.argv[1]) if len(sys.argv) > 1 else 1; sys.argv = sys.argv[:1]
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
sys.path[:0] = ["tests", "custom_components"]
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
import numpy as np, golden
from heatpump_optimizer import const
from heatpump_optimizer.dhw_schedule import HotWaterBy
MID = golden.START


def specs():
    import zone_rows
    out = {k: v for k, v in golden.SCENARIOS.items() if v.get("dhw", True)}
    for k in (1, 3, 5):
        out[f"groups_{k}"] = dict(two_zone=True, config_overrides={const.CONF_ZONE_GROUPS: zone_rows.groups(k)})
    return out


def run(job):
    name, at, wish = job
    real, seen = golden.make, {}
    golden.START = MID + timedelta(hours=at)

    def make(**spec):
        spec["config_overrides"] = {**(spec.get("config_overrides") or {}), "dhw_windows": "06:30-08:00"}  # the scenarios' own evening window would warm the tank anyway
        b = real(**spec)
        p, n = b["optimizer"].model.params, len(b["prices"])
        for key, v in list(b.items()):
            if isinstance(v, (np.ndarray, list)) and len(v)==n:
                b[key] = np.roll(v, -int(at * 4))
        ahead = min(19.0 - at, n * 0.25 - 1)
        want = min(45.0, float(p.dhw_store.tap_temp_for_store(p.dhw_reach_c)))
        b["state"].dhw_temperature = min(float(b["state"].dhw_temperature), float(p.dhw_store.store_temp_for_tap(want - 8.0)))
        if wish:
            by = golden.START + timedelta(hours=ahead)
            p.dhw_wish = HotWaterBy(by, by + timedelta(minutes=15), want)
        seen.update(p=p, k=int(ahead * 4), want=want)
        return b
    golden.make = make
    try:
        d = golden.capture(name, specs()[name])
    except (Exception, SystemExit) as e:  # noqa: BLE001
        return dict(error=repr(e)[:200])
    finally:
        golden.make, golden.START = real, MID
    tank = d["dhw_temp_trajectory"]; dhw = np.asarray(d["dhw_power_schedule"], float)[:seen["k"]]
    return dict(tap=round(float(seen["p"].dhw_store.tap_temp_for_store(tank[seen["k"]])), 2), want=round(seen["want"], 2), sek=d["predicted_cost"], steps=int((dhw > 1e-6).sum()), of=seen["k"])


if __name__=="__main__":
    jobs = [(n, at, w) for n in specs() for at in (7.0, 17.5) for w in (False, True)]
    with ProcessPoolExecutor(JOBS) as ex:
        res = dict(zip(jobs, ex.map(run, jobs)))
    tot = {}
    for n, at, w in jobs:
        if w:
            continue
        a, b = res[n, at, False], res[n, at, True]
        if "error" in a or "error" in b:
            print("ERROR", n, at, a, b); continue
        miss, met = a["want"] - a["tap"] > 0.5, b["tap"] >= b["want"] - 0.5
        t = tot.setdefault(at, [0, 0, 0]); t[0] += 1; t[1] += miss; t[2] += miss and met
        print(f"{'ok  ' if miss and met else 'WARM' if not miss else 'MISS'} {n:28s} {at:4} tap {a['tap']} -> {b['tap']} want {b['want']} charge steps before it {a['steps']} -> {b['steps']} of {b['of']} day {a['sek']} -> {b['sek']}")
    print("asked at: rows, cold without, met with", tot)
