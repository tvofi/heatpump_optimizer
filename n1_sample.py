"""A sample of the finder's preset houses (derived figures), one night each, sensor noise 0.02 K, read to 0.01 K.
arm right: the told weather is the real one; arm forecast: told wind is real + N(0, 2 m/s), never below 0; arm sheltered: the real house feels a third
of the told wind sensitivity. Counts: finished, aborted, adopted, adopted over 10 % off; the median and worst adopted bias; base and head, same draws."""
import itertools, sys, time, dataclasses
import numpy as np
import nights as N
def params(tree, st, era, fo, lo, up, two):
    PR, TM, C = tree["presets"], tree["thermal_model"], tree["const"]
    pr = PR.BuildingPreset(structure=st, era=era, foundation=fo, lower_emitter=lo, **({"upper_emitter": up, "two_zone": True} if two else {}))
    return TM.ThermalParameters.from_config({C.CONF_HEATED_AREA: pr.heated_area_m2, C.CONF_UPPER_EMITTER: pr.upper_emitter, C.CONF_LOWER_EMITTER: pr.lower_emitter,
                                             C.CONF_TWO_ZONE_MODE: pr.two_zone, **PR.derive(pr)})
PR = N.H["presets"]
cells = [(s, e, f, lo, up, two) for s, e, f in itertools.product(PR.STRUCTURES, PR._ERA_LOSS_W_PER_M2K, PR._FOUNDATION_ADJUST)
         for two in (False, True) for lo in PR.EMITTERS for up in (PR.EMITTERS if two else (None,))]
rng = np.random.default_rng(11); n = int(sys.argv[1]) if len(sys.argv) > 1 else 16
ones, twos = [c for c in cells if not c[5]], [c for c in cells if c[5]]
pick = [ones[i] for i in rng.choice(len(ones), n // 2, replace=False)] + [twos[i] for i in rng.choice(len(twos), n - n // 2, replace=False)]
for arm in ("right", "forecast", "sheltered"):
    rows = {"base": [], "head": []}; t0 = time.time()
    for i, c in enumerate(pick):
        wind = float(rng.choice([3., 5., 8.])); told = max(0.0, wind + float(rng.normal(0, 2.0))) if arm.startswith("f") else wind
        for tag, tree in (("base", N.B), ("head", N.H)):
            p, truth = params(tree, *c), params(N.H, *c)
            if arm.startswith("s"): truth = dataclasses.replace(truth, wind_sensitivity=truth.wind_sensitivity / 3)
            r = N.house_night(tree, p, truth, sky=lambda h: (wind, 0.0), told_sky=lambda h: (told, 0.0), noise=0.02, quantum=0.01, seed=i)
            rows[tag].append(r)
    for tag, R in rows.items():
        ad = [r for r in R if r.get("admit")]; b = np.array([r["bias"] for r in ad]) if ad else np.array([np.nan])
        moved = np.array([r["weight"] * r["bias"] for r in ad]) if ad else np.array([np.nan])
        why = {}
        for r in R:
            if "bias" not in r: why[r["reason"][:44]] = why.get(r["reason"][:44], 0) + 1
        print(f"{arm:9s} {tag}: nights {len(R)} finished {sum('bias' in r for r in R)} adopted {len(ad)} over10% {int(np.sum(np.abs(b) > .10)) if ad else 0} "
              f"median {np.nanmedian(b)*100:+.1f} % worst {(b[np.nanargmax(np.abs(b))] if ad else np.nan)*100:+.1f} % scale moved wrong by at most {np.nanmax(np.abs(moved))*100 if ad else np.nan:.1f} % peak {max(r.get('peak') or 0 for r in R):.2f} K not finished {why}", flush=True)
    print(f"  {time.time() - t0:.0f} s", flush=True)
