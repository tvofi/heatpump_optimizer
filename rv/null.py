"""Null control of the final review: whole entries (set-up, real solves, a reload, an unload, a removal) in kinds of house the builder did not run.
PYTHONPATH=tests:tests/hastub python3 null.py <house>   from the root of a checkout; prints commands, stores and the record's sums."""
import asyncio, hashlib, json, sys, random
from datetime import datetime, timedelta, timezone
import harness  # noqa: F401
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
from homeassistant.helpers import storage
from homeassistant.util import dt as sdt
import heatpump_optimizer as integ
import uuid
from heatpump_optimizer import running_signal as rs
try:
    from heatpump_optimizer import day_record as dr
except ImportError:
    dr = None
START = datetime(2026, 12, 1, 5, 7, 13, tzinfo=timezone.utc)
BASE = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in",
        "outdoor_temp_entity": "sensor.out", "heat_pump_power_entity": "sensor.p", "compressor_freq_sensor": "sensor.hz", "grid_fee": 0.45,
        "heat_pump_switch_entity": "switch.hp", "space_setpoint_entity": "number.space", "optimization_interval": 30}
TANK = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw", "dhw_setpoint_entity": "number.dhw"}
def zone(i, slab):
    return {"group_id": f"z{i}", "label": f"Z{i}", "rooms": [], "thermal_mass_kwh_per_k": 3.0, "ua_share": 1.0 + i / 4, "emitter_share": 1.0,
            "emitter_kind": "slab" if slab else "direct", "slab_mass_kwh_per_k": 2.0 if slab else 0.0, "slab_transfer_kw_per_k": 0.4 if slab else 0.0,
            "sensor_entity": f"sensor.z{i}"}
HOUSES = {
    "three zone groups, one on a slab": {**BASE, **TANK, "zone_groups": [zone(0, False), zone(1, True), zone(2, False)]},
    "two floors, slab, buffer, valve written": {**BASE, **TANK, "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.low", "floor_return_temp_entity": "sensor.ret",
        "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "buffer_tank_volume": 300.0, "buffer_tank_temp_entity": "sensor.buf",
        "slab_thermal_mass": 4.0, "slab_heat_transfer": 0.5},
    "slab, one zone": {**BASE, **TANK, "upper_floor_emitter": "slab", "slab_thermal_mass": 6.0, "slab_heat_transfer": 0.6, "floor_return_temp_entity": "sensor.ret"},
    "combi store, layered": {**BASE, **TANK, "combi_store": "layered", "buffer_tank_volume": 500.0, "buffer_tank_temp_entity": "sensor.buf"},
    "two tanks, four-way valve": {**BASE, **TANK, "topology_layout": "two_tank_4way", "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.low",
        "buffer_tank_volume": 300.0, "buffer_tank_temp_entity": "sensor.buf", "mixing_valve_mode": "manual"},
    "the pump cooling": {**BASE, **TANK, "heat_pump_mode_entity": "select.mode"},
    "no hot water": {**BASE, "dhw_enabled": False},
    "no meter, no thermometer": {k: v for k, v in {**BASE, "dhw_enabled": False}.items() if k not in ("heat_pump_power_entity", "compressor_freq_sensor", "indoor_temp_entity", "outdoor_temp_entity")},
}
VALUES = {"sensor.in": (20.9, "\u00b0C"), "sensor.out": (-4.0, "\u00b0C"), "sensor.dhw": (47.0, "\u00b0C"), "sensor.low": (20.2, "\u00b0C"), "sensor.ret": (26.0, "\u00b0C"),
          "sensor.buf": (38.0, "\u00b0C"), "sensor.z0": (20.9, "\u00b0C"), "sensor.z1": (20.1, "\u00b0C"), "sensor.z2": (19.7, "\u00b0C"), "number.valve": (20.0, "\u00b0C"),
          "number.space": (35.0, "\u00b0C"), "number.dhw": (48.0, "\u00b0C"), "sensor.hz": (0, "Hz"), "sensor.p": (0.0, "kW"), "switch.hp": ("on", None)}


