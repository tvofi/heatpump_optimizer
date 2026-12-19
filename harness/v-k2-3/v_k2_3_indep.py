"""V2 independent check for D12-k2-3 (smart_write, no valve write entity).

Part R (reach): the production options flow's `building` page (HeatPumpOptimizerOptionsFlow.async_step_building)
  is posted mixing_valve_mode=smart_write with no mixing_valve_write_entity on an entry that has a buffer tank.
  RESULT reach_saved=1 if the page returns create_entry and the in-force options hold smart_write with no write
  entity. Instrument control: the same page posted write_target_kind=flow without two zones must be refused.
Part C (consequence). Metric (one line): held_steps = steps of the first cycle's published plan whose valve
  target lies below the static mixing_valve_target (the plan relies on holding the valve down), with
  writes = number/input_number/climate service calls in that cycle; plus savings = predicted_savings.
  Price profile: own synthetic (0.4 SEK 00-06, 1.0 day, 3.0 16-21 UTC).
  Perturbation: --ablate (in memory: Optimizer._derive_hold_schedule returns None -> no hold candidate).
  Null: flat price 1.0 everywhere (no candidate should be proposed, held_steps=0, ablation changes nothing).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/v_k2_3_indep.py [--ablate]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, argparse, logging, tempfile
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
from datetime import datetime, timedelta, timezone
import harness  # noqa: F401
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C, config_flow as cf, optimizer as opt
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

PROPOSED = []
NOW = datetime(2026, 2, 3, 0, 0, tzinfo=timezone.utc)


def peaky(q):
    h = (q // 4) % 24
    return 0.4 if h < 6 else 3.0 if 16 <= h < 21 else 1.0


async def reach():
    hass = FakeHass()
    hass.states._states = {}
    base = {"name": "x", C.CONF_TIBBER_TOKEN: "t", C.CONF_WEATHER_ENTITY: "weather.home"}
    opts = {C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf", C.CONF_BUFFER_TANK_VOLUME: 500.0}
    e = FakeEntry(data=base, options=dict(opts))
    hass.config_entries.entries.append(e)
    f = cf.HeatPumpOptimizerOptionsFlow(e)
    f.hass = hass
    r = await f.async_step_building({**opts, C.CONF_MIXING_VALVE_MODE: "smart_write"})
    inforce = {**e.data, **e.options}
    # the options flow saves the page into entry.options and returns to its menu (no errors) -- count the stored entry
    saved = not r.get("errors")
    print(f"RESULT reach_result_type={r.get('type')} errors={r.get('errors')}")
    print(f"RESULT reach_saved={int(saved and inforce.get(C.CONF_MIXING_VALVE_MODE) == 'smart_write' and not inforce.get(C.CONF_MIXING_VALVE_WRITE_ENTITY))}")
    # instrument control: a known refusal on the same page
    h2 = FakeHass(); h2.states._states = {}
    e2 = FakeEntry(data=base, options=dict(opts)); h2.config_entries.entries.append(e2)
    f2 = cf.HeatPumpOptimizerOptionsFlow(e2); f2.hass = h2
    r2 = await f2.async_step_building({**opts, C.CONF_MIXING_VALVE_MODE: "smart_write",
                                       C.CONF_MIXING_VALVE_WRITE_ENTITY: "number.v",
                                       C.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"})
    print(f"RESULT control_refused_errors={r2.get('errors')}")


async def cycle(price_fn, write):
    hass = FakeHass()
    states = {"sensor.indoor": "21.0", "sensor.outdoor": "-8.0", "sensor.buffer": "40.0"}
    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
           "target_temperature": 21.0, "min_temperature": 19.5, "max_temperature": 23.0,
           C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer", C.CONF_BUFFER_TANK_VOLUME: 600.0,
           "buffer_max_temperature": 65.0, "upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 7.0,
           C.CONF_MIXING_VALVE_MODE: "smart_write"}
    if write:
        cfg[C.CONF_MIXING_VALVE_WRITE_ENTITY] = "number.vw"
        states["number.vw"] = "33.0"
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"i-{write}"))
    co._prices = [{"total": price_fn(q), "starts_at": (NOW + timedelta(minutes=15 * q)).isoformat(),
                   "level": "NORMAL"} for q in range(192)]
    co._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -8.0,
                             "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]

    async def noop(*a, **k):
        return None
    co._fetch_tibber_prices = co._fetch_weather_forecast = co._fetch_solar_forecast = noop
    dt_util.freeze(NOW)
    for eid, v in states.items():
        hass.states.set(eid, FakeState(v, unit="°C", attributes={"min": 20, "max": 60} if eid.startswith("number.") else None,
                                       last_updated=NOW - timedelta(minutes=1)))
    d = await co._async_update_data()
    sched = (d.get("space_plan") or {}).get("valve_target_schedule") or []
    static = co._thermal_params.mixing_valve_target or co._thermal_params.comfort_ceiling
    held = sum(1 for x in sched if x is not None and float(x) < static - 1e-6)
    writes = [c for c in hass.services.calls if c[0] in ("number", "input_number", "climate")]
    cur = (co._current_action or {}).get("valve_target")
    return held, len(writes), d.get("predicted_savings"), cur, static, len(sched)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ablate", action="store_true"); a = ap.parse_args()
    logging.disable(logging.CRITICAL)
    asyncio.run(reach())
    # the coordinator solves in a worker subprocess; run it in-process so the spy/ablation reach the optimizer
    import heatpump_optimizer.coordinator as coordmod
    coordmod._run_in_process = lambda fn, args, cancelled=None: fn(*args)
    cls = next(v for v in vars(opt).values() if isinstance(v, type) and "_derive_hold_schedule" in vars(v))
    orig = cls._derive_hold_schedule

    def spy(self, *x, **k):
        r = None if a.ablate else orig(self, *x, **k)
        PROPOSED.append(r is not None)
        return r
    cls._derive_hold_schedule = spy
    for name, pf in (("peaky", peaky), ("flat", lambda q: 1.0)):
        for write in (False, True):
            PROPOSED.clear()
            held, w, sav, cur, st, n = asyncio.run(cycle(pf, write))
            print(f"RESULT {name}_{'write' if write else 'nowrite'} held_steps={held} sched_len={n} proposed={PROPOSED} writes={w} "
                  f"savings={sav} current_valve_target={cur} static={st}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
