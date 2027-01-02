"""The coordinator's own whole cycles (real solves, the real order of its steps) against the record's rows.

The pump does what the plan says; its frequency sensor answers ``answer`` seconds after the writes of the cycle.
"""
import gc, time, weakref
from common import *
from harness import FakeEntry, FakeHass
import heatpump_optimizer as integ  # noqa: E402
from harness import ha_unload_entry  # noqa: E402

START = datetime(2026, 12, 1, 5, 7, 13, tzinfo=timezone.utc)
clock = [START]


def at(seconds):
    """The clock moves on."""
    clock[0] += timedelta(seconds=seconds)
    sdt.freeze(clock[0])


def coordinator(rooms_n, minutes, **more):
    hass = FakeHass()
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw", "compressor_freq_sensor": "sensor.hz", "heat_pump_power_entity": "sensor.p",
           "grid_fee": 0.45, "optimization_interval": minutes, **more}
    for e, v, u in (("sensor.indoor", 21.0, "\u00b0C"), ("sensor.outdoor", -3.0, "\u00b0C"), ("sensor.dhw", 48.0, "\u00b0C"), ("sensor.hz", 0, "Hz"), ("sensor.p", 0.0, "kW")):
        hass.states.set(e, FakeState(str(v), unit=u))
    if rooms_n:
        cfg["room_temperature_entities"] = [f"sensor.r{i}" for i in range(rooms_n)]
        for i in range(rooms_n):
            hass.states.set(f"sensor.r{i}", FakeState(str(20 + i / 32), unit="\u00b0C"))
    coord = co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id="lv7"))
    hour = START.replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL", "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(60)]
    coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(60)]

    async def nothing():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nothing
    return hass, coord


async def house_run(name, rooms_n, minutes, cycles, answer, **more):
    storage._DISK.clear()
    clock[0] = START
    sdt.freeze(START)
    hass, c = coordinator(rooms_n, minutes, **more)
    await asyncio.gather(*getattr(hass, "_tasks", []))
    sig, ran, edges, spent = rs.signal_for(c), [], [], []
    state = {"on": False, "since": None}
    plain = c._apply_action

    async def apply():
        await plain()
        want = (c._current_action.get("power") or 0) + (c._current_action.get("dhw_power") or 0) > 0.1
        kw = (c._current_action.get("power") or 0) + (c._current_action.get("dhw_power") or 0)
        at(answer)
        hass.states.set("sensor.p", FakeState(f"{kw:.3f}", unit="kW"))
        if want != state["on"]:
            state["on"] = want
            edges.append((clock[0], want))
            hass.states.set("sensor.hz", FakeState("45" if want else "0", unit="Hz"))
            rs.note(sig, clock[0])
        at(2)
    c._apply_action = apply
    for k in range(cycles):
        start = START + timedelta(minutes=minutes * k)
        clock[0] = start
        sdt.freeze(start)
        t = time.process_time()
        data = await c._async_update_data()
        spent.append(time.process_time() - t)
        if edges and edges[-1][0] > start:
            clock[0] = edges[-1][0] + timedelta(seconds=30)
            sdt.freeze(clock[0])
            rs.confirm(sig, clock[0])
    rec = dr.record_of(c)
    first = int(START.timestamp()) // 900 + 1
    n = minutes * (cycles - 1) // 15 - 1
    got = {col: cells(rec, col, datetime.fromtimestamp(first * 900, timezone.utc), n) for col in dr.COLUMNS if col != "lap"}
    truth = []
    for i in range(n):
        a, b, s, on, since = (first + i) * 900.0, (first + i + 1) * 900.0, 0.0, False, START.timestamp()
        for t, v in [*((e.timestamp(), v) for e, v in edges), (b, None)]:
            if on:
                s += max(0.0, min(b, t) - max(a, since))
            on, since = v, t
        truth.append(round(s))
    lost = [i for i in range(n) if truth[i] and got["on"][i] is None]
    wrong = [(i, got["on"][i], truth[i]) for i in range(n) if got["on"][i] is not None and abs(got["on"][i] - truth[i]) > 5]
    booked = c._energy_totals["total_energy_kwh"], c._energy_totals["total_cost"]
    total = [sum(v for v in rec.ring.cells[x] if v != dr.NONE) / dr.COLUMNS[x][0] for x in ("space", "dhw", "cost")]
    print(f"{name}: {cycles} cycles of {minutes} min, answer after {answer} s, {len(edges)} starts and stops; kWh booked {booked[0]:.3f}, in the rows {total[0] + total[1]:.3f}; cost {booked[1]:.3f} / {total[2]:.3f}; "
          f"of {n} quarters {sum(v is None for v in got['space'])} without energy, {len(lost)} without the run time there was ({sum(truth[i] for i in lost)} s of {sum(truth)}), {len(wrong)} with another {wrong[:4]}")
    print("   modes", sorted({str(v) for v in got["mode"]}), "space", sorted({str(v) for v in got["why_space"]}), "water", sorted({str(v) for v in got["why_dhw"]}),
          "room", sorted({v for v in got["room"] if v is not None})[:3], "tank", {v for v in got["tank"]}, "outdoor", {v for v in got["outdoor"]}, "price", [round(v, 2) for v in got["price"][:6] if v is not None],
          f"CPU s a cycle {sorted(spent)[len(spent)//2]:.2f}", flush=True)
    return c, hass


async def body():
    await house_run("plain", 0, 30, 14, 90)
    await house_run("plain, quick answer", 0, 30, 14, 1)
    await house_run("32 rooms", 32, 60, 8, 1)
    await house_run("two floors", 0, 10, 20, 1, two_zone_mode="on", lower_floor_temp_entity="sensor.indoor")

run_plain = asyncio.run(body())
