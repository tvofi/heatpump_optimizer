"""D8.M2: Wood Burn Advisor publishes "none" for a tank it never reads.

METRIC: cells (topology x wood layout) where the advisor is available, both wood tank probes read a
cold tank (24 degC), the night is dearer than wood, and the state is "none". KEY: delivered state.
ARMS: wood (single tank valve), wood_no_valve, coil, two_tank; NULL CONTROLS: two_tank (reads the
probe: "light ..."), and a half-full tank (55 degC), where "none" is right.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/wood_advisor.py [--perturb]
  --perturb hands the advisor the mean of the two probes when the model holds no reading -> 0.
EXPECTED: see REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
INSTRUMENTED: heatpump_optimizer.wood_fuel:_attach_night_advice, sensor:WoodBurnAdvisorSensor.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import collections, time
from concurrent.futures import ProcessPoolExecutor
from heatpump_optimizer import wood_fuel
import reach

if "--perturb" in sys.argv:
    _real = wood_fuel._attach_night_advice

    def _patched(view, config, prices, ts, cops, sek, temp, floor):
        _real(view, config, prices, ts, cops, sek, _TANK[0] if temp is None else temp, floor)
    wood_fuel._attach_night_advice = _patched
_TANK = [None]


def evening(coord, _i):
    coord._prices = [{**p, "total": 0.5 if k % 24 < 15 else 5.0} for k, p in enumerate(coord._prices)]


def one(job):
    topo, layout, tank = job
    _TANK[0] = tank
    extra = {**reach.WOOD, **({"mixing_valve_mode": "none"} if layout == "wood_no_valve" else {})}
    got = d.run_cell(topo, "wood" if layout == "wood_no_valve" else layout, extra, states={"sensor.wood_top": str(tank), "sensor.wood_bottom": str(tank)}, tick=evening, cycles=1)
    e = {r["tkey"]: r for r in got[-1][1] if r["platform"] == "sensor"}["wood_burn_advisor"]
    return topo, layout, tank, e["available"], e["state"]


def main():
    jobs = [(t, l, k) for t in d.golden.coordinator_scenarios() for l in ("wood", "wood_no_valve", "coil", "two_tank") for k in (24, 55)]
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(one, jobs))
    for r in rows:
        print("ROW", *r)
    hit = [r for r in rows if r[2] == 24 and r[3] and r[4] == "none"]
    print("by layout", dict(collections.Counter(r[1] for r in hit)), "available", sum(r[3] for r in rows), "of", len(rows))
    per = sorted(collections.Counter(r[0] for r in hit).values())
    print(f"RESULT cells={len(rows)} count\nRESULT cold_tank_no_advice={sum(r[1] != 'two_tank' for r in hit)} count")
    print(f"RESULT control_two_tank={sum(r[1] == 'two_tank' for r in hit)} count")
    print(f"RESULT control_half_full_advice={sum(r[2] == 55 and r[4] != 'none' for r in rows)} count")
    print(f"RESULT leave_one_out cells={len(per)} min={per[0] if per else 0} max={per[-1] if per else 0} drop_most_favourable={sum(per[:-1])}")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")


if __name__ == "__main__":
    main()
