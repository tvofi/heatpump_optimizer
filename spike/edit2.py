"""Lays the wish on the record, the cycle, the store, the action and the entity. For measuring only; run after edit.py."""
P = 'custom_components/heatpump_optimizer/'


def sub(f, a, b, n=1):
    s = open(P + f).read()
    assert s.count(a) >= 1, (f, a)
    open(P + f, 'w').write(s.replace(a, b, n))


# the record: one more kind, and the value it needs
sub('wishes.py', 'AWAY = "away"\n', 'AWAY = "away"\nHOT_WATER_BY = "hot_water_by"\n')
sub('wishes.py', '    until: datetime | None\n\n    @property', '    until: datetime | None\n    #: What was asked for, where a kind has a figure: degC at the tap.\n    value: float | None = None\n\n    @property')
sub('wishes.py', '**({} if length is None else {"hours"', '**({} if self.value is None else {"value": self.value}),\n                **({} if length is None else {"hours"')

open(P + 'hot_water_by.py', 'w').write('''"""Hot water by a chosen time: the wish as the plan's demand window, and the one way to ask for it or take it back."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util

from . import boost, wishes
from .dhw_schedule import HotWaterBy
from .drift import utc_shift

DHW = boost.CHANNEL_DHW
#: How long the water stays asked for once due: a second shower, or the rest of a charge that came late.
HELD = timedelta(hours=1)


def window(coord: Any) -> HotWaterBy | None:
    """The wish as a demand window; its due time is its end less ``HELD``, never stored twice."""
    wish = wishes.book_of(coord).get(wishes.HOT_WATER_BY, DHW)
    if wish is None or wish.until is None or wish.value is None or wish.ended(dt_util.now()):
        return None
    return HotWaterBy(utc_shift(wish.until, -HELD), wish.until, wish.value)


def most_c(params: Any) -> float:
    """The warmest tap water the tank's everyday charge gives: the most a wish may ask."""
    return float(params.dhw_store.tap_temp_for_store(params.dhw_tank_setpoint))


async def ask(coord: Any, by: datetime | None, tap_c: float | None = None) -> None:
    """Hot water of ``tap_c`` (a full tank when omitted) by ``by``; ``None`` takes the wish back."""
    await boost.session_restored(coord)
    book, now = wishes.book_of(coord), dt_util.now()
    book.lapse(now)
    if by is None:
        book.take(wishes.HOT_WATER_BY, DHW)
    else:
        top = most_c(coord.thermal_params)
        book.put(wishes.Wish(wishes.HOT_WATER_BY, DHW, None, utc_shift(max(by, now, key=datetime.timestamp), HELD), top if tap_c is None else min(tap_c, top)))
    await boost.persist(coord)
''')

# the store: the boost document, one more record
sub('boost.py', '    held.ignore_extheat_block = raw.get("ignore_extheat_block") is True\n', '''    if isinstance(by := raw.get(HOT_WATER_BY_KEY), Mapping) and admitted("boost", {HOT_WATER_BY_KEY: {"value": by.get("value")}}) and (end := _parse_until(by.get("until"))):
        held.book.put(wishes.Wish(wishes.HOT_WATER_BY, CHANNEL_DHW, None, end, by["value"]))
        held.book.lapse(now)
    held.ignore_extheat_block = raw.get("ignore_extheat_block") is True
''')
sub('boost.py', 'AWAY_KEY = f"{wishes.AWAY}_{wishes.HOUSE}"\n', 'AWAY_KEY = f"{wishes.AWAY}_{wishes.HOUSE}"\nHOT_WATER_BY_KEY = f"{wishes.HOT_WATER_BY}_{CHANNEL_DHW}"\n')
sub('boost.py', 'for kind in (wishes.BOOST, wishes.BLOCK)', 'for kind in (wishes.BOOST, wishes.BLOCK, wishes.HOT_WATER_BY)')
sub('store_schema.py', '        "away_house/until"', '        "hot_water_by_dhw/until": Domain("instant", ahead_h=8 * 24), "hot_water_by_dhw/value": Domain("real", 30.0, 70.0),\n        "away_house/until"')
sub('boost.py', 'windows_in_force(snap.params, snap.plan, now, holidays, binding=True)', 'windows_in_force(snap.params, snap.plan, now, holidays, binding=True, wish=getattr(snap, "hot_water_by", None))')

