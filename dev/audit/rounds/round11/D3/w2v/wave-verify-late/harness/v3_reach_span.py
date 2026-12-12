#!/usr/bin/env python3
"""V3 reach (verifier D3-w2v): whether the span==0 tie of wood_share (2906) / _wood_share_vec (2946) is reached by a
production caller on realistic inputs. Outdoor 25 C >= the valve target (comfort_ceiling 23) makes
mixing_valve.flow_setpoint return the target exactly; the upper zone reads exactly 23.0, so floor_temp == flow_set.
Drives thermal_model._valve_two_zone_delivery (two tanks, wood tank cold at 18 C, HP tank 40 C) with the on-disk
mutant of each key, and the batched ThermalModel path is not driven here.
Command: OPENBLAS_NUM_THREADS=1 python3 harness/v3_reach_span.py <tree>
RESULT lines: per arm the returned tuple or the exception."""
import os, shutil, subprocess, sys, tempfile, json, pathlib
tree = pathlib.Path(sys.argv[1]); tmp = pathlib.Path(tempfile.mkdtemp())
CODE = r'''
import sys, warnings; warnings.simplefilter("ignore"); sys.path[:0]=[sys.argv[1], sys.argv[2]+"/tests/hastub"]
from custom_components.heatpump_optimizer import thermal_model as tm
p = tm.ThermalParameters(comfort_ceiling=23.0, wood_tank_configured=True)
for tu, label in ((23.0, "tie_zone_at_target"), (22.9, "null_zone_below_target")):
    st = tm.ThermalState(upper_floor_temperature=tu, slab_temperature=24.0, buffer_tank_temperature=40.0, wood_tank_temperature=18.0)
    try: r = tm._valve_two_zone_delivery(p, st, 2.0, 0.0, 0.1, None, 25.0, 0.2, 0.25, True)
    except Exception as e: r = "EXC " + type(e).__name__
    print("RESULT", label, r)
'''
for arm, key in (("baseline", None), ("6fa8436f09ad7e06", 2906)):
    root = tmp / arm; shutil.copytree(tree / "custom_components", root / "custom_components")
    if key:
        m = json.load(open(tree / f"dev/audit/rounds/round11/D3/s1/state/results/complete/{arm}.json"))["mutant"]
        f = root / m["file"]; L = f.read_text().split("\n"); assert L[m["line"]-1] == m["old"]; L[m["line"]-1] = m["new"]; f.write_text("\n".join(L))
    out = subprocess.run([sys.executable, "-I", "-c", CODE, str(root), str(tree)], capture_output=True, text=True, env=dict(os.environ, OPENBLAS_NUM_THREADS="1"))
    print("ARM", arm); print(out.stdout + out.stderr[-500:])
shutil.rmtree(tmp)
