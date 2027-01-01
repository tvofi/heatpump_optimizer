"""Every solver scenario of tests/golden.py that has hot water, and houses of 1, 3 and 5 zone groups: the day without a wish and with 45 C at the tap ten hours on.

Command: PYTHONPATH=tests:tests/hastub python3 spike/matrix.py [null]   (null: the digest without a wish only, for the unpatched tree)
"""
import hashlib, json, os, sys
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
NULL = "null" in sys.argv[1:]
sys.argv = sys.argv[:1]
sys.path[:0] = ["tests", "custom_components"]
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
import golden
from heatpump_optimizer import const


def specs():
    out = {k: v for k, v in golden.SCENARIOS.items() if v.get("dhw", True)}
    import zone_rows
    for k in (1, 3, 5):
        out[f"groups_{k}"] = dict(two_zone=True, config_overrides={const.CONF_ZONE_GROUPS: zone_rows.groups(k)})
    return out


def digest(d):
    return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:12]


def run(job):
    name, wish = job
    real, seen = golden.make, {}

    def make(**spec):
        b = real(**spec)
        p, ahead = b["optimizer"].model.params, int(min(10, len(b["prices"]) * 0.25 - 1))
        if wish:
            from heatpump_optimizer.dhw_schedule import HotWaterBy
            by = golden.START + timedelta(hours=ahead)
            p.dhw_wish = HotWaterBy(by, by + timedelta(minutes=15), 45.0)
        seen.update(p=p, k=ahead * 4)
        return b
    golden.make = make
    try:
        d = golden.capture(name, specs()[name])
    except Exception as e:  # noqa: BLE001
        return dict(error=repr(e)[:160])
    finally:
        golden.make = real
    store = seen["p"].dhw_store
    tank = d["dhw_temp_trajectory"]
    return dict(tap=round(float(store.tap_temp_for_store(tank[seen["k"]])), 2) if tank else None,
                want=round(min(45.0, float(store.tap_temp_for_store(seen["p"].dhw_tank_setpoint))), 2),
                sek=d["predicted_cost"], base=d["baseline_cost"], rooms=round(sum(d["power_schedule"]) * .25, 2), dig=digest(d))


if __name__ == "__main__":
    names = list(specs())
    jobs = [(n, w) for n in names for w in ((False,) if NULL else (False, True))]
    with ProcessPoolExecutor(2) as ex:
        res = dict(zip(jobs, ex.map(run, jobs)))
    for n in names:
        a, b = res[n, False], res.get((n, True))
        if b is None or "error" in a or "error" in b:
            print(n, a, b)
            continue
        print(f"{n:28s} dig {a['dig']} tap {a['tap']} -> {b['tap']} want {b['want']} | day {a['sek']} -> {b['sek']} | reference {a['base']} -> {b['base']} | rooms kWh {a['rooms']} -> {b['rooms']}")
