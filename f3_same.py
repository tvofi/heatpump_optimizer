"""The slab pair a house without groups is given, old reading (emitters.slabs) against new (the zones), over many houses."""
import itertools, random
import nights as N
S, E, K = N.H["sysid"], N.H["emitters"], N.E
P = N.H["thermal_model"].ThermalParameters
old = lambda p: (float(sum(s.mass for s in E.slabs(p))), float(sum(s.transfer for s in E.slabs(p))))
rng = random.Random(3); bad = []; n = 0
kinds = [None, "radiators", "floor_heating"] + [v for k, v in vars(K).items() if k.startswith("EMITTER_") and isinstance(v, str)]
for two in (False, True):
    for up, low in itertools.product(dict.fromkeys(kinds), dict.fromkeys(kinds)):
        for _ in range(3):
            kw = dict(two_zone_enabled=two, slab_thermal_mass=rng.uniform(1, 12), slab_heat_transfer=rng.uniform(.2, 2.0))
            if up is not None: kw["upper_floor_emitter"] = up
            if low is not None: kw["lower_floor_emitter"] = low
            try: p = P(**kw)
            except Exception as err: continue
            a, b = old(p), S.declared_slab(p); n += 1
            if max(abs(x - y) for x, y in zip(a, b)) > 0: bad.append((two, up, low, a, b))
print("houses", n, "differ", len(bad)); [print(x) for x in bad[:8]]
