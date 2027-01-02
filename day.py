"""Warmth by day, one degree more or less: what the plan does with it, per kind of house, day and law of comfort.

  REPO=<tree of design/r13-seam-objective-wip> STUDY=<study/ of design/r13-what-if-page> DOB=<objective arms, comma list> \
  PYTHONPATH=$STUDY python3 day.py OUT.jsonl --houses ABCDGH --days cs,cf,ms,mf --arms now,band,wish,shift --by 0,1 [--lived 2]

Every job is built by the integration's own coordinator from stored settings (study/wlib.py); the slider is the stored
`comfort_temp_day`, 07 to 22. A day is solved at 06:00 for 24 h; the next starts where the plan before it ended (same prices and
weather), so day 1 carries the start at 21.0 and day 2 is what the setting does once the house has got used to it.
Laws (only the day's steps differ from the product):
  now    the product's: the target moves, the floor stays, the pull is 0.025 w ((T - target) / (target - floor))^2
  band   as now, but the pull's band is counted from the home's shipped day target, so the slider does not widen it
  wish   the thermostat prototype's law for a warmer wish (comfort_floor.asked_floor): floor by day = target - 0.5 K
  shift  the floor by day moves as far as the target
  pair   the product's law with two stored settings moved together, comfort_temp_day and min_temperature (the night's floor follows)
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.environ["STUDY"])
from dataclasses import replace
from wlib import *
from wlib import _h
from heatpump_optimizer import optimizer as om
from heatpump_optimizer.thermal_model import ThermalModel

C = om.HeatPumpOptimizer
T500 = {"buffer_tank_volume": 500.0, "buffer_max_temperature": 55.0, "buffer_tank_temp_entity": "sensor.buffer"}
MORE = {
    "J 1z masonry, floor heat": _h(False, False, "", "", "heavy_old"),
    "K 1z timber, radiators": _h(False, False, "", "", "light_new"),
    "L 2z slab 1970": _h(True, False, "", "", "typical_slab"),
    "M 2z+water masonry": _h(True, True, "", "", "heavy_old"),
    "N 1z small pump": _h(False, False, "", "", heat_pump_max_power=2.5, heat_pump_min_power=0.5),
    "O 1z tank, no valve": _h(False, False, "", "", **T500),
    "P 2z tank, no valve": _h(True, False, "", "", **T500),
    "Q 1z lowest 17": _h(False, False, "", "", min_temperature=17.0),
    "R 1z lowest 20": _h(False, False, "", "", min_temperature=20.0),
    "S 1z strictness 1": _h(False, False, "", "", comfort_weight=1.0),
    "T 1z strictness 15": _h(False, False, "", "", comfort_weight=15.0),
    "U 2z timber": _h(True, False, "", "", "light_new"),
    "V three zone groups": dict(_h(False, False, "", ""), groups=3),
    "W 1z highest 22": _h(False, False, "", "", max_temperature=22.0),
}
HOUSES.update(MORE)
# _h sets the lowest temperature to 19 before `extra` goes on top, so Q and R keep their own
DAYS = {"cs": ("winter_typical", "winter_cold"), "cf": ("flat", "winter_cold"), "ms": ("winter_typical", "winter_mild"), "mf": ("flat", "winter_mild"),
        "cx": ("winter_extreme", "winter_cold"), "sp": ("shoulder", "shoulder")}
FIELDS = {"room_temperature": "room_temp_trajectory", "slab_temperature": "slab_temp_trajectory", "upper_floor_temperature": "upper_temp_trajectory",
          "lower_floor_temperature": "lower_temp_trajectory", "upper_slab_temperature": "upper_slab_temp_trajectory", "dhw_temperature": "dhw_temp_trajectory",
          "buffer_tank_temperature": "buffer_temp_trajectory", "wood_tank_temperature": "wood_temp_trajectory"}
LAW = {"law": "now", "by": 0.0}
BOUNDS, TERMS, OBJ = C._build_comfort_bounds, C._comfort_terms_batch, C._solve_objectives
GOT = {}


def bounds(self, *a, **k):
    t, lo, hi, why = BOUNDS(self, *a, **k)
    law, by = LAW["law"], LAW["by"]
    day = np.isclose(np.asarray(t, float), self.config.comfort_temp_day)
    GOT["day"] = day
    if by > 0 and law == "wish":
        lo = np.where(day, np.maximum(lo, np.minimum(np.asarray(t) - 0.5, np.asarray(hi) - 0.5)), lo)
    elif by and law == "shift":
        lo = np.where(day, np.minimum(np.asarray(lo) + by, np.asarray(hi) - 0.5), lo)
    return t, lo, hi, why


def terms(self, room, up, low, targets, mins, maxs, band, zone_air=None):
    if LAW["law"] == "band" and LAW["by"]:
        band = np.maximum(np.where(GOT["day"], np.asarray(targets) - LAW["by"], targets) - mins, 1.0)
    return TERMS(self, room, up, low, targets, mins, maxs, band, zone_air)


def objectives(self, h):
    out = OBJ(self, h)
    GOT["obj"], GOT["h"] = out[1], h
    return out


C._build_comfort_bounds, C._comfort_terms_batch, C._solve_objectives = bounds, terms, objectives


def start(name, by):
    spec = HOUSES[name]
    change = {"comfort_temp_day": float(spec["cfg"].get("comfort_temp_day", 21.0)) + by}
    if LAW["law"] == "pair":
        change["min_temperature"] = float(spec["cfg"].get("min_temperature", 19.0)) + by
    o, i = job(name, change if by else None)
    if spec.get("groups"):
        from heatpump_optimizer.zone_groups import ZoneGroupSpec
        p = replace(o.model.params, zone_groups=tuple(ZoneGroupSpec(f"g{k}", f"g{k}", thermal_mass_kwh_per_k=2.0 + 2.0 * k) for k in range(spec["groups"])))
        o = C(ThermalModel(p), o.config)
    return o, i


def split(x, dw):
    """The objective's terms at the plan ``x``, by the objective of the solve just made."""
    box = []
    total = GOT["obj"](np.asarray(x, float), None if dw is None else np.asarray(dw, float), scored=box)
    out = {}
    for (term, _zone), v in box[0].terms.items():
        out[term] = out.get(term, 0.0) + float(v)
    return {k: round(v, 3) for k, v in out.items()} | {"total": round(float(total), 3)}