# the cycle
sub('coordinator.py', 'from . import boost, wishes\n', 'from . import boost, hot_water_by, wishes\n')
sub('coordinator.py', '            "dhw_window_ready_energy": None,\n            # T4a', '            "dhw_window_ready_energy": None, "dhw_wish": hot_water_by.window(self),\n            # T4a')
sub('coordinator.py', 'self._optimization_result, now, holidays, days, binding=True)', 'self._optimization_result, now, holidays, days, binding=True, wish=hot_water_by.window(self))')
sub('coordinator.py', 'away_mode.holiday_dates(self.hass, ctx._config.holiday_calendar_entity, now),\n            )\n            await circulation', 'away_mode.holiday_dates(self.hass, ctx._config.holiday_calendar_entity, now), hot_water_by.window(self),\n            )\n            await circulation')
sub('pump_schedule.py', 'lead_minutes: float, holidays: Collection[date] = (),\n', 'lead_minutes: float, holidays: Collection[date] = (), wish: HotWaterBy | None = None,\n')
sub('pump_schedule.py', 'windows_in_force(params, None, now, holidays),', 'windows_in_force(params, None, now, holidays, wish=wish),')
sub('pump_schedule.py', 'windows_in_force(params, None, now, holidays, days=1),', 'windows_in_force(params, None, now, holidays, days=1, wish=wish),')
sub('pump_schedule.py', 'from .dhw_schedule import Window,', 'from .dhw_schedule import HotWaterBy, Window,')
sub('pump_arbiter.py', '    tank_measured: bool = True', '    hot_water_by: Any = None\n    tank_measured: bool = True')
sub('coordinator.py', 'tank_measured=self._reading_ok(CONF_DHW_TEMP_ENTITY))', 'tank_measured=self._reading_ok(CONF_DHW_TEMP_ENTITY), hot_water_by=hot_water_by.window(self))')
# the planner's own countdown
sub('dhw_planner.py', 'return hours_until_next_window(start, binding_windows(today, dt), binding_windows(tomorrow, dt))', '''def whole(own: list[Window], days: int) -> list[Window]:
        wish = params.dhw_wish
        return binding_windows(own if wish is None else _normalize([*own, *wish.on((start + timedelta(days=days)).date(), start.tzinfo or timezone.utc)]), dt)
    return hours_until_next_window(start, whole(today, 0), whole(tomorrow, 1))''')
s = open(P + 'dhw_planner.py').read()
s = s.replace('from datetime import datetime\n', 'from datetime import datetime, timedelta, timezone\n', 1)
s = s.replace('from .dhw_schedule import (\n', 'from .dhw_schedule import (\n    _normalize,\n', 1)
open(P + 'dhw_planner.py', 'w').write(s)

# the action
sub('services.py', 'async def handle_set_mode(', '''async def handle_hot_water_by(hass: HomeAssistant, call: ServiceCall) -> None:
    by = stored_instant(call.data["by"], dt_util.DEFAULT_TIME_ZONE) if call.data.get("by") else None
    for entry in _loaded_entries(hass, call.data.get("entry_id")):
        _refuse_hot_water_without_tank([(entry.entry_id, entry.runtime_data)], "boost_no_hot_water", "there is no tank to heat")
        await hot_water_by.ask(entry.runtime_data, by, call.data.get("temperature"))
        await entry.runtime_data.async_request_refresh()


async def handle_set_mode(''')
s = open(P + 'services.py').read()
s = s.replace("from . import boost\n", "from . import boost, hot_water_by\nfrom .drift import stored_instant\n", 1)
s = s.replace("""    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_SET_THERMAL_PARAMS,""", """    hass.services.async_register(
        DOMAIN, "set_hot_water_by", partial(handle_hot_water_by, hass),
        schema=vol.Schema({vol.Optional("by"): str, vol.Optional("temperature"): vol.Coerce(float), vol.Optional("entry_id"): str}),
    )
    async_register_admin_service(
        hass,
        DOMAIN,
        SERVICE_SET_THERMAL_PARAMS,""", 1)
