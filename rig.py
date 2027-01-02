"""Shared rig of the D16-s3 harnesses (no RESULT of its own): the repo's own plant (tests/plants.py) with every
written entity configured, driven through the real async_setup_entry / async_unload_entry / async_remove_entry."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, itertools, logging, resource, sys, tempfile, time  # noqa: E401,E402
from datetime import timedelta  # noqa: E402
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d16s3_"))
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeState, ha_setup_entry, ha_stop_event, ha_unload_entry  # noqa: E402
import plants as P  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import off_restore, pump_arbiter  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO, MODE_OFF  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

T0 = P._R11AR_T0
IDS = itertools.count()
SILENT = "switch.hp_silent"
NIGHT = {"number.hp_night_mode_start_hour": "21", "number.hp_night_mode_start_minute": "0",
         "number.hp_night_mode_end_hour": "5", "number.hp_night_mode_end_minute": "0"}
FLAG = "binary_sensor.hp_night_mode_frequency_reduction_active"
SPACE_PUMP = "switch.space_pump"
#: config key -> the entity the optimizer writes through it
WRITTEN = {"heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
           "space_setpoint_entity": "number.water_set", "heat_pump_switch_entity": "switch.hp",
           "compressor_freq_entity": "number.freq", "mixing_valve_write_entity": "number.valve",
           "vvc_pump_entity": "switch.vvc", "space_circulation_pump_entity": SPACE_PUMP,
           "heat_curve_displace_entity": "number.offset", "dhw_disinfection_switch_entity": "switch.dis",
           "heat_pump_capacity_limited_entity": SILENT}


def norm(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return v


def plant(night=None, **over):
    """night: None, 'switch' (capacity-limited switch with silent rows) or 'modbus' (night registers)."""
    dt_util.freeze(T0)
    hass = P._r11ar_hass()
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    hass.states.set(SPACE_PUMP, FakeState("on"))
    hass.states.set(SILENT, FakeState("off"))
    hass.states.set(FLAG, FakeState("off"))
    for e, v in NIGHT.items():
        hass.states.set(e, FakeState(v, attributes={"min": 0, "max": 59 if e.endswith("minute") else 23}))
    hour = T0.replace(minute=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    cfg = {**P._r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices", "dhw_enabled": True,
           "dhw_temp_entity": "sensor.dhw", "space_circulation_pump_entity": SPACE_PUMP}
    if night:
        cfg.update(heat_pump_capacity_limited_entity=SILENT if night == "switch" else FLAG,
                   quiet_silent_windows="05:00-08:00", silent_mode_fraction=0.7)
    cfg.update(over)
    entry = FakeEntry(data=cfg, entry_id=f"d16s3_{next(IDS)}")
    return hass, entry


def read(hass, ents):
    return {e: hass.states.get(e).state for e in ents}


def plan_of(duties, c):
    """The rig's plan; 'm' the modulation floor, 'f' the maximum, 'x' a plan whose last step has passed."""
    if duties[0] not in "mfx":
        return P._r11ar_plan(duties)
    plan = P._r11ar_plan("s" * 8, start=T0 - timedelta(hours=4) if duties[0] == "x" else T0)
    plan.duty_floor_kw = 1.0
    if duties[0] != "x":
        plan.power_schedule = [1.0 if duties[0] == "m" else float(c.effective_config.get("heat_pump_max_power") or 6.0)] * 8
    return plan


async def run_pass(c, duties="ssssssss", minute=2, on=True):
    c._mode = MODE_AUTO
    c._optimization_result = plan_of(duties, c)
    c._current_action = {"heat_pump_on": on, "displace_value": 2.0, "valve_target": 20.0}
    P.learners_of(c).freq_map.recommend = lambda *_a, **_k: 45.0
    c._freq_last_write = None
    await P._r11ar_cycle(c, minute)


async def start(hass, entry, duties="ssssssss", on=True, minute=2, disinfect=False):
    """Real setup, then one controlling pass whose writes the device takes; {entity: its reading then}."""
    await ha_setup_entry(integ, hass, entry)
    P._r11ar_settle(hass)
    c = entry.runtime_data
    await c._legionella.async_load()  # the stub closes the store loads the coordinator spawns
    await run_pass(c, duties, minute, on)
    P._r11ar_settle(hass)
    if disinfect:
        await c._legionella.disinfect.turn_on(dhw_blocked=False)
        P._r11ar_settle(hass)
    return c


async def off(hass, entry, cycle=True):
    c = entry.runtime_data
    await c.async_set_mode(MODE_OFF, refresh=False)
    calls = P._r11ar_settle(hass)
    if cycle:
        await P._r11ar_cycle(c, 32, post=True)
        calls += P._r11ar_settle(hass)
    return calls


def n(calls, e):
    return P._r11ar_n(calls, e)


def tail(t0):
    wall = time.perf_counter() - t0[0]
    cpu, th = time.process_time() - t0[1], time.thread_time() - t0[2]
    print(f"RESULT wall={wall:.1f} s provisional")
    print(f"RESULT thread_factor={cpu / max(th, 1e-9):.2f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


def clocks():
    return time.perf_counter(), time.process_time(), time.thread_time()


def run(coro):
    try:
        return asyncio.run(coro)
    finally:
        dt_util.freeze(None)
