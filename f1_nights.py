"""One zone, its own wind and rain sensitivity: whole nights, base and head."""
import nights as N
E = N.E
for name, kw in {"1z rad C=5": dict(lower_floor_emitter=E.EMITTER_RADIATORS, room_thermal_mass=5.0), "1z rad C=10": dict(lower_floor_emitter=E.EMITTER_RADIATORS), "1z slab": {}}.items():
    for sens in (0.0, 0.1):
        for sky in ((8.0, 0.0), (10.0, 2.0)):
            k = dict(kw, wind_sensitivity=sens, rain_heat_loss_multiplier=1.15 if sens else 1.0)
            print(name, "sensitivity", sens, "sky", sky, flush=True)
            for t, v in N.both(told_kw=k, sky=lambda h: sky).items(): print("   ", N.line(t, v), flush=True)
