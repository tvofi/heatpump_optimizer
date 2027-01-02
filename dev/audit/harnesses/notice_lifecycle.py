"""Repair notices over an entry's life: raised, unloaded, reloaded, switched off, removed, and shared by two entries.

Every notice is raised by its own production writer, every step is the
integration's own (``async_unload_entry``, ``async_remove_entry``, one input
cycle), and a notice is matched with or without its entry's suffix, so the
file reads a tree from before the ids carried an entry and one after alike.
Ported from round 13's D10/s2/repairs_lifecycle.py, D10/s2-twin/h_repair_issues.py
and D12/s2-twin/h78_dhw_setpoint_when_off.py, whose lookups spell the bare id.

Metric: counts of notices or registry deletes, each beside the control that must not read 0.
Run: PYTHONPATH=tests/hastub python3 dev/audit/harnesses/notice_lifecycle.py
Expected: (after / at the baseline) unload_deletes 0/4, removal_left 0/6, feature_off_left 0/3,
  overwritten 0/1, dhw_off_writes_offered 0/1, exact; the controls raised=6, stands_on=5 and dhw_on_writes_offered=1 at both.
Perturbation: --perturb makes the unload delete every notice and the removal none: unload_deletes and removal_left rise.
Baseline: f7caa76e9c7d18a54eca94e51c6b543a459f64d6. Machine: linux x86_64, 4 CPU.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import logging
import sys
import time
P0, T0 = time.process_time(), time.thread_time()
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integration
from heatpump_optimizer import const as c, coordinator as cm, issues, legionella_notices
from heatpump_optimizer import pump_arbiter, setpoint_check

CYCLES = 3
BASE = {"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
        "min_temperature": 17.0, "max_temperature": 23.0, "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor", c.CONF_DHW_ENABLED: True, "dhw_tank_volume": 200.0,
        c.CONF_DHW_LEGIONELLA_ENABLED: True, c.CONF_POWER_ENTITY: "sensor.power", c.CONF_THERMAL_POWER_ENTITY: "sensor.heat_power",
        c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_CONTROL,
        c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: "Mon-Fri 06:00-22:00 = 0.25", c.CONF_GRID_FEE_FIXED: -0.05}
#: Each notice with the option change that ends its feature.
OFF = {"dhw_legionella_unverified": {c.CONF_DHW_LEGIONELLA_ENABLED: False},
       "dhw_legionella_unreachable": {c.CONF_DHW_LEGIONELLA_ENABLED: False},
       "cop_degradation": {c.CONF_POWER_ENTITY: None},
       "grid_fee_sign": {c.CONF_GRID_FEE_FIXED: 0.0},
       "freq_watchdog": {c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_OBSERVE}}


def new_hass():
    hass = FakeHass()
    hass.issues = []
    for eid, v in (("sensor.indoor", "21.4"), ("sensor.outdoor", "-3.0"), ("sensor.power", "2.0"), ("sensor.heat_power", "6.0")):
        hass.states.set(eid, FakeState(v, attributes={"unit_of_measurement": "kW"} if "power" in eid else {}))
    hass.states.set("number.hz", FakeState("40", attributes={"min": 20, "max": 90, "unit_of_measurement": "Hz"}))
    return hass


def up(hass, issue, entry_id):
    """Whether ``issue`` is up for the entry, its id spelled either way."""
    return any(i[1] in (issue, f"{issue}_{entry_id}") for i in hass.issues)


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


def raise_persistent(coord):
    """The six persistent notices, each through its own production writer."""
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


def raise_changing(coord):
    """A plan breach, a write the pump ignored, and the worker that fell back."""
    breach = {"space_heating": {}, "plan_floor_breach": None}
    with mock.patch.object(issues.plan_breach, "breach_of", lambda data, kind: {"floor_breach_c": 1.0}), \
            mock.patch.object(issues.plan_breach, "notice", lambda found, kind: f"k_{kind}"):
        issues.note_plan_breaches(coord.hass, coord.entry, breach)
    issues.set_issue(coord.hass, "pump_write_ignored", True, entry_id=coord.entry.entry_id)
    cm.issues.note_worker_fallback(coord.hass, RuntimeError("gone"), coord.entry.entry_id)


async def unload_deletes(perturb):
    """Registry rows an unload deletes of an entry that is only reloading."""
    hass, entry, gone = new_hass(), FakeEntry(data=BASE, entry_id="one"), []
    coord = await setup(hass, entry)
    raise_changing(coord)
    rows, real = {i[1] for i in hass.issues}, issues.ir.async_delete_issue

    def delete(h, domain, issue_id):
        if issue_id in rows:
            gone.append(issue_id)
        real(h, domain, issue_id)
    with mock.patch.object(issues.ir, "async_delete_issue", delete), \
            mock.patch.object(getattr(cm, "ir", issues.ir), "async_delete_issue", delete):
        assert await ha_unload_entry(integration, hass, entry)
        for issue_id in sorted(rows) if perturb else ():
            issues.ir.async_delete_issue(hass, "heatpump_optimizer", issue_id)
    return len(set(gone))


async def removal(perturb):
    hass, entry = new_hass(), FakeEntry(data=BASE, entry_id="gone")
    raise_persistent(await setup(hass, entry))
    keeps = [i for i in hass.issues if i[2].get("is_persistent")]
    assert await ha_unload_entry(integration, hass, entry)
    hass.config_entries.entries.remove(entry)
    await integration.async_remove_entry(hass, entry)
    if perturb:
        hass.issues[:] = keeps
    return len(keeps), len([i for i in hass.issues if i[2].get("is_persistent")])


async def reloaded_with(issue, options):
    """Whether ``issue`` still stands after a reload with ``options`` and a few cycles."""
    hass, entry = new_hass(), FakeEntry(data=BASE, entry_id="e")
    coord = await setup(hass, entry)
    raise_persistent(coord)
    assert up(hass, issue, "e"), issue
    latch, coord._learned.cop_health_cusum.tripped = coord._freq_fallback, True
    await coord._learned.async_save()  # the stub closes the save a trip starts
    assert await ha_unload_entry(integration, hass, entry)
    entry.options = dict(options)
    coord = await setup(hass, entry)
    if hasattr(cm.thermal_learning, "async_start"):  # the stub closes the load a set-up spawns
        await cm.thermal_learning.async_start(coord._learned)
    coord._freq_fallback = latch  # restored from the learned store in production
    for _ in range(CYCLES):
        await cycle(coord)
    return up(hass, issue, "e")


def overwritten():
    """Notices of entry a that entry b's own raise takes the place of."""
    hass = new_hass()
    for entry_id in ("a", "b"):
        issues.set_issue(hass, "cop_degradation", True, persistent=True, placeholders={"of": entry_id}, entry_id=entry_id)
    return 2 - len({i[2]["translation_placeholders"]["of"] for i in hass.issues})


