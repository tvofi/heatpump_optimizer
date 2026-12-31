"""One out-of-range reading on a measured-heat or room-source power input collapses the plan.
Run from the repository root: python3 <this file> thermal|flow|room [control]. Exit 1 = planned energy under half of
the healthy run's, 0 = not. control feeds the healthy reading both times."""
import os, sys
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[_k] = "1"
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath(p) for p in ("tests/hastub", "tests", "custom_components")]
import asyncio, datetime as dt, math, logging
from zoneinfo import ZoneInfo
logging.disable(logging.CRITICAL)
from homeassistant.util import dt as du
TZ = ZoneInfo("Europe/Stockholm"); du.DEFAULT_TIME_ZONE = TZ
T0 = dt.datetime(2026, 1, 15, 8, 0, tzinfo=TZ)
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

D0 = T0.replace(hour=0)
PRICE = [{"start": (D0 + dt.timedelta(hours=h)).isoformat(), "value": 1.0} for h in range(72)]
WEATHER = [{"datetime": (D0 + dt.timedelta(hours=h)).isoformat(), "temperature": -8.0, "wind_speed": 3.0, "precipitation": 0.0, "solar_irradiance": 0.0} for h in range(96)]
N, K = 10, 4   # cycles, first faulty cycle
BASE = {"sensor.flow": (17.0, "L/min"), "sensor.sup": (35.0, "°C"), "sensor.ret": (30.0, "°C"), "sensor.rs": (1000.0, "W"), "sensor.power": (2000.0, "W"), "sensor.heat": (6000.0, "W"), "sensor.hkwh": (1000.0, "kWh"), "sensor.ekwh": (500.0, "kWh")}
# arm: (entity, fn(healthy value, cycles since fault) -> raw state, unit override)
once = lambda v: (lambda x, i: v if i == 0 else x)
ARMS = {"healthy": None, "thermal_healthy": ("sensor.heat", lambda x, i: x, None)}
for tag, raw in (("nan", "nan"), ("inf", "inf"), ("65535", 65535), ("6553", 6553.5), ("u32", 0xFFFFFFFF), ("neg", -5000), ("bool", "on")):
    ARMS[f"thermal_{tag}"] = ("sensor.heat", lambda x, i, raw=raw: raw, None)
ARMS["thermal_unit"] = ("sensor.heat", lambda x, i: x, "BTU/h")
ARMS["thermal_kw_as_w"] = ("sensor.heat", lambda x, i: x, "kW")
ARMS["thermal_spike_u32"] = ("sensor.heat", once(0xFFFFFFFF), None)
ARMS["thermal_spike_65535"] = ("sensor.heat", once(65535), None)
ARMS["heatctr_GJ"] = ("sensor.hkwh", lambda x, i: x * 0.0036, "GJ")
ARMS["room_healthy"] = ("sensor.rs", lambda x, i: x, None)
ARMS["room_65535"] = ("sensor.rs", once(65535), None)
ARMS["room_65535_stays"] = ("sensor.rs", lambda x, i: 65535, None)
ARMS["room_kw_as_w"] = ("sensor.rs", lambda x, i: x, "kW")
ARMS["flow_healthy"] = ("sensor.flow", lambda x, i: x, None)
ARMS["flow_65535"] = ("sensor.flow", lambda x, i: 65535, None)
ARMS["flow_65535_once"] = ("sensor.flow", once(65535), None)
for ent, p in (("sensor.hkwh", "heatctr"), ("sensor.ekwh", "elecctr")):
    ARMS[f"{p}_reset"] = (ent, lambda x, i: x - 900 if ent == "sensor.hkwh" else x, None)
    ARMS[f"{p}_reset0"] = (ent, lambda x, i, b=BASE[ent][0]: x - b - 6 * 3.0, None)
    ARMS[f"{p}_back_once"] = (ent, lambda x, i: x - 100 if i == 0 else x, None)
    ARMS[f"{p}_jump1e6"] = (ent, lambda x, i: x + 1e6, None)
    ARMS[f"{p}_spike1e6"] = (ent, lambda x, i: x + 1e6 if i == 0 else x, None)
    ARMS[f"{p}_u32"] = (ent, once(0xFFFFFFFF), None)
    ARMS[f"{p}_neg"] = (ent, once(-5), None)
    ARMS[f"{p}_nan"] = (ent, once("nan"), None)
    ARMS[f"{p}_wrongunit"] = (ent, lambda x, i: x, "GJ")
    ARMS[f"{p}_stuck"] = (ent, lambda x, i, b=BASE[ent][0]: b + 6 * 3.0, None)

