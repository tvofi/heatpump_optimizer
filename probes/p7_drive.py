"""The group's own checks and the pins of the functions it touched, alone and quick, against the production code of one tree.

    python3 p7_drive.py <tree with the tests> <tree with custom_components> [timings]

Prints one line per failing check, and DONE with the count that ran. The sections are cut out of the test files as they
stand, so what fails here fails there. Group: r13-one-engine-end."""
import logging
import os
import re
import sys
import time

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_n] = "1"
tests, prod = (os.path.abspath(x) for x in sys.argv[1:3])
sys.path[:0] = [os.path.join(tests, "tests"), os.path.join(tests, "tests/hastub"), os.path.join(prod, "custom_components")]
import heatpump_optimizer  # noqa: E402

assert heatpump_optimizer.__file__.startswith(prod), heatpump_optimizer.__file__
logging.disable(logging.CRITICAL)
from dataclasses import replace  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402
from heatpump_optimizer import const, optimizer as om  # noqa: E402

UTC = timezone.utc
ran, failed = 0, []


class R:
    @staticmethod
    def check(name, ok, detail=""):
        global ran
        ran += 1
        if not ok:
            failed.append(f"{name[:110]} | {str(detail)[:160]}")

    @staticmethod
    def section(name):
        pass


def cut(path, start, end):
    text = open(os.path.join(tests, "tests", path)).read()
    a = text.index(start)
    return text[a:text.index(end, a)] if end else text[a:]


def run(name, code, **names):
    begun = time.process_time()
    try:
        exec(compile(code, name, "exec"), {"R": R, "np": np, "replace": replace, "datetime": datetime, "UTC": UTC, "SimpleNamespace": SimpleNamespace, **names})
    except Exception as err:  # noqa: BLE001
        failed.append(f"{name}: RAISED {type(err).__name__}: {err}"[:300])
    if "timings" in sys.argv:
        print(f"  {name}: {time.process_time() - begun:.1f} s")


model = cut("features_model.py", 'R.section("R13-ONE-ENGINE-END', None)
rest = re.search(r'\nR\.section\("(?!R13-ONE-ENGINE-END)|\nsys\.exit|\nR\.(?:done|finish|summary|report)|\nraise SystemExit', model)
run("the group's section of features_model", model[:rest.start()] if rest else model)
run("the night of features_plan", cut("features_plan.py", "# A zone group's own minimum is its day's", "repr(_no_stored(16.9)),\n)\n") + "repr(_no_stored(16.9)),\n)\n", _DspCfg=om.OptimizationConfig, _no_const=const)
os.chdir(tests)
import guard_pins  # noqa: E402

for name in sorted(vars(guard_pins)):
    if not re.fullmatch(r"_r12_batch_\w*pins|_valve_batch_params_pins|_r13_one_engine_pins|_r13_step_kernel_pins|_r12_4952_tighten_c_small_pins|_r12_4952_optimizer_solve_pins|_brc_v1135_\w*pins", name):
        continue
    begun = time.process_time()
    try:
        got = getattr(guard_pins, name)()
    except Exception as err:  # noqa: BLE001
        failed.append(f"guard_pins.{name}: RAISED {type(err).__name__}: {err}"[:300])
        got = {}
    for check, ok in got.items():
        ran += 1
        if not ok:
            failed.append(f"guard_pins.{name}: {check}"[:200])
    if "timings" in sys.argv:
        print(f"  {name}: {len(got)} pins {time.process_time() - begun:.1f} s")
for line in failed:
    print("FAIL", line)
print("DONE", ran, "ran", len(failed), "failed")
