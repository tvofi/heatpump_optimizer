"""The smallest changes this review names, on the same homes: no home is told an untrue or a double row."""
import harness, runpy, os
ns = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "i1.py")); c, R = ns["c"], ns["R"]
from heatpump_optimizer.thermal_model import learner_unmetered, probe_install
F = c.CONF_COMPRESSOR_FREQ_SENSOR
out = []
for r in R.INPUTS:
    if r.key == F: r = r._replace(helps=lambda h: learner_unmetered(h.config) is not None and learner_unmetered({**h.config, F: "x"}) is None)
    if r.key == c.CONF_POWER_ENTITY and r.gain == "little":
        was = r.helps
        out.append(r._replace(loses="No saving can be measured.", helps=lambda h, was=was: was(h) and probe_install(h.config).cop_measured(False)))
        r = r._replace(helps=lambda h, was=was: was(h) and not probe_install(h.config).cop_measured(False))
    out.append(r)
R.INPUTS = tuple(out)
def missing(cfg):
    seen = {}
    for r in R.missing(cfg): seen.setdefault(r.key, r)
    return list(seen.values())
for n, cfg in ns["homes"].items(): print(f"{n:48}", [(r.gain, r.key.replace("_entity", "")) + ((r.loses,) if r.gain == "little" else ()) for r in missing(cfg)])
