"""Run one test script and record which production lines it executes.

metric: set of custom_components/heatpump_optimizer (file, line) pairs executed at least once
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/linecov.py OUT.json tests/wear_script.py [args]
expected: OUT.json holds {file: [lines]}; exit status is the script's own
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import atexit, json, runpy, sys
out, script = sys.argv[1], sys.argv[2]
sys.argv = sys.argv[2:]
sys.path[0] = os.path.dirname(os.path.abspath(script))
hits, mon, pid = {}, sys.monitoring, os.getpid()
def line(code, no):
    f = code.co_filename
    if "custom_components/heatpump_optimizer/" in f:
        hits.setdefault(f.split("custom_components/heatpump_optimizer/")[1], set()).add(no)
    return mon.DISABLE
def dump():
    if os.getpid() == pid:
        json.dump({k: sorted(v) for k, v in hits.items()}, open(out, "w"))
mon.use_tool_id(mon.COVERAGE_ID, "linecov")
mon.register_callback(mon.COVERAGE_ID, mon.events.LINE, line)
mon.set_events(mon.COVERAGE_ID, mon.events.LINE)
atexit.register(dump)
runpy.run_path(script, run_name="__main__")
