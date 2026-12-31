"""The config and states that reach every d1-lifecycle registration. Imported by h3/h4; not a harness."""
from rig import *

FULL = {**BASE, "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
        "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow", "heat_pump_dhw_booster_entity": "binary_sensor.booster",
        "heat_pump_defrost_entity": "binary_sensor.defrost", "peak_guard_enabled": True, "house_power_entity": "sensor.house_power",
        "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 45.0, "heat_pump_power_entity": "sensor.p",
        "away_enabled": True, "away_presence_entity": "binary_sensor.presence", "holiday_calendar_entity": "calendar.holidays",
        "space_circulation_pump_entity": "switch.circ", "heat_pump_fault_text_entities": ["sensor.fault"],
        "room_temperature_entities": ["sensor.r1", "sensor.r2"], "debug_collect_enabled": True, "scenario_savings_enabled": True,
        "hybrid_source_enabled": True, "mixing_valve_mode": "none", "hybrid_source_capacity_kw": 6.0, "hybrid_source_hold_temp": 45.0,
        "system_identification_enabled": True, "dhw_disinfection_switch_entity": "switch.disinf"}
FULL_STATES = {"select.pump_mode": "DHW+Heating", "number.dhw_set": "50", "number.water_set": "35", "binary_sensor.booster": "off",
               "binary_sensor.defrost": "off", "sensor.house_power": "2.0", "sensor.p": "1.0", "binary_sensor.presence": "on",
               "calendar.holidays": "off", "switch.circ": "on", "sensor.fault": "none", "sensor.r1": "21.0", "sensor.r2": "20.5",
               "switch.disinf": "off"}
ATTRS = {"select.pump_mode": {"options": ["Heating", "DHW", "DHW+Heating", "Cooling"]}, "number.dhw_set": {"min": 20, "max": 65, "step": 1},
         "number.water_set": {"min": 20, "max": 60, "step": 1, "unit_of_measurement": "°C"}, "sensor.house_power": {"unit_of_measurement": "kW"},
         "sensor.p": {"unit_of_measurement": "kW"}, "binary_sensor.presence": {"device_class": "presence"}}
CONFIG = {k: v for k, v in FULL.items()}


def full_states(over=None):
    now = dt_util.utcnow()
    return {k: FakeState(v, attributes=dict(ATTRS.get(k, {})), last_updated=now) for k, v in {**VALUES, **FULL_STATES, **(over or {})}.items()}


def refresh_states(hass, over=None):
    for i, v in full_states(over).items():
        old = hass.states.get(i)
        if over is None or i not in over:
            v.state = getattr(old, "state", v.state)
        v.last_changed = dt_util.utcnow() - timedelta(days=1)
        hass.states.set(i, v)


class House(Hass):
    """Service calls suspend for `latency` s, then land in the state the entity reports."""
    latency = 0.0
    is_running = True

    def __init__(self, st=None):
        super().__init__(st if st is not None else full_states())
        call = self.services.async_call
        self.writes = []

        async def slow(domain, service, data=None, blocking=False, context=None, **k):
            if self.latency:
                await asyncio.sleep(self.latency)
            self.writes.append((time.monotonic(), domain, service, dict(data or {})))
            out = await call(domain, service, data, blocking, context, **k)
            eid = (data or {}).get("entity_id")
            new = {"turn_on": "on", "turn_off": "off"}.get(service, (data or {}).get("value", (data or {}).get("option")))
            if eid and new is not None and self.states.get(eid) is not None:
                old = self.states.get(eid)
                self.fire(eid, FakeState(str(new), attributes=dict(old.attributes), last_updated=dt_util.utcnow()))
            return out
        self.services.async_call = slow
        self.bus.async_fire = lambda *a, **k: None
