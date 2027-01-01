"""The band-contradiction notices a user sees say the plan runs "in permanent slight violation of a band it can never satisfy"."""
import importlib.util
from pathlib import Path
import probelib
from probelib import check
VAR = {"translations/fi.json#6fd6309356.1": ("min_above_target", (("min_temperature", 22.0), ("target_temperature", 21.0))),
       "translations/fi.json#6fd6309356.2": ("max_below_target", (("target_temperature", 24.0),)),
       "translations/fi.json#6fd6309356.3": ("day_outside_band", (("comfort_temp_day", 24.0),)),
       "translations/fi.json#6fd6309356.4": ("night_outside_band", (("comfort_temp_night", 24.0), ("comfort_temp_day", 24.0)))}
RIG = {}


def rig():
    if not RIG:
        n = len(probelib.CHECKS)
        s = importlib.util.spec_from_file_location("s10_rig", Path(__file__).with_name("s10.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        del probelib.CHECKS[n:]; RIG["m"] = m
    return RIG["m"]


def steps_outside(items):
    runs, found = rig().band(items); return [o for _ok, o, _n in runs], [n for _ok, _o, n in runs], found


for uid, (variant, items) in VAR.items():
    def violated(variant=variant, items=items):
        out, n, found = steps_outside(items)
        print(variant, "steps outside the band", out, "of", n, "variants", found)
        assert variant in found, found
        return all(out)   # a band never satisfied is broken in every profile
    check(uid, f"{variant}: the plan is outside the band at some step in both price and weather profiles", violated)


def dip(weight, prices, weather):
    s = importlib.util.spec_from_file_location("findings_rig", Path(__file__).parents[1] / "findings.py"); src = Path(s.origin).read_text(encoding="utf-8")
    ns = {"__file__": s.origin, "__name__": "rig"}; exec(compile(src.rsplit("\nmain()", 1)[0], s.origin, "exec"), ns)
    return ns["shortfall"](weight, prices, weather)


check("translations/fi.json#42605df26a", "weight 20 behaves almost like a thermostat: the plan stays within 1 K of the comfort temperature in a cold spell with extreme prices",
      lambda: dip(20, "winter_extreme", "winter_cold") <= 1.0)
