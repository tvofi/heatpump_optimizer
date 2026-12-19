"""D1 M1 (s1/m1c): torn-down coordinators kept alive by pump_arbiter's per-coordinator state.

Metric: alive_after_reloads = number of HeatPumpOptimizerCoordinator instances, other than the one
  loaded, that survive gc.collect() after N reloads (unload + setup through the entry manager's
  order on a real asyncio loop with a ThreadPoolExecutor), each generation having run one full
  cycle. Key: weakrefs to the coordinator objects production built (entry.runtime_data), not a
  label. retention = the module-global path from which the first survivor is reachable.
  retained_kib = tracemalloc's traced-memory growth from after reload 1 to after reload N
  (provisional: a memory number).
Instrumented symbols: heatpump_optimizer.pump_arbiter:note_supply (stores ArbiterState.wiring),
  pump_arbiter:release_supply (unload; leaves it), pump_arbiter._STATES (WeakKeyDictionary).
Perturbation: --perturb clear_wiring  -> release_supply also sets ``held.wiring = None`` (one line);
  alive_after_reloads must fall from N to 0.
Null control: --config minimal_off -> an install whose plan never actuates (mode off), so note_supply
  never runs; alive_after_reloads must be 0 at baseline too.
Command: cd <repo root> && PYTHONPATH=tests/hastub python3 <this file> [--n 5] [--config full|minimal|minimal_off] [--perturb clear_wiring]
Expected at baseline 20d2f3a9: alive_after_reloads=N (=5) for full and minimal; 0 with the perturbation; 0 for minimal_off.
Machine: 4-core shared Linux box, Python 3.14.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rl  # noqa: E402  (thread pin + tracker patch before numpy / the integration)

import asyncio  # noqa: E402
import gc  # noqa: E402
import logging  # noqa: E402
import time  # noqa: E402
import tracemalloc  # noqa: E402
import weakref  # noqa: E402
from datetime import timedelta  # noqa: E402

from homeassistant.util import dt as dt_util  # noqa: E402

import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402

N = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 5
CFG = sys.argv[sys.argv.index("--config") + 1] if "--config" in sys.argv else "full"
PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None

if PERTURB == "clear_wiring":
    _orig_rs = pa.release_supply

    def _rs(held):
        _orig_rs(held)
        held.wiring = None  # the one-line fix: drop what note_supply stored
    pa.release_supply = _rs

BASE = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
        "frost_hold": False, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
CONFIGS = {
    "minimal": dict(BASE),
    "minimal_off": dict(BASE),
    "full": {**BASE, "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "control",
             "heat_pump_mode_entity": "select.hp_mode", "dhw_tank_volume": 180.0},
}
NOTE_SUPPLY_CALLS = [0]
_orig_ns = pa.note_supply


def _ns(*a, **k):
    NOTE_SUPPLY_CALLS[0] += 1
    return _orig_ns(*a, **k)


pa.note_supply = _ns


def seed(hass):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", rl.FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.3 * (h % 6), 3)}
        for h in range(48)]}))
    t = dt_util.utcnow()
    hass.states.set("sensor.indoor", rl.FakeState("21.0", last_updated=t, unit="°C"))
    hass.states.set("sensor.outdoor", rl.FakeState("-2.0", last_updated=t, unit="°C"))
    hass.states.set("switch.hp", rl.FakeState("on", last_updated=t))
    hass.states.set("select.hp_mode", rl.FakeState("heat", last_updated=t, attributes={"options": ["heat", "dhw"]}))


async def wait_cycle(c, timeout=120):
    t0 = time.time()
    while time.time() - t0 < timeout:
        await asyncio.sleep(0.1)
        if c._last_optimization is not None and c._refresh_task is None:
            return True
        if CFG == "minimal_off" and c.data is not None and time.time() - t0 > 1.0:
            return True
    return False


async def main():
    logging.getLogger().setLevel(logging.ERROR)
    hass = rl.RealHass()
    hass.config_entries.integration = integ
    seed(hass)
    entry = rl.FakeEntry(data=dict(CONFIGS[CFG]))
    entry.version, entry.minor_version = 7, 2
    hass.config_entries.entries.append(entry)
    refs, cycles = [], 0
    await rl.ha_setup_entry(integ, hass, entry)
    if CFG == "minimal_off":
        await entry.runtime_data.async_set_mode("off", refresh=False)
    cycles += await wait_cycle(entry.runtime_data)
    tracemalloc.start()
    base_mem = None
    for i in range(N):
        refs.append(weakref.ref(entry.runtime_data))
        await hass.config_entries.async_reload(entry.entry_id)
        c = entry.runtime_data
        if CFG == "minimal_off":
            await c.async_set_mode("off", refresh=False)
        cycles += await wait_cycle(c)
        del c
        await asyncio.sleep(0.3)
        gc.collect()
        if i == 0:
            base_mem = tracemalloc.get_traced_memory()[0]
    gc.collect()
    gc.collect()
    end_mem = tracemalloc.get_traced_memory()[0]
    alive = [r for r in refs if r() is not None]
    print(f"RESULT config={CFG} perturb={PERTURB}")
    print(f"RESULT reloads={N}")
    print(f"RESULT cycles_completed={cycles}")
    print(f"RESULT note_supply_calls={NOTE_SUPPLY_CALLS[0]}")
    print(f"RESULT alive_after_reloads={len(alive)}")
    print(f"RESULT retained_kib_reload1_to_N={(end_mem - base_mem) / 1024:.0f} (provisional, tracemalloc)")
    if alive:
        roots = {id(hass): "hass", id(hass.data): "hass.data", id(rl.REG): "REG", id(entry): "entry"}
        for p in rl.retention_paths(alive[0](), roots, max_paths=4):
            print(f"  retention: {p}")
    in_states = sum(1 for k in list(pa._STATES.keys()) if k is not entry.runtime_data)
    print(f"RESULT pump_arbiter_states_for_dead_coordinators={in_states}")
    await rl.ha_unload_entry(integ, hass, entry)
    hass.executor.shutdown(wait=True)


asyncio.run(main())
cmod._shutdown_process_pool()
rl.tail_results()
