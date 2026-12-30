"""Upgrade round trip: an old tree writes entry + stores, the candidate (and the old tree, as the null) reads them.

Parent:  upgrade.py                     (runs the children one at a time)
Child:   upgrade.py write OUT.json      (cwd = a tree)
Child:   upgrade.py read IN.json OUT.json [control]
"""
import asyncio
import copy
import dataclasses
import json
import math
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

H = os.path.dirname(os.path.abspath(__file__))
WT = os.path.join(os.path.dirname(H), "wt")
OUT = os.path.join(H, "upg")
AT = datetime(2026, 1, 14, 12, 0, tzinfo=timezone.utc)
ENTITY = "sensor.planted_tank"
CONTROL_HOUSE, CONTROL_NAME = "two", "house_heat_loss_scale"


def canon(o, depth=0):
    """A JSON view of any live object, floats rounded, caches and callables left out."""
    if o is None or isinstance(o, (bool, str, int)):
        return o
    if isinstance(o, float):
        return round(o, 5) if math.isfinite(o) else repr(o)
    if hasattr(o, "tolist"):
        return canon(o.tolist(), depth)
    if isinstance(o, datetime):
        return o.isoformat()
    if depth > 8:
        return "<deep>"
    if isinstance(o, dict):
        return {str(k): canon(v, depth + 1) for k, v in o.items() if not callable(v)}
    if isinstance(o, (set, frozenset)):
        return sorted((canon(v, depth + 1) for v in o), key=repr)
    if isinstance(o, (list, tuple)):
        return [canon(v, depth + 1) for v in o]
    if dataclasses.is_dataclass(o):
        return {f.name: canon(getattr(o, f.name), depth + 1) for f in dataclasses.fields(o) if not f.name.startswith("_")}
    if hasattr(o, "__dict__"):
        return {k: canon(v, depth + 1) for k, v in vars(o).items() if not k.startswith("__") and k != "_factor_memo" and not callable(v)}
    return repr(o)


# ---------------------------------------------------------------- child side

class Live:
    """A coordinator built the way setup builds it, its own startup loads run to the end."""

    def __init__(self, data, options, version, minor):
        import heatpump_optimizer as integration
        from harness import FakeEntry, FakeHass
        from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
        self.integration, self.cls = integration, HeatPumpOptimizerCoordinator
        self.hass = FakeHass()
        self.entry = FakeEntry(data=dict(data), options=dict(options))
        self.entry.version, self.entry.minor_version = version, minor
        self.hass.config_entries.entries.append(self.entry)
        self.tasks = []
        self.errors = []

    def _task(self, coro, *a, **k):
        t = asyncio.get_running_loop().create_task(coro)
        self.tasks.append(t)
        return t

    async def start(self):
        assert await self.integration.async_migrate_entry(self.hass, self.entry) is True
        self.hass.async_create_task = self._task  # the harness's closes the coroutine; the loads must run
        self.c = self.cls(self.hass, self.entry)
        done = 0
        while done < len(self.tasks):
            batch = self.tasks[done:]
            done = len(self.tasks)
            for r in await asyncio.wait_for(asyncio.gather(*batch, return_exceptions=True), 30):
                if isinstance(r, BaseException):
                    self.errors.append(repr(r))
        return self.c


def holder(c):
    """Where the thermal learners live, and the prefix of their names there."""
    return (c._learned, "") if hasattr(c, "_learned") else (c, "_")


def get(c, name):
    h, p = holder(c)
    return getattr(h, p + name)


def put(c, name, value):
    h, p = holder(c)
    assert hasattr(h, p + name), name
    setattr(h, p + name, value)


def tanks(c):
    return getattr(getattr(c, "_ctx", None), "tanks", None)


def lower(c):
    return get(c, "splits")["lower floor"]


