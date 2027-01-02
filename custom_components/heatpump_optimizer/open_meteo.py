"""Solar irradiance from Open-Meteo.

Most Home Assistant weather integrations publish temperature, wind and rain but
not irradiance, which left the thermal model planning with zero solar gain. On a
clear winter day in a glazed house that is a large, systematically one-sided
error: the optimizer buys heat it did not need.

Open-Meteo serves global horizontal irradiance for any coordinate, free and
without an API key, from two endpoints that this module uses for different jobs:

* ``/v1/forecast`` is the only one that looks *forward*, so it supplies the
  planning horizon. Where available it is queried at 15 minute resolution,
  which lines up exactly with the optimizer's step grid.
* The satellite archive is *observed* rather than modelled and is current to
  within about ten minutes, so it supplies "what is the sun doing right now".
  That value feeds the house heat loss learner, where using a modelled number
  would fold forecast error into the learned parameter.

The satellite endpoint has no forecast route, so it cannot replace the first;
the forecast endpoint is modelled, so it should not replace the second.

Timestamp convention
--------------------
Open-Meteo labels each radiation sample with the **end** of its averaging
interval: the value at 04:00 is the mean irradiance over 03:00-04:00. This was
verified against sunrise and sunset rather than assumed. The first non-zero
hourly sample is the one labelled with the end of the hour that contains
sunrise, and the last the one labelled with the end of the hour that contains
sunset. Under a start-of-interval reading each would have sat one sample
earlier, and both were the other way round. ``tests/open_meteo.py``'s live
check re-verifies this against the API's own sunrise at the tree's placeholder
location.

Getting this backwards would shift every solar gain by a full interval, which
around sunrise and sunset is the difference between full sun and darkness.
"""
from __future__ import annotations

import logging
import math
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Awaitable, TypedDict

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    OPEN_METEO_FORECAST_URL,
    OPEN_METEO_MIN_REFRESH_MINUTES,
    OPEN_METEO_OBSERVED_MAX_AGE_MINUTES,
    OPEN_METEO_SATELLITE_MODEL,
    OPEN_METEO_SATELLITE_URL,
    OPEN_METEO_TIMEOUT_SECONDS,
    finite_float,
)
from .drift import stored_instant, utc_instant, utc_step_starts
from .replay_doc import MAX_COORDINATE_DECIMALS

_LOGGER = logging.getLogger(__name__)

# Global horizontal irradiance. The thermal model's ``solar_radiation`` is
# documented as GHI and its window gain multiplies by an orientation factor, so
# direct-beam radiation would be the wrong input: it excludes the diffuse
# component, which on an overcast day is essentially all of the light there is.
_VARIABLE = "shortwave_radiation"
# T4b: the defrost derate's second dimension (#21) and the rain/snow split
# (#30) ride the same forecast request. Hourly is enough for both — frost
# and precipitation type do not turn on quarter-hour timescales.
_VARIABLE_HUMIDITY = "relative_humidity_2m"
_VARIABLE_SNOWFALL = "snowfall"

# Physical ceiling used to reject nonsense rather than feed it to the model.
# The solar constant is ~1361 W/m^2, so surface GHI ordinarily sits at or
# below it; cloud-edge focusing can spike a reading above that without it
# being nonsense, so this ceiling sits ~39 W/m^2 above the constant rather
# than at it.
_MAX_PLAUSIBLE_GHI = 1400.0




class SolarDiagnostics(TypedDict):
    """``OpenMeteoSolar.diagnostics``: the payload's ``solar_diagnostics``.

    Defined here, not in ``payload.py``: ``tests/open_meteo.py`` executes this
    module with ``const.py`` alone, so it can import no other package module.
    """

    latitude: float
    longitude: float
    forecast_points: int
    forecast_resolution_minutes: int | None
    forecast_until: str | None
    observed_points: int
    observed_until: str | None
    humidity_points: int
    snowfall_points: int
    last_success: str | None
    consecutive_failures: int