async def body(name):
    cfg = HOUSES[name]
    random.seed(1)
    storage._DISK.clear()
    sdt.freeze(START)
    hass = FakeHass()
    hour = START.replace(minute=0, second=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (hour + timedelta(hours=h - 2)).isoformat(), "value": round(0.5 + 0.13 * ((h * 7) % 5), 3)} for h in range(60)]}))
    hass.states.set("weather.home", FakeState("cloudy", attributes={"temperature": -4.0}))

    def feel(k, kw):
        for e, (v, unit) in VALUES.items():
            if isinstance(v, str):
                hass.states.set(e, FakeState(v))
                continue
            if e == "sensor.p":
                v = kw
            elif e == "sensor.hz":
                v = 45 if kw > 0.1 else 0
            elif e not in ("number.space", "number.dhw", "number.valve"):
                v = round(v + 0.2 * ((k * 5) % 7 - 3) / 3, 2)
            hass.states.set(e, FakeState(str(v), unit=unit))
        if "heat_pump_mode_entity" in cfg:
            hass.states.set("select.mode", FakeState("cool" if 3 <= k < 7 else "heat", attributes={"options": ["heat", "cool", "auto"]}))
    feel(0, 0.0)
    entry = FakeEntry(data=cfg, entry_id="nul")
    await ha_setup_entry(integ, hass, entry)
    n, rows, booked, actions, led, early = 12, None, [0.0, 0.0], [], [], [0.0, 0.0]
    for k in range(n):
        at = START + timedelta(minutes=30 * k)
        sdt.freeze(at)
        if k == 7:
            e = entry.runtime_data
            led.append([e._energy_totals, e._ledger.as_dict()])
            was = [e._energy_totals["total_energy_kwh"], e._energy_totals["total_cost"]]
            await ha_unload_entry(integ, hass, entry)
            await ha_setup_entry(integ, hass, entry)
            e = entry.runtime_data._energy_totals
            early = [was[0] - e["total_energy_kwh"], was[1] - e["total_cost"]]
        c = entry.runtime_data
        await c.async_refresh()
        a = c._current_action or {}
        actions.append({x: a.get(x) for x in ("mode", "power", "dhw_power", "space_reason", "dhw_reason")})
        sdt.freeze(at + timedelta(seconds=40))
        feel(k, round((a.get("power") or 0) + (a.get("dhw_power") or 0), 3))
        rs.note(rs.signal_for(c), sdt.now())
        sdt.freeze(at + timedelta(seconds=75))
        rs.confirm(rs.signal_for(c), sdt.now())
    c = entry.runtime_data
    led.append([c._energy_totals, c._ledger.as_dict()])
    booked = [c._energy_totals["total_energy_kwh"] + early[0], c._energy_totals["total_cost"] + early[1]]
    if dr:
        cells = dr.record_of(c).ring.cells
        rows = [round(sum(v for v in cells[x] if v != dr.NONE) / dr.COLUMNS[x][0], 3) for x in ("space", "dhw", "cost", "on")] + [
            {x: sum(v != dr.NONE for v in cells[x]) for x in dr.COLUMNS}, sorted({dr.record_of(c).ring.codes[v] for x in ("mode", "why_space", "why_dhw") for v in cells[x] if v != dr.NONE})]
    sdt.freeze(START + timedelta(hours=6))
    ok = await ha_unload_entry(integ, hass, entry)
    disk = {k: v for k, v in storage._DISK.items() if not k.endswith("_day_record")}
    had = [k for k in storage._DISK if k.endswith("_day_record")]
    await integ.async_remove_entry(hass, entry)
    after = [k for k in storage._DISK if k.endswith("_day_record")]
    calls = json.dumps(hass.services.calls, sort_keys=True, default=str)
    out = {"house": name, "unloaded": ok, "commands": len(hass.services.calls), "commands_sha": hashlib.sha256(calls.encode()).hexdigest()[:16],
           "actions_sha": hashlib.sha256(json.dumps(actions, sort_keys=True, default=str).encode()).hexdigest()[:16],
           "ledger_sha": hashlib.sha256(json.dumps(led, sort_keys=True, default=str).encode()).hexdigest()[:16],
           "stores": {k.replace("heatpump_optimizer_nul_", ""): hashlib.sha256(v.encode()).hexdigest()[:12] for k, v in sorted(disk.items())},
           "store_bytes": sum(map(len, disk.values()))}
    print("NULL", json.dumps(out, sort_keys=True))
    print("MODES", sorted({str(a["mode"]) for a in actions}), "heating steps", sum((a["power"] or 0) > 0.1 for a in actions), "water steps", sum((a["dhw_power"] or 0) > 0.1 for a in actions))
    print("RECORD", "booked", [round(x, 3) for x in booked], "rows space dhw cost on, filled, codes", rows, "| file before, after removal", had, after)

asyncio.run(body(sys.argv[1]))
