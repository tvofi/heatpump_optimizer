"""D17 r12 k2 (d_): the config flow's `zones` step and its twelve fields, end to end.

Metric (one line): per field, max |delta| of the solved plan (space power,
room/upper/lower trajectories, solar gain, buffer trajectory) between the entry
the REAL config flow creates with the field at its default and with it changed,
in each two-zone state the page offers (tick on / tick off).
Count key: coordinator._optimization_result after one real `_async_update_data`
(production `optimizer.HeatPumpOptimizer.optimize`, solve forced in-process).
Null control: the same arm solved twice (`null_delta` must be 0.0).

Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/d_zones.py
Expected: `RESULT null_delta=0.0`; per zone field `on_delta>0` and `off_delta=0`
(docs: Off -> "modelled as one zone whatever the fields say"); per solar field
the solar gain moves in both states; buffer stored as a store only with a
throttling valve and >= 100 L; `RESULT zones_fields_ok=13/13` (12 + restart).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (Linux sandbox).
Perturbation: `--perturb` swaps thermal_model.two_zone_from_config to always
True (in memory) -> every `ok_<zone field>` reads 0 (off_delta > 0).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d_rig as R  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

SERIES = ("power_schedule", "room_temp_trajectory", "upper_temp_trajectory",
          "lower_temp_trajectory", "solar_gain_trajectory", "buffer_temp_trajectory")

ZONE_FIELDS = {
    const.CONF_UPPER_FLOOR_THERMAL_MASS: 6.0,
    const.CONF_LOWER_FLOOR_THERMAL_MASS: 16.0,
    const.CONF_UPPER_FLOOR_HEAT_LOSS: 0.16,
    const.CONF_LOWER_FLOOR_HEAT_LOSS: 0.14,
    const.CONF_INTER_ZONE_TRANSFER: 0.05,
    const.CONF_RADIATOR_POWER_FRACTION: 0.9,
    const.CONF_UPPER_FLOOR_AREA_RATIO: 0.2,
}
SOLAR_FIELDS = {
    const.CONF_WINDOW_AREA: 25.0,
    const.CONF_SOLAR_ORIENTATION_FACTOR: 1.0,
    const.CONF_SOLAR_HEAT_GAIN_COEFF: 0.3,
}


def plan(zones, seed=None):
    data, options = R.walk(zones, {const.CONF_DHW_ENABLED: False}, extra_seed=seed)
    coord, _reason, res = R.solve(data, options)
    return coord, res, data, options


def delta(a, b):
    worst = 0.0
    for name in SERIES:
        x, y = list(getattr(a, name) or []), list(getattr(b, name) or [])
        if len(x) != len(y):
            return float("inf")
        worst = max([worst] + [abs(p - q) for p, q in zip(x, y)])
    return round(worst, 6)


def main() -> None:
    ok = {}
    c_on, on, d_on, o_on = plan({"two_zone": True})
    c_off, off, _, _ = plan({"two_zone": False})
    _, off2, _, _ = plan({"two_zone": False})
    print(f"RESULT null_delta={delta(off, off2)} C|kW")
    print(f"RESULT base_on_two_zone_enabled={int(c_on._thermal_params.two_zone_enabled)}")
    print(f"RESULT base_off_two_zone_enabled={int(c_off._thermal_params.two_zone_enabled)}")
    ok["two_zone"] = (c_on._thermal_params.two_zone_enabled and not c_off._thermal_params.two_zone_enabled
                      and on.upper_temp_trajectory != on.lower_temp_trajectory
                      and off.upper_temp_trajectory == off.room_temp_trajectory == off.lower_temp_trajectory)

    for key, value in ZONE_FIELDS.items():
        _, a_on, _, _ = plan({"two_zone": True, key: value})
        _, a_off, _, _ = plan({"two_zone": False, key: value})
        d1, d0 = delta(on, a_on), delta(off, a_off)
        print(f"RESULT {key}_on_delta={d1} C|kW")
        print(f"RESULT {key}_off_delta={d0} C|kW")
        ok[key] = d1 > 1e-4 and d0 == 0.0

    for key, value in SOLAR_FIELDS.items():
        _, a_on, _, _ = plan({"two_zone": True, key: value})
        _, a_off, _, _ = plan({"two_zone": False, key: value})
        g = lambda r: round(sum(r.solar_gain_trajectory or [0.0]), 4)  # noqa: E731
        print(f"RESULT {key}_solar_on={g(on)}->{g(a_on)} kWh")
        print(f"RESULT {key}_solar_off={g(off)}->{g(a_off)} kWh")
        e = lambda r: round(sum(r.power_schedule) * 0.25, 4)  # noqa: E731
        print(f"RESULT {key}_power_off={e(off)}->{e(a_off)} kWh")
        ok[key] = g(a_on) != g(on) and g(a_off) != g(off) and g(on) > 0

    # buffer: a store only with a throttling valve and >= 100 L (strings.json zones.buffer_tank_volume).
    cells = {}
    for mode in ("none", "manual"):
        for vol in (95.0, 300.0):
            c, r, _, _ = plan({"two_zone": False, const.CONF_BUFFER_TANK_VOLUME: vol},
                              seed={const.CONF_MIXING_VALVE_MODE: mode})
            bt = list(r.buffer_temp_trajectory or [0.0])
            cells[(mode, vol)] = (c._thermal_params.buffer_is_store, max(bt) - min(bt), r)
            print(f"RESULT buffer_{mode}_{int(vol)}_is_store={int(c._thermal_params.buffer_is_store)}")
            print(f"RESULT buffer_{mode}_{int(vol)}_swing={round(max(bt) - min(bt), 3)} C")
    d_none = delta(cells[("none", 95.0)][2], cells[("none", 300.0)][2])
    print(f"RESULT buffer_none_95_vs_300_delta={d_none} C|kW")
    ok[const.CONF_BUFFER_TANK_VOLUME] = (
        cells[("manual", 300.0)][0] and not cells[("manual", 95.0)][0]
        and not cells[("none", 300.0)][0] and c_off._thermal_params.buffer_tank_volume == 35.0
    )

    # restart: a new coordinator on the stored entry plans the same.
    again = R.make_coord(d_on, o_on, entry_id=c_on.entry.entry_id)
    _, res2 = R.run_cycle(again)
    print(f"RESULT restart_delta={delta(on, res2)} C|kW")
    ok["restart"] = delta(on, res2) == 0.0

    for k, v in ok.items():
        print(f"RESULT ok_{k}={int(bool(v))}")
    print(f"RESULT zones_fields_ok={sum(map(bool, ok.values()))}/{len(ok)}")


if __name__ == "__main__":
    if "--perturb" in sys.argv:
        with mock.patch.object(tm, "two_zone_from_config", lambda config: True):
            main()
    else:
        main()
    R.tail_lines()