@dataclass(frozen=True)
class IrradianceSeries:
    """A uniformly spaced irradiance series in W/m^2.

    ``times`` are timezone-aware UTC, ascending, and mark the END of each sample's
    averaging interval, so sample ``i`` describes ``(t_i - resolution, t_i]``.
    """

    times: tuple[datetime, ...]
    values: tuple[float, ...]
    resolution: timedelta

    def __bool__(self) -> bool:
        return bool(self.times)

    @property
    def end(self) -> datetime | None:
        """Last instant covered by the series."""
        return self.times[-1] if self.times else None

    def mean_over(self, start: datetime, end: datetime) -> float | None:
        """Mean irradiance over ``[start, end)``, or None if not covered.

        Averaging by overlap rather than picking the nearest sample means the
        caller's step length does not have to match the API's resolution: an
        hourly series answers a 15 minute question, and a 10 minute series
        answers an hourly one, both without special cases.
        """
        if not self.times:
            return None
        start = utc_instant(start)
        end = utc_instant(end)
        if end <= start:
            return None

        total_weight = 0.0
        total = 0.0
        # Ascending (``_parse_block``), so the samples the span touches lie
        # together: one that ends at ``start`` or begins at ``end`` is outside.
        first, past = bisect_right(self.times, start), bisect_left(self.times, end + self.resolution)
        for t, v in zip(self.times[first:past], self.values[first:past]):
            sample_start = t - self.resolution
            overlap = min(end, t) - max(start, sample_start)
            seconds = overlap.total_seconds()
            if seconds <= 0:
                continue
            total += v * seconds
            total_weight += seconds

        if total_weight <= 0:
            return None
        # Require the request to be mostly covered. A step that overlaps the
        # series by a few seconds at its edge would otherwise return a value
        # derived from almost none of the requested window.
        requested = (end - start).total_seconds()
        if total_weight < 0.5 * requested:
            return None
        return total / total_weight

    def latest_before(self, when: datetime, max_age: timedelta) -> float | None:
        """Most recent sample at or before ``when``, if fresh enough."""
        when = utc_instant(when)
        at = bisect_right(self.times, when) - 1
        if at < 0 or when - self.times[at] > max_age:
            return None
        return self.values[bisect_left(self.times, self.times[at])]  # the first of equal stamps


_EMPTY = IrradianceSeries(times=(), values=(), resolution=timedelta(hours=1))


def coordinate(latitude: Any, longitude: Any) -> tuple[float, float] | None:
    """A place to ask for, or ``None`` where either half is no finite number."""
    lat, lon = finite_float(latitude), finite_float(longitude)
    return None if lat is None or lon is None else (lat, lon)


def _parse_block(
    block: dict[str, Any], variable: str, max_value: float = _MAX_PLAUSIBLE_GHI
) -> IrradianceSeries:
    """Build a series from one Open-Meteo time block, skipping null samples.

    Open-Meteo pads the tail of a block with nulls when a model has not
    produced that far ahead, and the satellite archive has gaps where no image
    was usable. Both must be dropped rather than coerced to zero, which would
    read as "no sun" instead of "no data". ``max_value`` is the variable's own
    plausibility ceiling — the GHI limit means nothing to a humidity series.
    """
    # A wrong-shaped member (a list, a string, a scalar ``time``) is no data,
    # not an exception out of a refresh that promises never to raise (#1519).
    if not isinstance(block, dict):
        return _EMPTY
    times_raw = block.get("time") or []
    values_raw = block.get(variable) or []
    if not isinstance(times_raw, list) or not isinstance(values_raw, list):
        return _EMPTY

    times: list[datetime] = []
    values: list[float] = []
    for raw_t, raw_v in zip(times_raw, values_raw):
        # Null, NaN, a boolean and text that is no number are all no data.
        value = finite_float(raw_v)
        if value is None or value < 0.0 or value > max_value:
            continue
        parsed = stored_instant(raw_t)
        if parsed is None:
            continue
        times.append(utc_instant(parsed))
        values.append(value)

    if len(times) < 2:
        return _EMPTY

    order = sorted(range(len(times)), key=lambda i: times[i])
    times = [times[i] for i in order]
    values = [values[i] for i in order]

    # Infer the sample interval from the data: the most common positive gap,
    # the smaller on a tie. Not the first, or a single missing sample would
    # double the inferred resolution and smear every value across twice its
    # true span; not the smallest, or one stray off-grid stamp would shrink
    # every sample's span to its gap and void the whole horizon (D1-s5-04).
    gaps = Counter(
        (times[i + 1] - times[i]).total_seconds()
        for i in range(len(times) - 1)
        if (times[i + 1] - times[i]).total_seconds() > 0
    )
    if not gaps:
        return _EMPTY
    resolution = timedelta(seconds=min(gaps, key=lambda gap: (-gaps[gap], gap)))

    # A sample covers ``(t - resolution, t]``. A stamp within one resolution
    # of year 1 has no representable span, and ``mean_over`` raised
    # OverflowError on it for every plan step, failing every solve (D1-s3-03).
    floor = utc_instant(datetime.min) + resolution
    kept = [i for i, t in enumerate(times) if t >= floor]
    if len(kept) < 2:
        return _EMPTY

    return IrradianceSeries(
        times=tuple(times[i] for i in kept),
        values=tuple(values[i] for i in kept),
        resolution=resolution,
    )