#: stable name -> reader of the live object
READ = {
    "house_heat_loss_scale": lambda c: get(c, "house_heat_loss_scale"),
    "house_heat_loss_samples": lambda c: get(c, "house_heat_loss_samples"),
    "lower_floor_loss_ratio": lambda c: lower(c).ratio,
    "lower_floor_loss_samples": lambda c: lower(c).samples,
    "cop_scale": lambda c: get(c, "cop_scale"),
    "cop_samples": lambda c: get(c, "cop_samples"),
    "measured_cop": lambda c: get(c, "measured_cop").cop,
    "cop_health_cusum": lambda c: get(c, "cop_health_cusum").stat,
    "cop_baseline": lambda c: get(c, "cop_baseline"),
    "buffer_cooling_rate": lambda c: get(c, "buffer_cooling_rate"),
    "buffer_cooling_samples": lambda c: get(c, "buffer_cooling_samples"),
    "vent_cusum": lambda c: get(c, "vent_cusum").stat,
    "capacity_envelope": lambda c: get(c, "capacity_envelope"),
    "solar_aperture": lambda c: get(c, "solar_aperture"),
    "internal_gains_profile": lambda c: get(c, "internal_gains_profile"),
    "heat_curve_bias": lambda c: get(c, "curve_learner").bias,
    "frequency_map": lambda c: get(c, "freq_map").buckets,
    "flow_curve_bias": lambda c: (get(c, "flow_bias").bias_k, get(c, "flow_bias").samples),
    "emitter_scales": lambda c: (list(get(c, "emitter_learner").scales), get(c, "emitter_learner").count),
    "dhw_hourly_profile": lambda c: c._dhw_learner.hourly_profile,
    "dhw_profile_weekday": lambda c: c._dhw_learner.profile_weekday,
    "dhw_profile_weekend": lambda c: c._dhw_learner.profile_weekend,
    "dhw_daytype_samples": lambda c: c._dhw_learner.daytype_samples,
    "dhw_cooling_rate": lambda c: (c._dhw_learner.standby.rate, c._dhw_learner.standby.samples),
    "dhw_draw_stats": lambda c: c._dhw_learner.draw_stats.reservoirs,
    "defrost_duty": lambda c: (c._defrost.duty, c._defrost.duty_counts, c._defrost.duty_events),
    "defrost_inferred": lambda c: (c._defrost.factors, c._defrost.counts),
    "defrost_factor_at_3C_85": lambda c: c._defrost.factor(3.0, 85.0),
    "price_shape": lambda c: (c._price_learner.model.shapes, c._price_learner.model.days, sorted(c._price_learner.days_seen)),
    "comfort_weight_learned": lambda c: (c._comfort_learner.learned_weight, c._comfort_learner.evidence, c._comfort_learner.overrides),
    "capacity_tariff_peaks": lambda c: (c._peak_tracker.month, c._peak_tracker.peaks, c._peak_tracker.peak_days),
    "energy_totals": lambda c: c._energy_totals,
    "monthly_ledger_line": lambda c: c._ledger.line("2026-01", "space"),
    "compressor_starts": lambda c: (c._start_counter.as_dict()["lifetime"], c._start_counter.as_dict()["months"]),
    "operation_score": lambda c: c._operation_score,
    "legionella_last_cycle": lambda c: c._legionella.last_cycle,
    "legionella_countdown_anchor": lambda c: c._legionella.last_cycle or getattr(c._legionella, "counted_from", None),
    "tank_memory": lambda c: {k: (v.level_c, v.at, v.entity_id) for k, v in tanks(c).records.items()},
    "operation_mode": lambda c: c._mode,
}


def read_all(c):
    out = {}
    for name, fn in READ.items():
        try:
            out[name] = canon(fn(c))
        except Exception as err:  # noqa: BLE001 - a learner a tree lacks is reported, not faked
            out[name] = "ABSENT:%s" % type(err).__name__
    return out


