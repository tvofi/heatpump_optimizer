"""A second-source house whose replay is slow when the entry is reloaded: what the last save leaves. HPO_TREE names the tree."""
from lv import *
CONF = {**BASE, "heat_pump_power_entity": "sensor.p", "hybrid_source_enabled": True, "hybrid_source_capacity_kw": 6.0,
        "hybrid_source_hold_temp": 45.0, "hybrid_source_cost": 0.9, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0}
ACTION = {"power": 1.5, "dhw_power": 0.0, "mode": "heating", "baseline_kw": 1.8, "stored_kw_th": 0.0, "comfort_kw": 0.0, "steady_cop": 3.0}
DELAY = [0.0]

def st():
    s = states({"sensor.p": "1.5"}); s["sensor.p"].attributes = {"unit_of_measurement": "kW"}
    return s

async def slow(hass, fn, *a):
    await asyncio.sleep(DELAY[0])
    return fn(*a)

async def run(wait_s):
    storage._reset_store_disk(); feed(); DELAY[0] = 0.0
    t0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc); dt_util.freeze(t0)
    h, e = Hass(st()), Entry(data=dict(CONF))
    await H.ha_setup_entry(integration, h, e); await settle(h)
    c = e.runtime_data
    for k in range(1, 5):
        dt_util.freeze(t0 + timedelta(minutes=30 * k))
        for i, v in st().items():
            h.states.set(i, v)
        await c._async_read_inputs(); c._pipeline.hub.action = dict(ACTION); c._record_accuracy()
        await c._async_save_energy_totals()
    await settle(h)
    had = doc("energy")["total_energy_kwh"]; DELAY[0] = wait_s
    dt_util.freeze(t0 + timedelta(minutes=132)); t = time.monotonic()
    await H.ha_unload_entry(integration, h, e); took = time.monotonic() - t; await settle(h)
    d = doc("energy"); led = json.dumps(doc("ledger") or {})
    one_line(f"replay_{wait_s:g}s", {"unload_s": round(took, 1), "booked_by_the_end_kwh": round(d["total_energy_kwh"] - had, 3),
             "heartbeat_age_min": round((dt_util.now() - datetime.fromisoformat(d["last_tick"])).total_seconds() / 60, 1), "ledger_bytes": len(led)})

async def main():
    logging.disable(logging.ERROR); C._await_off_loop = slow
    with no_refresh():
        await run(0.0); await run(7.0)
asyncio.run(main())
