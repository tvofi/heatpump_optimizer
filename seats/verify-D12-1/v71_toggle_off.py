"""D12-s1-71, verifier's own harness (V2/V3). Nothing of the guard's running state is set by hand.
Life: hot water ON, last confirmed cycle 10 days old, disinfection switch mapped on `control`; hourly real
refreshes until the integration itself turns the switch on. Then the option goes OFF: a new coordinator on the
same entry/store, legionella store loaded, hourly refreshes.
Metric A: hours after the option went off in which the disinfection switch still stands on.
Metric B: entities of the real platforms, hot water off, that are available AND carry a non-null
          dhw_legionella*/dhw_window*/dhw_hold* attribute (what an owner can see).
Metric C: switch writes in a house that NEVER had hot water (default options, anchor 10 days old).
Perturbation: ThermalParameters.legionella_cycle_active returns False while dhw_enabled is false.
Null: the option stays on.
Run (tree root): PYTHONPATH=tests/hastub:tests:custom_components python3 v71_toggle_off.py <shipped|gated|stays_on>
Counts; immune to load.
"""
import asyncio, importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v01_v02_dhw_off_day as V
from datetime import timedelta, timezone
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer.thermal_model import ThermalParameters as TP
C, dt_util, T0, SW = V.C, V.dt_util, V.T0, "switch.disinfect"
arm = sys.argv[1]
if arm == "gated":
    real = TP.legionella_cycle_active.fget
    TP.legionella_cycle_active = property(lambda s: s.dhw_enabled and real(s))


class House:
    def __init__(self):
        self.hass, self.sw, self.log, self.h = FakeHass(), "off", [], 0
        self.changed = T0 - timedelta(days=1)
        for w in ("on", "off"):
            async def f(call, w=w):
                self.sw = w; self.log.append((self.h, w)); self.changed = dt_util.utcnow()
                self.put_switch()  # Home Assistant shows the new state at once
            for d in ("switch", "homeassistant", "input_boolean"): self.hass.services.async_register(d, "turn_" + w, f)
        async def num(call): pass
        self.hass.services.async_register("number", "set_value", num)
        async def fc(call):
            n = dt_util.utcnow()
            return {"weather.home": {"forecast": [{"datetime": (n + timedelta(hours=i)).isoformat(), "temperature": -2.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0} for i in range(48)]}}
        self.hass.services.async_register("weather", "get_forecasts", fc)

    def put_switch(self):
        n = dt_util.utcnow(); st = FakeState(self.sw, last_updated=n); st.last_changed = self.changed; self.hass.states.set(SW, st)

    def build(self, on, eid):
        conf = V.cfg(pump_duty_mode="off", dhw_enabled=on, dhw_disinfection_switch_entity=SW, dhw_disinfection_mode="control")
        conf.pop("dhw_setpoint_entity")
        self.entry = FakeEntry(data=conf, entry_id=eid)
        self.co = C.HeatPumpOptimizerCoordinator(self.hass, self.entry); self.entry.runtime_data = self.co

    async def tick(self):
        now = T0 + timedelta(hours=self.h); dt_util.freeze(now)
        def s(e, v, u=None, a=None):
            st = FakeState(str(v), unit=u, attributes=a or {}, last_updated=now); st.last_changed = T0 - timedelta(days=1); self.hass.states.set(e, st)
        raw = [{"start": (T0 + timedelta(hours=i)).isoformat(), "end": (T0 + timedelta(hours=i + 1)).isoformat(), "value": V.price(i)} for i in range(72)]
        d = self.h // 24 * 24
        s("weather.home", "cloudy", a={"temperature": -2.0, "temperature_unit": "°C", "wind_speed_unit": "m/s", "humidity": 80.0})
        s("sensor.price", 1, "SEK/kWh", {"raw_today": raw[d:d + 24], "raw_tomorrow": raw[d + 24:d + 48]})
        s("sensor.in", 21.0, "°C"); s("sensor.out", -2.0, "°C"); s("sensor.tank", 50.0, "°C")
        s("number.pump_space", 21.0, "°C", {"min": 5, "max": 30, "step": .5}); self.put_switch()
        self.co.data = await self.co._async_update_data()
        for _ in range(20): await asyncio.sleep(0)
        self.h += 1


def visible(H):
    out = {}
    for p in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
        got = []; asyncio.run(importlib.import_module("heatpump_optimizer." + p).async_setup_entry(H.hass, H.entry, got.extend))
        for e in got:
            e.hass = H.hass
            a = getattr(e, "extra_state_attributes", None) or {}
            k = {x: v for x, v in a.items() if x.startswith(("dhw_legionella", "dhw_window", "dhw_next", "dhw_hold")) and v not in (None, False, [], {})}
            if k: out[type(e).__name__] = (bool(e.available), sorted(k))
    return out


C.async_get_clientsession = V.OM.async_get_clientsession = lambda *a, **k: V.NoNet()
dt_util.DEFAULT_TIME_ZONE = timezone.utc; dt_util.freeze(T0)
H = House(); H.build(True, "life")
async def life():
    g = H.co._legionella; g.last_cycle = T0 - timedelta(days=10); await g.async_save()
    while H.sw != "on" and H.h < 30: await H.tick()
    print(f"DETAIL opened at hour {H.h - 1 if H.sw == 'on' else None}; cycle={H.co._legionella.cycle}; writes={H.log}")
    H.build(arm == "stays_on", "life"); await H.co._legionella.async_load()
    print("DETAIL restored cycle:", H.co._legionella.cycle, "memo", H.co._legionella.disinfect.memo, "owned", H.co._legionella.disinfect.owned)
    on = 0
    for _ in range(10): await H.tick(); on += H.sw == "on"
    return on
on = asyncio.run(life())
print(f"DETAIL all writes={H.log}\nRESULT {arm}_hours_switch_on_after_option={on} of 10 h\nRESULT {arm}_due_in_hours={H.co.data.get('dhw_legionella_due_in_hours')}")
v = visible(H); print("DETAIL entities", v); print(f"RESULT {arm}_available_entities_leaking={sum(a for a, _ in v.values())} of {len(v)}")
N = House(); N.build(False, "never")
async def never():
    N.co._legionella.counted_from = T0 - timedelta(days=10)
    for _ in range(12): await N.tick()
asyncio.run(never()); print(f"RESULT {arm}_never_had_hot_water_switch_writes={len(N.log)}\nRESULT {arm}_never_due={N.co.data.get('dhw_legionella_due_in_hours')}\nRESULT load1={os.getloadavg()[0]:.2f}")