async def plant(c, two_zone, not_planted):
    """Distinctive values on the live objects, then the tree's own saves."""
    from types import SimpleNamespace

    def step(name, fn):
        try:
            fn()
        except Exception as err:  # noqa: BLE001
            not_planted[name] = "plant failed: %r" % err

    h, p = holder(c)
    step("house_heat_loss_scale", lambda: (getattr(h, "_apply_house_scale", getattr(h, "_apply_house_heat_loss_scale", None))(1.17), put(c, "house_heat_loss_samples", 37)))
    if two_zone:
        def split():
            s = lower(c)._replace(ratio=0.9, samples=23)
            if hasattr(h, "_apply_split"):
                h._apply_split("lower floor", s)
            else:
                sys.modules[type(c).__module__]._apply_split(c, "lower floor", s)
        step("lower_floor_loss_ratio", split)
    else:
        for n in ("lower_floor_loss_ratio", "lower_floor_loss_samples"):
            not_planted[n] = "single zone house"
    step("cop_scale", lambda: (h._apply_cop_scale(0.93), put(c, "cop_samples", 44)))

    def measured():
        cls = type(get(c, "measured_cop"))
        put(c, "measured_cop", cls(cop=3.17, curve_dhw=False, dhw_temp=None, at=AT))
    step("measured_cop", measured)
    step("cop_health_cusum", lambda: setattr(get(c, "cop_health_cusum"), "stat", 0.07))
    step("cop_baseline", lambda: get(c, "cop_baseline").update({(2, True): [3.05, 7]}))
    step("buffer_cooling_rate", lambda: (getattr(h, "_apply_buffer_rate", getattr(h, "_apply_buffer_cooling_rate", None))(0.37), put(c, "buffer_cooling_samples", 12)))
    step("vent_cusum", lambda: setattr(get(c, "vent_cusum"), "stat", 0.21))
    step("capacity_envelope", lambda: get(c, "capacity_envelope").update({-10: [3.2, 9]}))
    step("solar_aperture", lambda: get(c, "solar_aperture").update(n=40.0, mx=1.2, my=0.9, cov=0.3, var=0.4, scale=0.83))
    step("internal_gains_profile", lambda: put(c, "internal_gains_profile", [0.31] * 12 + [0.52] * 12))
    step("heat_curve_bias", lambda: setattr(get(c, "curve_learner"), "bias", 1.4))
    step("frequency_map", lambda: [get(c, "freq_map").observe(55.0, 2.1, 20.0, 90.0) for _ in range(5)])
    step("flow_curve_bias", lambda: (setattr(get(c, "flow_bias"), "bias_k", 2.5), setattr(get(c, "flow_bias"), "samples", 30)))

    def emitters():
        import importlib.util
        import numpy as np
        if importlib.util.find_spec("heatpump_optimizer.emitter_learning") is None:
            not_planted["emitter_scales"] = "the writing tree has no emitter learner"
            return
        from heatpump_optimizer import emitter_learning
        lr = get(c, "emitter_learner")
        lr._sync_specs(emitter_learning.zone_specs(c._thermal_params))
        assert len(lr.zone_ids), "no emitter zones for this house"
        lr.B = lr.A @ (np.asarray(lr._prior_scales) * 1.1)
        lr.scales = emitter_learning.solve_bounded(lr.A, lr.B)
        lr.count, lr.zone_counts = 31, [31] * len(lr.zone_ids)
    step("emitter_scales", emitters)

    d = c._dhw_learner
    day = [0.4] * 6 + [2.6, 2.2] + [0.6] * 9 + [2.0] * 4 + [0.5] * 3
    step("dhw_hourly_profile", lambda: setattr(d, "hourly_profile", d.normalize_profile(day)))
    step("dhw_profile_weekday", lambda: setattr(d, "profile_weekday", d.normalize_profile(day[1:] + day[:1])))
    step("dhw_profile_weekend", lambda: setattr(d, "profile_weekend", d.normalize_profile(day[-2:] + day[:-2])))
    step("dhw_daytype_samples", lambda: setattr(d, "daytype_samples", [9, 4]))
    step("dhw_cooling_rate", lambda: (d.standby.apply(0.55), setattr(d.standby, "samples", 25)))
    step("dhw_draw_stats", lambda: d.draw_stats.reservoirs.update({"06:00-08:30": [3.1, 2.7, 3.4], "17:00-22:00": [4.2, 3.9]}))
    step("defrost_duty", lambda: [c._defrost.observe_duty(3.0, 85.0, 0.12, 2) for _ in range(20)])
    step("defrost_inferred", lambda: [c._defrost.observe(1.0, 60.0, 0.8) for _ in range(15)])

    def price():
        m = c._price_learner
        for k in range(1, 15):
            m.model.observe_day(AT - timedelta(days=k), [1.0 + (0.6 if 7 <= i < 20 else 0.0) + 0.01 * i for i in range(24)])
            m.days_seen.add((AT - timedelta(days=k)).date().isoformat())
    step("price_shape", price)
    step("comfort_weight_learned", lambda: (setattr(c._comfort_learner, "learned_weight", c._comfort_learner.configured_weight * 1.4),
                                            setattr(c._comfort_learner, "evidence", 1.1), setattr(c._comfort_learner, "overrides", 3)))
    step("capacity_tariff_peaks", lambda: (setattr(c._peak_tracker, "month", "2026-01"),
                                           setattr(c._peak_tracker, "peaks", [5.4, 4.8]), setattr(c._peak_tracker, "peak_days", ["2026-01-03", "2026-01-08"])))
    step("energy_totals", lambda: c._energy_totals.update(space_energy_kwh=1234.5, dhw_energy_kwh=321.25, total_energy_kwh=1555.75, total_cost=987.5))
    step("monthly_ledger_line", lambda: c._ledger.add(AT, "space", kwh=88.5, sek=123.25))
    step("compressor_starts", lambda: c._start_counter.restore({"lifetime": 417, "months": {"2026-01": 36}, "running": False}))
    step("operation_score", lambda: setattr(c, "_operation_score", 77.5))
    step("legionella_last_cycle", lambda: setattr(c._legionella, "last_cycle", AT - timedelta(days=2)))
    step("operation_mode", lambda: setattr(c, "_mode", "economy"))

    saves = []
    if hasattr(c, "_learned"):
        saves.append(c._learned.async_save)
    else:
        saves.append(c._async_save_thermal_learning)
    saves += [d.async_save_profile, d.async_save_draws, c._async_save_price_model, c._async_save_accuracy,
              c._async_save_energy_totals, c._async_save_ledger, c._legionella.async_save, c._async_save_snapshots]
    for save in saves:
        await save()
    if tanks(c) is not None:
        try:
            reading = SimpleNamespace(ok=True, value=47.5)
            await tanks(c).async_note(AT, ((reading, ENTITY), (SimpleNamespace(ok=True, value=33.25), ENTITY + "_b")))
        except Exception as err:  # noqa: BLE001
            not_planted["tank_memory"] = "plant failed: %r" % err
    else:
        not_planted["tank_memory"] = "the writing tree has no tank memory"


