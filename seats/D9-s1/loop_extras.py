"""D9.M1 loop_thread_work of the modules a replayed cycle reaches only with their feature on, or never.

Metric: ``time.thread_time()`` of one call on the event loop thread, median of
repeats, in ms; Pi ms = x 5 (F, D9-criteria.md), against B2's 100 ms for one
contiguous call and B3's 0.5 s for a cycle.
Hooks (driven, unpatched): coordinator:_on_power_event (power_guard),
open_meteo:OpenMeteoSolar.async_refresh and coordinator:_forecast_arrays,
notifier:Notifier.handle through async_setup_notifier's listener,
circulation:async_drive_space (pump_schedule), prefill_offer:offered,
device_prefill:resolve_with_fallback, name_match:matches, quick_setup:derive /
suggested_answers / reanswer, repairs:async_create_fix_flow.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/loop_extras.py
Perturbation: the entity count of the registry (500 -> 2000 -> 5000) moves offered() in proportion;
no Open-Meteo client is the null arm of the overlay; a house without a tariff or fuse is the null arm of the meter event.
Expected: provisional, +-25 %; the ratios across sizes are the claim. Counts exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core cloud x86-64 container.
"""
import _rig
import asyncio
import json
import statistics
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

F = 5.0


def timed(fn, repeats=7):
    out = []
    for _ in range(repeats):
        t = time.thread_time()
        fn()
        out.append((time.thread_time() - t) * 1e3)
    return statistics.median(out)


def show(name, ms, unit="ms"):
    _rig.result(name + "_ms", ms, unit)
    _rig.result(name + "_pi_ms_F5", ms * F, unit)


NOUNS = ["Temperature", "Humidity", "Battery", "Signal strength", "Power", "Energy today", "Voltage", "Current", "Outdoor temperature",
         "Hot water temperature", "Supply temperature", "Return line temperature", "Compressor frequency", "Linkquality", "Restart", "Firmware",
         "Illuminance", "Motion", "Buffer tank temperature", "Operating mode"]
UNITS = ["°C", "%", "%", "dBm", "W", "kWh", "V", "A", "°C", "°C", "°C", "°C", "Hz", None, None, None, "lx", None, "°C", None]


def registry(entities, per_device):
    from heatpump_optimizer.device_prefill import EntityRecord
    out = {}
    for i in range(entities):
        dev, k = divmod(i, per_device)
        noun, unit = NOUNS[(k + dev) % 20], UNITS[(k + dev) % 20]
        out.setdefault(f"dev{dev}", []).append(EntityRecord(
            platform="zha", unique_id=f"{dev}-{k}", entity_id=f"sensor.room_{dev}_{noun.lower().replace(' ', '_')}_{k}",
            original_name=f"{noun} {k}", device_class="temperature" if unit == "°C" else None, unit=unit))
    return out


