from homeassistant.util import dt as dt_util
from plants import _t2_coord  # noqa: E402
import asyncio as _pa_aio  # noqa: E402
from heatpump_optimizer import pump_arbiter as _pa  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
_pa_ticks: list = []
_pa.async_track_time_interval = (
    lambda hass, action, interval: _pa_ticks.append(action) or (lambda: None)
)
_pa_orig_delete_issue = _pa.ir.async_delete_issue
_pa.ir.async_delete_issue = _pa_orig_delete_issue
_pa_orig_store = _pa._store
_pa._store = _pa_orig_store
import asyncio as _si_aio  # noqa: E402
import json as _si_json  # noqa: E402
from zoneinfo import ZoneInfo as _SiZone  # noqa: E402
from heatpump_optimizer import pump_arbiter as _si_pa  # noqa: E402
from homeassistant.helpers import storage as _si_storage  # noqa: E402
_SI_STHLM = _SiZone("Europe/Stockholm")
dt_util.DEFAULT_TIME_ZONE = _SI_STHLM
dt_util.DEFAULT_TIME_ZONE = _SI_STHLM
