"""D12-k1: sensor-advisor rows for plant features the config omits.

Metric: phantom_rows = rows topology.rank_sensor_advisor returns whose slot's
  subject is a feature the config lacks (lower_floor_temp_entity with
  two_zone_from_config False; dhw_temp_entity with dhw_enabled_from_config False),
  summed over the level cells of a small feature grid (count key: the returned
  rows' "key" field, as the production seam delivers it).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/advisor.py [--gate]
Expected: phantom_rows=6 (baseline), 0 under --gate (perturbation: the
  candidate list filtered by the two feature answers). Null control: the
  two-zone+DHW cells contribute 0 by construction of the metric; their rows
  are printed.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: CCR cloud container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time
sys.path.insert(0, "tests")
import harness  # noqa: F401  (stub path set-up)
from heatpump_optimizer import topology, const
from heatpump_optimizer.thermal_model import two_zone_from_config, dhw_enabled_from_config

GATE = {const.CONF_LOWER_FLOOR_TEMP_ENTITY: two_zone_from_config,
        const.CONF_DHW_TEMP_ENTITY: dhw_enabled_from_config}
if "--gate" in sys.argv:
    real = topology.rank_sensor_advisor
    base = topology._ADVISOR_CANDIDATES

    def gated(config, *a, **k):
        topology._ADVISOR_CANDIDATES = tuple(c for c in base if c not in GATE or GATE[c](config))
        try:
            return real(config, *a, **k)
        finally:
            topology._ADVISOR_CANDIDATES = base
    topology.rank_sensor_advisor = gated

BASE = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
ZONE = {const.CONF_TWO_ZONE_MODE: "on"}
DHW = {const.CONF_DHW_TANK_VOLUME: 200.0}
CELLS = {
    "minimal": {}, "dhw": DHW, "two_zone": ZONE, "two_zone_dhw": {**ZONE, **DHW},
    "wood": {const.CONF_WOOD_FURNACE_ENABLED: True}, "pv": {const.CONF_PV_ENABLED: True, "pv_peak_kw": 8.0},
    "onoff": {const.CONF_COMPRESSOR_MODULATION: "on_off"},
}
t0p, t0t = time.process_time(), time.thread_time()
phantom = 0
for name, extra in CELLS.items():
    cfg = {**BASE, **extra}
    adv = topology.rank_sensor_advisor(cfg)
    rows = (adv or {}).get("candidates", [])
    keys = [r.get("key") if isinstance(r, dict) else getattr(r, "key", None) for r in rows]
    bad = [k for k in keys if k in GATE and not GATE[k](cfg)]
    phantom += len(bad)
    print(f"CELL {name}\trows={keys}\tphantom={bad}")
pc, tc = time.process_time() - t0p, time.thread_time() - t0t
print(f"RESULT phantom_rows={phantom} count")
print(f"RESULT thread_factor={pc / tc if tc else 0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')), "0"))