class Session:
    """aiohttp's shape, answering Open-Meteo's: 15-minutely rows as the request's own parameters ask."""

    def __init__(self):
        self.asked, self.rows = [], 0

    def get(self, url, params=None, timeout=None):
        from heatpump_optimizer import open_meteo as om
        self.asked.append((url, dict(params or {})))
        body = {}
        start = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0, tzinfo=None) - timedelta(days=int(params.get("past_days", 0) or 0))
        days = int(params.get("past_days", 0) or 0) + int(params.get("forecast_days", 3) or 3)
        for block, minutes in (("minutely_15", 15), ("hourly", 60)):
            if block in params:
                n = days * 1440 // minutes
                self.rows += n
                body[block] = {"time": [(start + timedelta(minutes=minutes * i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)],
                               **{v: [float(i % 90) for i in range(n)] for v in str(params[block]).split(",")}}
        text = json.dumps(body)

        class Resp:
            status = 200

            async def __aenter__(self):
                return self

            async def __aexit__(self, *a):
                return False

            async def json(self, content_type=None):
                return json.loads(text)
        return Resp()


def coordinator(**extra):
    import golden
    from harness import FakeEntry, FakeHass, FakeState
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    states = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("-5.0", unit="°C"),
              "sensor.house_power": FakeState("6500", unit="W"), "sensor.hp_power": FakeState("2000", unit="W"),
              "switch.vvc": FakeState("on"), "switch.space_pump": FakeState("on")}
    cfg = {**golden.coordinator_scenarios()["coord_all_features"], "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", **extra}
    entry = FakeEntry(data=cfg)
    c = HeatPumpOptimizerCoordinator(FakeHass(states), entry)
    entry.runtime_data = c
    base = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    c._prices = [{"total": 0.6 + 0.04 * (h % 12), "starts_at": (base + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    c._weather_forecast = [{"datetime": (base + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    c._solar_radiation_forecast = [100.0] * 48
    return c, entry


def main():
    from harness import FakeState
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import circulation, const, device_prefill, name_match, notifier, open_meteo, prefill_offer, quick_setup, repairs
    from heatpump_optimizer import power_guard, pump_schedule

    # C1 power_guard: one meter event, the throttle taken off so that each does its whole work
    for name, extra in (("power_event_guard_on", dict(house_power_entity="sensor.house_power", peak_guard_enabled=True, fuse_guard_enabled=True, main_fuse_amperes=20.0, main_fuse_phases=3)),
                        ("power_event_null_no_line", dict(house_power_entity="sensor.house_power", peak_tariff_enabled=False))):
        c, _ = coordinator(**extra)
        c._peak_guard.throttled = lambda now: False
        c.tasks.spawn = lambda coro, **k: coro.close()
        events = [SimpleNamespace(data={"new_state": FakeState(str(3000 + i), unit="W")}) for i in range(200)]
        ran = [0]
        project = c._peak_guard.update
        c._peak_guard.update = lambda *a, **k: (ran.__setitem__(0, ran[0] + 1), project(*a, **k))[1]
        per = timed(lambda: [c._on_power_event(e) for e in events]) / len(events)
        show(name, per)
        _rig.result(name + "_reached_guard", ran[0], "count")
    spacing = getattr(power_guard, "MIN_EVENT_SPACING_S", None) or getattr(const, "MIN_EVENT_SPACING_S", 5.0)
    _rig.result("power_event_min_spacing", spacing, "s")

    # C3 open_meteo: the whole refresh, and the overlay on the horizon beside the null arm without a client
    c, _ = coordinator(solar_forecast_source="open_meteo")
    show("forecast_arrays_no_client", timed(lambda: c._forecast_arrays()))
    session = Session()
    open_meteo.async_get_clientsession = lambda hass: session
    client = open_meteo.OpenMeteoSolar(c.hass, 59.3, 18.0)
    loop = asyncio.new_event_loop()
    show("open_meteo_refresh", timed(lambda: loop.run_until_complete(client.async_refresh(dt_util.utcnow(), force=True))))
    _rig.result("open_meteo_rows_per_refresh", session.rows // 7, "count")
    print("ASKED", session.asked[:2])
    c._open_meteo = client
    show("forecast_arrays_open_meteo", timed(lambda: c._forecast_arrays()))
    show("solar_forecast_view", timed(lambda: c._solar_forecast_view()))

    # C4 notifier: one coordinator update
    c, entry = coordinator(house_power_entity="sensor.house_power")
    c.data = c._build_data_dict()
    heard = []
    c.async_add_listener = lambda cb, *a: (heard.append(cb), lambda: None)[1]
    entry.async_create_background_task = lambda hass, coro, name=None, **k: coro.close()
    loop.run_until_complete(notifier.async_setup_notifier(c.hass, entry, c))
    show("notifier_update", timed(lambda: [heard[0]() for _ in range(50)]) / 50)

    # C2 pump_schedule: both pumps, one pass
    c, entry = coordinator(vvc_pump_entity="switch.vvc", space_circulation_pump_entity="switch.space_pump", dhw_windows="06:00-08:30, 17:00-22:00", buffer_tank_volume=500.0)
    now = dt_util.now()
    from heatpump_optimizer.away import AwayState
    facts = circulation.SpaceFacts(now=now, result=None, action={"power": 2.0}, params=c._thermal_params, opt_config=c._opt_config, away_state=c._away_state,
                                   holidays=frozenset(), listed=(), rails=c._floor_rails(now), state=c._current_state, health=None, forecast_c=-5.0, external_heat=False, overridden=False)
    try:
        show("drive_space_pump", timed(lambda: loop.run_until_complete(circulation.async_drive_space(c.hass, entry, c._config if hasattr(c, "_config") else entry.data, facts))))
    except Exception as err:  # reported, never hidden
        print("DRIVE_SPACE", type(err).__name__, err)

    # C5-C7: the prefill offer over a whole registry, in one call of a flow step on the loop
    for per_device in (10, 40):
        for n in (500, 2000, 5000):
            reg = registry(n, per_device)
            show(f"prefill_offered_{n}_entities_{per_device}_per_device", timed(lambda: prefill_offer.offered(reg), 3))
    for n in (10, 40, 160):
        rows = next(iter(registry(n, n).values()))
        show(f"prefill_one_device_{n}_entities", timed(lambda: device_prefill.resolve_with_fallback(rows)))
        show(f"name_matches_{n}_entities", timed(lambda: name_match.matches(rows)))

    # C8, C9
    answers = {quick_setup.FIELD_TWO_ZONE: True, quick_setup.FIELD_BUFFER_TANK: True, quick_setup.FIELD_DHW_TANK: True, quick_setup.FIELD_WOOD_FURNACE: True}
    show("quick_setup_derive", timed(lambda: quick_setup.derive(dict(answers))))
    show("quick_setup_suggested_answers", timed(lambda: quick_setup.suggested_answers(quick_setup.derive(dict(answers)))))
    for issue in ("dhw_setpoint_below_plan", "combi_store", "scenario_external_offer", "unknown"):
        try:
            show(f"repair_flow_{issue}", timed(lambda: loop.run_until_complete(repairs.async_create_fix_flow(c.hass, issue, {"entity_id": "number.x", "target": 60.0}))))
        except Exception as err:
            print("REPAIR", issue, type(err).__name__, err)
    _rig.footer()


if __name__ == "__main__":
    main()