open(P + 'services.py', 'w').write(s)

open(P + 'water_heater.py', 'w').write('''"""Hot water as Home Assistant's own kind of device: a face on the plan, the boost, the wish and away. It holds nothing."""
from __future__ import annotations

from functools import partial
from typing import Any

from homeassistant.components.water_heater import STATE_ECO, STATE_OFF, STATE_PERFORMANCE, WaterHeaterEntity, WaterHeaterEntityFeature
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.util import dt as dt_util

from . import away, boost, hot_water_by
from .const import MODE_OFF
from .entity import DHWEntityMixin, live_mode, off_the_action, publish_then_refresh

PARALLEL_UPDATES = 1


async def async_setup_entry(hass: Any, entry: Any, async_add_entities: Any) -> None:
    async_add_entities([HotWater(entry.runtime_data, entry)])


class HotWater(DHWEntityMixin, WaterHeaterEntity):
    _attr_translation_key = "hot_water"
    _platform_domain = "water_heater"
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_operation_list = [STATE_ECO, STATE_PERFORMANCE]
    _attr_supported_features = (
        WaterHeaterEntityFeature.TARGET_TEMPERATURE | WaterHeaterEntityFeature.OPERATION_MODE | WaterHeaterEntityFeature.AWAY_MODE)
    _attr_min_temp = 30.0

    def __init__(self, coordinator: Any, entry: Any) -> None:
        super().__init__(coordinator)
        self._pin_identity(entry, "hot_water")

    @property
    def max_temp(self) -> float:
        return hot_water_by.most_c(self.coordinator.thermal_params)

    @property
    def current_temperature(self) -> float | None:
        tank = (self.coordinator.data or {}).get("dhw_temperature")
        return None if tank is None else round(self.coordinator.thermal_params.dhw_store.tap_temp_for_store(float(tank)), 1)

    @property
    def target_temperature(self) -> float:
        wish = hot_water_by.window(self.coordinator)
        return self.max_temp if wish is None else wish.tap_c

    @property
    def current_operation(self) -> str:
        if live_mode(self.coordinator) == MODE_OFF:
            return STATE_OFF
        return STATE_PERFORMANCE if boost.held_for(self.coordinator).active(boost.CHANNEL_DHW, dt_util.now()) else STATE_ECO

    @property
    def is_away_mode_on(self) -> bool:
        return away.wish_of(self.coordinator) is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        wish = hot_water_by.window(self.coordinator)
        return {} if wish is None else {"hot_water_by": wish.by.isoformat()}

    async def async_set_temperature(self, **kwargs: Any) -> None:
        await hot_water_by.ask(self.coordinator, dt_util.now(), float(kwargs[ATTR_TEMPERATURE]))
        publish_then_refresh(self)

    async def async_set_operation_mode(self, operation_mode: str) -> None:
        await boost.press(
            self.coordinator, boost.set_channel(self.coordinator, boost.CHANNEL_DHW, operation_mode == STATE_PERFORMANCE, refresh=False),
            publish=self.async_write_ha_state, spawn=partial(off_the_action, self))

    async def async_turn_away_mode_on(self) -> None:
        await self.coordinator.async_set_away(active=True, refresh=False)
        publish_then_refresh(self)

    async def async_turn_away_mode_off(self) -> None:
        await self.coordinator.async_set_away(active=False, refresh=False)
        publish_then_refresh(self)
''')
open('tests/hastub/homeassistant/components/water_heater.py', 'w').write('''"""Minimal stand-in for the water heater platform's entity API."""
from enum import IntFlag

from homeassistant.helpers.entity import Entity

STATE_ECO, STATE_PERFORMANCE, STATE_OFF = "eco", "performance", "off"


class WaterHeaterEntityFeature(IntFlag):
    TARGET_TEMPERATURE = 1
    OPERATION_MODE = 2
    AWAY_MODE = 4


class WaterHeaterEntity(Entity):
    _attr_has_entity_name = False
    _attr_name = None
    _attr_unique_id = None
''')
