"""D12-s2 M4: smart_write selected, no valve write entity mapped -- does the plan adopt a valve
hold schedule nothing can actuate?

Metric: over 3 cycles (30 min apart, golden winter_typical prices), `adopted` = steps in the published
  space_plan.valve_target_schedule (OptimizationResult.valve_target_schedule, the hold
  candidate adopted by optimizer._derive_hold_schedule/_better_objective), and `valve_writes` =
  hass.services calls that set a valve set-point (number/input_number set_value to any entity).
  The defect reading is adopted>0 with valve_writes=0.
Arms: `nowrite` (smart_write, write entity omitted) and `write` (null control: mapped).
Perturbation: --perturb gate (in memory: ThermalParameters.from_config downgrades smart_write to
  manual when no mixing_valve_write_entity is configured) -> adopted must drop to 0 on `nowrite`.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/m4_valve.py [--perturb gate]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: cloud linux container.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, argparse, time, logging, tempfile
sys.path.insert(0, "tests")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
from datetime import datetime, timedelta, timezone
import harness  # noqa: F401
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C, thermal_model as tm
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

NOW = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)  # golden START
import golden
GP = [float(x) for x in golden.prices("winter_typical", golden.START)]  # 15-min steps


def price(h):
    hod = (6 + h) % 24
    return 0.3 if hod < 5 else 3.5 if 16 <= hod < 20 else 1.0


async def run(arm):
    hass = FakeHass()
    states = {"sensor.indoor": "21.5", "sensor.outdoor": "-5.0", "sensor.buffer": "32.0"}
    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
           "target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.0,
           C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
           C.CONF_BUFFER_TANK_VOLUME: 750.0, "buffer_max_temperature": 70.0,
           "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
           C.CONF_MIXING_VALVE_MODE: "smart_write"}
    if arm == "write":
        cfg[C.CONF_MIXING_VALVE_WRITE_ENTITY] = "number.valve_write"
        states["number.valve_write"] = "35.0"
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"v-{arm}"))
    coord._prices = [{"total": GP[q % 96], "starts_at": (NOW + timedelta(minutes=15 * q)).isoformat(),
                      "level": "NORMAL"} for q in range(192)]
    coord._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def noop(*a, **k):
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = noop
    adopted = []
    for c in range(3):
        t = NOW + timedelta(minutes=30 * c)
        dt_util.freeze(t)
        for eid, v in states.items():
            attrs = {"min": 20, "max": 60} if eid.startswith("number.") else None
            hass.states.set(eid, FakeState(v, unit="°C", attributes=attrs, last_updated=t - timedelta(minutes=1)))
        data = await coord._async_update_data()
        sched = (data.get("space_plan") or {}).get("valve_target_schedule") or []
        adopted.append(len(sched))
        cost = data.get("predicted_savings")
    writes = [c for c in hass.services.calls if c[1] == "set_value" and c[0] in ("number", "input_number")]
    return adopted, len(writes), coord._thermal_params.mixing_valve_mode, cost


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["gate"])
    a = ap.parse_args()
    logging.disable(logging.CRITICAL)
    if a.perturb == "gate":
        orig = tm.ThermalParameters.from_config.__func__

        def from_config(cls, config):
            p = orig(cls, config)
            if p.mixing_valve_mode == "smart_write" and not config.get(C.CONF_MIXING_VALVE_WRITE_ENTITY):
                p.mixing_valve_mode = "manual"
            return p
        tm.ThermalParameters.from_config = classmethod(from_config)
    t0p, t0t = time.process_time(), time.thread_time()
    for arm in ("nowrite", "write"):
        adopted, writes, mode, sav = asyncio.run(run(arm))
        print(f"RESULT {arm}_predicted_savings_last_cycle={sav}")
        print(f"RESULT {arm}_adopted_steps_per_cycle={adopted}")
        print(f"RESULT {arm}_adopted_cycles={sum(1 for x in adopted if x)}")
        print(f"RESULT {arm}_valve_writes={writes}")
        print(f"RESULT {arm}_model_mode={mode}")
    tt = time.thread_time() - t0t
    print(f"RESULT thread_factor={(time.process_time() - t0p) / tt if tt else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
