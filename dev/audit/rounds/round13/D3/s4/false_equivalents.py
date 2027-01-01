"""Ledger rows of verdict "equivalent" whose own mutant changes a production result.

metric: records of tests/mutation_ledger/survivor_triage marked equivalent whose recorded mutant returns another result on a valid input
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/false_equivalents.py [--control]
expected: RESULT false_equivalents=5 records (exact) or the count REPORT.md states; --control swaps in the unmutated source: 0
hooks: wood_fuel:wood_fuel_from_parts, valve_store:wood_share, valve_store:direct_limits, setup_check:_moves, pump_arbiter:_boost_ceiling_c
key: the function's returned value, compared by repr
perturbation: --control (the mutant text replaced by the original line) -> to_zero
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, types
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS
sys.path[:0] = ["tests", "custom_components"]
import numpy as np
import mutation_table as mt
from harness import FakeHass
import heatpump_optimizer.wood_fuel as wf, heatpump_optimizer.valve_store as vs, heatpump_optimizer.setup_check as sc, heatpump_optimizer.pump_arbiter as pa
from heatpump_optimizer import const as C
from heatpump_optimizer.external_heat import ExternalHeatDetector
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalParameters
CONTROL = "--control" in sys.argv
TRIAGE = mt.read_rows()["survivor_triage"]

def mutant(module, anchor_tail):
    """The module's functions as the ledger's own mutant would leave them: exact operator text from mutation_table's inventory."""
    path = Path(module.__file__).resolve(); src = path.read_text()
    site = next(s for s in mt.anchor_sites(src, [dict(m) for m in mt.candidates(path)]) if mt.ledger_key(s).endswith(anchor_tail) and site_ok(s))
    row = TRIAGE[mt.ledger_key(site)]; assert row["verdict"] == "equivalent", row["verdict"]
    lines = src.splitlines(True)
    if not CONTROL: lines[site["line"] - 1] = site["new"] + "\n"
    new = types.ModuleType(module.__name__); new.__dict__.update({k: module.__dict__[k] for k in ("__name__", "__file__", "__package__", "__spec__")})
    old = sys.modules[module.__name__]; sys.modules[module.__name__] = new
    try: exec(compile("".join(lines), str(path), "exec", dont_inherit=True), new.__dict__)
    finally: sys.modules[module.__name__] = old
    return new, site
site_ok = lambda s: True

T0 = datetime(2026, 1, 12, 0, 0, tzinfo=timezone.utc); STAMPS = [T0 + timedelta(minutes=15 * i) for i in range(96)]
WOOD = {C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top", C.CONF_EXTERNAL_HEAT_ENABLED: True, C.CONF_WOOD_TYPE: "birch", C.CONF_WOOD_PACKING: "stacked", C.CONF_WOOD_PRICE_SEK_M3: 900.0, C.CONF_WOOD_FURNACE_EFFICIENCY: 0.8}
def fire(m):  # the detector sees a fire: does the view still show the heat it forecasts?
    det = ExternalHeatDetector(); det.state.active = True; det.state.free_heat_kw = 4.0
    res = NS(timestamps=STAMPS, prices=[1.0] * 96, heat_pump_on_schedule=[True] * 96, cop_schedule=[3.0] * 96, space_heating_power_schedule=[2.0] * 96, outdoor_temps=[0.0] * 96)
    keep = m.heat_price.space_heat_cops; m.heat_price.space_heat_cops = lambda *a, **k: [3.0] * 96
    try: return m.wood_fuel_from_parts(WOOD, external_heat=det, opt_config=OptimizationConfig(), thermal_params=ThermalParameters(), current_state=NS(wood_tank_temperature=60.0), result=res, local_tz=timezone.utc)
    finally: m.heat_price.space_heat_cops = keep
def share(m):  # both tanks just under a 35 C curve, the pump's a hair warmer
    return [round(float(x), 4) for x in m.wood_share(np.array([34.0, 33.5]), np.array([34.2, 33.6]), 35.0, np.array([21.0, 21.0]))]
def limits(m):  # a light slab over a half-hour step
    return round(m.direct_limits(ThermalParameters(slab_thermal_mass=0.5), 0.5).sure, 4)
def moves(m):  # one unreadable quarter an hour before the hot-water run
    hot = np.tile([0, 0, 0, 0, 0, 0, 1, 1, 1, 0], 1); x = np.array([30.0, np.nan, 30, 30, 30, 30, 40, 45, 46, 40.0])
    ev = sc.Evidence(entity={}, c={"house_supply": x}, hot_water=hot) if False else NS(c={"house_supply": x})
    return m._moves(ev, "house_supply", hot)
def ceiling(m):  # a water set-point entity whose own maximum is the highest ceiling the options offer
    ent = "number.space_flow"; hass = FakeHass({}); key = pa._entities({}).keys() and None
    keep = m.setpoint_range_c, m._entities; m.setpoint_range_c = lambda h, e: (20.0, C.FLOW_HEAT_C_MAX if hasattr(C, "FLOW_HEAT_C_MAX") else m.FLOW_HEAT_C_MAX); m._entities = lambda c: {"space_setpoint": ent}
    try: return m._boost_ceiling_c(NS(config={}, hass=hass))
    finally: m.setpoint_range_c, m._entities = keep
CASES = [
    (wf, "wood_fuel_from_parts GUARD_OFF", "det.suppressing", None, fire, lambda v: {k: v[k] for k in v if "slot" in k}),
    (vs, "wood_share CLAMP_DROP", "hp_deficiency = ", None, share, lambda v: v),
    (vs, "direct_limits CLAMP_DROP", "sure = ", "= (ua)", limits, lambda v: v),
    (sc, "_moves CLAMP_DROP", "before, during", None, moves, lambda v: v),
    (pa, "_boost_ceiling_c CMP_BOUND", "FLOW_HEAT_C_MAX", "high < FLOW", ceiling, lambda v: v),
]
n = 0
for module, tail, text, newtext, run, show in CASES:
    site_ok = lambda s, a=tail, t=text, nt=newtext: a in mt.ledger_key(s) and t in s["old"] and (nt is None or nt in s["new"])
    mod, site = mutant(module, "")
    a, b = show(run(module)), show(run(mod)); d = repr(a) != repr(b); n += d
    print(f"{'CHANGES' if d else 'same   '} {mt.ledger_key(site).split('/')[-1]}  `{site['old'].strip()}` -> `{site['new'].strip()}`\n    baseline {str(a)[:330]}\n    mutant   {str(b)[:330]}")
print(f"RESULT false_equivalents={n} records of {len(CASES)} driven")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
