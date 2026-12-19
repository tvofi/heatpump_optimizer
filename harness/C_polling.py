"""D10 group C: appropriate-polling and parallel-updates.

Metric 1 (appropriate-polling): number of config/options flow fields
(config_flow._OPTION_FIELDS, every field the flow presents) whose value, set
on the entry's options, changes the DataUpdateCoordinator.update_interval of a
real HeatPumpOptimizerCoordinator (key: coord.update_interval). The rule:
"The interval is a choice you make as the developer ... It is not a field in
the config flow." Also prints update_interval at default and the field's range.
Metric 2 (parallel-updates): platform modules in const.PLATFORMS lacking a
module-level PARALLEL_UPDATES (AST over each production module file).
Metric 3: every async_track_time_interval / update_interval site with its period.
Run: PYTHONPATH=tests/hastub python3 <this file>   (from WT root)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import sys, ast, logging, pathlib, re
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow, const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
PKG = pathlib.Path("custom_components/heatpump_optimizer")

def interval(options):
    entry = FakeEntry(data={}); entry.options = options
    return HeatPumpOptimizerCoordinator(FakeHass(), entry).update_interval

base = interval({})
print("default update_interval:", base)
movers = []
for f in config_flow._OPTION_FIELDS:
    key = f.key if hasattr(f, "key") else f[1]
    for probe in (10, 15, 60, 120):
        try:
            got = interval({key: probe})
        except Exception:
            continue
        if got != base:
            movers.append((key, probe, got)); break
print("fields moving update_interval:", movers)
print("RESULT option_fields_examined=%d" % len(config_flow._OPTION_FIELDS))
print("RESULT flow_fields_setting_update_interval=%d" % len(movers))
print("RESULT default_update_interval_s=%d" % base.total_seconds())

missing = []
for p in const.PLATFORMS:
    name = str(getattr(p, "value", p))
    path = PKG / f"{name}.py"
    tree = ast.parse(path.read_text())
    vals = [ast.unparse(n.value) for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))
            and any(getattr(t, "id", None) == "PARALLEL_UPDATES" for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
    print(f"platform {name}: PARALLEL_UPDATES={vals}")
    if not vals: missing.append(name)
print("RESULT platforms=%d" % len(const.PLATFORMS))
print("RESULT platforms_missing_parallel_updates=%d" % len(missing))

sites = 0
for f in sorted(PKG.glob("*.py")):
    for i, line in enumerate(f.read_text().splitlines(), 1):
        if re.search(r"async_track_time_interval\(|update_interval=|SCAN_INTERVAL\s*=", line):
            sites += 1; print(f"  interval site {f.name}:{i}: {line.strip()[:110]}")
print("RESULT interval_sites=%d" % sites)
