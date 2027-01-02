"""A full house without a solve: its settings, its states and one interval of its books."""
from lv import *
from house import full_states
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

T0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc)
