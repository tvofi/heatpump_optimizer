"""Reviewer's companion to D17/s2/outdoor_sensor.py: the same arms, with the
outdoor option set directly on the walked entry data (the rig's expert walk no
longer assigns it). Run from a checkout root with PYTHONPATH=tests/hastub."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round11/D17/s2"))
import rig
from heatpump_optimizer import const
R = ("-25.0", "-3.0", "10.0")
def arm(reading, unset=False):
    d = dict(rig.walk("expert"))
    if unset: d.pop(const.CONF_OUTDOOR_TEMP_ENTITY, None)
    else: d[const.CONF_OUTDOOR_TEMP_ENTITY] = "sensor.outdoor"
    _, _, c = rig.build(d, states={"sensor.outdoor": reading})
    _, res, _ = rig.cycle(c)
    return res.outdoor_temps[0], res.outdoor_temps[4]
for unset in (False, True):
    rows = [arm(r, unset) for r in R]
    tag = "unset_" if unset else ""
    sp = lambda i: max(x[i] for x in rows) - min(x[i] for x in rows)
    print("rows", tag, rows)
    print(f"RESULT {tag}step0_outdoor_spread_K={sp(0):.3f}")
    print(f"RESULT {tag}step4_outdoor_spread_K={sp(1):.3f}")
