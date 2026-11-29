from types import SimpleNamespace
import asyncio as _asyncio
from harness import FakeEntry, FakeHass
import asyncio as _pa_aio  # noqa: E402
from heatpump_optimizer import pump_arbiter as _pa  # noqa: E402
from homeassistant.util import dt as _sa_dt
from heatpump_optimizer import boost as _sa_boost
from heatpump_optimizer import pump_arbiter as _sa_pa
import importlib
import logging
_sh_coord_mod = importlib.import_module(_sa_pa.__package__ + ".coordinator")
