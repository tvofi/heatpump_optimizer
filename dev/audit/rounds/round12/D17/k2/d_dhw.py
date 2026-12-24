"""D17 r12 k2 (d_): the config flow's `dhw` step and its twelve fields, end to end.

Metric (one line): per field, the planned DHW quantity the documented effect names
(planned DHW kWh, tank-temperature min/max inside or outside the demand windows),
read from coordinator._optimization_result after one real `_async_update_data`
cycle on the entry the REAL config flow created (thermal -> zones -> dhw ->
weather_sensitivity -> setup_overview -> create_entry, answers through each
step's own schema), with the field at its default and at a changed value.
Count key: the solved plan's `dhw_power_schedule` / `dhw_temp_trajectory`
(production `optimizer.HeatPumpOptimizer.optimize` via the coordinator cycle).

Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/d_dhw.py
Expected: every `RESULT ok_<field>=1`; `RESULT dhw_fields_ok=13/13` (12 fields + restart).
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (Linux sandbox).
Perturbation: `--perturb` swaps ThermalParameters.from_config so dhw_min_temp is
pinned to the default (in memory) -> `ok_dhw_min_temperature` must read 0.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d_rig as R  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

PROBE = {const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}
SAT = datetime(2026, 1, 17, 4, 0, tzinfo=timezone.utc)


def _windows(spec):
    out = []
    for part in spec.split(","):
        part = part.strip().split()[-1]
        a, b = part.split("-")
        ha, ma = map(int, a.split(":"))
        hb, mb = map(int, b.split(":"))
        out.append((ha + ma / 60, hb + mb / 60))
    return out


def arm(dhw=None, *, enabled=True, last_days=None, tank=40.0, now=R.NOW, spec=None):
    answers = {const.CONF_DHW_ENABLED: enabled, **(dhw or {})}
    data, options = R.walk({}, answers, extra_seed=PROBE)
    coord = R.make_coord(data, options, now)
    coord.hass.states.set("sensor.dhw", R.FakeState(str(tank)))
    if last_days is not None:
        coord._legionella.last_cycle = now - timedelta(days=last_days)
    reason, res = R.run_cycle(coord, now)
    spec = spec or options.get(const.CONF_DHW_WINDOWS, "06:00-08:30, 17:00-22:00")
    win = _windows(spec)
    traj = list(res.dhw_temp_trajectory or [])
    inside, outside = [], []
    for i, ts in enumerate(res.timestamps):
        if i + 1 >= len(traj):
            break
        h = (ts + timedelta(minutes=15)).hour + (ts + timedelta(minutes=15)).minute / 60
        temp = traj[i + 1]  # tank at the end of step i
        (inside if any(a <= h <= b for a, b in win) else outside).append(temp)
    e = sum(res.dhw_power_schedule or [0.0]) * 0.25
    return {
        "E": round(e, 3),
        "max": round(max(traj), 2) if traj else float("nan"),
        "in_min": round(min(inside), 2) if inside else float("nan"),
        "out_min": round(min(outside), 2) if outside else float("nan"),
        "status": res.status,
        "data": data, "options": options, "coord": coord, "res": res,
    }


def main(perturb: bool) -> None:
    ok = {}
    base = arm()
    print(f"RESULT base_E={base['E']} kWh")
    print(f"RESULT base_in_min={base['in_min']} C")
    print(f"RESULT base_out_min={base['out_min']} C")
    print(f"RESULT base_max={base['max']} C")

    # dhw_enabled: on plans hot water, off plans none (other fields still posted).
    off = arm(enabled=False)
    print(f"RESULT dhw_enabled_off_E={off['E']} kWh")
    ok["dhw_enabled"] = base["E"] > 0.5 and off["E"] == 0.0

    # dhw_schedule_enabled: off keeps the tank hot around the clock (>= min temp everywhere), costs more.
    sched_off = arm({const.CONF_DHW_SCHEDULE_ENABLED: False})
    print(f"RESULT schedule_off_out_min={sched_off['out_min']} C")
    print(f"RESULT schedule_off_E={sched_off['E']} kWh")
    ok["dhw_schedule_enabled"] = sched_off["out_min"] >= 45.0 - 0.5 and sched_off["E"] > base["E"]

    # dhw_windows: a noon window gets a usable tank at noon.
    noon = arm({const.CONF_DHW_WINDOWS: "12:00-13:00"}, spec="12:00-13:00")
    print(f"RESULT windows_noon_in_min={noon['in_min']} C")
    # with a weekday selector, Saturday follows the weekend times
    wk = "weekdays 12:00-13:00, weekend 18:00-19:00"
    sat = arm({const.CONF_DHW_WINDOWS: wk}, now=SAT, spec="18:00-19:00")
    print(f"RESULT windows_weekend_in_min={sat['in_min']} C")
    ok["dhw_windows"] = noon["in_min"] >= 45.0 - 0.5 and sat["in_min"] >= 45.0 - 0.5

    # dhw_min_temperature: the tank reaches it inside the windows.
    hi = arm({const.CONF_DHW_MIN_TEMP: 50.0})
    print(f"RESULT min50_in_min={hi['in_min']} C")
    ok["dhw_min_temperature"] = base["in_min"] >= 45.0 - 0.5 and hi["in_min"] >= 50.0 - 0.5

    # dhw_idle_min_temperature: the floor outside the windows.
    idle = arm({const.CONF_DHW_IDLE_MIN_TEMP: 44.0})
    print(f"RESULT idle44_out_min={idle['out_min']} C")
    ok["dhw_idle_min_temperature"] = idle["out_min"] >= 44.0 - 0.5 and base["out_min"] < 44.0 - 0.5

    # dhw_setpoint: an upper limit on charging (legionella off so nothing is exempt).
    sp = arm({const.CONF_DHW_SETPOINT: 50.0, const.CONF_DHW_LEGIONELLA_ENABLED: False})
    print(f"RESULT setpoint50_max={sp['max']} C")
    ok["dhw_setpoint"] = sp["max"] <= 50.0 + 0.5

    # dhw_tank_volume / daily consumption / cooling rate: they change how much is stored.
    vol = arm({const.CONF_DHW_TANK_VOLUME: 400.0})
    print(f"RESULT tank400_E={vol['E']} kWh")
    ok["dhw_tank_volume"] = abs(vol["E"] - base["E"]) > 0.05
    use = arm({const.CONF_DHW_DAILY_CONSUMPTION: 300.0})
    print(f"RESULT use300_E={use['E']} kWh")
    ok["dhw_daily_consumption"] = use["E"] > base["E"] + 0.05
    cool = arm({const.CONF_DHW_COOLING_RATE: 1.0})
    print(f"RESULT cool1_E={cool['E']} kWh")
    ok["dhw_cooling_rate"] = cool["E"] > base["E"] + 0.05

    # legionella: last cycle 6.5 days ago, 7-day interval -> due in the horizon.
    leg = arm(last_days=6.5)
    leg_off = arm({const.CONF_DHW_LEGIONELLA_ENABLED: False}, last_days=6.5)
    leg65 = arm({const.CONF_DHW_LEGIONELLA_TEMP: 65.0}, last_days=6.5)
    leg14 = arm({const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 14}, last_days=6.5)
    print(f"RESULT legionella_on_max={leg['max']} C")
    print(f"RESULT legionella_off_max={leg_off['max']} C")
    print(f"RESULT legionella_65_max={leg65['max']} C")
    print(f"RESULT legionella_interval14_max={leg14['max']} C")
    ok["dhw_legionella_enabled"] = leg["max"] >= 60.0 - 0.5 and leg_off["max"] < 59.0
    ok["dhw_legionella_temperature"] = leg65["max"] >= 65.0 - 0.5
    ok["dhw_legionella_interval_days"] = leg14["max"] < 59.0

    # restart: a new coordinator on the same stored entry plans the same hot water.
    again = R.make_coord(base["data"], base["options"], entry_id=base["coord"].entry.entry_id)
    again.hass.states.set("sensor.dhw", R.FakeState("40.0"))
    _, res2 = R.run_cycle(again)
    e2 = round(sum(res2.dhw_power_schedule) * 0.25, 3)
    print(f"RESULT restart_E={e2} kWh")
    ok["restart"] = e2 == base["E"]

    for k, v in ok.items():
        print(f"RESULT ok_{k}={int(bool(v))}")
    print(f"RESULT dhw_fields_ok={sum(map(bool, ok.values()))}/{len(ok)}")


if __name__ == "__main__":
    perturb = "--perturb" in sys.argv
    if perturb:
        real = tm.ThermalParameters.from_config.__func__

        def pinned(cls, config):
            p = real(cls, config)
            object.__setattr__(p, "dhw_min_temp", const.DEFAULT_DHW_MIN_TEMP)
            return p

        with mock.patch.object(tm.ThermalParameters, "from_config", classmethod(pinned)):
            main(perturb)
    else:
        main(perturb)
    R.tail_lines()
