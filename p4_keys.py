"""Which stores a house keeps, and what stands in them after a few intervals. No solve runs."""
import sys
from lv import *
CONF = {**BASE, "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow", "heat_pump_power_entity": "sensor.p",
        "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, "house_power_entity": "sensor.house_power",
        "heat_pump_fault_text_entities": ["sensor.fault"], "room_temperature_entities": ["sensor.r1", "sensor.r2"],
        "debug_collect_enabled": True, "scenario_savings_enabled": True}
ACTION = {"power": 1.5, "dhw_power": 0.0, "mode": "heating", "baseline_kw": 1.8, "stored_kw_th": 0.0, "comfort_kw": 0.0, "steady_cop": 3.0}

async def cycle(c, h, at):
    dt_util.freeze(at)
    for k, v in full_states({"sensor.p": "1.5", "sensor.indoor": "20.6"}).items():
        h.states.set(k, v)
    await c._async_read_inputs()
    c._pipeline.hub.action = dict(ACTION)
    c._record_accuracy()
    c._track_realised_peak()
    await c._async_save_accuracy(); await c._async_save_energy_totals()
    await c._async_watch_learning_drift()

async def main():
    logging.disable(logging.ERROR); inline_model_work()
    storage._reset_store_disk(); feed()
    t0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc)
    dt_util.freeze(t0)
    h, e = House(), Entry(data=dict(CONF))
    with no_refresh():
        await H.ha_setup_entry(integration, h, e); await settle(h)
        c = e.runtime_data
        for k in range(1, 7):
            await cycle(c, h, t0 + timedelta(minutes=30 * k))
        print("kept at idle:", sorted(t.get_coro().__qualname__ for t in c.tasks._kept))
        for k in sorted(DISK):
            print(k, len(DISK[k]), DISK[k][:160])
        print("--- unload")
        await H.ha_unload_entry(integration, h, e); await settle(h)
        for k in sorted(DISK):
            print(k, len(DISK[k]), DISK[k][:260])
asyncio.run(main())
