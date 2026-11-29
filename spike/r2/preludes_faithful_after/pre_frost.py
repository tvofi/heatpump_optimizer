from types import SimpleNamespace
import asyncio as _asyncio
from harness import FakeEntry, FakeHass
import asyncio as _pa_aio  # noqa: E402
from heatpump_optimizer import pump_arbiter as _pa  # noqa: E402
_pa_ticks: list = []
_pa.async_track_time_interval = (
    lambda hass, action, interval: _pa_ticks.append(action) or (lambda: None)
)
_pa_orig_delete_issue = _pa.ir.async_delete_issue
_pa.ir.async_delete_issue = _pa_orig_delete_issue
_pa_orig_store = _pa._store
_pa._store = _pa_orig_store
from homeassistant.util import dt as _sa_dt
from heatpump_optimizer import boost as _sa_boost
from heatpump_optimizer import pump_arbiter as _sa_pa
import importlib
import logging
_sh_coord_mod = importlib.import_module(_sa_pa.__package__ + ".coordinator")
