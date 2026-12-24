"""Feature checks of the cycle seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_cycle.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span naming no production module
outside ``const``, ``coordinator`` and the package ``__init__`` has the cycle
seam as its home, and runs here, in its own process.

The first span is D1-s1-02 (R11-REINTAKE-test-barriers): the harness's entry
lifecycle (``harness.ha_setup_entry``, ``harness.ha_unload_entry``) runs the
``async_on_unload`` callbacks in Home Assistant's order.
"""
from __future__ import annotations

import asyncio as _asyncio
import logging as _zl_logging
import sys
from datetime import timedelta as _zl_timedelta
from types import SimpleNamespace

from homeassistant.config_entries import ConfigEntryState as _OU_State
from homeassistant.exceptions import (
    ConfigEntryAuthFailed as _OU_AuthFailed,
    ConfigEntryNotReady as _OU_NotReady,
)
from homeassistant.util import dt as _zl_dt

from harness import FakeEntry, FakeHass, FakeState, Results
from harness import ha_setup_entry as _ha_setup_entry, ha_unload_entry as _ha_unload_entry
from plants import _LC_DATA

import heatpump_optimizer as _zl_integ
from heatpump_optimizer.const import CONF_ZONE_GROUPS as _ZL_KEY, DOMAIN as _DOMAIN

R = Results("Feature modules: the cycle seam")

R.section("D1-s1-02: the harness runs on_unload callbacks in Home Assistant's order")

# Home Assistant's order (``ConfigEntry._async_process_on_unload``): last
# registered first, a returned coroutine awaited -- the coordinator's own
# shutdown is one such coroutine -- and after a ConfigEntryNotReady or
# ConfigEntryAuthFailed setup as well as after an unload. A FIFO,
# fire-and-forget harness ran the shutdown once where Home Assistant runs it
# twice, and leaked a failed attempt's registrations into the next one.


def _ou_integration(order, fail=None):
    async def _awaited(tag):
        # Eagerly started: runs to its first suspension before the next
        # callback is popped, and the unload waits for its end. A timer, not
        # ``sleep(0)``: a step already queued would still run before
        # ``asyncio.run`` stops, so an unload that did not wait would pass.
        order.append(f"{tag} started")
        await _asyncio.sleep(0.01)
        order.append(f"{tag} done")

    async def setup_entry(hass, entry):
        for tag in ("first", "second", "third"):
            entry.async_on_unload(lambda tag=tag: order.append(tag))
        entry.async_on_unload(lambda: _awaited("coroutine"))
        if fail is not None:
            raise fail
        return True

    async def unload_entry(hass, entry):
        return True

    return SimpleNamespace(DOMAIN=_DOMAIN, async_setup_entry=setup_entry,
                           async_unload_entry=unload_entry)


#: upstream's order over the four registrations above
_OU_HA_ORDER = ["coroutine started", "third", "second", "first", "coroutine done"]
_ou_order: list = []
_ou_entry = FakeEntry(data=_LC_DATA)
_ou_hass = FakeHass()
_ou_integ = _ou_integration(_ou_order)
_asyncio.run(_ha_setup_entry(_ou_integ, _ou_hass, _ou_entry))
_asyncio.run(_ha_unload_entry(_ou_integ, _ou_hass, _ou_entry))
R.check(
    "the harness's unload runs on_unload callbacks last-registered first and "
    "awaits a returned coroutine, as Home Assistant does (D1-s1-02)",
    _ou_order == _OU_HA_ORDER
    and _ou_entry._on_unload == [],
    f"ran {_ou_order}, left {len(_ou_entry._on_unload)}",
)
for _ou_err, _ou_state in ((_OU_NotReady("not yet"), _OU_State.SETUP_RETRY),
                           (_OU_AuthFailed("token"), _OU_State.SETUP_ERROR)):
    _ou_order = []
    _ou_entry = FakeEntry(data=_LC_DATA)
    _ou_raised = None
    try:
        _asyncio.run(_ha_setup_entry(_ou_integration(_ou_order, _ou_err), FakeHass(), _ou_entry))
    except type(_ou_err) as _err:
        _ou_raised = _err
    R.check(
        f"a setup raising {type(_ou_err).__name__} through the harness runs the "
        "attempt's on_unload callbacks, re-raises and leaves the entry "
        f"{_ou_state.name}, as Home Assistant does (D1-s1-02)",
        _ou_raised is _ou_err
        and _ou_order == _OU_HA_ORDER
        and _ou_entry._on_unload == [] and _ou_entry.state == _ou_state,
        f"raised {_ou_raised!r}, ran {_ou_order}, left {len(_ou_entry._on_unload)}, "
        f"state {_ou_entry.state}",
    )

R.section("R12-NZONE-SCHEMA: a refused zone list is reported once, not once per parse (N-log-flood)")


async def _zl_drive(*stored):
    """Per zone list in ``stored``, the levels from INFO up logged about it: one entry set up with it, three cycles,
    ten reads that parse the entry again, then unloaded, as an options save reloads it."""
    hass, seen, lines = FakeHass(), [], []
    now = _zl_dt.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + _zl_timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    entry = FakeEntry(data=_LC_DATA, entry_id="zl_entry")
    handler, package = _zl_logging.Handler(), _zl_logging.getLogger("heatpump_optimizer")
    handler.emit = lambda r: lines.append(r.levelname) if "zone groups" in r.getMessage() else None
    level = package.level
    package.addHandler(handler)
    package.setLevel(_zl_logging.INFO)
    try:
        for groups in stored:
            lines.clear()
            entry.options = {} if groups is None else {_ZL_KEY: groups}
            await _ha_setup_entry(_zl_integ, hass, entry)
            for _ in range(3):
                await entry.runtime_data._async_update_data()
            for _ in range(10):
                entry.runtime_data.target_temperature
            await _ha_unload_entry(_zl_integ, hass, entry)
            seen.append(list(lines))
    finally:
        package.setLevel(level)
        package.removeHandler(handler)
    return seen


_zl_good = [{"group_id": "a", "label": "A"}]
_zl_later, _zl_kind = [{**_zl_good[0], "later_key": 1}], [{**_zl_good[0], "emitter_kind": "ceiling"}]
_zl_seen = _asyncio.run(_zl_drive(_zl_later, _zl_later, _zl_kind, _zl_good, _zl_later))
R.check(
    "a refused zone list warns once over setup, three cycles, ten reads and a reload; null controls, another "
    "misconfiguration warns once, its repair is reported, and the first one stored again warns once more",
    _zl_seen == [["WARNING"], [], ["WARNING"], ["INFO"], ["WARNING"]], str(_zl_seen))
_zl_null = _asyncio.run(_zl_drive(None, _zl_good))
R.check("null control: no zone list and a valid one log nothing about it", _zl_null == [[], []], str(_zl_null))

sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