async def write_offered(dhw):
    """Whether a Fix would write the hot-water set-point left configured."""
    hass = new_hass()
    hass.states.set("number.dhw", FakeState("50", attributes={"min": 30, "max": 52, "step": 1, "unit_of_measurement": "°C"}))
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(
        entry_id="w", data={**BASE, c.CONF_DHW_ENABLED: dhw, c.CONF_DHW_SETPOINT_ENTITY: "number.dhw"}))
    getattr(pump_arbiter, "check_setpoints", setpoint_check.evaluate)(coord)
    return up(hass, setpoint_check.ISSUE_DHW, "w")


async def main():
    perturb = "--perturb" in sys.argv
    raised, left = await removal(perturb)
    print(f"RESULT raised={raised} count")
    print(f"RESULT removal_left={left} count")
    print(f"RESULT unload_deletes={await unload_deletes(perturb)} count")
    off = {i: await reloaded_with(i, options) for i, options in OFF.items()}
    on = {i: await reloaded_with(i, {}) for i in OFF}
    print("still up with its feature off:", sorted(i for i in off if off[i]))
    print(f"RESULT feature_off_left={sum(off.values())} count")
    print(f"RESULT stands_on={sum(on.values())} count")
    print(f"RESULT overwritten={overwritten()} count")
    print(f"RESULT dhw_off_writes_offered={int(await write_offered(False))} count")
    print(f"RESULT dhw_on_writes_offered={int(await write_offered(True))} count")
    print(f"RESULT thread_factor={(time.process_time() - P0) / (time.thread_time() - T0):.3f} ratio")
    print("RESULT swapins=" + open("/proc/vmstat").read().split("pswpin ")[1].split()[0] + " count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")


if __name__ == "__main__":
    asyncio.run(main())
