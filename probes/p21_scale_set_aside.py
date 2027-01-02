"""P21: the learned COP scale is set aside by somebody else than the learner while the watch of its walk goes on: the nominal COP is corrected
in the options (the scale starts again at 1.0), or the weekly snapshot is put back. The pump delivers the heat asked; no heat reading.
Real coordinator, its stores, its reset and its fold. True scale: the pump's own COP over the nominal one entered.
args: <the pump's own COP> <nominal first entered> <comma list of nominals it is corrected to> [seeds] [stored: the first learned scale comes from v12.0.0's store]"""
import json, math, sys
from datetime import timedelta
sys.argv, ARGS = ["m6.py", "maximum", "0.8", "0", "0", "0"], sys.argv[1:]
import m6  # noqa: E402
from real_house import RealHouse  # noqa: E402
import heatpump_optimizer as pkg  # noqa: E402

NAME = pkg.__file__.split("/")[-4]
OWN, FIRST, SEEDS = float(ARGS[0]), float(ARGS[1]), int(ARGS[3]) if len(ARGS) > 3 else 2


def days(h, nominal, first, count, path):
    for d in range(first, first + count):
        for i in range(30):
            ask = m6.ask_of(h)
            h.cycle(m6.T0 + timedelta(days=d, minutes=30 * i), ask, ask * h.scale * nominal / OWN)
        if (d - first) % 5 == 4:
            path.append(round(h.scale, 3))


for corrected in (float(x) for x in ARGS[2].split(",")):
    for seed in range(1, SEEDS + 1):
        h, before, path = RealHouse(seed, 3.0, dhw_enabled=False, heat_pump_cop_nominal=FIRST), [], []
        if "stored" in ARGS:
            h.updated(OWN / FIRST)
        days(h, FIRST, 0, 30, before)
        was = h.state()
        h.restart(heat_pump_cop_nominal=corrected)
        loaded = round(h.scale, 3)
        days(h, corrected, 30, 40, path)
        print(NAME, f"own COP {OWN}, nominal {FIRST} entered (true scale {OWN / FIRST:.3f}), after 30 d [{was}]; corrected to {corrected} (true {OWN / corrected:.3f}), seed {seed}: "
              f"loaded {loaded}, each 5 days {path}; off by {abs(math.log(h.scale * corrected / OWN)):.3f} at the end; {h.state()}{m6.watch(h)}", flush=True)
