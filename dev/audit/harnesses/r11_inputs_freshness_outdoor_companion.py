"""PR #3930's companion to dev/audit/rounds/round11/D17/s2/outdoor_sensor.py (D17-s2-02).

The same arms as the round harness, with the outdoor option set directly on the
walked entry data, because the rig's expert walk no longer assigns it. Three
live outdoor readings (-25, -3 and 10 degC) each run one cycle. The metric is
the spread of the planned outdoor temperature at step 0, the current hour that
``plan_step.hold_current_hour`` plans at the live reading, and at step 4, a
forecast hour the reading must not move. The ``unset_`` arms, with no outdoor
entity configured, are the null control: their spread is 0 at both steps.

This is the reviewer's revision of the fixer's out-of-tree probe (sha1
594947b9, not kept); both print the same RESULT lines.

Run from a checkout root:
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py
Recorded on review/3930 (evidence/ports_base_head.txt, commit 013ac5ca4d):
  at the merge base b34a7a2386: step0_outdoor_spread_K=0.000, step4_outdoor_spread_K=0.000;
  at the PR head: step0_outdoor_spread_K=35.000, step4_outdoor_spread_K=0.000;
  the unset_ arms read 0.000 in both trees.
"""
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
