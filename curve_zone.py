"""The heat-curve learner in a house of zone groups: does a cold zone stop it? Run in a tree: python curve_zone.py <dir of house_run.py>

The indoor thermometer reads 21.0 C for 60 days; the named second zone reads COLD or 21. Every simulated hour the coordinator
reads its entities as a cycle does. Printed: the learned shift of the curve, its resets, and what each zone reads to the integration.
Controls: every zone warm (the shift may fall), and a two-floor house with the same cold floor (the shift must stay 0).
"""
import asyncio
import logging
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, sys.argv[1])
import house_run as hr
import harness as H
import zone_rows
from homeassistant.util import dt as dt_util
from heatpump_optimizer import pump_arbiter

logging.disable(logging.CRITICAL)
CURVE = {"heat_curve_displace_entity": "number.curve", "curve_learning_enabled": True}
GROUPS = [{**row, "rooms": [], "emitter_share": 1.0, "sensor_entity": f"sensor.room{i}"} for i, row in enumerate(zone_rows.groups(2))]
hr.HOUSES["zones"] = {**{k: v for k, v in hr.HOUSES["groups"].items() if k != "room_temperature_entities"}, "zone_groups": GROUPS, **CURVE}
hr.HOUSES["floors"] = {**hr.HOUSES["radiators"], **CURVE}
COLD = 16.0


async def run(name, second, days=60):
    hr.TICKS.clear()
    hr.TIMERS.clear()
    hr.storage._DISK.clear()
    hr.storage._VERSIONS.clear()
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    dt_util.freeze(start)
    rig = hr.Rig(name, None)
    rig.entities["number.curve"] = ["0", {"min": -10, "max": 10, "step": 1}]
    hr.cm._run_in_process = hr.Solver(rig, 1)
    for k, v in (("_fetch_tibber_prices", hr.fake_prices), ("_fetch_weather_forecast", hr.fake_weather), ("_fetch_solar_forecast", hr.fake_none)):
        setattr(hr.cm.HeatPumpOptimizerCoordinator, k, v)

    def hold(now):
        rig.entities["switch.hp"][0] = "on"
        rig.states(now)
        for ent, c in {"sensor.indoor": 21.0, "sensor.room0": 21.0, "sensor.room1": second, "sensor.room2": 21.0, "sensor.lower": second}.items():
            rig.put(ent, H.FakeState(f"{c:.2f}", last_updated=now, attributes={"unit_of_measurement": "°C"}))
    hold(start)
    entry = H.FakeEntry(data=dict(rig.cfg), entry_id="curve_" + name)
    await H.ha_setup_entry(hr.integration, rig.hass, entry)
    await rig.hass.drain()
    c, track = entry.runtime_data, []
    for h in range(days * 24):
        now = start + timedelta(hours=h, minutes=1)
        dt_util.freeze(now)
        hold(now)
        held = pump_arbiter.state_for(c)  # no minute pass runs here: the pump is on, as its switch reads
        held.supply_held, held.held_at = False, None
        await c._update_current_state()
        if h in (30, 100) and "-v" in sys.argv:
            from heatpump_optimizer import learning_freeze as LF
            print("   frozen:", c._learned._ports.frozen("indoor_temp_entity", sample=LF.Sample.COMFORT, since=c._learned._last_house_sample_time), c._learned._last_house_sample_time)
        if h % 240 == 239:
            track.append(round(c._learned.curve_learner.bias, 2))
    s, learner = c._current_state, c._learned.curve_learner
    zones = s.zone_temperatures and [round(float(x), 1) for x in s.zone_temperatures]
    print(f"{name:7s} second zone {second:4.1f} C: shift at each 10 days {track}, resets {learner.resets}, comfortable days {learner.comfortable_days}, last day {learner._last_day}, open day's worst margin {learner.open_worst}, "
          f"zones read {zones}, lower floor {s.lower_floor_temperature}", flush=True)
    await rig.hass.drain()


async def main():
    for name in ("zones", "floors"):
        for second in (COLD, 21.0):
            await run(name, second)


asyncio.run(main())