async def run_write():
    sys.path.insert(0, H)
    from houses import HOUSES
    from homeassistant.helpers import storage
    from homeassistant.util import dt

    dt.freeze(AT)
    out = {}
    for name, (config, _plant) in HOUSES.items():
        storage._reset_store_disk()
        live = Live(config, {}, 1, 1)
        c = await live.start()
        not_planted = {}
        await plant(c, config.get("two_zone_mode") == "on", not_planted)
        planted = read_all(c)
        out[name] = {"config": config, "data": dict(live.entry.data), "options": dict(live.entry.options),
                     "version": live.entry.version, "minor": live.entry.minor_version, "planted": planted,
                     "not_planted": not_planted, "errors": live.errors,
                     "stores": {k: {"version": storage._VERSIONS.get(k), "data": json.loads(v)} for k, v in storage._DISK.items()}}
    return out


async def read_house(rec):
    from homeassistant.helpers import storage
    from homeassistant.util import dt

    storage._reset_store_disk()
    for key, s in rec["stores"].items():
        storage._DISK[key] = json.dumps(s["data"])
        storage._VERSIONS[key] = s["version"]
    dt.freeze(AT)
    live = Live(rec["data"], rec["options"], rec["version"], rec["minor"])
    c = await live.start()
    values = read_all(c)
    cfg, params, _state = c._solve_hubs(96, banded=False)
    return {"data": dict(live.entry.data), "options": dict(live.entry.options), "version": live.entry.version,
            "minor": live.entry.minor_version, "values": values, "errors": live.errors,
            "params": canon(params), "cfg": canon(cfg)}


