"""The weather feed: the forecast's rows, when they went stale, and the one answer to what the plan stands on now.

The plan stands on the first of these that there is:

1. the rows a provider published, while one of them covers now;
2. the temperature the weather entity shows now. Where a published forecast has
   ended it lifts that forecast's last whole day (``plan_step.read_instants``)
   to today's level, as an outdoor thermometer does; where none was ever
   fetched it stands alone, as a constant trajectory;
3. the last rows held, or with none the last outdoor temperature the house had,
   a stored one after a restart (``coordinator._outdoor_level``).

A reply replaces the held rows only when it can carry a plan
(:func:`forecast_reply_problem`), and a gap in one that does is read off its
neighbours. So no reader of a row has to invent a temperature.
"""
from __future__ import annotations

import logging
import math
from bisect import bisect_right
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from operator import itemgetter
from typing import Any, Final, cast

import numpy as np
from homeassistant.const import UnitOfSpeed
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import issues
from .const import OUTDOOR_AIR_RANGE_C, TEMPERATURE_UNIT_TO_C, finite_float
from .drift import comparable_ts, utc_elapsed_seconds, utc_shift
from .event_watch import FeedOutage
from .inputs import temperature_c
from .log_latch import log_held
from .plan_step import OUTDOOR_ANCHOR_TAU_HOURS, covering_index, hold_current_hour, read_instants

_LOGGER = logging.getLogger(__name__)

Rows = list[dict[str, Any]]

#: How long the feed may fail before its repair is raised. An hourly feed that
#: missed six answers is broken; one that is merely late after a restart is not.
NOTICE_AFTER_H = 6.0

#: The stretch of a reply the plan is made on, in which its temperatures are judged.
_HORIZON = timedelta(hours=24)

# Forecast wind speed arrives in whatever unit the user's Home Assistant is
# configured for, so it has to be converted explicitly rather than guessed.
# Forecast precipitation likewise, per hour into the mm the model reads:
# an inch entity's 0.1 in/h is 2.54 mm/h, not 0.1 (#1513 follow-up).
_PRECIPITATION_UNIT_TO_MM: dict[Any, float] = {"mm": 1.0, "cm": 10.0, "in": 25.4}

_WIND_UNIT_TO_MS = {
    UnitOfSpeed.METERS_PER_SECOND: 1.0,
    UnitOfSpeed.KILOMETERS_PER_HOUR: 1.0 / 3.6,
    UnitOfSpeed.MILES_PER_HOUR: 1.0 / 2.236936,
    UnitOfSpeed.FEET_PER_SECOND: 0.3048,
    UnitOfSpeed.KNOTS: 1.0 / 1.943844,
}


def _unit_scale_of(state: Any, attribute: str, table: dict[Any, float]) -> float:
    """Factor converting a weather entity's ``attribute`` unit to the model's.

    Home Assistant converts a weather entity's forecast into whichever units
    the user has configured and reports each on the entity (``wind_speed_unit``,
    ``precipitation_unit``). An unrecognised or absent unit falls back to 1.0,
    the Home Assistant metric default.
    """
    unit: Any = (getattr(state, "attributes", None) or {}).get(attribute)
    scale = table.get(unit) if isinstance(unit, str) else None
    if scale is None:
        if unit:
            _LOGGER.debug("Unknown %s %r; assuming the metric default", attribute, unit)
        return 1.0
    return scale


