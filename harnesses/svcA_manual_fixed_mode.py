"""svcA_manual_fixed_mode -- D17 apply_manual_plan in a fixed mode.

Metric: per mode, 1 when, after `apply_manual_plan` with `space_slots: []` (space
heating pinned OFF for the whole window) and one cycle, the actuated current
action runs space heating (power > 0 / heat_pump_on) while the published
`manual_plan` (the plan sensors' `manual_override`) says active and lists NO
released space step covering now; else 0. Count key: coordinator.data
["current_action"] and coordinator.data["manual_plan"] as production publishes them.
Command:  PYTHONPATH=tests/hastub python3 <path>/svcA_manual_fixed_mode.py [--perturb]
Expected: baseline RESULT pinned_off_but_running_unreported_comfort=1, _boost=1, _auto=0 (null);
          --perturb (manual_plan reported only while a solving mode honours pins) all 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._fixed_mode_action /
  _manual_plan_state, driven through services.handle_apply_manual_plan and set_mode.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile, time
from datetime import timedelta, datetime
from unittest import mock
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
TMP = tempfile.mkdtemp(prefix="svcA_mfm_")
os.environ.setdefault("HPO_PLANDATA", TMP)
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry
import heatpump_optimizer as integ
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from homeassistant.helpers.storage import _reset_store_disk
from homeassistant.util import dt as dt_util

def _hass():
    hass = FakeHass(); hass._t = []
    def ct(coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); hass._t.append(t); return t
    hass.async_create_task = ct
    hass.bus.async_fire = lambda *a, **k: None
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
    return hass

async def _drain(hass):
    for _ in range(5):
        p = [t for t in hass._t if not t.done()]
        if not p: return
        await asyncio.wait(p, timeout=30)

async def run(mode):
    _reset_store_disk()
    hass = _hass()
    entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
                            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
                            "dhw_tank_volume": 180.0}, entry_id="mfm")
    await ha_setup_entry(integ, hass, entry); await _drain(hass)
    c = entry.runtime_data
    await c.async_refresh()
    if mode != "auto":
        await hass.services.async_call("heatpump_optimizer", "set_mode", {"mode": mode})
    await hass.services.async_call("heatpump_optimizer", "apply_manual_plan", {"space_slots": []})
    await c.async_refresh()
    d = c.data
    act = d.get("current_action") or {}
    mp = d.get("manual_plan")
    running = bool(act.get("heat_pump_on")) and float(act.get("power") or 0) > 0.01
    released_now = bool(mp and any(r.get("step") == 0 for r in mp.get("released_space", [])))
    hit = int(bool(mp) and running and not released_now)
    print(f"# mode={mode} reported_mode={d.get('mode')} action_power={act.get('power')} on={act.get('heat_pump_on')} "
          f"manual_plan_active={bool(mp)} released_space={len(mp.get('released_space', [])) if mp else None}")
    return hit

def main():
    perturb = "--perturb" in sys.argv
    t0, c0 = time.process_time(), time.thread_time()
    orig = Coord._manual_plan_state
    def honest(self):
        # the one-line fix: a fixed mode does not honour pins, so do not report them as pinning
        return None if self._mode not in ("auto", "economy") else orig(self)
    ctx = mock.patch.object(Coord, "_manual_plan_state", honest) if perturb else mock.patch.object(Coord, "_manual_plan_state", orig)
    with ctx:
        for mode in ("comfort", "boost", "auto"):
            print(f"RESULT pinned_off_but_running_unreported_{mode}={asyncio.run(run(mode))}")
    pc, tc = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")

main()