async def run_read(src, control):
    out = {}
    for name, rec in src.items():
        out[name] = await read_house(rec)
    if control:
        rec = copy.deepcopy(src[CONTROL_HOUSE])
        hits = 0
        for key, s in rec["stores"].items():
            if key.endswith("_thermal_learning"):
                s["data"][CONTROL_NAME] = 1.31
                hits += 1
        assert hits == 1
        out["__control__"] = await read_house(rec)
    return out


# ---------------------------------------------------------------- parent side

def child(tree, *args):
    cwd = os.path.join(WT, tree)
    env = dict(os.environ, PYTHONPATH=os.path.join(cwd, "tests", "hastub"), PYTHONDONTWRITEBYTECODE="1")
    log = os.path.join(OUT, "%s-%s.log" % (tree, "-".join(os.path.basename(a) for a in args)))
    with open(log, "w") as f:
        rc = subprocess.run([sys.executable, "-W", "ignore", os.path.abspath(__file__), *args], cwd=cwd, env=env,
                            stdout=f, stderr=subprocess.STDOUT, timeout=300).returncode
    if rc:
        print(open(log).read()[-4000:])
        sys.exit("child failed: %s %s" % (tree, args))


def load(path):
    with open(path) as f:
        return json.load(f)


def short(v, n=70):
    s = json.dumps(v, sort_keys=True)
    return s if len(s) <= n else s[:n] + "..."


def flat(d, prefix=""):
    if isinstance(d, dict) and d:
        out = {}
        for k, v in d.items():
            out.update(flat(v, prefix + "." + k if prefix else k))
        return out
    return {prefix: d}


def diff(old, new):
    a, b = flat(old), flat(new)
    return ([(k, a[k], b[k]) for k in sorted(a.keys() & b.keys()) if a[k] != b[k]],
            sorted(a.keys() - b.keys()), sorted(b.keys() - a.keys()))