def run(name, sees_dhw=True):
    hass = FakeHass({})
    cfg = {"weather_entity": "weather.home", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price",
           const.CONF_INDOOR_TEMP_ENTITY: "sensor.in", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
           const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_POWER_ENTITY: "sensor.power", const.CONF_THERMAL_POWER_ENTITY: "sensor.heat",
           const.CONF_THERMAL_POWER_SOURCE: "meter", const.CONF_ENERGY_ENTITY: "sensor.ekwh", const.CONF_HEAT_METER_SEES_DHW: sees_dhw,
           "capacity_curve_enabled": True, "optimization_interval": 30, "optimization_horizon": 12}
    if not name.startswith("thermal"):
        cfg[const.CONF_HEAT_ENERGY_ENTITY] = "sensor.hkwh"; del cfg[const.CONF_THERMAL_POWER_ENTITY]
    if name.startswith("room"):
        cfg[const.CONF_ROOM_SOURCE_B_KIND] = "air-to-air"; cfg[const.CONF_ROOM_SOURCE_B_POWER_ENTITY] = "sensor.rs"
    if name.startswith("flow"):
        del cfg[const.CONF_HEAT_ENERGY_ENTITY]
        cfg.update({const.CONF_FLOW_METER_ENTITY: "sensor.flow", const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup", const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret"})
    async def forecasts(call): return {"weather.home": {"forecast": WEATHER}}
    hass.services.async_register("weather", "get_forecasts", forecasts)
    def put(i):
        hass.states.set("sensor.price", FakeState("1.0", unit="SEK/kWh", attributes={"raw_today": PRICE[:24], "raw_tomorrow": PRICE[24:48], "unit_of_measurement": "SEK/kWh"}))
        for e, v, u in (("sensor.in", 20.3 - 0.12 * i, "°C"), ("sensor.out", -8.0, "°C"), ("sensor.dhw", 50.0 - 0.4 * i, "°C")):
            hass.states.set(e, FakeState(str(v), unit=u))
        hass.states.set("weather.home", FakeState("cloudy", attributes={"temperature": -8.0, "temperature_unit": "°C"}))
        for e, (v, u) in BASE.items():
            val = v + (3.0 if e == "sensor.hkwh" else 1.0) * i if e.endswith("kwh") else v
            arm = ARMS[name]
            if arm and arm[0] == e and i >= K:
                val, u = arm[1](val, i - K), arm[2] or u
            hass.states.set(e, FakeState(str(val), unit=u))
    async def go():
        du.freeze(T0); put(0)
        c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        peak = {"cop_scale": 0.0, "measured_cop": 0.0, "heat_kw": 0.0}
        for i in range(N):
            du.freeze(T0 + dt.timedelta(minutes=30 * i)); put(i)
            await c._async_update_data()
            if os.environ.get("WHY"): print(i, c._learned.measured_cop.refusal, getattr(c, "_learner_freezes", None), c._current_action.get("power"), (c._pending_prediction or {}).get("split"), flush=True)
            lr = c._learned
            peak["measured_cop"] = max(peak["measured_cop"], lr.measured_cop.cop or 0.0)
            peak["heat_kw"] = max(peak["heat_kw"], lr.flow_bias.heat_output_kw or 0.0)
        lr, dh = c._learned, c._dhw_learner
        r = c._optimization_result
        draws = dh.draw_stats
        out = {"cop_scale": round(lr.cop_scale, 3), "cop_n": lr.cop_samples, "mcop": peak["measured_cop"], "heat_kw": peak["heat_kw"],
               "house_scale": round(lr.house_heat_loss_scale, 3), "house_n": lr.house_heat_loss_samples,
               "cap_env": round(max((v[0] for v in lr.capacity_envelope.values()), default=0.0), 1),
               "draw_max": round(max([x for v in draws.reservoirs.values() for x in v] + [draws._open_kwh]), 2),
               "dhw_prof_max": round(max(dh.hourly_profile), 2),
               "refusal": lr.measured_cop.refusal, "slab": round(c._current_state.slab_temperature, 1), "room": round(c._current_state.room_temperature, 1), "tot_kwh": round(c._energy_totals["total_energy_kwh"], 1),
               "plan_kwh": round((sum(r.power_schedule) + sum(r.dhw_power_schedule or [])) * c._opt_config.dt_hours, 2)}
        return out
    return asyncio.run(go())

# thermal: a kW unit on a watt figure. flow: one 65535 L/min read. room: a heat source power stuck at 65535 W.
PAIRS = {"thermal": ("thermal_healthy", "thermal_kw_as_w"), "flow": ("flow_healthy", "flow_65535_once"), "room": ("room_healthy", "room_65535_stays")}
healthy, hostile = PAIRS[sys.argv[1]]
if "control" in sys.argv[2:]: hostile = healthy
want, got = run(healthy), run(hostile)
for tag, out in ((healthy, want), (hostile, got)):
    print("RESULT", tag, {k: out[k] for k in ("heat_kw", "mcop", "cap_env", "slab", "plan_kwh")})
raise SystemExit(got["plan_kwh"] < 0.5 * want["plan_kwh"])
