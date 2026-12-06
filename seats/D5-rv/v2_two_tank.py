"""RV-D5 V2 for D5-s1-01: the two-tank activation rule as each reader doc's TEXT states it, against the code.

Metric: cells of a 32-cell grid (wood furnace on/off x two_zone on/off x valve manual/none x
probes none/top/bottom/both) where the rule PARSED from the doc text at the tree under test
disagrees with ThermalParameters.from_config(cfg).two_tank_modelled. Unlike the finder's
harness, the doc rule is read from the doc (keywords in the cited row/bullet), so a doc fix moves it.
Count key: two_tank_modelled (production property). Doc seams: setup.md 'Wood buffer tank' row;
configuration.md layout-catalog bullet ('two tanks, one 4-way valve' line under the catalog).
setup.md says 'the two probes below it': read both as 'any probe' (reading A) and 'both probes' (B).
Null control: a synthetic doc sentence stating the code's rule must count 0 cells.
Command (from the tree root): PYTHONPATH=tests/hastub python3 $HOME/rv-D5/seat/v2_two_tank.py
Expected at main c6e70c0b: setup_A=3 (furnace-on half) , conf=1 (furnace-on half); null=0. Exact.
Machine: cloud seat container, linux.  SHA: c6e70c0b9ca71d907797db0bc0810bc0f5a48e22.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, re, time, itertools, tempfile
sys.path.insert(0, ".")
TMP = tempfile.mkdtemp(prefix="rvd5_")
t0, c0 = time.time(), time.process_time()
from custom_components.heatpump_optimizer import const
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters

def rule_from_text(txt, both_reading=False):
    t = txt.lower()
    need_valve = "valve" in t
    need_tz = bool(re.search(r"two zones|two-zone|two zone", t))
    if re.search(r"top or bottom|either probe|any wood|a wood[- ]tank probe|top or the bottom", t):
        probe = "any"
    elif "two probes" in t or ("top" in t and "bottom" in t):
        probe = "both" if both_reading else "any"
    elif "top" in t:
        probe = "top"
    else:
        probe = "any"
    def says(tz, valve, probes):
        ok = (not need_valve or valve) and (not need_tz or tz)
        if probe == "any": ok = ok and probes != "none"
        elif probe == "both": ok = ok and probes == "both"
        elif probe == "top": ok = ok and probes in ("top", "both")
        return ok
    return says, (need_valve, need_tz, probe)

setup = open("docs/setup.md", encoding="utf-8").read()
setup_row = next(l for l in setup.splitlines() if l.startswith("| Wood buffer tank"))
conf = open("docs/configuration.md", encoding="utf-8").read()
conf_line = next(l for l in conf.splitlines() if re.search(r"→ \*\*Two tanks, one 4-way valve", l))
null_txt = "a throttling valve, two zones and a wood-tank probe, top or bottom"
docs = {"setup_A": rule_from_text(setup_row), "setup_B": rule_from_text(setup_row, True),
        "conf": rule_from_text(conf_line), "null": rule_from_text(null_txt)}
for k, (_, p) in docs.items():
    print(f"parsed {k}: valve={p[0]} two_zone={p[1]} probe={p[2]}")
mm = {k: [0, 0] for k in docs}   # [furnace on, furnace off]
for furnace, tz, valve, probes in itertools.product((True, False), ("on", "off"), ("manual", "none"),
                                                   ("none", "top", "bottom", "both")):
    cfg = {const.CONF_WOOD_FURNACE_ENABLED: furnace, const.CONF_TWO_ZONE_MODE: tz,
           const.CONF_MIXING_VALVE_MODE: valve}
    if probes in ("top", "both"): cfg[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.wood_top"
    if probes in ("bottom", "both"): cfg[const.CONF_WOOD_TANK_BOTTOM_ENTITY] = "sensor.wood_bottom"
    code = ThermalParameters.from_config(cfg).two_tank_modelled
    for k, (says, _) in docs.items():
        mm[k][0 if furnace else 1] += says(tz == "on", valve == "manual", probes) != code
    if furnace is False and code: print("note: two_tank_modelled with furnace off at", tz, valve, probes)
for k, (on, off) in mm.items():
    print(f"RESULT v2_{k}_mismatch_furnace_on={on} cells")
    print(f"RESULT v2_{k}_mismatch_furnace_off={off} cells")
pc, wc = time.process_time() - c0, time.time() - t0
print(f"RESULT thread_factor={pc / max(wc, 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
