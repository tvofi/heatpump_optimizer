"""V2 independent harness for D12-k2-2 / D12-k3-3 (ecl110 displace values with no displace surface).

Metrics (one line each):
  phantom_sends  = heat_curve.publish calls that return True while the hass records zero
                   outbound service calls (direct call, per cell).
  payload_claims = cells whose real coordinator cycle leaves data["ecl110_last_payload"] truthy
                   with zero mqtt/number/input_number service calls recorded.
  surface_vals   = non-None count of {data.ecl110_displace, climate.ecl110_displace,
                   climate.ecl110_effective_displace, action.ecl110_displace} on cells with no sink.
Cells (no sink): none (indoor/outdoor only), state_only (only ecl110_state_topic).
Null cell: set_topic (ecl110_displace_set_topic configured).
Perturbation (--perturb): in-memory fix -- publish returns False when heat_curve.commanded is
False, and the three entity attributes are None when not commanded.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/v_ecl_indep.py [--perturb]
"""
import asyncio
import sys
from datetime import timedelta

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import climate, heat_curve, sensor  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

PERTURB = "--perturb" in sys.argv
BASE = {"tibber_token": "t", "weather_entity": "weather.w",
        "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out",
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}
CELLS = {"none": {}, "state_only": {"ecl110_state_topic": "ecl/state"},
         "set_topic": {"ecl110_displace_set_topic": "ecl/displace/set"}}
NULL = {"set_topic"}

if PERTURB:
    _orig_pub = heat_curve.publish

    async def _honest(hass, entry, config, *a, **k):
        ok = await _orig_pub(hass, entry, config, *a, **k)
        has_sink = bool(config.ecl110_displace_set_topic or config.ecl110_command_topic
                        or config.heat_curve_displace_entity)
        return ok and has_sink
    heat_curve.publish = _honest

    def _gate(cls, keys):
        orig = cls.extra_state_attributes

        def prop(self, _o=orig):
            a = dict(_o.fget(self))
            if not heat_curve.commanded(self.coordinator.effective_config):
                for k in keys:
                    if k in a:
                        a[k] = None
            return a
        cls.extra_state_attributes = property(prop)
    _gate(climate.HeatPumpOptimizerClimate, ("ecl110_displace", "ecl110_effective_displace"))
    _gate(sensor.HeatPumpActionSensor, ("ecl110_displace",))


def direct_publish(cfg, n):
    hass = FakeHass()
    entry = FakeEntry(data={**BASE, **cfg})
    entry.entry_id = f"vecl_d{n}"
    conf = EntryConfig.from_mapping({**BASE, **cfg})
    ret = asyncio.run(heat_curve.publish(hass, entry, conf, 2, {"displace": 2}))
    return ret, len(hass.services.calls)


def cycle(cfg, n):
    hass = FakeHass({"sensor.in": FakeState("20.5"), "sensor.out": FakeState("-4.0")})
    entry = FakeEntry(data={**BASE, **cfg})
    entry.entry_id = f"vecl_c{n}"
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": 0.4 + 0.05 * (h % 9), "level": "NORMAL",
                      "starts_at": (now + timedelta(hours=h - 1)).isoformat()} for h in range(48)]
    coord._weather_forecast = [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -6.0,
                                "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]

    async def none():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = none
    saved = cm._run_in_process
    cm._run_in_process = lambda fn, a, _c=None: fn(*a)

    async def go():
        d = None
        for _ in range(2):
            d = await coord._async_update_data()
        await asyncio.gather(*getattr(hass, "_tasks", []))
        return d
    try:
        data = asyncio.run(go())
    finally:
        cm._run_in_process = saved
    coord.data = data
    entry.runtime_data = coord
    ents = []
    asyncio.run(climate.async_setup_entry(hass, entry, ents.extend))
    asyncio.run(sensor.async_setup_entry(hass, entry, ents.extend))
    for e in ents:
        e.hass = hass
    cl = next(e for e in ents if isinstance(e, climate.HeatPumpOptimizerClimate)).extra_state_attributes
    ac = next(e for e in ents if isinstance(e, sensor.HeatPumpActionSensor)).extra_state_attributes
    ecl = [e for e in ents if isinstance(e, sensor.ECL110DisplaceSensor)]
    out_calls = [c for c in hass.services.calls if c[0] in ("mqtt", "number", "input_number")]
    vals = {"data.ecl110_displace": data.get("ecl110_displace"),
            "climate.ecl110_displace": cl.get("ecl110_displace"),
            "climate.ecl110_effective_displace": cl.get("ecl110_effective_displace"),
            "action.ecl110_displace": ac.get("ecl110_displace")}
    avail = [bool(e.available) for e in ecl]
    return data.get("ecl110_last_payload"), out_calls, vals, avail


phantom = payload_claims = surface_vals = 0
null_phantom = null_payload = null_vals = 0
for i, (name, cfg) in enumerate(CELLS.items()):
    ret, ncalls = direct_publish(cfg, i)
    pay, calls, vals, avail = cycle(cfg, i)
    nonnone = sum(v is not None for v in vals.values())
    ph = int(ret is True and ncalls == 0)
    pc = int(bool(pay) and not calls)
    print(f"CELL {name}: publish_ret={ret} calls={ncalls} | last_payload={pay} outbound={len(calls)} "
          f"vals={vals} ecl110_sensor_available={avail}")
    if name in NULL:
        null_phantom += ph; null_payload += pc; null_vals += nonnone
    else:
        phantom += ph; payload_claims += pc; surface_vals += nonnone
print(f"RESULT phantom_sends={phantom} payload_claims={payload_claims} surface_vals={surface_vals} "
      f"(no-sink cells) perturb={PERTURB}")
print(f"RESULT null(set_topic): phantom_sends={null_phantom} payload_claims={null_payload} backed_vals={null_vals}")