class OpenMeteoSolar:
    """Fetches and caches irradiance for one coordinate."""

    def __init__(
        self, hass: HomeAssistant, latitude: float, longitude: float
    ) -> None:
        self._hass = hass
        self.latitude = float(latitude)
        self.longitude = float(longitude)
        self._forecast: IrradianceSeries = _EMPTY
        self._observed: IrradianceSeries = _EMPTY
        # T4b side series from the same forecast payload: relative humidity
        # in % (#21) and snowfall in cm per interval (#30). The series class
        # is a generic timestamped sequence despite its name.
        self._humidity: IrradianceSeries = _EMPTY
        self._snowfall: IrradianceSeries = _EMPTY
        self._last_success: datetime | None = None
        self._last_attempt: datetime | None = None
        self._failures = 0
        #: The sources that fail while the other answers, each said once.
        self._silent: set[str] = set()

    # ---- state ----------------------------------------------------------

    @property
    def forecast(self) -> IrradianceSeries:
        return self._forecast

    @property
    def available(self) -> bool:
        return bool(self._forecast) or bool(self._observed)

    def matches(self, latitude: float, longitude: float) -> bool:
        """True when this client already covers the given coordinate."""
        return (
            abs(self.latitude - float(latitude)) < 1e-6
            and abs(self.longitude - float(longitude)) < 1e-6
        )

    # ---- reads ----------------------------------------------------------

    def irradiance_for(self, start: datetime, duration: timedelta) -> float | None:
        """Mean irradiance over one optimizer step.

        Observed satellite data wins where it exists, because for steps that
        have already partly happened it is measurement rather than prediction.
        """
        end = start + duration
        observed = self._observed.mean_over(start, end)
        if observed is not None:
            return observed
        return self._forecast.mean_over(start, end)

    def humidity_for(self, start: datetime, duration: timedelta) -> float | None:
        """Mean forecast relative humidity (%) over one optimizer step (#21)."""
        return self._humidity.mean_over(start, start + duration)

    def snowfall_for(self, start: datetime, duration: timedelta) -> float | None:
        """Mean forecast snowfall rate (cm/h) over one optimizer step (#30)."""
        return self._snowfall.mean_over(start, start + duration)

    def current_irradiance(self, now: datetime) -> float | None:
        """Best estimate of irradiance right now.

        Prefers the newest satellite observation, which trails real time by
        roughly ten minutes, and falls back to the forecast when the archive is
        stale or unreachable.
        """
        observed = self._observed.latest_before(
            now, timedelta(minutes=OPEN_METEO_OBSERVED_MAX_AGE_MINUTES)
        )
        if observed is not None:
            return observed
        return self._forecast.mean_over(now - timedelta(minutes=15), now)

    # ---- fetching -------------------------------------------------------

    def _should_refresh(self, now: datetime, force: bool) -> bool:
        if force or self._last_attempt is None:
            return True
        age = now - self._last_attempt
        # A negative age is a clock set back: refresh rather than wait for it.
        return not timedelta(0) <= age < timedelta(minutes=OPEN_METEO_MIN_REFRESH_MINUTES)

    async def async_refresh(self, now: datetime, force: bool = False) -> bool:
        """Refresh both series. Returns True when usable data is held.

        Never raises: a weather API being down must not stop the optimizer, so
        a failed refresh keeps the previous series and the caller carries on
        with slightly stale sun.
        """
        if not self._should_refresh(now, force):
            return self.available

        self._last_attempt = now
        session = async_get_clientsession(self._hass)

        forecast = await self._fenced(self._fetch_forecast(session))
        if forecast:
            self._forecast = forecast

        observed = await self._fenced(self._fetch_observed(session))
        if observed:
            self._observed = observed

        if forecast or observed:
            # Each source latches its own outage, so the one that answers does
            # not hide the one that fails (D1-s3-79). One that answers without
            # data has not failed: the satellites do not see every house.
            self._note_source("solar forecast", forecast is None)
            self._note_source("satellite irradiance", observed is None)
            self._last_success = now
            if self._failures:
                _LOGGER.info(
                    "Open-Meteo solar irradiance recovered after %d failure(s)",
                    self._failures,
                )
            self._failures = 0
        else:
            self._failures += 1
            # Log loudly once, then stay quiet: a multi-hour outage should not
            # fill the log with one warning per coordinator cycle.
            if self._failures == 1:
                # No coordinates in the message: four decimals of
                # geolocation is identifying, and diagnostics() already
                # publishes rounded ones where they are wanted.
                _LOGGER.warning(
                    "Could not fetch solar irradiance from Open-Meteo; "
                    "continuing with cached data"
                )
            else:
                _LOGGER.debug(
                    "Open-Meteo solar fetch still failing (%d consecutive)",
                    self._failures,
                )

        return self.available

    def _note_source(self, source: str, failed: bool) -> None:
        """Log that one source went silent, or came back: once each, not once a cycle."""
        if failed and source not in self._silent:
            self._silent.add(source)
            _LOGGER.warning("Could not fetch the %s from Open-Meteo; continuing without a new one", source)
        elif not failed and source in self._silent:
            self._silent.discard(source)
            _LOGGER.info("Open-Meteo's %s is back", source)

    @staticmethod
    async def _fenced(fetch: Awaitable[IrradianceSeries | None]) -> IrradianceSeries | None:
        """The fetch's series, or ``None`` when it failed or parsing a body raised.

        The shape guards in ``_parse_block`` cover the shapes seen so far; this
        fence covers the next one, so the "never raises" above holds by
        construction rather than by enumeration (#1519).
        """
        try:
            return await fetch
        except Exception as err:  # noqa: BLE001 - never break the update cycle
            _LOGGER.debug("Open-Meteo response could not be parsed: %r", err)
            return None

    async def _get_json(
        self, session: aiohttp.ClientSession, url: str, params: dict[str, Any]
    ) -> dict[str, Any] | None:
        try:
            async with session.get(
                url,
                params=params,
                timeout=aiohttp.ClientTimeout(total=OPEN_METEO_TIMEOUT_SECONDS),
            ) as resp:
                if resp.status != 200:
                    _LOGGER.debug(
                        "Open-Meteo %s returned HTTP %s", url, resp.status
                    )
                    return None
                # The API answers errors with 400 + JSON, but content type has
                # been seen to vary, so do not let aiohttp police it.
                data = await resp.json(content_type=None)
        except Exception as err:  # noqa: BLE001 - never break the update cycle
            _LOGGER.debug("Open-Meteo request to %s failed: %s", url, err)
            return None

        if not isinstance(data, dict) or data.get("error"):
            _LOGGER.debug(
                "Open-Meteo %s reported an error: %s",
                url,
                data.get("reason") if isinstance(data, dict) else data,
            )
            return None
        return data

    def _point(self) -> dict[str, str]:
        """The coordinate a request sends, at ``MAX_COORDINATE_DECIMALS`` places:
        the ceiling for a coordinate leaving the install. That is within about
        half a kilometre of the point, on grids kilometres wide; a further place
        locates the home more closely than a forecast needs."""
        return {"latitude": f"{self.latitude:.{MAX_COORDINATE_DECIMALS}f}",
                "longitude": f"{self.longitude:.{MAX_COORDINATE_DECIMALS}f}"}

    async def _fetch_forecast(
        self, session: aiohttp.ClientSession
    ) -> IrradianceSeries | None:
        """Forward horizon, at 15 minute resolution where the model offers it."""
        data = await self._get_json(
            session,
            OPEN_METEO_FORECAST_URL,
            {
                **self._point(),
                "minutely_15": _VARIABLE,
                "hourly": ",".join(
                    (_VARIABLE, _VARIABLE_HUMIDITY, _VARIABLE_SNOWFALL)
                ),
                # UTC keeps parsing unambiguous and immune to DST transitions,
                # which is exactly the kind of edge a heating plan spans.
                "timezone": "UTC",
                # Two days covers the longest supported optimization horizon
                # with room for the run to start late in the day.
                "forecast_days": "3",
            },
        )
        if data is None:
            return None

        # The side series (#21 #30) parse from the same hourly block; a
        # missing variable leaves the previous series in place, exactly
        # like a failed irradiance fetch.
        hourly_block = data.get("hourly") or {}
        humidity = _parse_block(hourly_block, _VARIABLE_HUMIDITY, max_value=100.0)
        if humidity:
            self._humidity = humidity
        # 50 cm in one hour is beyond any recorded snowfall rate.
        snowfall = _parse_block(hourly_block, _VARIABLE_SNOWFALL, max_value=50.0)
        if snowfall:
            self._snowfall = snowfall

        fine = _parse_block(data.get("minutely_15") or {}, _VARIABLE)
        coarse = _parse_block(hourly_block, _VARIABLE)

        # 15 minute data is only published for some regions and models. Prefer
        # it when present, but only if it actually spans a useful horizon;
        # otherwise the hourly block is the more complete answer.
        if fine and coarse and fine.end and coarse.end:
            if fine.end >= coarse.end - timedelta(hours=6):
                return fine
            return coarse
        return fine or coarse

    async def _fetch_observed(
        self, session: aiohttp.ClientSession
    ) -> IrradianceSeries | None:
        """Recent observed irradiance from the geostationary satellite archive."""
        data = await self._get_json(
            session,
            OPEN_METEO_SATELLITE_URL,
            {
                **self._point(),
                "hourly": _VARIABLE,
                "models": OPEN_METEO_SATELLITE_MODEL,
                "timezone": "UTC",
                # Native resolution is ~10 minutes; resampling to hours here
                # would throw away the freshness that makes this worth calling.
                "temporal_resolution": "native",
            },
        )
        if data is None:
            return None
        return _parse_block(data.get("hourly") or {}, _VARIABLE)

    def diagnostics(self) -> SolarDiagnostics:
        """Small summary for sensor attributes and troubleshooting."""
        return {
            "latitude": round(self.latitude, 5),
            "longitude": round(self.longitude, 5),
            "forecast_points": len(self._forecast.times),
            "forecast_resolution_minutes": int(
                self._forecast.resolution.total_seconds() // 60
            )
            if self._forecast
            else None,
            "forecast_until": self._forecast.end.isoformat()
            if self._forecast.end
            else None,
            "observed_points": len(self._observed.times),
            "observed_until": self._observed.end.isoformat()
            if self._observed.end
            else None,
            "humidity_points": len(self._humidity.times),
            "snowfall_points": len(self._snowfall.times),
            "last_success": self._last_success.isoformat()
            if self._last_success
            else None,
            "consecutive_failures": self._failures,
        }


def overlay_humidity_snow(
    client: Any,
    humidity: list[float],
    snowfall: list[float],
    midnight: datetime,
    step: timedelta,
    step_offset: int,
) -> None:
    """Overlay Open-Meteo hourly humidity (%) and snowfall (cm/h) onto step lists.

    The steps' start times are worked out only for a client that has data.
    """
    if client is None or not client.available:
        return
    for i, step_start in enumerate(utc_step_starts(midnight, len(snowfall), step, step_offset)):
        rh = client.humidity_for(step_start, step)
        if rh is not None:
            rh_val = float(rh)
            humidity[i] = rh_val if math.isnan(rh_val) else min(100.0, max(0.0, rh_val))
        snow = client.snowfall_for(step_start, step)
        if snow is not None:
            snowfall[i] = max(0.0, float(snow))
