"""D10-s2 repair-notice lifecycle: Gold rule `repair-issues`.

Metric A (removal): persistent repair notices of an entry still in the issue
registry after Home Assistant unloads and removes that entry.
Metric B (switched off): persistent notices still up after the option that
gives the notice its meaning is turned off and the reloaded entry has run
CYCLES input cycles plus the per-cycle legionella/frequency/COP watchers.
Keyed on the delivered registry content (domain, issue_id), not on kwargs.
Every notice is raised by its own production writer.
Run:  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 \
      dev/audit/rounds/round13/D10/s2/repairs_lifecycle.py
Expected: see REPORT.md, exact counts.
Perturbation (in memory, printed as *_perturbed): async_remove_entry also
clears the entry's persistent notices / the disabled branch clears its two.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, logging, sys, time
P0, T0 = time.process_time(), time.thread_time()
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import const as c, coordinator as cm, issues, legionella, legionella_notices

CYCLES = 5
BASE = {"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
        "min_temperature": 17.0, "max_temperature": 23.0, "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor", c.CONF_DHW_ENABLED: True, "dhw_tank_volume": 200.0,
        c.CONF_DHW_LEGIONELLA_ENABLED: True, c.CONF_POWER_ENTITY: "sensor.power",
        c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_CONTROL,
        c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: "Mon-Fri 06:00-22:00 = 0.25",
        c.CONF_GRID_FEE_FIXED: -0.05}
OFF = {"dhw_legionella_unverified": {c.CONF_DHW_LEGIONELLA_ENABLED: False},
       "dhw_legionella_unreachable": {c.CONF_DHW_LEGIONELLA_ENABLED: False},
       "cop_degradation": {c.CONF_POWER_ENTITY: None},
       "grid_fee_sign": {c.CONF_GRID_FEE_FIXED: 0.0},
       "freq_watchdog": {c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_OBSERVE}}


def new_hass():
    hass = FakeHass()
    hass.issues = []
    for eid, v in (("sensor.indoor", "21.4"), ("sensor.outdoor", "-3.0"), ("sensor.power", "2.0")):
        hass.states.set(eid, FakeState(v, attributes={"unit_of_measurement": "kW"} if "power" in eid else {}))
    hass.states.set("number.hz", FakeState("40", attributes={"min": 20, "max": 90, "unit_of_measurement": "Hz"}))
    return hass


def up(hass):
    return sorted(i[1] for i in hass.issues if i[2].get("is_persistent"))


async def setup(hass, entry):
    async def no_feed(self):  # the feed is offline; the notices do not depend on it
        return {}
    with mock.patch.object(cm.HeatPumpOptimizerCoordinator, "_async_update_data", no_feed):
        assert await ha_setup_entry(integration, hass, entry)
    return entry.runtime_data


async def cycle(coord):
    await coord._update_current_state()
    await coord._legionella.async_track_cycle(None)
    coord._observe_frequency()
    coord._audit_grid_fee(coord._grid_fee_schedule(), None)


def raise_all(coord):
    """Each notice through its own production writer."""
    hass, eid = coord.hass, coord.entry.entry_id
    legionella_notices.unverified(hass, eid, 60.0)
    coord._legionella.raise_unreachable_issue(51.0, 60.0)
    cm._note_cop_watch(coord, 3.0)
    for _ in range(cm.SOLVE_FAILURE_ISSUE_COUNT):
        cm._note_solve_failure(coord, RuntimeError("x"))
    coord._audit_grid_fee(coord._grid_fee_schedule(), None)
    coord._freq_watchdog.commanded = 80.0
    with mock.patch.object(coord._freq_watchdog, "note_report", lambda *a, **k: True):
        coord._observe_frequency()


async def removal(clear=False):
    hass, entry = new_hass(), FakeEntry(data=BASE, entry_id="gone")
    coord = await setup(hass, entry)
    raise_all(coord)
    raised = up(hass)
    assert await ha_unload_entry(integration, hass, entry)
    unloaded = up(hass)
    hass.config_entries.entries.remove(entry)
    await integration.async_remove_entry(hass, entry)
    if clear:
        for i in up(hass):
            issues.clear_issue(hass, i)
    return raised, unloaded, up(hass)


async def switched_off(issue, off=None):
    hass, entry = new_hass(), FakeEntry(data=BASE, entry_id="e")
    coord = await setup(hass, entry)
    raise_all(coord)
    assert issue in up(hass), issue
    latch = coord._freq_fallback
    assert await ha_unload_entry(integration, hass, entry)
    entry.options = {k: v for k, v in (off if off is not None else OFF[issue]).items()}
    coord = await setup(hass, entry)
    coord._freq_fallback = latch  # restored from the learned store in production
    for _ in range(CYCLES):
        await cycle(coord)
    return issue in up(hass)


async def main():
    raised, unloaded, left = await removal()
    print("raised:", raised)
    print("after removal:", left)
    print(f"RESULT persistent_raised={len(raised)} count")
    print(f"RESULT persistent_after_unload={len(unloaded)} count")
    print(f"RESULT persistent_after_removal={len(left)} count")
    print(f"RESULT persistent_after_removal_perturbed={len((await removal(True))[2])} count")
    stay = {i: await switched_off(i) for i in OFF}
    print("left after its feature is off:", stay)
    print(f"RESULT stale_after_feature_off={sum(stay.values())} count")
    print(f"RESULT control_freq_watchdog_left={int(stay['freq_watchdog'])} count")
    close = legionella._close_disabled

    async def clearing(guard):
        await close(guard)
        guard.clear_unverified_issue()
        guard.clear_unreachable_issue()
    with mock.patch.object(legionella, "_close_disabled", clearing):
        fixed = {i: await switched_off(i) for i in OFF}
    print(f"RESULT stale_after_feature_off_perturbed={sum(fixed.values())} count")
    print(f"RESULT thread_factor={(time.process_time() - P0) / (time.thread_time() - T0):.3f} ratio")
    print("RESULT swapins=" + open("/proc/vmstat").read().split("pswpin ")[1].split()[0] + " count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")


asyncio.run(main())
