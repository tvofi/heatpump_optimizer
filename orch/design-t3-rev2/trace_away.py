import json
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

WT = Path("/Users/timmalmstrom/hpo-orch/r10s6/orch-scratch/design-t3-rev2/wt")
for p in (WT / "tests" / "hastub", WT / "tests", WT / "custom_components", WT / "tools" / "replay"):
    sys.path.insert(0, str(p))

import replay  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel  # noqa: E402

counts = {}
cpu_ms = {}
log = sys.__stdout__


def wrap(obj, name, label=None):
    lbl = label or name
    real = getattr(obj, name)

    def fn(*a, **k):
        t0 = time.process_time()
        res = real(*a, **k)
        dt = (time.process_time() - t0) * 1000.0
        counts[lbl] = counts.get(lbl, 0) + 1
        cpu_ms[lbl] = cpu_ms.get(lbl, 0.0) + dt
        return res

    setattr(obj, name, fn)
    return real


wrap(om.HeatPumpOptimizer, "optimize")
wrap(om.HeatPumpOptimizer, "_optimize_with_dhw")
wrap(om.HeatPumpOptimizer, "_solve_space")
wrap(om.HeatPumpOptimizer, "_co_optimize")
wrap(om, "_relaxed_plans")
wrap(om, "_commit_runs")
wrap(om, "_published_walk")
wrap(om, "_avoid_priced_switches")
wrap(om, "_dhw_build")
wrap(om, "_hot_water_better")
wrap(om, "_lowest_arm")
wrap(DhwPlanner, "_dhw_coil_wood_forecast")
wrap(ThermalModel, "simulate_trajectory_with_dhw")

real_pw = om._published_walk


def trace_pw(*a, **k):
    arm, wood = a[7], a[8]
    print(f"  _published_walk arm={arm} wood={'yes' if wood is not None else 'no'}", file=log, flush=True)
    return real_pw(*a, **k)


om._published_walk = trace_pw

real_co = om.HeatPumpOptimizer._co_optimize


def trace_co(self, h, **kw):
    arm = kw["solve_space"].keywords.get("arm")
    res = real_co(self, h, **kw)
    adopted = res[1] is not kw["dhw_power"]
    print(f"  _co_optimize arm={arm} adopted={adopted}", file=log, flush=True)
    return res


om.HeatPumpOptimizer._co_optimize = trace_co

real_ss = om.HeatPumpOptimizer._solve_space


def trace_ss(self, dhw_plan, warm_start, h, p_max, init_base, obj, objb, arm="_both", first=None):
    t0 = time.process_time()
    out = real_ss(self, dhw_plan, warm_start, h, p_max, init_base, obj, objb, arm, first)
    dt = (time.process_time() - t0) * 1000.0
    print(
        f"  _solve_space arm={arm} warm={warm_start is not None} first={None if first is None else len(first)} "
        f"start_price={self.config.start_price:.4f} priced_stops={om._priced_stops(self)} dt={dt:.1f}ms",
        file=log,
        flush=True,
    )
    return out


om.HeatPumpOptimizer._solve_space = trace_ss

src = json.loads((WT / "tests" / "replay" / "owner-2026-10-30-away.json").read_text())
start = datetime.fromisoformat(src["window"]["start"])
src["window"]["end"] = (start + timedelta(minutes=60)).isoformat()

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "away_4cycles.json"
    path.write_text(json.dumps(src))
    res = replay.run_fixture(path, None)

print("Cycles:", res["cycles"], "Seconds:", res["seconds"], "Cost:", res["cost"], file=log)
print("Errors:", res["results"], file=log)
print("Counts:", json.dumps(counts, indent=2), file=log)
print("Cumulative CPU ms:", json.dumps({k: round(v, 2) for k, v in cpu_ms.items()}, indent=2), file=log)