def _forecast_in_model_units(state: Any, forecast: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Forecast rows in degC, m/s and mm, by the weather entity's own units (#1513).

    Home Assistant hands a weather entity's forecast over in the entity's
    display units -- degF, mph and inches on a US-customary instance. Converting
    once, where the rows are stored, gives every reader the model's units:
    the horizon arrays, the outdoor temperature and the current wind, which the
    learners read and which used to see the display unit. A degC, m/s and mm
    entity returns the rows untouched, and a temperature that will not parse
    is kept, for :func:`_with_temperatures` to judge.
    Humidity (%) and irradiance (W/m2) carry no unit attribute to honour, and
    pressure, visibility and the other forecast fields are read by nothing.
    """
    unit = (getattr(state, "attributes", None) or {}).get("temperature_unit")
    to_c = TEMPERATURE_UNIT_TO_C.get(str(unit).strip(), (0.0, 1.0)) != (0.0, 1.0)
    wind = _unit_scale_of(state, "wind_speed_unit", _WIND_UNIT_TO_MS)
    rain = _unit_scale_of(state, "precipitation_unit", _PRECIPITATION_UNIT_TO_MM)
    if not to_c and wind == 1.0 and rain == 1.0:
        return forecast
    rows: list[dict[str, Any]] = []
    for entry in forecast:
        row = dict(entry)
        value = temperature_c(entry.get("temperature"), unit) if to_c else None
        if value is not None:
            row["temperature"] = value
        if wind != 1.0:  # every reader takes a missing wind as 0.0 anyway
            row["wind_speed"] = finite_float(entry.get("wind_speed"), 0.0) * wind
        if rain != 1.0:  # and a missing precipitation as 0.0
            row["precipitation"] = finite_float(entry.get("precipitation"), 0.0) * rain
        rows.append(row)
    return rows


#: The physical window of each numeric forecast field, in the model units
#: ``_forecast_in_model_units`` leaves them in. The weather feed is live
#: external input (round-9 class N-plausibility, D1-s2-02): a finite but
#: absurd row -- ``1e308`` degrees, a negative wind -- reached the solve
#: unbounded and failed plans. The temperature window is the same one the
#: inputs module holds the outdoor *entity* to, so the boundary a forecast
#: row crosses is the boundary a current-conditions reading crosses; a value
#: outside its window is dropped to ``None``, exactly as one that will not parse.
_FORECAST_FIELD_RANGE: Final[dict[str, tuple[float, float]]] = {
    "temperature": OUTDOOR_AIR_RANGE_C,
    "wind_speed": (0.0, 100.0),
    "precipitation": (0.0, 1000.0),
    "humidity": (0.0, 100.0),
    "solar_irradiance": (0.0, 2000.0),
    "native_solar_irradiance": (0.0, 2000.0),
}


def _plausible_forecast_rows(forecast: Any) -> list[dict[str, Any]]:
    """The forecast's dict rows with every out-of-window field value dropped.

    A row that is not a dict -- the string, number, list or ``None`` a broken
    integration or a hostile feed puts among the rows -- is dropped whole:
    every reader of a stored row calls ``.get`` on it, so one such row raised
    on this cycle and, read as entry 0 by the humidity reader on the next,
    wedged every later cycle too. A numeric field outside its window in
    :data:`_FORECAST_FIELD_RANGE` becomes ``None``: a missing temperature is
    :func:`_with_temperatures`' to fill, and no wind or rain reads as 0.0.
    """
    if not isinstance(forecast, list):
        return []
    rows: list[dict[str, Any]] = []
    for entry in forecast:
        if not isinstance(entry, dict):
            continue  # raised on this cycle and wedged the next (D1-s2-02)
        for key, (lo, hi) in _FORECAST_FIELD_RANGE.items():
            raw = entry.get(key)
            if raw is None or isinstance(raw, bool):
                continue
            try:
                value = float(raw)
            except (TypeError, ValueError, OverflowError):
                continue  # a non-numeric field is the parse consumer's problem
            if not math.isfinite(value) or not lo <= value <= hi:
                entry[key] = None
        rows.append(entry)
    return rows


def _fabricated_forecast(state: Any, hours: int = 48) -> list[dict[str, Any]]:
    """``hours`` constant hourly rows from a weather entity's current attributes.

    What a failed first fetch plans on, converted like a fetched forecast
    (#1513): the temperature in degC, the wind in m/s, scaled here only.
    Windowed like one too (D1-s2-02): an absurd wind drops to ``None``, the
    consumers' 0.0. A temperature missing (an unavailable entity), unparseable
    or absurd leaves nothing to fabricate from: no rows, so ``WeatherFeed.trajectories``
    plans on the measured outdoor temperature, not an invented 5.0 C (#4492).
    """
    attrs = getattr(state, "attributes", None) or {}
    start = dt_util.now()
    rows = _plausible_forecast_rows(_forecast_in_model_units(state, [
        {
            "datetime": utc_shift(start, timedelta(hours=i)).isoformat(),
            "temperature": temperature_c(attrs.get("temperature"), None),
            "wind_speed": attrs.get("wind_speed"),
            "precipitation": 0.0,
        }
        for i in range(hours)
    ]))
    return [r for r in rows if r["temperature"] is not None]


def _row_start(entry: Mapping[str, Any], reference: datetime) -> datetime | None:
    """A row's timestamp, ordered against ``reference`` (``drift.comparable_ts``)."""
    return comparable_ts(entry.get("datetime"), reference, local_fn=dt_util.as_local)


def _dated(rows: list[dict[str, Any]], now: datetime) -> list[tuple[datetime, dict[str, Any]]]:
    """The rows that say when they start, in that order, each with its start."""
    return sorted(((at, row) for row in rows if (at := _row_start(row, now)) is not None), key=itemgetter(0))


def covering_forecast_row(
    forecast: list[dict[str, Any]], now: datetime
) -> dict[str, Any] | None:
    """The forecast row covering ``now``, or ``None`` past the last row's hour.

    Matched by the rows' own timestamps: row 0 is the current hour only while
    the forecast is fresh, and a held one reads hours out of phase (#2229,
    D14-s2-02). Before the first row, the first is the best information.
    """
    if not forecast:
        return None
    timed = _dated(forecast, now)
    if not timed:
        # No timestamps anywhere: the same positional assumption
        # `WeatherFeed.trajectories` falls back to, which starts the series at now.
        return forecast[0]
    starts = [ts for ts, _ in timed]
    index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))
    return None if index is None else timed[index][1]


def forecast_reply_problem(rows: Rows, now: datetime, entity_id: str) -> str | None:
    """Why a fetched forecast may not replace the held one, or ``None`` when it may.

    The held forecast stays the best data either way, but stale from here on:
    an empty reply used to keep it forever with no signal (D8-02), a reply
    whose rows have all ended is a provider's last answer, not a recovery
    (D1-s2-03), and one with a temperature in fewer than half of the rows the
    plan is made on is no forecast of it (D1-s3-01).
    """
    if not rows:
        return f"Empty forecast returned for {entity_id}"
    covering = covering_forecast_row(rows, now)
    if covering is None:
        return f"Forecast for {entity_id} ends before now"
    ahead = [
        row for row in rows
        if row is covering or (at := _row_start(row, now)) is None or 0.0 <= utc_elapsed_seconds(at, now) < _HORIZON.total_seconds()
    ]
    if 2 * sum(finite_float(row.get("temperature")) is not None for row in ahead) < len(ahead):
        return f"Forecast for {entity_id} carries too few temperatures"
    return None


def _with_temperatures(rows: Rows, now: datetime) -> Rows:
    """``rows`` with each missing temperature read off its neighbours in time, the nearest one's past either end."""
    known = {i: t for i, row in enumerate(rows) if (t := finite_float(row.get("temperature"))) is not None}
    if len(known) in (0, len(rows)):
        return rows
    starts = [start for row in rows if (start := _row_start(row, now))]
    # Undated rows are hourly from now, by position, as the plan reads them.
    at = [utc_elapsed_seconds(s, now) for s in starts] if len(starts) == len(rows) else [float(i) for i in range(len(rows))]
    order = sorted(known, key=at.__getitem__)
    filled = np.interp(at, [at[i] for i in order], [known[i] for i in order]).tolist()
    return [row if i in known else {**row, "temperature": filled[i]} for i, row in enumerate(rows)]


class WeatherFeed:
    """One entry's weather forecast, and what stands in for it while the provider does not answer.

    A failed or empty fetch is never silently papered over (M2): a flat
    forecast fabricated from the current temperature read as real data and cost
    +41.9 % realized on the verification panel's cold-front scenario, and an
    empty result used to keep a stale forecast for ever with no signal. So a
    failure logs once an outage, the payload says how long it has lasted, and
    a repair names the entity once it has lasted ``NOTICE_AFTER_H``.
    """

    def __init__(self, rows: Rows | None = None) -> None:
        #: degC, m/s, mm/h, each row with its temperature.
        self.rows: Rows = rows or []
        self.outage = FeedOutage()
        #: The rows are a constant trajectory, not a provider's.
        self.fabricated = False
        #: What the weather entity itself shows, from this cycle's look at it: a row, or ``None``.
        self.live: dict[str, Any] | None = None
        #: The last outdoor temperature the house had, whoever knew it, and whether this cycle does.
        self.level_c: float | None = None
        self.level_known = True

    def look(self, state: Any) -> None:
        """See what the weather entity shows now: the one answer there is before the first forecast is asked for."""
        self.live = next(iter(_fabricated_forecast(state, 1)), None)

    def note_level(self, level_c: float | None, known: bool) -> None:
        """Remember the outdoor temperature this cycle stands on, and whether anything measured or forecast it now."""
        self.level_known = known
        if level_c is not None:
            self.level_c = level_c

    def if_known(self, level_c: float) -> float | None:
        """This cycle's level as a sample has it: none of one nobody knew, which the next start would take for the house's last."""
        return level_c if self.level_known else None

    @property
    def _live_c(self) -> float | None:
        return self.live["temperature"] if self.live else None

    async def async_refresh(self, hass: HomeAssistant, entity_id: str | None, entry_id: str) -> None:
        """Ask the weather entity for its hourly forecast; never raises."""
        problem: str | None = None
        try:
            problem = await self._async_fetch(hass, entity_id) if entity_id else "No weather entity configured"
        except Exception as err:  # noqa: BLE001 - a provider must not end the cycle
            problem = f"Error fetching weather forecast: {err}"
        if problem is None:
            self._recovered()
        else:
            self._failed(problem, hass.states.get(entity_id) if entity_id else None)
        issues.set_issue(
            hass, "weather_feed_stale", bool(entity_id) and (self.stale_hours() or 0.0) >= NOTICE_AFTER_H,
            # A notice that there is an old forecast to plan on must not say so where none is held.
            translation_key="weather_feed_stale_no_forecast" if self.fabricated or not self.rows else "weather_feed_stale",
            placeholders={"entity": str(entity_id)}, entry_id=entry_id)

    async def _async_fetch(self, hass: HomeAssistant, entity_id: str) -> str | None:
        """Hold the provider's reply, or say why it may not replace what is held."""
        result = await hass.services.async_call(
            "weather", "get_forecasts", {"entity_id": entity_id, "type": "hourly"}, blocking=True, return_response=True,
        )
        if not result or entity_id not in result:
            return f"No forecast data returned for {entity_id}"
        # #2233: rows that all fail plausibility are an empty result,
        # never a successful fetch replacing the held forecast.
        rows = _plausible_forecast_rows(_forecast_in_model_units(  # HA: {entity_id: {"forecast": [row]}}
            hass.states.get(entity_id), cast("Mapping[str, Rows]", result[entity_id]).get("forecast", [])))
        now = dt_util.utcnow()
        problem = forecast_reply_problem(rows, now, entity_id)
        if problem is None:
            self.rows, self.fabricated = _with_temperatures(rows, now), False
            _LOGGER.debug("Fetched %d weather forecast entries", len(rows))
        return problem

    def _failed(self, reason: str, state: Any) -> None:
        """Count one failed fetch, log the first, and see what the entity itself still shows."""
        self.look(state)
        if self.fabricated or not self.rows:
            stand_in = _fabricated_forecast(state)
            self.rows, self.fabricated = stand_in or self.rows, self.fabricated or bool(stand_in)
        if self.outage.failed(dt_util.now()) == 1:
            _LOGGER.warning("%s. Plans continue on %s, marked stale.", reason, self._stands_on())
        else:
            _LOGGER.debug("Weather forecast still failing (%s)", reason)

    def _stands_on(self) -> str:
        """What the plan has while the feed fails, in the log's words."""
        if not self.rows:
            return "the model's default outdoor temperature" if self.level_c is None else "the last known outdoor temperature"
        return "the weather entity's current temperature" if self.fabricated else "the last forecast"

    def _recovered(self) -> None:
        if cycles := self.outage.recovered():
            _LOGGER.info("Weather forecast recovered after %d failed cycle(s)", cycles)

    def stale_hours(self) -> float | None:
        """How long the forecast has been stale, in hours; None while it is fresh.

        Published, so the card, sensors and diagnostics can disclose it: a plan
        built on stale weather must be able to say so (M2).
        """
        return self.outage.stale_hours(dt_util.now())

    def current_c(self, now: datetime) -> float | None:
        """The row covering ``now``, else what the entity shows, else ``None``: what a protection may read, no repeated day."""
        row = covering_forecast_row(self.rows, now) or self.live or {}
        return finite_float(row.get("temperature"))

    def outdoor_now(self, now: datetime) -> float | None:
        """The outdoor temperature the plan starts on, degC, as ``trajectories`` has it; ``None`` where the feed knows none.

        The plan is solved on the forecast, not on the outdoor thermometer, and
        without a thermometer nothing else ever overwrites the state's outdoor
        temperature, a constructor default every model reader then took (#282).
        """
        current = self.current_c(now)
        return current if current is not None else finite_float((self._repeated_row(now) or {}).get("temperature"))

    def _repeated_row(self, now: datetime) -> dict[str, Any] | None:
        """What an ended forecast says of ``now``: its last day's row (``read_instants``), or its last."""
        starts = [at for at, _ in _dated(self.rows, now)]
        if not starts:
            return None
        return covering_forecast_row(self.rows, read_instants(starts, [now])[0]) or covering_forecast_row(self.rows, starts[-1])

    def wind_and_rain(self, now: datetime) -> tuple[float, float]:
        """Wind (m/s) and precipitation (mm/h) of the row covering ``now``, past the last what the entity shows, else calm and dry."""
        row = covering_forecast_row(self.rows, now) or self.live or {}
        return (
            max(0.0, finite_float(row.get("wind_speed"), 0.0)),
            max(0.0, finite_float(row.get("precipitation"), 0.0)),
        )

    def humidity(self, now: datetime) -> float | None:
        """Outdoor relative humidity (%) of the dated row nearest ``now``, else of the first row that has one."""
        offered = [(_row_start(row, now), raw) for row in self.rows if (raw := row.get("humidity")) is not None]
        if not offered:
            return None
        nearest = min(offered, key=lambda o: math.inf if o[0] is None else abs(utc_elapsed_seconds(o[0], now)))
        value = finite_float(nearest[1])
        return value if value is not None and 0.0 <= value <= 100.0 else None

    def trajectories(
        self, step_starts: Sequence[datetime], midnight: datetime, n_steps: int, state: Any, thermometer_c: float | None,
    ) -> tuple[list[float], list[float], list[float], list[float], list[float]]:
        """Per-step outdoor temperature, wind, precipitation, irradiance
        and relative humidity (NaN where the entry offers none, #21).

        These are *forecast trajectories*, not current conditions: using the
        whole horizon is what makes the control anticipatory rather than
        reactive. Entries are matched to steps by their own timestamps where
        they carry one -- assuming the first entry is the current hour breaks
        as soon as the forecast is stale or starts at the *next* hour, and
        the whole horizon then reads a few hours out of phase.
        """
        parsed: list[tuple[datetime | None, tuple[float, float, float, float, float]]] = []
        for entry in self.rows:
            if (temp := finite_float(entry.get("temperature"))) is None:
                continue
            # The rows are already in m/s (#1513): guessing from the magnitude
            # misreads a moderate 20 km/h breeze as a 20 m/s storm.
            # A missing humidity is NaN, not a guess: the model reads NaN as
            # "use the ambient value", while any invented number would select
            # a real defrost bucket (#21).
            parsed.append((_row_start(entry, step_starts[0]) if step_starts else None, (
                temp,
                max(0.0, finite_float(entry.get("wind_speed"), 0.0)),
                max(0.0, finite_float(entry.get("precipitation"), 0.0)),
                max(0.0, finite_float(entry.get("solar_irradiance") or entry.get("native_solar_irradiance"), 0.0)),
                finite_float(entry.get("humidity"), float("nan")),
            )))
        if log_held(self, "no_weather_forecast", not parsed,
                    "No weather forecast available -- using current conditions. "
                    "Predictive optimization will be limited."):
            return (
                [state.outdoor_temperature] * n_steps, [0.0] * n_steps, [0.0] * n_steps,
                ([state.solar_radiation] + [0.0] * (n_steps - 1))[:n_steps], [float("nan")] * n_steps,
            )

        ended = covering_forecast_row(self.rows, next(iter(step_starts), midnight)) is None
        timed = sorted(((ts, values) for ts, values in parsed if ts is not None), key=itemgetter(0))
        rows: list[tuple[float, float, float, float, float]] = []
        if timed:
            starts = [ts for ts, _ in timed]
            for step_start in read_instants(starts, step_starts):
                # Each entry holds until the next one begins; before the first
                # entry the first is the best information there is, and past
                # the last the last holds (`read_instants` says when not).
                rows.append(timed[max(0, bisect_right(starts, step_start) - 1)][1])
        else:
            # No timestamps at all: the old positional assumption, hourly
            # entries starting now.
            for _, row in parsed:
                rows.extend((row,) * 4)
        outdoor, wind, precipitation, solar, humidity = np.reshape(rows, (-1, 5)).T.tolist()
        # An ended forecast says nothing of today's level for the thermometer to fade into (#4742),
        # and where there is no thermometer the weather entity's own temperature is that level (D1-s2-01).
        level_c = self._live_c if ended and thermometer_c is None else thermometer_c
        outdoor = hold_current_hour(outdoor, step_starts, level_c, decay_hours=math.inf if ended else OUTDOOR_ANCHOR_TAU_HOURS)
        return outdoor, wind, precipitation, solar, humidity