def main():
    os.makedirs(OUT, exist_ok=True)
    bad, ok_names, unchecked = [], {}, {}
    for tree in ("v1120", "v1135"):
        w, rn, ro = (os.path.join(OUT, "%s-%s.json" % (tree, x)) for x in ("written", "read-now", "read-old"))
        child(tree, "write", w)
        child("now", "read", w, rn, "control")
        child(tree, "read", w, ro)
        written, now, old = load(w), load(rn), load(ro)
        print("\n================ source %s -> now (null: %s reads its own)" % (tree, tree))
        for house, rec in written.items():
            n, o = now[house], old[house]
            before = {**rec["data"], **rec["options"]}
            sets = {}
            for label, side in (("now", n), (tree, o)):
                after = {**side["data"], **side["options"]}
                sets[label] = ({k for k in before if k not in after}, {k for k in before if k in after and after[k] != before[k]},
                               set(after) - set(before))
            lost, changed, added = sets["now"]
            entry_lost = (lost - sets[tree][0]) | (changed - sets[tree][1])
            bad += ["%s %s setting %s" % (tree, house, k) for k in entry_lost]
            moved_cfg = {k for k in rec["config"] if {**n["data"], **n["options"]}.get(k) != rec["config"][k]}
            planted = kept_both = 0
            rows = []
            for name, want in rec["planted"].items():
                if name in rec["not_planted"]:
                    unchecked.setdefault((name, rec["not_planted"][name]), []).append("%s/%s" % (tree, house))
                    continue
                if isinstance(want, str) and want.startswith("ABSENT"):
                    unchecked.setdefault((name, "no such learner: " + want), []).append("%s/%s" % (tree, house))
                    continue
                planted += 1
                got_new, got_old = n["values"][name], o["values"][name]
                if got_new == want and got_old == want:
                    kept_both += 1
                    ok_names.setdefault(name, set()).add("%s/%s" % (tree, house))
                    continue
                verdict = ("LOST IN NOW" if got_old == want else
                           "kept by now only" if got_new == want else
                           "not restored by either (old itself drops it)" if got_new == got_old else "differs, neither as planted")
                if got_old == want and got_new != want:
                    bad.append("%s %s learned %s" % (tree, house, name))
                if got_old != want:
                    unchecked.setdefault((name, verdict), []).append("%s/%s" % (tree, house))
                rows.append("    %-26s planted=%s now=%s null=%s  %s" % (name, short(want, 45), short(got_new, 45), short(got_old, 45), verdict))
            print("\n--- %s: entry v%s.%s -> now v%s.%s; settings %d, lost=%s changed=%s added=%s (null lost=%s changed=%s); vs house config moved=%s"
                  % (house, rec["version"], rec["minor"], n["version"], n["minor"], len(before), sorted(lost), sorted(changed), sorted(added),
                     sorted(sets[tree][0]), sorted(sets[tree][1]), sorted(moved_cfg)))
            print("    stores %d: %s" % (len(rec["stores"]), " ".join(sorted("%s@%s" % (k.replace("heatpump_optimizer_test_entry_", ""), s["version"]) for k, s in rec["stores"].items()))))
            print("    learned planted=%d, identical in now and null=%d" % (planted, kept_both))
            for r in rows:
                print(r)
            if rec["errors"] or n["errors"] or o["errors"]:
                print("    LOAD ERRORS write=%s now=%s null=%s" % (rec["errors"], n["errors"], o["errors"]))
            for label, key in (("ThermalParameters", "params"), ("OptimizationConfig", "cfg")):
                changed_f, only_old, only_new = diff(o[key], n[key])
                print("    %s: fields %d, differ=%d, only-%s=%s, only-now=%s" % (label, len(o[key]), len(changed_f), tree, only_old, only_new))
                for k, x, y in changed_f:
                    print("        %-40s %s=%s now=%s" % (k, tree, short(x, 50), short(y, 50)))
        ctl = now["__control__"]["values"][CONTROL_NAME]
        want = written[CONTROL_HOUSE]["planted"][CONTROL_NAME]
        caught = ctl != want
        print("\n  POSITIVE CONTROL (%s %s: stored %s corrupted to 1.31): now read %s, planted %s -> %s"
              % (tree, CONTROL_HOUSE, CONTROL_NAME, ctl, want, "CAUGHT" if caught else "NOT CAUGHT"))
        if not caught:
            bad.append("positive control not caught " + tree)
    print("\nROUND-TRIPPED (planted == now == null), name: cases of 12")
    for name in READ:
        if name in ok_names:
            print("    %-26s %d" % (name, len(ok_names[name])))
    print("NOT CHECKED")
    for (name, why), cases in sorted(unchecked.items()):
        print("    %-26s %s [%s]" % (name, why, " ".join(cases)))
    print("\nVERDICT: %s" % ("nothing lost in now that the null keeps" if not bad else "LOSSES: " + "; ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.exit(main())
    sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
    if sys.argv[1] == "write":
        result, target = asyncio.run(run_write()), sys.argv[2]
    else:
        result, target = asyncio.run(run_read(load(sys.argv[2]), "control" in sys.argv[4:])), sys.argv[3]
    with open(target, "w") as f:
        json.dump(result, f)
