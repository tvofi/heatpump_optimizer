"""Lens-2 harness for D17-k3-8 (independent).

Doc promise: README.md:787 'Block Space Heating | Holds space heating at zero for two hours';
README.md:813 'the blocked duty is held at zero and the pump arbiter drops it'.
Metric: over a scan of frozen clock times (hourly across a day, cold weather), on a mode-select install
(Heating / DHW (Hot Water) / Heating + DHW, supply switch, pump_duty_mode=control), take the arms where the
UNBLOCKED cycle leaves the pump able to heat the house (supply switch on, select option containing
'Heating'). Press switch.block_space (BlockSpaceSwitch.async_turn_on) and run one more cycle; count the arms
where the pump is STILL able to heat the house (switch on, mode contains 'Heating'). Also record the
mode written by the step tick (pump_arbiter.supply_tick) if exposed. The device reflects every write.
Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k3-8.py
"""
import os, sys, asyncio, tempfile, logging
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
from datetime import timedelta, datetime, timezone
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "custom_components", "tests/hastub")]
logging.disable(logging.WARNING)
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
import heatpump_optimizer.coordinator as cm
from heatpump_optimizer import switch as sw

OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Off"]


class Q(FakeHass):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.q = []
        self.writes = []

    def async_create_task(self, coro, name=None, eager_start=True):
        self.q.append(coro)


async def drain(h):
    while h.q:
        await h.q.pop(0)


def make(tag, when, indoor):
    dt_util.freeze(when)
    h = Q()
    orig = h.services.async_call

    async def call(domain, service, data=None, *a, **k):
        r = await orig(domain, service, data, *a, **k)
        eid = (data or {}).get("entity_id")
        if isinstance(eid, str):
            old = h.states.get(eid)
            attrs = dict(getattr(old, "attributes", {}) or {})
            if service == "select_option":
                h.states.set(eid, FakeState(data["option"], attributes=attrs)); h.writes.append(data["option"])
            elif domain == "switch" and service in ("turn_on", "turn_off"):
                h.states.set(eid, FakeState("on" if service == "turn_on" else "off", attributes=attrs))
                h.writes.append(service)
        return r
    h.services.async_call = call
    h.states.set("sensor.in", FakeState(str(indoor)))
    h.states.set("sensor.out", FakeState("-6.0"))
    h.states.set("switch.pump", FakeState("on"))
    h.states.set("select.pump_mode", FakeState("Heating", attributes={"options": OPTS}))
    h.states.set("sensor.tank", FakeState("50.0", attributes={"unit_of_measurement": "°C"}))
    e = FakeEntry(data={"tibber_token": "t", "weather_entity": "weather.w", "indoor_temp_entity": "sensor.in",
                        "outdoor_temp_entity": "sensor.out", "dhw_tank_volume": 180.0, "dhw_temp_entity": "sensor.tank",
                        "heat_pump_switch_entity": "switch.pump", "heat_pump_mode_entity": "select.pump_mode",
                        "pump_duty_mode": "control"})
    e.entry_id = tag
    c = cm.HeatPumpOptimizerCoordinator(h, e)
    hr = when.replace(minute=0, second=0, microsecond=0)
    c._prices = [{"total": round(0.9 + 0.4 * ((h_ * 5) % 7) / 7, 4), "level": "NORMAL",
                  "starts_at": (hr + timedelta(hours=h_ - 1)).isoformat()} for h_ in range(48)]
    c._weather_forecast = [{"datetime": (hr + timedelta(hours=h_)).isoformat(), "temperature": -6.0, "wind_speed": 4.0,
                            "precipitation": 0.0, "humidity": 80.0} for h_ in range(48)]

    async def none(*a, **k):
        return None
    c._fetch_tibber_prices = c._fetch_weather_forecast = c._fetch_solar_forecast = none
    ents = []
    e.runtime_data = c
    asyncio.run(sw.async_setup_entry(h, e, lambda es: [setattr(x, "hass", h) or ents.append(x) for x in es]))
    return h, c, {x._attr_translation_key: x for x in ents}


async def cyc(h, c):
    await drain(h)
    c.data = await c._async_update_data()
    await drain(h)


def heats(h):
    return h.states.get("switch.pump").state == "on" and "Heating" in h.states.get("select.pump_mode").state


def arm(tag, when, indoor, press):
    h, c, s = make(tag, when, indoor)
    asyncio.run(cyc(h, c))
    pre = (heats(h), c.data["current_action"].get("power"), h.states.get("select.pump_mode").state)
    if press:
        asyncio.run(s["block_space"].async_turn_on()); asyncio.run(drain(h))
        when2 = when + timedelta(minutes=1)
        dt_util.freeze(when2)
        asyncio.run(cyc(h, c))
    post = (heats(h), c.data["current_action"].get("power"), h.states.get("select.pump_mode").state,
            s["block_space"].is_on)
    return pre, post


def main():
    base = datetime(2026, 1, 14, 0, 7, tzinfo=timezone.utc)
    space_arms = open_under_block = 0
    rows = []
    for i in range(0, 24, 2):
        for indoor in (19.5, 20.5):
            when = base + timedelta(hours=i)
            pre, post = arm(f"k38_{i}_{indoor}", when, indoor, True)
            if pre[0] and (pre[1] or 0) > 0:
                space_arms += 1
                if post[0] and post[3]:
                    open_under_block += 1
            rows.append((i, indoor, pre, post))
    for r in rows:
        print("#", r)
    dt_util.freeze(None)
    print(f"RESULT space_arms_before_press={space_arms}")
    print(f"RESULT still_heating_house_under_block={open_under_block}")


main()
