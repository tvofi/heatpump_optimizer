import sys; sys.path[:0]=["tests/hastub","tests"]
from harness import Results
R = Results("probe")
R.section("#4239: the slab estimate kept across an unload and a setup")
import asyncio  # noqa: E402
import json  # noqa: E402
from datetime import UTC, datetime, timedelta  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402

from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import const as _tr_const  # noqa: E402
from homeassistant.helpers import storage as _cm_storage  # noqa: E402
from homeassistant.util import dt as _tr_dt  # noqa: E402

import heatpump_optimizer as _sk_integ  # noqa: E402
from harness import FakeState as _SkState, ha_setup_entry as _sk_setup, ha_unload_entry as _sk_unload  # noqa: E402
from heatpump_optimizer import slab_keep as _sk, slab_seed as _sk_seed  # noqa: E402
from heatpump_optimizer.coordinator import _ctx_of as _sk_ctx  # noqa: E402
from heatpump_optimizer.store import QuarantiningStore as _SkStore  # noqa: E402

_SK_T0 = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
_SK_ROOM, _SK_SAVED = 21.0, 25.0
_SK_TAU_H = _tr_const.DEFAULT_SLAB_THERMAL_MASS / _tr_const.DEFAULT_SLAB_HEAT_TRANSFER  # 6.25 h


class _SkHass(FakeHass):
    """A hass whose tasks run: the plain stub closes them, so no loader reads a store."""

    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)


def _sk_hass(floor_return):
    hass = _SkHass()
    hass.states.set("sensor.indoor", _SkState(str(_SK_ROOM)))
    hass.states.set("sensor.outdoor", _SkState("-2.0"))
    if floor_return is not None:
        hass.states.set("sensor.floor_return", _SkState(str(floor_return)))
    hass.states.set("sensor.prices", _SkState("0.5", attributes={"raw_today": [
        {"start": (_SK_T0 + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)} for h in range(48)]}))
    return hass


def _sk_data(floor_return):
    data = {"price_source": "entity", "price_entity": "sensor.prices",
            _tr_const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", _tr_const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    if floor_return is not None:
        data[_tr_const.CONF_FLOOR_RETURN_TEMP_ENTITY] = "sensor.floor_return"
    return data


def _sk_key(entry_id):
    return f"{_tr_const.DOMAIN}_{entry_id}_slab_state"


async def _sk_first_cycle(saved, floor_return=None, entry_id="sk", power=False, pump=None, extra=None):
    """The slab after a setup's first cycle at _SK_T0, ``saved`` on disk beforehand (None: no record).

    ``pump``: the space circulation pump's state word, mapped only when given.
    ``extra``: more entry keys, each an option value or ``(entity, FakeState)``.
    """
    _cm_storage._reset_store_disk()
    _tr_dt.freeze(_SK_T0)
    hass = _sk_hass(floor_return)
    if power:  # the draw `_propagated_slab` replays from the setup's second cycle on
        hass.states.set("sensor.power", _SkState("1.5", attributes={"unit_of_measurement": "kW"}))
    if pump is not None:
        hass.states.set("switch.floor_pump", _SkState(pump))
    for key, value in (extra or {}).items():
        if isinstance(value, tuple):
            hass.states.set(*value)
    if saved is not None:
        await _SkStore(hass, 1, _sk_key(entry_id)).async_save(saved)  # as the first release writes it
    data = {**_sk_data(floor_return), **({_tr_const.CONF_POWER_ENTITY: "sensor.power"} if power else {}),
            **({_tr_const.CONF_SPACE_PUMP_ENTITY: "switch.floor_pump"} if pump is not None else {}),
            **{k: v[0] if isinstance(v, tuple) else v for k, v in (extra or {}).items()}}
    entry = FakeEntry(data=data, entry_id=entry_id)
    assert await _sk_setup(_sk_integ, hass, entry)
    slab = _sk_ctx(entry.runtime_data)._current_state.slab_temperature
    await _sk_unload(_sk_integ, hass, entry)
    return slab


def _sk_run(*args, **kwargs):
    try:
        return asyncio.run(_sk_first_cycle(*args, **kwargs))
    finally:
        _tr_dt.freeze(None)


def _sk_saved(age_min, slab_c=_SK_SAVED):
    return {"slab_c": slab_c, "at": (_SK_T0 - timedelta(minutes=age_min)).isoformat()}


def _sk_advanced(age_min, zone_c=_SK_ROOM, slab_c=_SK_SAVED):
    return zone_c + (slab_c - zone_c) * np.exp(-(age_min / 60.0) / _SK_TAU_H)


_SK_SEED = _SK_ROOM + 1.0
for doc in (None, _sk_saved(2), _sk_saved(60)):
    got = _sk_run(doc, extra={_tr_const.CONF_TWO_ZONE_MODE: _tr_const.TWO_ZONE_MODE_ON})
    print("PROBE two-zone no lower thermometer", "none" if doc is None else doc["at"], "slab", round(got, 6),
          "want_room", None if doc is None else round(float(_sk_advanced((_SK_T0 - __import__('datetime').datetime.fromisoformat(doc['at'])).total_seconds()/60)), 6))
