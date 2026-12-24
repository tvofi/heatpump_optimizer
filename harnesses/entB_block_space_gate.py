"""entB_block_space_gate -- D17, switch.block_space ("Holds space heating at zero for two hours").

Metric: space_gate_open_under_block = 1 when, after BlockSpaceSwitch.async_turn_on on a real
coordinator whose current step is a space-heating step (pump duty control "control", Tuya-style
mode select offering Heating / DHW (Hot Water) / Heating + DHW, a supply switch), the published
action says space power 0 while the pump is left in a mode that serves heating with its supply
switch on (so the pump keeps heating the house); 0 when the pump is gated off space heat.
Command (repo root): PYTHONPATH=tests/hastub python3 <path>/entB_block_space_gate.py [--perturb]
Expected: baseline RESULT space_gate_open_under_block=1 ; --perturb RESULT space_gate_open_under_block=0
Null control: RESULT null_unblocked_gate_open=1 under both readings (no block: heating is wanted).
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: linux sandbox.
Instrumented symbol: heatpump_optimizer.pump_arbiter._without_block (drops the blocked duty to "idle").
Perturbation (--perturb): mock.patch.object(pump_arbiter, "_without_block", ...) so a space duty
dropped by a space block with nothing left is served as the hot-water-only row (the mode gate),
instead of the idle row that leaves the Heating mode in place.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, tempfile, time
from datetime import timedelta
from unittest import mock
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "tests", "hastub"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
tempfile.mkdtemp()  # nothing written to disk; the stub Store is in memory
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
import heatpump_optimizer.coordinator as cm
from heatpump_optimizer import switch as sw, pump_arbiter, boost

OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Off"]


class QueueHass(FakeHass):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.pending = []

    def async_create_task(self, coro, name=None, eager_start=True):
        self.pending.append(coro)
        return None


async def drain(hass):
    while hass.pending:
        await hass.pending.pop(0)


def build(entry_id):
    hass = QueueHass()
    orig = hass.services.async_call

    async def reflect(domain, service, data=None, *a, **k):  # the device takes what is written
        r = await orig(domain, service, data, *a, **k)
        eid = (data or {}).get("entity_id")
        old = hass.states.get(eid) if isinstance(eid, str) else None
        attrs = dict(getattr(old, "attributes", {}) or {})
        if service == "select_option":
            hass.states.set(eid, FakeState(data["option"], attributes=attrs))
        elif service in ("turn_on", "turn_off") and domain == "switch":
            hass.states.set(eid, FakeState(service[5:], attributes=attrs))
        return r
    hass.services.async_call = reflect
    for k, v in {"sensor.indoor": "21.5", "sensor.outdoor": "3.0", "switch.hp": "on"}.items():
        hass.states.set(k, FakeState(v))
    hass.states.set("select.hp_mode", FakeState("Heating + DHW", attributes={"options": OPTS}))
    hass.states.set("sensor.tank", FakeState("45.0", attributes={"unit_of_measurement": "°C"}))
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank",
           "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.hp_mode", "pump_duty_mode": "control"}
    entry = FakeEntry(data=cfg)
    entry.entry_id = entry_id
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def nf(*a, **k):
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nf
    added = []

    def add(ents):
        for e in ents:
            e.hass = hass
        added.extend(ents)
    entry.runtime_data = coord
    asyncio.run(sw.async_setup_entry(hass, entry, add))
    return hass, coord, {e._attr_translation_key: e for e in added}


async def cycle(hass, coord):
    await drain(hass)
    coord.data = await coord._async_update_data()
    await drain(hass)


def gate_open(hass):
    return int(hass.states.get("switch.hp").state == "on" and "Heating" in hass.states.get("select.hp_mode").state)


def scenario(press_block, tag):
    hass, coord, sws = build(f"entb_bsg_{tag}")
    asyncio.run(cycle(hass, coord))
    planned_space = coord.data["current_action"]["power"]
    if press_block:
        asyncio.run(sws["block_space"].async_turn_on())
        asyncio.run(drain(hass))
        asyncio.run(cycle(hass, coord))
    a = coord.data["current_action"]
    return planned_space, sws["block_space"].is_on, a["power"], gate_open(hass), hass.states.get("select.hp_mode").state


real = pump_arbiter._without_block


def fixed(coord, duty, now):
    out = real(coord, duty, now)
    held = boost.held_for(coord)
    if out == "idle" and duty in ("space", "both", None) and held.block_in_force(boost.CHANNEL_SPACE, now) \
            and not held.block_in_force(boost.CHANNEL_DHW, now):
        return "dhw"
    return out


def main():
    perturb = "--perturb" in sys.argv
    t0, c0 = time.time(), time.process_time()
    ctx = mock.patch.object(pump_arbiter, "_without_block", fixed) if perturb else mock.patch.object(pump_arbiter, "_without_block", real)
    with ctx:
        planned, on, pw, gate, mode = scenario(True, "b" + str(perturb))
        _, _, _, null_gate, _ = scenario(False, "n" + str(perturb))
    print(f"# planned space kW before press={planned} block is_on={on} published space kW={pw} pump mode={mode}")
    print(f"RESULT planned_space_kw_before_press={planned}")
    print(f"RESULT published_space_kw_under_block={pw}")
    print(f"RESULT space_gate_open_under_block={int(on and pw == 0.0 and gate)}")
    print(f"RESULT null_unblocked_gate_open={null_gate}")
    print(f"RESULT wall_s={time.time() - t0:.1f}")


if __name__ == "__main__":
    main()
