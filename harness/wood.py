"""Run from a work tree root, PYTHONPATH=tests/hastub. (1) the wood line of the setup text in every language; (2) where 3 kW of wood heat goes, per plant."""
import sys, inspect; sys.path.insert(0, ".")
from dataclasses import replace
from custom_components.heatpump_optimizer import topology as t, thermal_model as tm
base = replace(tm.ThermalParameters(), two_zone_enabled=False)
def setup(p, lang):
    kw = {"language": lang} if "language" in inspect.signature(t.describe_setup).parameters else {}
    cfg = {"external_heat_enabled": True, "wood_tank_temp_entity": "sensor.w", "wood_tank_volume": 750.0}
    s = t.describe_setup(cfg, lang); s["language"] = lang; s.setdefault("wood", {})["present"] = True; return s
print("render", inspect.signature(t.render_text_summary), "describe", inspect.signature(t.describe_setup))
for lang in ("en", "sv", "de", "fi", "nb", "da"):
    try:
        txt = t.render_text_summary(setup(base, lang)); i = [k for k, l in enumerate(txt.splitlines()) if "(m" in l.lower() or "(als" in l]
        print(lang, "|", [l.strip() for l in txt.splitlines() if any(w in l for w in ("(modell", "(als W", "(mallinn"))])
    except Exception as e: print(lang, "ERR", type(e).__name__, str(e)[:200])
print("wood heat 3 kW, pump off, 15 min, difference to the same step without it (K)")
st = tm.ThermalState(); fields = [f for f in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature", "slab_temperature", "buffer_tank_temperature") if hasattr(st, f)]
for tz in (False, True):
    for mode in ("none", "manual"):
        m = tm.ThermalModel(replace(tm.ThermalParameters(), two_zone_enabled=tz, mixing_valve_mode=mode))
        a, b = (m.simulate_step(tm.ThermalState(), 0.0, 0.0, external_heat_kw=k) for k in (0.0, 3.0))
        print("two zones" if tz else "one zone ", "valve" if mode == "manual" else "no valve", {f: round(getattr(b, f) - getattr(a, f), 4) for f in fields})