def rooms(r):
    z = list(r.zone_temps.values()) if getattr(r, "zone_temps", None) else []
    z = z or [x for x in (r.upper_temp_trajectory, r.lower_temp_trajectory) if len(x)] or [r.room_temp_trajectory]
    return np.array([np.asarray(x, float)[1:97] for x in z])


def row(r):
    air, day = rooms(r), np.asarray(GOT["day"])
    day = day[0] if day.ndim == 2 else day
    day = day[:air.shape[1]]
    sp, dw = np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule or [0.0] * len(r.power_schedule), float)
    return dict(day=[round(float(x), 4) for x in air[:, day].mean(axis=1)], all=[round(float(x), 4) for x in air.mean(axis=1)],
                low_day=[round(float(x), 3) for x in air[:, day].min(axis=1)], low=[round(float(x), 3) for x in air.min(axis=1)], top=round(float(air.max()), 3),
                cost=round(float(r.predicted_cost), 3), settled=round(float(r.predicted_cost + r.deferred_energy_cost), 3), skwh=round(float(sp.sum() * 0.25), 3),
                wkwh=round(float(dw.sum() * 0.25), 3), starts=int(r.compressor_starts), obj=round(float(r.objective_value), 3), status=str(r.status)[:12])


def lived(name, law, by, days, warm=None):
    LAW.update(law=law, by=by)
    o, i = start(name, by)
    at, out, first = i.state, [], None
    for k in range(days):
        c = time.process_time()
        r = o.optimize(inputs=replace(i, state=at))
        got = row(r) | {"cpu": round(time.process_time() - c, 2)}
        first = first or (r.power_schedule, r.dhw_power_schedule or None)
        try:
            got["terms"] = split(r.power_schedule, r.dhw_power_schedule or None)
            if k == 0 and warm is not None:  # the same objective at the plan that holds the degree
                got["terms_at_warm"] = split(*warm)
        except Exception as e:  # noqa: BLE001
            got["terms"] = repr(e)[:90]
        out.append(got)
        at = replace(at, **{f: float(getattr(r, t)[-1]) for f, t in FIELDS.items()
                            if hasattr(at, f) and getattr(r, t, None) is not None and len(getattr(r, t))})
        if getattr(r, "zone_temps", None) and getattr(at, "zone_temperatures", None) is not None:
            at = replace(at, zone_temperatures=tuple(float(x[-1]) for x in r.zone_temps.values()))
    return out, first


def main():
    a = argparse.ArgumentParser()
    a.add_argument("out")
    a.add_argument("--houses", default="ABCDGH")
    a.add_argument("--days", default="cs,cf,ms,mf")
    a.add_argument("--arms", default="now,band,wish,shift")
    a.add_argument("--by", default="0,1")
    a.add_argument("--lived", type=int, default=2)
    a = a.parse_args()
    f = open(a.out, "a")
    dob, steps = os.environ.get("DOB", ""), [float(x) for x in a.by.split(",")]
    for d in a.days.split(","):
        for letter in a.houses:
            name = next(h for h in HOUSES if h.startswith(letter + " "))
            HOUSES[name]["price"], HOUSES[name]["wx"] = DAYS[d]
            warm = {}
            for law in [x for x in a.arms.split(",") if x != "now"] + (["now"] if "now" in a.arms.split(",") else []):
                for by in steps:
                    if by == 0 and law != "now":
                        continue
                    who = dict(house=name, day=d, dob=dob, law=law, by=by)
                    try:
                        out, plan = lived(name, law, by, a.lived, (warm.get("shift") or warm.get("wish")) if law == "now" and by == 1 else None)
                        who["days"] = out
                        if by == 1 and law in ("wish", "shift"):
                            warm[law] = plan
                    except Exception as e:  # noqa: BLE001
                        who["error"] = repr(e)[:300]
                    f.write(json.dumps(who) + "\n")
                    f.flush()


if __name__ == "__main__":
    main()
