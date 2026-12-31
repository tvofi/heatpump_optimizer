"""D17-k1-C3: the away recovery ramp is sized to the comfort of *now*, not of the return.

Metric (one line): closed loop, 15-minute cycles from 16 h before a stated
return (an away calendar's `end_time`, Saturday 12:00) until the return; each
cycle runs the real coordinator (`_update_current_state` +
`async_run_optimization`, in process) and the next indoor reading is the
published plan's own `schedule[1]["room_temp"]` (the model as plant). RESULT
room_at_return is the room temperature at the return instant, against the
weekend daytime comfort in force then (23 C, saved through the options
flow's Comfort page; weekday day/night 21/20). RESULT recovery_start_h is the
hours before return at which `data["away_recovery_active"]` first turned on.
Key: the published plan's room temperature and `away_recovery_active`.

Oracle (docs, before reading code): docs/how-it-works.md "Away and holiday
mode": "Knowing when the house must be comfortable again lets the recovery
heat be bought in the cheapest hours beforehand"; "the ramp begins a full
estimated recovery duration plus an hour's margin before the stated return";
strings.json options.step.away description "If you also say when you are
coming back, the heat needed to warm the house again is bought in the
cheapest hours beforehand". Comfortable at the return means the comfort in
force at the return (configuration.md: "Saturday and Sunday use this pair").

Instrumented symbols: heatpump_optimizer.coordinator:
HeatPumpOptimizerCoordinator._resolve_away (its `comfort_temp=` argument to
heatpump_optimizer.away:resolve), heatpump_optimizer.away:_apply_return.

Perturbation: `--perturb` wraps heatpump_optimizer.away.resolve in memory so
`comfort_temp` is the comfort in force at the return instant
(`OptimizationConfig.get_comfort_temp(hour, when=return)`) instead of the
weekday pair at the current hour; recovery must start earlier and
room_at_return must rise.
Null control: `--weekday` moves the same scenario to a Thursday return at
12:00 where the comfort at the return (weekday day 21) and the weekday pair
agree in the day; the gap between the two readings must shrink.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/C/away_recovery_target.py [--perturb] [--weekday]
Expected (baseline): shortfall_at_return ~ 1.46 K (+-0.2), recovery_start_h 9.25;
  --perturb: shortfall ~ 0.40 K, recovery_start_h 16.00;
  --weekday: 0.07 K; --weekday --perturb: -0.07 K (gap 0.14 K against 1.07 K).
Takes about 90 s per reading (65 solves).
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64 shared box.
"""
from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rig import (  # noqa: E402
    FakeState, const, coordinator, datetime, freeze, new_entry, new_hass, save,
    solve, tail, timedelta, timezone,
)
from heatpump_optimizer import away as away_mode  # noqa: E402

WEEKDAY = "--weekday" in sys.argv
RETURN = datetime(2026, 1, 15 if WEEKDAY else 17, 12, 0, tzinfo=timezone.utc)
LEAD_H = int(sys.argv[sys.argv.index("--lead")+1]) if "--lead" in sys.argv else 16
START = RETURN - timedelta(hours=LEAD_H)


def _sched(d):
    import gc
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as K
    import weakref
    r = _LAST[0]._optimization_result
    dt = 0.25
    t0 = r.timestamps[0] if hasattr(r, "timestamps") else None
    return [{"room_temp": float(x), "power": float(p), "time": (_NOW() + timedelta(minutes=15 * i)).isoformat()} for i, (x, p) in enumerate(zip(r.room_temp_trajectory, list(r.power_schedule) + [0.0]))]


_LAST = [None]


def _NOW():
    from homeassistant.util import dt as du
    return du.now()


def main() -> None:
    holder = {}
    if "--perturb" in sys.argv:
        real = away_mode.resolve

        async def resolve_at_return(config, **kw):
            opt = holder["coord"]._ctx._opt_config
            kw["comfort_temp"] = opt.get_comfort_temp(RETURN.hour + RETURN.minute / 60.0, when=RETURN)
            return await real(config, **kw)

        away_mode.resolve = resolve_at_return
        print("PERTURBATION away.resolve comfort_temp := comfort in force at the return instant")
    freeze(START)
    hass = new_hass({"calendar.away": FakeState("on", attributes={
        "start_time": (START - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S"),
        "end_time": RETURN.strftime("%Y-%m-%d %H:%M:%S")})})
    hass.states.set("sensor.indoor", FakeState("16.0"))
    entry = new_entry(hass, entry_id=f"art{'w' if WEEKDAY else 's'}{int('--perturb' in sys.argv)}")
    assert save(hass, entry, "away", {const.CONF_AWAY_PRESENCE_ENTITY: "calendar.away",
                                      const.CONF_AWAY_TEMPERATURE: 16.0},
                after_save=const.AFTER_SAVE_CLOSE).get("type") == "create_entry"
    assert save(hass, entry, "comfort", {const.CONF_COMFORT_TEMP_DAY_WEEKEND: 23.0,
                                         const.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 22.0},
                after_save=const.AFTER_SAVE_CLOSE).get("type") == "create_entry"
    coord = coordinator(hass, entry, START)
    holder["coord"] = coord
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (START + timedelta(hours=h - 2)).isoformat(), "level": "NORMAL"}
                     for h in range(80)]
    coord._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
                               for h in range(80)]
    temp, started, est = 16.0, None, []
    data = {}
    for i in range(LEAD_H * 4 + 1):
        t = START + timedelta(minutes=15 * i)
        freeze(t)
        hass.states.set("sensor.indoor", FakeState(f"{temp:.3f}"))
        _r, data = (_LAST.__setitem__(0, coord), solve(coord))[1]
        if data.get("away_recovery_active") and started is None:
            started = (RETURN - t).total_seconds() / 3600.0
        if i % 8 == 0:
            _r2 = coord._optimization_result; k = int(round((RETURN - t).total_seconds() / 900)); _st = coord._ctx._current_state
            print(f"h={(RETURN - t).total_seconds()/3600:.1f} room={temp:.2f} slab={_st.slab_temperature:.2f} promise_at_return={_r2.room_temp_trajectory[min(k, len(_r2.room_temp_trajectory)-1)]:.2f} max24={max(_r2.room_temp_trajectory):.2f} p0={_r2.power_schedule[0]:.2f} kwh_to_return={sum(_r2.power_schedule[:k])*.25:.1f} cap={k*.25*coord._ctx._thermal_params.max_electrical_power:.0f}")
            est.append(round(float(data.get("away_recovery_hours") or 0.0), 1))
        nxt = [s for s in _sched(data) if datetime.fromisoformat(s["time"]) >= t + timedelta(minutes=15)]
        if t < RETURN and nxt:
            temp = nxt[0]["room_temp"]
    opt = coord._ctx._opt_config
    comfort_at_return = opt.get_comfort_temp(RETURN.hour, when=RETURN)
    print(f"RESULT comfort_at_return={comfort_at_return:.2f} C")
    print(f"RESULT room_at_return={temp:.3f} C")
    print(f"RESULT shortfall_at_return={comfort_at_return - temp:.3f} K")
    print(f"RESULT recovery_start_h={started if started is not None else -1:.2f} h")
    print(f"RESULT recovery_estimates_every_2h={est}")
    tail()


if __name__ == "__main__":
    main()
