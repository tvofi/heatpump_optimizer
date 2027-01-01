"""The combi-store message in each language, and the fire-credit promise on the heating-system page."""
import importlib.util, re
from pathlib import Path
from probelib import check
from custom_components.heatpump_optimizer import comfort_band, const as c

WANT = ["held", "tap", "minimum", "needed"]   # the cap, what it gives at the tap, the tap temperature asked for, the tank it takes
TEXTS = next(v for v in vars(comfort_band).values() if isinstance(v, dict) and set(v) >= {"en", "fi"} and "{held}" in str(v.get("fi")))
for lang, text in TEXTS.items():
    def order(text=text): return [x for x in re.findall(r"\{(\w+)\}", text)] == WANT
    line = next(i for i, l in enumerate(Path(comfort_band.__file__).read_text(encoding="utf-8").splitlines(), 1) if text[:60] in l)
    check(f"comfort_band.py:{line}", f"{lang}: the cap, the tap, the asked minimum and the tank needed each fill their own place", order)


def combi_hot_water_probe_credits():
    s = importlib.util.spec_from_file_location("s0_rig", Path(__file__).with_name("s0.py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return all(m.wood_credit({**m.COMBI, m.c.CONF_COMBI_STORE: k}, {m.c.CONF_DHW_TEMP_ENTITY: ("sensor.d", "40")})[0] > 0 for k in c.COMBI_STORE_MODES)


import probelib
_rig = combi_hot_water_probe_credits
def credits():
    n = len(probelib.CHECKS)
    try: return _rig()
    finally: del probelib.CHECKS[n:]
check("translations/fi.json#d6eb6095b8", "a combi tank whose hot water probe reads gives a fire its credit", credits)
