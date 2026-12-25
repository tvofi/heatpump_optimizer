"""Does the same house, asked twice, get the same plan?

why.py TREE ROW-START VARIANT   every combi row whose name starts so, solved nine times in one process: three times with nothing changed, once with
every descent slowed by 30 ms (a clock would cut it short), once with the repair's evaluation limit lifted, then the three small changes the spread
probe makes (prices a millionth up, a millionth down, start temperatures a millikelvin up), then once more with nothing changed.
Per solve: the objective and the missed hot water to every digit, evaluations, descents by stop reason, limit hits, seconds, and a digest of the plan.
"""
import collections
import hashlib
import os
import platform
import sys
import time

TREE, ROW, VARIANT = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "spread.py")).read()
sys.argv = ["spread.py", "run", TREE, os.path.join(HERE, "coil.json"), os.devnull, "0/1"]
a, b = src.index("TREE, ROWS, OUT, PART = "), src.index('k, n = map(int, PART.split("/"))')
head = "import glob\nimport json\nimport os\nimport sys\nimport time\n"
exec(compile(head + src[a:b], "spread.py", "exec"))
from heatpump_optimizer import dhw_charges as DC  # noqa: E402

stops, hits, slow = collections.Counter(), [0], [0.0]
real_run, real_work = O._lbfgsb_run, DC.CAP_REPAIR_WORK


def counted(*args, **kw):
    if slow[0]:
        time.sleep(slow[0])
    res = real_run(*args, **kw)
    message = getattr(res, "message", "")
    stops[(message.decode() if isinstance(message, bytes) else str(message))[:60]] += 1
    return res


class Limit(float):
    def __le__(self, spent):  # ``spent >= limit``
        hit = float.__le__(self, spent)
        hits[0] += bool(hit)
        return hit


class Work(float):
    def __mul__(self, first):
        return Limit(float(self) * first)


O._lbfgsb_run = counted
if VARIANT == "default":
    info = [(d.get("internal_api"), d.get("version"), d.get("architecture"), d.get("num_threads")) for d in O._blas_threads.info()] if O._blas_threads else "no threadpoolctl"
    print("WHY machine", platform.platform(), platform.processor(), "python", platform.python_version(), "numpy", np.__version__, "blas", info)
RUNS = [("same 1", {}), ("same 2", {}), ("same 3", {}), ("slowed", {"slow": 0.03}), ("limit lifted", {"work": float("inf")}),
        ("price +1e-6", {"px": 1.000001}), ("price -1e-6", {"px": 0.999999}), ("start +1 mK", {"warm": True}), ("same 4", {})]
for name, (params, cfg, state, px, ot, wi, ra, so), more, start in combi_rows():
    if not name.startswith(ROW):
        continue
    for label, how in RUNS[: int(os.environ.get("RUNS", len(RUNS)))]:
        stops.clear()
        hits[0], slow[0], DC.CAP_REPAIR_WORK = 0, how.get("slow", 0.0), Work(how.get("work", real_work))
        o = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg)
        t = time.monotonic()
        r = o.optimize(inputs=solve_inputs(initial_state=warmer(state) if how.get("warm") else state, prices=px * how.get("px", 1.0), outdoor_temps=ot,
                                           wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start, **more))
        t = time.monotonic() - t
        plan = np.concatenate([np.asarray(r.power_schedule, dtype=float), np.asarray(r.dhw_power_schedule, dtype=float)])
        print(f"WHY {name} | {VARIANT} | {label} | obj {float(r.objective_value)!r} miss {float(r.dhw_breach_cost)!r} | evals {o._evaluations} | limit hits {hits[0]} | "
              f"{t:.1f} s | plan {hashlib.sha256(plan.tobytes()).hexdigest()[:12]} rounded {hashlib.sha256((np.round(plan, 3) + 0.0).tobytes()).hexdigest()[:12]} | {dict(stops)}", flush=True)
