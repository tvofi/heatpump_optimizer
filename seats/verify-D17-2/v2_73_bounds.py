"""V2 of D17-s3-73. Metrics: (a) over every number selector of services.yaml, values the form can send (min, max) that the service's schema refuses,
and selectors narrower than the schema; (b) the stored buffer rate for the form's documented example and its min and max, per tank volume;
(c) whether set_thermal_parameters says anything when it clips. Baseline 9b111749."""
from common import *  # noqa: F403
import yaml
import voluptuous as vol


async def forms():
    fresh(); r = await Rig(price=lambda t: .8).start(); doc = yaml.safe_load(open("custom_components/heatpump_optimizer/services.yaml")); svc = r.hass.services
    sch = getattr(svc, "schemas", None) or getattr(svc, "_schemas", None); from heatpump_optimizer import services as S
    names = {k: v for k, v in vars(S).items() if k.startswith("SERVICE_SCHEMA") and isinstance(v, vol.Schema)}
    fields = {}
    for s in names.values():
        if isinstance(s.schema, dict):
            for k, v in s.schema.items(): fields.setdefault(str(k), []).append(v)
    tot = refused = narrow = miss = 0; bad = []
    for sn, sd in doc.items():
        for f, fd in ((sd or {}).get("fields") or {}).items():
            n = ((fd or {}).get("selector") or {}).get("number")
            if not isinstance(n, dict) or "min" not in n: continue
            vs = fields.get(f)
            if not vs: miss += 1; continue
            tot += 1
            def ok(x):
                for v in vs:
                    try: vol.Schema(v)(x); return True
                    except vol.Invalid: pass
                return False
            if not (ok(n["min"]) and ok(n["max"])): refused += 1; bad.append((sn, f, "refused"))
            if ok(n["max"] * 1.01 + .01) or ok(n["min"] - .01): narrow += 1; bad.append((sn, f, n["min"], n["max"]))
    res("number_selectors", tot, "count"); res("not_matched", miss, "count"); res("form_values_refused", refused, "count"); res("selectors_narrower_than_schema", narrow, "count"); print("  ", bad)


async def clip():
    doc = yaml.safe_load(open("custom_components/heatpump_optimizer/services.yaml"))["set_thermal_parameters"]["fields"]["buffer_cooling_rate"]; print("  ", doc); n = doc["selector"]["number"]; hit = 0
    for vol_l in (35.0, 100.0, 300.0, 750.0):
        for v in (n["min"], float(doc.get("example", 6.0)), n["max"]):
            fresh(); r = await Rig({"buffer_tank_volume": vol_l}, price=lambda t: .8).start(solve=False); e = await r.refused("set_thermal_parameters", {"buffer_cooling_rate": v}); got = r.c._learned.buffer_cooling_rate; hit += abs(got - v) > 1e-6
            print(f"  tank {vol_l:.0f} L: asked {v} -> refused {e}, stored {got:.3f}")
    res("values_silently_changed_of_12", hit, "count")
go({"forms": forms, "clip": clip})
