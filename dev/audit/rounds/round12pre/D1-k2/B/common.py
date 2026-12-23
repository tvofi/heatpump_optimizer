"""Shared rig for the round12pre D1-k2/B harnesses (store upgrade / corruption, step 2).

Not a harness itself: the full-setup runner every arm uses. It sets an entry up
through ``tests/harness.py:ha_setup_entry`` on a hass whose background tasks run
on the real loop (FakeHass closes them), lets them land, runs two full
``async_refresh`` cycles and unloads, and records per phase: escapes, task
errors, ``last_update_success``, every WARNING+ record from the integration,
and every service call (the actuator writes).

Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")

import asyncio  # noqa: E402
import contextlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import sys  # noqa: E402
from datetime import timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tests" / "hastub"))
sys.path.insert(0, str(ROOT / "custom_components"))

with contextlib.redirect_stdout(io.StringIO()):
    import finite_boundary as fb  # noqa: E402  (its module-level checks print)

logging.disable(logging.NOTSET)

from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from homeassistant.helpers import storage as st  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

ENTRY_ID = "test_entry"
PFX = f"{const.DOMAIN}_{ENTRY_ID}_"

PUMP_STATES = {
    "select.pump_mode": ("Heating + DHW", {"options": ["Heating", "DHW (Hot Water)", "Heating + DHW", "Off"]}),
    "number.dhw_set": ("53", {"min": 40, "max": 63}),
    "number.water_set": ("53", {"min": 25, "max": 63}),
}

#: Every store's loader reached by setup or the cycle: duty control, rooms,
#: a fault entity, a room source, hybrid source, debug collection.
CONFIG = {
    "price_source": "entity", "price_entity": "sensor.prices",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    const.CONF_DHW_TANK_VOLUME: 180.0,
    const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
    "heat_pump_mode_entity": "select.pump_mode", "dhw_setpoint_entity": "number.dhw_set",
    "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
    "pump_duty_mode": "control",
    const.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room_a"],
    "hybrid_source_enabled": True,
    **fb._FAULT_LOG_CONFIG,
    **fb._ROOM_SOURCE_CFG,
}
OPTIONS = {const.CONF_DEBUG_COLLECT: True}


class _Rec(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.DEBUG)
        self.phase = "pre"
        self.recs: list[tuple[str, int, str, str, str]] = []

    def emit(self, r: logging.LogRecord) -> None:
        if r.name.startswith("heatpump_optimizer") or r.name.startswith("custom_components"):
            try:
                msg = r.getMessage()
            except Exception:  # noqa: BLE001
                msg = str(r.msg)
            self.recs.append((self.phase, r.levelno, r.name, str(r.msg), msg))


REC = _Rec()
logging.getLogger().addHandler(REC)
logging.getLogger().setLevel(logging.DEBUG)


class LoopHass(FakeHass):
    """FakeHass whose tasks run on the real loop instead of being closed."""

    def __init__(self, *a) -> None:
        super().__init__(*a)
        self.running: list[asyncio.Task] = []
        self.errors: list[str] = []
        self.fired: list[tuple] = []
        # the hastub FakeBus has no async_fire; the manual plan fires its change event
        if not hasattr(self.bus, "async_fire"):
            self.bus.async_fire = lambda *a, **k: self.fired.append((a, k))

    def _mk(self, coro, name=None):
        task = asyncio.get_running_loop().create_task(coro)
        self.running.append(task)
        return task

    def async_create_task(self, coro, name=None, eager_start=True):
        return self._mk(coro, name)

    def async_create_background_task(self, coro, name=None, eager_start=True):
        return self._mk(coro, name)

    async def settle(self, phase: str) -> None:
        for _ in range(10):
            pending = [t for t in self.running if not t.done()]
            if not pending:
                break
            await asyncio.wait(pending, timeout=20)
        for t in self.running:
            if t.done() and not t.cancelled() and t.exception() is not None:
                self.errors.append(f"{phase}:{type(t.exception()).__name__}:{t.exception()}")
        self.running = [t for t in self.running if not t.done()]


def seed_states(hass) -> None:
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=k)).isoformat(), "value": round(0.5 + 0.1 * (k % 4), 3)}
        for k in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.4", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("-3.0", unit="°C"))
    hass.states.set("sensor.room_a", FakeState("21.0", unit="°C"))
    hass.states.set("sensor.fault_description", FakeState(""))
    hass.states.set("sensor.masonry_surf", FakeState("35.0", unit="°C"))
    hass.states.set("binary_sensor.masonry_fire", FakeState("off"))
    for eid, (state, attrs) in PUMP_STATES.items():
        hass.states.set(eid, FakeState(state, attributes=dict(attrs)))


def seed() -> dict[str, object]:
    """Every store's healthy payload, written by its real saver (finite_boundary's seeder)."""
    return fb._a4_seed()


async def _run(disk: dict[str, str], versions: dict[str, int], cycles: int, entry_kw: dict | None,
               patch=None, skip_clean=None) -> dict:
    st._DISK.clear()
    st._VERSIONS.clear()
    st._DISK.update(disk)
    st._VERSIONS.update(versions)
    REC.recs.clear()
    out: dict = {"escapes": [], "success": [], "calls": {}}
    hass = LoopHass()
    seed_states(hass)
    kw = entry_kw or {}
    entry = FakeEntry(data=kw.get("data", CONFIG), options=kw.get("options", OPTIONS), entry_id=ENTRY_ID)
    if "version" in kw:
        entry.version = kw["version"]
        entry.minor_version = kw.get("minor_version", 1)
        hass.config_entries.entries.append(entry)
        REC.phase = "migrate"
        try:
            ok = await integration.async_migrate_entry(hass, entry)
            out["migrated"] = ok
        except Exception as exc:  # noqa: BLE001
            out["escapes"].append(f"migrate:{type(exc).__name__}:{exc}")
            out["migrated"] = False
        out["entry_after"] = (entry.version, getattr(entry, "minor_version", None), dict(entry.data), dict(entry.options))
        if not out["migrated"]:
            return out
    REC.phase = "setup"
    try:
        ok = await ha_setup_entry(integration, hass, entry)
        if not ok:
            out["escapes"].append("setup:returned False")
    except Exception as exc:  # noqa: BLE001
        out["escapes"].append(f"setup:{type(exc).__name__}:{exc}")
        await hass.settle("setup")
        out["task_errors"] = hass.errors
        return out
    await hass.settle("setup")
    out["calls"]["setup"] = list(hass.services.calls)
    coord = entry.runtime_data
    out["coord"] = coord
    out["setup_success"] = bool(coord.last_update_success)
    if skip_clean is not None and not hass.errors and out["setup_success"] and not (
            {(n, t) for ph, lv, n, t, _m in REC.recs if lv >= logging.WARNING} - skip_clean):
        # the load and the background first cycle were clean: there is no failure to repeat
        cycles = 0
        out["skipped_next"] = True
    for i in range(cycles):
        REC.phase = f"c{i + 1}"
        mark = len(hass.services.calls)
        try:
            await coord.async_refresh()
        except Exception as exc:  # noqa: BLE001
            out["escapes"].append(f"c{i + 1}:{type(exc).__name__}:{exc}")
        await hass.settle(f"c{i + 1}")
        out["success"].append(bool(coord.last_update_success))
        out["calls"][f"c{i + 1}"] = list(hass.services.calls[mark:])
        if patch is not None and i == 0:
            patch(coord)
    REC.phase = "unload"
    try:
        await ha_unload_entry(integration, hass, entry)
    except Exception as exc:  # noqa: BLE001
        out["escapes"].append(f"unload:{type(exc).__name__}:{exc}")
    await hass.settle("unload")
    out["task_errors"] = list(hass.errors)
    out["logs"] = list(REC.recs)
    out["disk_after"] = dict(st._DISK)
    return out


def run(payloads: dict[str, object] | None = None, versions: dict[str, int] | None = None,
        cycles: int = 2, entry_kw: dict | None = None, raw: dict[str, str] | None = None,
        skip_clean: set | None = None) -> dict:
    """``skip_clean``: the healthy run's WARNING+ templates; when the setup phase (load and the
    background first cycle) succeeded with nothing outside them, the next cycle is not run."""
    disk = {k: json.dumps(v) for k, v in (payloads or {}).items()}
    disk.update(raw or {})
    return asyncio.run(_run(disk, versions or {}, cycles, entry_kw, skip_clean=skip_clean))


def warn_templates(out: dict, phases: tuple[str, ...], level: int = logging.WARNING) -> set[tuple[str, str]]:
    return {(name, tmpl) for ph, lv, name, tmpl, _m in out.get("logs", ()) if ph in phases and lv >= level}


def verdict(out: dict, healthy: dict) -> dict:
    """The step-2 oracle against the healthy run of the same rig."""
    base = warn_templates(healthy, ("setup", "c1", "c2", "unload"))
    early = warn_templates(out, ("setup", "c1")) - base
    late = warn_templates(out, ("c2",)) - base
    errors = {t for t in warn_templates(out, ("setup", "c1", "c2"), logging.ERROR)} - base
    return {
        "escape": bool(out["escapes"]) or bool(out.get("task_errors")),
        "cycle_failed": not all(out["success"]) if out["success"] else True,
        "c1_failed": not out["success"][0] if out["success"] else True,
        "c2_failed": len(out["success"]) < 2 or not out["success"][1],
        "new_error": sorted(errors),
        "new_warn_early": sorted(early),
        "repeat_c2": sorted(late & early),
        "new_c2_only": sorted(late - early),
    }
