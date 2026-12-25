#!/usr/bin/env python3
"""Arms of fabric_learning.fold_house_heat_loss_step on the _sf_ season simulator (tests/features_model.py).
Run from the tree under test:  PYTHONPATH=tests/hastub:custom_components:tests python3 <this> run ARM OUTDIR
                               python3 <this> report OUTDIR
Product code is imported, never edited; arm differences are subclasses of JointGainsMoments at run time."""
import inspect, json, math, os, sys, time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np

ARMS = {"A": "production", "B": "legacy only", "C": "joint, no fallback before first answer",
        "C2": "joint, no fallback ever", "D": "production, w = own dT (OLS)", "E": "production, pooled intercept"}
SCALES, GAINS = (0.8, 1.0, 1.25), ("c0.3", "c0.8", "eve")
NOISE, INTERVALS, SEEDS, READS, DAYS = (0.0, 0.02, 0.05), (15, 60), (1, 2, 3), (3, 7, 21, 60), 60
DARK = [h for h in range(24) if not 9 <= h < 15]
T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)


def gains_of(k):
    return {"c0.3": [0.3] * 24, "c0.8": [0.8] * 24, "eve": [1.0 if 17 <= h < 22 else 0.2 for h in range(24)]}[k]


def run_arm(arm, outdir):
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import const as c, coordinator as cm, fabric_learning as fl, thermal_model as tm

    class OwnDT(fl.JointGainsMoments):
        __slots__ = ()

        def add(self, hour, at, delta_t, z, dt_h):
            before = self.hours.copy()
            if not super().add(hour, at, delta_t, z, dt_h):
                return False
            self.hours = before * fl.JOINT_GAINS_DECAY
            self.hours[hour] += (1.0, delta_t, delta_t, z, delta_t * delta_t, delta_t * z)
            return True

    class Pooled(fl.JointGainsMoments):
        __slots__ = ()

        def solve(self):
            n, x, lx, y, lxx, lxy = self.hours.sum(axis=0)
            if n < fl.JOINT_GAINS_MIN_SAMPLES:
                return None
            spread = float(lxx - lx * x / n) / n
            if spread < fl.JOINT_GAINS_MIN_DT_VAR:
                return None
            ua = -float(lxy - lx * y / n) / n / spread
            return ua, np.full(24, (y + ua * x) / n), self.hours[:, 0].copy()

    cfg = {"tibber_token": "x", "weather_entity": "weather.home", c.CONF_INDOOR_TEMP_ENTITY: "sensor.in",
           c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", c.CONF_POWER_ENTITY: "sensor.kw",
           "dhw_enabled": False, "mixing_valve_mode": "none", "heat_pump_max_power": 5.0}
    p = cm.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=cfg))._ctx._thermal_params
    base, cap = fl.house_loss_terms(p)
    assert not p.two_zone_enabled and p.internal_gains == 0.3 and p.internal_gains_profile is None
    meta = dict(base_u=base, capacity=cap, slab_mass=p.slab_thermal_mass, ceiling=fl._internal_gains_ceiling(p),
                configured_gains=p.internal_gains)
    MT = {"D": OwnDT, "E": Pooled}.get(arm, fl.JointGainsMoments)
    if arm in ("F", "G"):  # run-time recompile of the one product function with one expression changed
        old_new = {"F": ("np.average(g_hat, weights=weight)", "np.average(np.clip(g_hat, 0.0, g_hi), weights=weight)"),
                   "G": ("old + level - float(np.average(old, weights=weight)))", "old)")}[arm]
        src = inspect.getsource(fl.fold_joint_heat_loss_and_gains)
        assert src.count(old_new[0]) == 1
        ns = dict(fl.__dict__)
        exec(compile("from __future__ import annotations\n" + src.replace(*old_new), "patched", "exec"), ns)
        fl.fold_joint_heat_loss_and_gains = ns["fold_joint_heat_loss_and_gains"]

    def control(out, room, true_scale, plant):
        need = (base * true_scale * (21.0 - out) - 0.3) / float(plant.compute_cop(out)) + 1.2 * (21.0 - room)
        return float(np.clip(need, 0.0, 5.0))

    def one(true_scale, gk, sigma, minutes, seed):
        gains = gains_of(gk)
        dt_h, stride, spd = minutes / 60.0, minutes // 15, 1440 // minutes
        plant = tm.ThermalModel(replace(p, internal_gains_profile=list(gains), house_heat_loss_scale=true_scale))
        rng = np.random.default_rng(seed)
        w, out, a = 0.0, [], math.exp(-0.25 / 48.0)
        for i in range((DAYS + 1) * 96 + 4):  # 15-min draw, so both intervals see one weather
            w = a * w + math.sqrt(1 - a * a) * 5.0 * rng.normal()
            out.append(1.0 + w + 2.0 * math.sin(2 * math.pi * (i * 0.25 - 9) / 24))
        out = out[::stride]

        def read(x):
            if sigma == "q0.1":  # rounded to 0.1 degC, no other noise
                rng.normal()
                return round(x / 0.1) * 0.1
            return x + sigma * rng.normal()

        s = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0,
                            lower_floor_temperature=21.0, outdoor_temperature=out[0])
        moments, scale, profile, before, samples = MT(), 1.0, None, read(21.0), 0
        answered_days, first, fb_after, fb_before, joint_n = set(), None, 0, 0, 0
        reads, rmin, rmax = {}, 21.0, 21.0
        orig = fl.fold_joint_heat_loss_and_gains
        hit = []

        def spy(*args):
            r = orig(*args)
            if r is not None:
                hit.append(1)
            return r
        fl.fold_joint_heat_loss_and_gains = spy
        try:
            for i in range(DAYS * spd):
                at, hour = T0 + timedelta(minutes=minutes * i), i % spd * dt_h
                dark = not 9 <= int(hour) < 15
                s = replace(s, outdoor_temperature=out[i], solar_radiation=0.0 if dark else 200.0)
                power = control(out[i], s.room_temperature, true_scale, plant)
                nxt = cm._replay_step(plant, s, power, out[i], (0.0, 0.0), dt_h, hour, None)
                after = read(nxt.room_temperature)
                rmin, rmax = min(rmin, nxt.room_temperature), max(rmax, nxt.room_temperature)
                if dark and before - out[i] >= fl.HOUSE_LOSS_MIN_DELTA:
                    learner = tm.ThermalModel(replace(p, internal_gains_profile=profile, house_heat_loss_scale=scale))
                    told = cm._replay_step(learner, replace(s, room_temperature=before), power, out[i], (0.0, 0.0),
                                           dt_h, hour, float(plant.compute_cop(out[i])) * power)
                    residual = after - told.room_temperature
                    if abs(residual) <= fl.HOUSE_LOSS_MAX_RESIDUAL:
                        held = [profile]
                        hit.clear()

                        def gains_fold():
                            nonlocal fb_after, fb_before
                            if first is None:
                                fb_before += 1
                            else:
                                fb_after += 1
                            if cm.internal_gains_gate_open(samples):  # the coordinator's #2223 gate
                                held[0] = fl.fold_internal_gains(held[0], learner.params, at, residual, dt_h)
                        args = (moments, scale, profile, learner.params, at, residual, before - out[i], dt_h)
                        if arm in ("C", "C2"):
                            j = fl.fold_joint_heat_loss_and_gains(*args)
                            if j is not None:
                                step = (j[0], j[0], j[1])
                            elif arm == "C" and first is not None:
                                gains_fold()
                                st = fl.fold_house_heat_loss(scale, learner.params, residual, before - out[i], dt_h)
                                step = None if st is None else (st[0], st[1], held[0])
                            else:
                                step = None
                        else:
                            step = fl.fold_house_heat_loss_step(*args, joint_enabled=arm != "B",
                                                                fallback=(gains_fold, lambda: held[0]))
                        profile = held[0]  # the coordinator's gains fold writes before the step returns
                        if hit:
                            joint_n += 1
                            answered_days.add(i // spd)
                            if first is None:
                                first = i // spd + 1
                        if step is not None:
                            scale = float(np.clip(step[1], c.HOUSE_HEAT_LOSS_SCALE_MIN, c.HOUSE_HEAT_LOSS_SCALE_MAX))
                            profile = step[2]
                            samples += 1
                s, before = nxt, after
                d = (i + 1) // spd
                if (i + 1) % spd == 0 and d in READS:
                    reads[d] = measure(s, i + 1, out, dt_h, spd, plant, true_scale, gains, scale, profile)
        finally:
            fl.fold_joint_heat_loss_and_gains = orig
        return dict(scale_true=true_scale, gains=gk, noise=sigma, interval=minutes, seed=seed, reads=reads,
                    first_ready_day=first, days_no_joint=DAYS - len(answered_days), joint_n=joint_n,
                    fallback_before=fb_before, fallback_after=fb_after, samples=samples, room_min=rmin, room_max=rmax)

    def measure(s0, i0, out, dt_h, spd, plant, true_scale, gains, scale, profile):
        learned = tm.ThermalModel(replace(p, internal_gains_profile=profile, house_heat_loss_scale=scale))
        t, l, sq = s0, s0, []
        for k in range(spd):
            i = i0 + k
            hour = i % spd * dt_h
            sun = 0.0 if not 9 <= int(hour) < 15 else 200.0
            t = replace(t, outdoor_temperature=out[i], solar_radiation=sun)
            l = replace(l, outdoor_temperature=out[i], solar_radiation=sun)
            power = control(out[i], t.room_temperature, true_scale, plant)  # same schedule for both
            t = cm._replay_step(plant, t, power, out[i], (0.0, 0.0), dt_h, hour, None)
            l = cm._replay_step(learned, l, power, out[i], (0.0, 0.0), dt_h, hour, None)
            sq.append((l.room_temperature - t.room_temperature) ** 2)
        prof = profile if profile is not None else [p.internal_gains] * 24
        return dict(scale=abs(scale - true_scale) / true_scale,
                    gains=float(np.mean([abs(prof[h] - gains[h]) for h in DARK])),
                    rmse=float(math.sqrt(np.mean(sq))), learned_scale=scale, profile=[round(float(g), 4) for g in prof])

    t = time.time()
    rows = [one(sc, gk, sg, m, sd) for sc in SCALES for gk in GAINS for sg in NOISE for m in INTERVALS for sd in SEEDS]
    json.dump(dict(arm=arm, meta=meta, rows=rows), open(os.path.join(outdir, arm + ".json"), "w"))
    print(arm, len(rows), "runs", round(time.time() - t, 1), "s", meta)


def report(outdir):
    data = {a: json.load(open(os.path.join(outdir, a + ".json"))) for a in ARMS}
    R = {a: {(r["scale_true"], r["gains"], r["noise"], r["interval"], r["seed"]): r for r in d["rows"]} for a, d in data.items()}
    keys = list(R["A"])
    cells = sorted({k[:4] for k in keys}, key=str)
    M = ("scale", "gains", "rmse")
    val = lambda a, k, d, m: R[a][k]["reads"][str(d)][m]
    cell = lambda a, cl, d, m: [val(a, cl + (s,), d, m) for s in SEEDS]
    mean = lambda x: float(np.mean(x))
    print("meta", data["A"]["meta"])
    for a, name in ARMS.items():
        print(f"\n## {a} {name}: mean over cells (scale rel err / gains kW / 24h RMSE degC)")
        print("noise | " + " | ".join(f"day {d}" for d in READS))
        for sg in NOISE:
            print(f"{sg} | " + " | ".join("/".join(f"{mean([val(a, k, d, m) for k in keys if k[2] == sg]):.4f}" for m in M) for d in READS))
        for iv in INTERVALS:
            print(f"{iv}min | " + " | ".join("/".join(f"{mean([val(a, k, d, m) for k in keys if k[3] == iv]):.4f}" for m in M) for d in READS))
        print("worst cells (seed-mean) (scale,gains,noise,min):")
        for m in M:
            for d in (7, 60):
                w = max(cells, key=lambda cl: mean(cell(a, cl, d, m)))
                print(f"  {m} day{d}: {w} {mean(cell(a, w, d, m)):.4f}")
    print("\n## null: seed range (max-min over 3 seeds) per cell, mean [max] over cells")
    for a in ARMS:
        print(a, " | ".join(f"d{d} " + " ".join(f"{m}={mean([np.ptp(cell(a, cl, d, m)) for cl in cells]):.4f}[{max(np.ptp(cell(a, cl, d, m)) for cl in cells):.4f}]" for m in M) for d in READS))
    print("\n## paired X - A, seed-mean per cell (positive: X worse). win/lose: cells where all 3 paired seed differences share a sign and |mean| > 1e-3")
    for a in list(ARMS)[1:]:
        for d in READS:
            out = []
            for m in M:
                diffs = {cl: np.array(cell(a, cl, d, m)) - np.array(cell("A", cl, d, m)) for cl in cells}
                better = [cl for cl, x in diffs.items() if (x < 0).all() and -x.mean() > 1e-3]
                worse = [cl for cl, x in diffs.items() if (x > 0).all() and x.mean() > 1e-3]
                out.append(f"{m} mean={mean([x.mean() for x in diffs.values()]):+.4f} X_better={len(better)} X_worse={len(worse)}")
            print(a, "d%d" % d, "; ".join(out), f"(of {len(cells)})")
    print("\n## where B beats A (all 3 seeds, > 1e-3)")
    for m in M:
        for d in READS:
            won = []
            for cl in cells:
                x = np.array(cell("B", cl, d, m)) - np.array(cell("A", cl, d, m))
                if (x < 0).all() and -x.mean() > 1e-3:
                    won.append((x.mean(), cl, mean(cell("A", cl, d, m)), mean(cell("B", cl, d, m))))
            won.sort()
            by = lambda i: {v: sum(1 for w in won if w[1][i] == v) for v in sorted({w[1][i] for w in won}, key=str)}
            print(f"{m} day{d}: {len(won)} cells; by scale {by(0)} gains {by(1)} noise {by(2)} min {by(3)}")
            for w in won[:3]:
                print(f"    {w[1]} A={w[2]:.4f} B={w[3]:.4f}")
    print("\n## A vs B by true scale/gains/interval (seed, noise mean) scale/gains/rmse at day 7, 21, 60")
    for i, vals in ((0, SCALES), (1, GAINS), (3, INTERVALS)):
        for v in vals:
            for a in ("A", "B"):
                print(v, a, " | ".join("/".join(f"{mean([val(a, k, d, m) for k in keys if k[i] == v]):.4f}" for m in M) for d in (7, 21, 60)))
    print("\n## readiness (per run, by interval)")
    for a in ARMS:
        for iv in INTERVALS:
            rs = [r for r in data[a]["rows"] if r["interval"] == iv]
            f = [r["first_ready_day"] for r in rs if r["first_ready_day"] is not None]
            print(f"{a} {iv}min runs={len(rs)} never_ready={len(rs) - len(f)} first_ready_day mean={mean(f) if f else 0:.1f} range={min(f) if f else '-'}..{max(f) if f else '-'} "
                  f"days_without_joint_answer mean={mean([r['days_no_joint'] for r in rs]):.1f}/60 joint_answers={mean([r['joint_n'] for r in rs]):.0f} "
                  f"fallback_before={mean([r['fallback_before'] for r in rs]):.0f} fallback_after={mean([r['fallback_after'] for r in rs]):.0f}")
    print("room temp range over all A runs", min(r["room_min"] for r in data["A"]["rows"]), max(r["room_max"] for r in data["A"]["rows"]))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        if sys.argv[4:] == ["noise2"]:
            NOISE = (0.1, "q0.1")
        run_arm(sys.argv[2], sys.argv[3])
    else:
        report(sys.argv[2])
