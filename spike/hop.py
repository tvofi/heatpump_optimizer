"""Is the rooms' change in two-zone scenarios the wish's price, or the rooms' descent ending elsewhere? A ladder of wishes, one tenth apart and wider."""
import sys
sys.path[:0] = ["tests", "custom_components"]
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
import golden
import numpy as np
from heatpump_optimizer.dhw_schedule import HotWaterBy


def one(job):
    name, tap = job
    real = golden.make

    def make(**s):
        b = real(**s)
        if tap:
            by = golden.START + timedelta(hours=10)
            b["optimizer"].model.params.dhw_wish = HotWaterBy(by, by + timedelta(minutes=15), tap)
        return b
    golden.make = make
    d = golden.capture(name, golden.SCENARIOS[name])
    golden.make = real
    lo = np.minimum(d["upper_temp_trajectory"], d["lower_temp_trajectory"]) if d["upper_temp_trajectory"] else np.asarray(d["room_temp_trajectory"])
    return name, tap, round(d["predicted_cost"], 2), round(sum(d["power_schedule"]) * .25, 2), round(sum(d["dhw_power_schedule"]) * .25, 2), round(float(np.mean(lo)), 3), round(float(np.maximum(20.5 - lo, 0).sum() * .25), 2)


if __name__ == "__main__":
    jobs = [(n, t) for n in ("winter_two_zone_dhw", "tariff_plus_two_zone", "capacity_tariff_15min") for t in (None, 44.3, 44.5, 45.0, 45.1, 46.0, 47.0)
            if not (n.startswith("cap") and t in (44.3, 45.1))]
    print("scenario, wish, SEK a day, rooms kWh, hot water kWh, mean of the coldest room, K h under 20.5")
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(one, jobs):
            print(*r, flush=True)
