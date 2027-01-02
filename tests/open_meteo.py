"""Tests for the Open-Meteo solar irradiance client.

Runs standalone: it stubs the small parts of Home Assistant that
``open_meteo.py`` imports, so no Home Assistant install or ``tests/hastub`` is
needed.

    python tests/open_meteo.py            # offline, fixture-driven
    HEATPUMP_LIVE=1 python tests/open_meteo.py   # also checks the real API

The live check exists because the one thing fixtures cannot catch is Open-Meteo
changing its response shape or its timestamp convention. It is opt-in so the
suite never fails because of someone's network.
"""
from __future__ import annotations

import asyncio
import importlib.util
import logging
import os
import sys
import types
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "custom_components", "heatpump_optimizer")


def _install_ha_stubs() -> None:
    """Minimal stand-ins for the third-party imports the module makes."""
    if "aiohttp" not in sys.modules:
        try:
            import aiohttp  # noqa: F401
        except ImportError:
            # Only referenced inside the network paths, which the offline
            # checks do not exercise. Stubbed so the pure parsing and
            # alignment logic can be tested without installing it.
            aiohttp_stub = types.ModuleType("aiohttp")

            class ClientTimeout:  # noqa: D401 - stub
                def __init__(self, total=None):
                    self.total = total

            class ClientSession:  # noqa: D401 - stub
                pass

            aiohttp_stub.ClientTimeout = ClientTimeout
            aiohttp_stub.ClientSession = ClientSession
            sys.modules["aiohttp"] = aiohttp_stub

    if "homeassistant" in sys.modules:
        return

    ha = types.ModuleType("homeassistant")
    ha.__path__ = []
    core = types.ModuleType("homeassistant.core")

    class HomeAssistant:  # noqa: D401 - stub
        """Placeholder; stores hass and passes it to async_get_clientsession."""

    core.HomeAssistant = HomeAssistant

    helpers = types.ModuleType("homeassistant.helpers")
    helpers.__path__ = []
    aiohttp_client = types.ModuleType("homeassistant.helpers.aiohttp_client")
    aiohttp_client.async_get_clientsession = lambda hass: None

    sys.modules.update(
        {
            "homeassistant": ha,
            "homeassistant.core": core,
            "homeassistant.helpers": helpers,
            "homeassistant.helpers.aiohttp_client": aiohttp_client,
        }
    )


def _load_module():
    """Load open_meteo.py with relative imports of .const, .drift and .replay_doc intact.

    ``drift`` holds the package's one reading of a naive instant (round 11),
    importing only ``.const`` and no Home Assistant module."""
    _install_ha_stubs()

    pkg = types.ModuleType("hpo")
    pkg.__path__ = [SRC]
    sys.modules["hpo"] = pkg

    for name in ("const", "drift", "replay_doc", "open_meteo"):
        spec = importlib.util.spec_from_file_location(
            f"hpo.{name}", os.path.join(SRC, f"{name}.py")
        )
        module = importlib.util.module_from_spec(spec)
        sys.modules[f"hpo.{name}"] = module
        spec.loader.exec_module(module)

    return sys.modules["hpo.open_meteo"]


om = _load_module()

FAILS = 0


def check(name: str, cond: bool, detail: str = "") -> None:
    global FAILS
    print(("  ok   " if cond else "  FAIL ") + name + (f"  [{detail}]" if detail and not cond else ""))
    if not cond:
        FAILS += 1


def approx(a, b, tol=1e-6) -> bool:
    return a is not None and abs(a - b) <= tol


UTC = timezone.utc


def block(start_hour: int, values, step_minutes: int = 60) -> dict:
    """Build an Open-Meteo style time block starting at ``start_hour``."""
    base = datetime(2026, 8, 21, start_hour, 0, tzinfo=UTC)
    times = [
        (base + timedelta(minutes=step_minutes * i)).strftime("%Y-%m-%dT%H:%M")
        for i in range(len(values))
    ]
    return {"time": times, "shortwave_radiation": list(values)}


print("== parsing ==")

# D1-s3-03: a year-1 stamp has no representable span, so mean_over raised
# OverflowError for every plan step and every solve failed.
_y1 = block(0, [100.0, 200.0, 300.0, 400.0])
_y1 = {
    "time": ["0001-01-01T00:00", "0001-01-01T01:00"] + _y1["time"],
    "shortwave_radiation": [500.0, 500.0] + _y1["shortwave_radiation"],
}
_y1_series = om._parse_block(_y1, "shortwave_radiation")
_y1_start = datetime(2026, 8, 21, 0, 0, tzinfo=UTC)
try:
    _y1_mean = _y1_series.mean_over(_y1_start, _y1_start + timedelta(hours=3))
except OverflowError as exc:  # the defect
    _y1_mean = exc
_y1_clean = om._parse_block(block(0, [100.0, 200.0, 300.0, 400.0]), "shortwave_radiation")
check(
    "a stamp with no representable span is dropped, and the block still averages",
    datetime(1, 1, 1, 0, 0, tzinfo=UTC) not in _y1_series.times
    and datetime(1, 1, 1, 1, 0, tzinfo=UTC) in _y1_series.times
    and all(t - _y1_series.resolution < t for t in _y1_series.times)
    and _y1_series.resolution == timedelta(hours=1)
    and approx(_y1_mean, _y1_clean.mean_over(_y1_start, _y1_start + timedelta(hours=3))),
    f"times={_y1_series.times[:2]} mean={_y1_mean!r}",
)
_y1_two = om._parse_block(
    {"time": ["0001-01-01T00:00", "2026-08-21T00:00", "2026-08-21T01:00"],
     "shortwave_radiation": [1.0, 100.0, 200.0]},
    "shortwave_radiation",
)
check(
    "the floor keeps a stamp exactly one resolution past year 1, and two kept samples are a series",
    len(_y1_two.times) == 2 and _y1_two.values == (100.0, 200.0),
    f"times={_y1_two.times}",
)
# Two stamps, one of them year 1: the survivor's resolution is inferred from
# its gap to the dropped stamp, so its span reaches back to year 1 and a lone
# survivor would claim every window before it. The block parses to nothing.
_y1_lone_block = {"time": ["0001-01-01T00:00", "2026-08-21T00:00"],
                  "shortwave_radiation": [1.0, 100.0]}
_y1_lone = om._parse_block(_y1_lone_block, "shortwave_radiation")
_y1_lone_at = datetime(2026, 8, 20, 22, 0, tzinfo=UTC)
check(
    "a lone sample left after the year-1 drop is no series: mean_over claims no window",
    _y1_lone.times == () and _y1_lone.mean_over(_y1_lone_at, _y1_lone_at + timedelta(hours=3)) is None,
    f"times={_y1_lone.times} resolution={_y1_lone.resolution}",
)
# Null control: the same survivor beside a second one-hour sample is a series
# and reads a value over the same window, so the check above is not empty
# on every block.
_y1_lone_ctl = om._parse_block(
    {"time": _y1_lone_block["time"] + ["2026-08-21T01:00"],
     "shortwave_radiation": [1.0, 100.0, 100.0]},
    "shortwave_radiation",
)
check(
    "the lone-sample check reads a value once a second sample is kept (null control)",
    _y1_lone_ctl.mean_over(_y1_lone_at, _y1_lone_at + timedelta(hours=3)) is not None,
    f"times={_y1_lone_ctl.times}",
)

hourly = om._parse_block(block(0, [0.0, 0.0, 100.0, 300.0, 500.0]), "shortwave_radiation")
check("parses an hourly block", len(hourly.times) == 5)
check("infers hourly resolution", hourly.resolution == timedelta(hours=1))
check(
    "times are timezone aware UTC",
    hourly.times[0] == datetime(2026, 8, 21, 0, 0, tzinfo=UTC),
)

# Round-9 D3-s3-01: every gate driver runs with the process zone at UTC,
# where ``astimezone`` reads a naive stamp as UTC anyway, so deleting the
# naive-is-UTC line changed nothing the suite measured. Under a non-UTC
# process zone that deletion reads the stamp as local wall time instead.
import time as _time  # noqa: E402

_saved_tz = os.environ.get("TZ")
os.environ["TZ"] = "Europe/Stockholm"
_time.tzset()
try:
    _zone_took = _time.localtime(1787270400).tm_gmtoff == 7200  # 2026-08-21
    _zoned = om._parse_block(block(0, [0.0, 0.0, 100.0]), "shortwave_radiation")
finally:
    if _saved_tz is None:
        os.environ.pop("TZ", None)
    else:
        os.environ["TZ"] = _saved_tz
    _time.tzset()
check(
    "a naive Open-Meteo stamp is UTC under a non-UTC process zone too",
    _zone_took and _zoned.times[0] == datetime(2026, 8, 21, 0, 0, tzinfo=UTC),
    f"zone took {_zone_took}, first instant {_zoned.times[0] if _zoned else None}",
)

quarter = om._parse_block(
    block(6, [10.0, 20.0, 30.0, 40.0], step_minutes=15), "shortwave_radiation"
)
check("infers 15 minute resolution", quarter.resolution == timedelta(minutes=15))

ten = om._parse_block(
    block(6, [60.0] * 6, step_minutes=10), "shortwave_radiation"
)
check("infers 10 minute resolution", ten.resolution == timedelta(minutes=10))

# Nulls are how Open-Meteo pads a model that has not run that far ahead, and how
# the satellite archive marks an unusable image. Treating them as 0.0 would read
# as darkness and suppress real solar gain.
nulled = om._parse_block(
    block(0, [100.0, None, 300.0, None, 500.0]), "shortwave_radiation"
)
check("drops null samples rather than zeroing them", len(nulled.times) == 3)
# A single missing sample must not double the inferred resolution, which would
# smear every value across twice its true span. Interleaved nulls genuinely
# cannot be recovered from, but Open-Meteo's nulls are trailing padding.
gapped = om._parse_block(
    {
        "time": [
            "2026-08-21T00:00",
            "2026-08-21T01:00",
            "2026-08-21T03:00",
            "2026-08-21T04:00",
        ],
        "shortwave_radiation": [100.0, 200.0, 400.0, 500.0],
    },
    "shortwave_radiation",
)
check("a single gap does not inflate resolution", gapped.resolution == timedelta(hours=1))

junk = om._parse_block(
    block(0, [100.0, -5.0, 99999.0, "abc", 400.0]), "shortwave_radiation"
)
check("rejects negative, absurd and non-numeric values", len(junk.times) == 2)

# R5-D1-06 (#1297): NaN fails BOTH range comparisons (`nan < 0` and
# `nan > max` are False), so a NaN sample in an Open-Meteo block passed
# the plausibility filter and reached the solar seam as a non-finite
# float. Dropped like a null: "no data", not "no sun", not NaN. +-inf was
# already outside the ceiling (the null control for this check).
nanish = om._parse_block(
    block(0, [float("nan"), 240.0, 500.0, float("inf")]),
    "shortwave_radiation",
)
check(
    "drops NaN samples; inf was already refused by the ceiling",
    len(nanish.times) == 2 and list(nanish.values) == [240.0, 500.0],
)

# A malformed `time` entry is the one bad field that is not a value: the skip
# has to cost its own sample and nothing else. Letting the ValueError out of
# _parse_block propagates through fetch() and discards the whole forecast --
# a usable block thrown away because one stamp in it was unreadable. (#251)
try:
    stamped = om._parse_block(
        {
            "time": [
                "2026-08-21T00:00",
                "2026-08-21T01:60",
                "2026-08-21T02:00",
                "2026-08-21T03:00",
            ],
            "shortwave_radiation": [100.0, 200.0, 300.0, 400.0],
        },
        "shortwave_radiation",
    )
    stamped_err = None
except Exception as _stamp_err:  # noqa: BLE001
    stamped, stamped_err = None, _stamp_err
check(
    "one malformed timestamp costs its own sample, not the whole block (#251)",
    stamped_err is None
    and stamped.values == (100.0, 300.0, 400.0)
    and stamped.resolution == timedelta(hours=1),
    f"raised {stamped_err!r}"
    if stamped_err is not None
    else f"got {stamped.values} at {stamped.resolution}",
)

check(
    "an unusable block yields an empty series",
    not om._parse_block({"time": ["2026-08-21T00:00"], "shortwave_radiation": [1.0]}, "shortwave_radiation"),
)
check("a missing block yields an empty series", not om._parse_block({}, "shortwave_radiation"))


print("\n== end-of-interval timestamp convention ==")

# Open-Meteo labels a sample with the END of its averaging window, so the value
# stamped 03:00 describes 02:00-03:00. Reading it as the start would shift every
# value one interval, which around sunrise is the difference between darkness
# and full sun.
conv = om._parse_block(block(0, [0.0, 0.0, 0.0, 400.0, 800.0]), "shortwave_radiation")
check(
    "value stamped 03:00 covers 02:00-03:00",
    approx(
        conv.mean_over(
            datetime(2026, 8, 21, 2, 0, tzinfo=UTC),
            datetime(2026, 8, 21, 3, 0, tzinfo=UTC),
        ),
        400.0,
    ),
)
check(
    "the preceding hour 01:00-02:00 is still dark",
    approx(
        conv.mean_over(
            datetime(2026, 8, 21, 1, 0, tzinfo=UTC),
            datetime(2026, 8, 21, 2, 0, tzinfo=UTC),
        ),
        0.0,
    ),
)


print("\n== resampling onto optimizer steps ==")

# An hourly series must answer a 15 minute question, because the optimizer's
# grid is 15 minutes regardless of what the API happens to publish.
check(
    "hourly series answers a 15 minute step",
    approx(
        conv.mean_over(
            datetime(2026, 8, 21, 2, 0, tzinfo=UTC),
            datetime(2026, 8, 21, 2, 15, tzinfo=UTC),
        ),
        400.0,
    ),
)

# A 10 minute observed series straddles 15 minute steps, so the result must be
# an overlap-weighted mean, not the nearest sample.
obs = om._parse_block(
    {
        "time": [
            "2026-08-21T10:00",
            "2026-08-21T10:10",
            "2026-08-21T10:20",
            "2026-08-21T10:30",
        ],
        "shortwave_radiation": [100.0, 200.0, 300.0, 400.0],
    },
    "shortwave_radiation",
)
# Step 10:00-10:15 overlaps the 10:10 sample (09:60-10:10 -> 10 min) and the
# 10:20 sample (10:10-10:20 -> 5 min): (200*10 + 300*5) / 15 = 233.33
check(
    "10 minute series is overlap-weighted onto a 15 minute step",
    approx(
        obs.mean_over(
            datetime(2026, 8, 21, 10, 0, tzinfo=UTC),
            datetime(2026, 8, 21, 10, 15, tzinfo=UTC),
        ),
        (200.0 * 10 + 300.0 * 5) / 15,
        1e-9,
    ),
)

check(
    "a window entirely outside the series returns None",
    obs.mean_over(
        datetime(2026, 8, 22, 10, 0, tzinfo=UTC),
        datetime(2026, 8, 22, 10, 15, tzinfo=UTC),
    )
    is None,
)
# Barely touching the end of the series must not pass as a covered answer.
check(
    "a barely-overlapping window returns None instead of a misleading value",
    obs.mean_over(
        datetime(2026, 8, 21, 10, 28, tzinfo=UTC),
        datetime(2026, 8, 21, 11, 28, tzinfo=UTC),
    )
    is None,
)
check("an inverted window returns None", obs.mean_over(
    datetime(2026, 8, 21, 10, 15, tzinfo=UTC),
    datetime(2026, 8, 21, 10, 0, tzinfo=UTC),
) is None)


print("\n== freshness ==")

now = datetime(2026, 8, 21, 10, 35, tzinfo=UTC)
check("latest_before picks the newest past sample", approx(obs.latest_before(now, timedelta(minutes=90)), 400.0))
check(
    "a stale series is rejected",
    obs.latest_before(datetime(2026, 8, 21, 23, 0, tzinfo=UTC), timedelta(minutes=90))
    is None,
)
check(
    "a sample whose interval has not finished is not treated as current",
    approx(
        obs.latest_before(datetime(2026, 8, 21, 10, 15, tzinfo=UTC), timedelta(minutes=90)),
        200.0,
    ),
)


print("\n== source precedence ==")

#: The tree's placeholder location, the pair tests/debug_collect.py uses.
PLACE_LAT, PLACE_LON = 59.334591, 18.063240
client = om.OpenMeteoSolar(hass=None, latitude=PLACE_LAT, longitude=PLACE_LON)
check("a fresh client reports unavailable", not client.available)
check(
    "an unavailable client returns None rather than 0",
    client.irradiance_for(datetime(2026, 8, 21, 10, 0, tzinfo=UTC), timedelta(minutes=15))
    is None,
)

client._forecast = om._parse_block(
    {
        "time": [
            "2026-08-21T10:00",
            "2026-08-21T10:15",
            "2026-08-21T10:30",
            "2026-08-21T10:45",
            "2026-08-21T11:00",
        ],
        "shortwave_radiation": [500.0, 500.0, 500.0, 500.0, 500.0],
    },
    "shortwave_radiation",
)
check("forecast alone is used when there is no observation",
      approx(client.irradiance_for(datetime(2026, 8, 21, 10, 0, tzinfo=UTC), timedelta(minutes=15)), 500.0))

client._observed = obs
# Observation is measurement, forecast is prediction: for a step that already
# happened the measurement must win.
check(
    "observed satellite data overrides the forecast where both exist",
    approx(
        client.irradiance_for(datetime(2026, 8, 21, 10, 0, tzinfo=UTC), timedelta(minutes=15)),
        (200.0 * 10 + 300.0 * 5) / 15,
        1e-9,
    ),
)
check(
    "forecast still covers steps beyond the observed horizon",
    approx(client.irradiance_for(datetime(2026, 8, 21, 10, 30, tzinfo=UTC), timedelta(minutes=15)), 500.0),
)
check("current_irradiance prefers the newest observation", approx(client.current_irradiance(now), 400.0))
check("coordinate matching tolerates float noise", client.matches(PLACE_LAT + 1e-10, PLACE_LON))
check("coordinate matching rejects a different place", not client.matches(59.0, PLACE_LON))

d = client.diagnostics()
check("diagnostics report both series", d["forecast_points"] == 5 and d["observed_points"] == 4)


print("\n== small getters, and current_irradiance's forecast fallback ==")

# The forecast getter, and diagnostics' read of the observed series (the
# class has no observed getter: nothing outside it reads one), are asserted
# against two DISTINCT, non-default objects planted in the client's private
# state. Comparing a getter to the private attribute it reads pins nothing:
# __init__ assigns _forecast and _observed the SAME module-level `_EMPTY`
# singleton, so `client.forecast is client._forecast` is `_EMPTY is _EMPTY` --
# true whatever the property body returns. That is tests/README.md's "a test
# that cannot fail" class. Naming the OTHER series in each check, and giving
# the two series different lengths, is what makes a reader that takes the wrong
# series, or the untouched default, fail.
ident_client = om.OpenMeteoSolar(hass=None, latitude=3.0, longitude=4.0)
ident_forecast = om._parse_block(block(0, [0.0, 0.0, 0.0, 400.0, 800.0]), "shortwave_radiation")
ident_observed = om._parse_block(block(0, [11.0, 22.0, 33.0]), "shortwave_radiation")
# A fixture precondition, deliberately an assert and not a check(): it guards
# the checks below from silently degenerating back into tautologies if
# _parse_block ever starts returning the _EMPTY singleton here. It is not a
# check because no single-line production mutation can make it fail while
# leaving it reachable -- such a mutation aborts this script 250 lines earlier
# -- and a check whose firing cannot be demonstrated is the defect being fixed.
assert (
    ident_forecast is not ident_observed
    and ident_forecast is not om._EMPTY
    and ident_observed is not om._EMPTY
    and len(ident_forecast.times) != len(ident_observed.times)
), "getter fixture degenerated: the planted series are not distinct"
ident_client._forecast = ident_forecast
ident_client._observed = ident_observed
check(
    "forecast property returns the forecast series, not the observed one",
    ident_client.forecast is ident_forecast and ident_client.forecast is not ident_observed,
    f"got {ident_client.forecast.values}",
)
ident_diag = ident_client.diagnostics()
check(
    "diagnostics count the observed series as observed, not the forecast one",
    ident_diag["observed_points"] == len(ident_observed.times)
    and ident_diag["forecast_points"] == len(ident_forecast.times),
    f"got observed_points={ident_diag['observed_points']} forecast_points={ident_diag['forecast_points']}",
)

getter_client = om.OpenMeteoSolar(hass=None, latitude=1.0, longitude=2.0)
getter_client._forecast = conv  # built above: hourly, 00:00-04:00, [0,0,0,400,800]
check(
    "current_irradiance falls back to the forecast when there is no observation",
    # now=04:00, 15 min lookback [03:45,04:00) sits entirely inside the
    # 03:00-04:00 sample (stamped 04:00, value 800.0) with full weight.
    approx(getter_client.current_irradiance(datetime(2026, 8, 21, 4, 0, tzinfo=UTC)), 800.0),
)


print("\n== _parse_block edges not reached above ==")

check(
    "latest_before returns None when no sample is at or before the moment asked",
    obs.latest_before(datetime(2026, 8, 21, 9, 0, tzinfo=UTC), timedelta(minutes=90)) is None,
)
check(
    "duplicate timestamps with no positive gap yield an empty series",
    not om._parse_block(
        {"time": ["2026-08-21T00:00", "2026-08-21T00:00"], "shortwave_radiation": [1.0, 2.0]},
        "shortwave_radiation",
    ),
)


print("\n== HTTP fetch layer (fake aiohttp session) ==")


class _FakeResponse:
    """Duck-types aiohttp's response as an async context manager."""

    def __init__(self, status=200, payload=None, json_exc=None):
        self.status = status
        self._payload = payload
        self._json_exc = json_exc

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def json(self, content_type=None):
        if self._json_exc is not None:
            raise self._json_exc
        return self._payload


class _FakeSession:
    """Pops one canned response (or raises a canned exception) per .get()."""

    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []
        self.params = []

    def get(self, url, params=None, timeout=None):
        self.calls.append(url)
        self.params.append(params)
        item = self._responses.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


def run(coro):
    return asyncio.run(coro)


fc = om.OpenMeteoSolar(hass=None, latitude=PLACE_LAT, longitude=PLACE_LON)

check(
    "_get_json returns the parsed body on HTTP 200",
    run(fc._get_json(_FakeSession([_FakeResponse(200, {"hourly": {}})]), "http://x", {}))
    == {"hourly": {}},
)
check(
    # The body is byte-for-byte the one the 200 check above proves _get_json
    # ACCEPTS, so the status guard is the only thing left that can reject it.
    # With `_FakeResponse(500, None)` the None body trips the later non-dict
    # guard and this passes whether or not the status guard exists at all --
    # the 500 is then never what makes it fail.
    "_get_json returns None on a non-200 status carrying an otherwise-good body",
    run(fc._get_json(_FakeSession([_FakeResponse(500, {"hourly": {}})]), "http://x", {}))
    is None,
)
check(
    "_get_json swallows a transport exception rather than raising",
    run(fc._get_json(_FakeSession([ConnectionError("dns failure")]), "http://x", {})) is None,
)
check(
    "_get_json rejects a non-dict body",
    run(fc._get_json(_FakeSession([_FakeResponse(200, [1, 2, 3])]), "http://x", {})) is None,
)
check(
    "_get_json rejects a body carrying Open-Meteo's own error flag",
    run(
        fc._get_json(
            _FakeSession([_FakeResponse(200, {"error": True, "reason": "bad params"})]),
            "http://x",
            {},
        )
    )
    is None,
)

# _fetch_forecast: the request fails outright.
check(
    "_fetch_forecast returns the empty series when the request fails",
    not run(fc._fetch_forecast(_FakeSession([_FakeResponse(500, None)]))),
)

# _fetch_forecast: hourly block only (no minutely_15). The humidity (#21) and
# snowfall (#30) side series must land on the client from the SAME response
# even though the caller only asked for irradiance.
hourly_body = {
    "time": [f"2026-08-21T{h:02d}:00" for h in range(6)],
    "shortwave_radiation": [0.0, 0.0, 100.0, 300.0, 500.0, 400.0],
    "relative_humidity_2m": [80.0, 80.0, 75.0, 70.0, 65.0, 68.0],
    "snowfall": [0.0, 0.0, 0.0, 0.1, 0.0, 0.0],
}
# Both requests send the coordinate at two places, the ceiling for one leaving
# the install (replay_doc.MAX_COORDINATE_DECIMALS), never the six it was given.
_point_client = om.OpenMeteoSolar(hass=None, latitude=12.345678, longitude=-45.678912)
_point_session = _FakeSession([_FakeResponse(500), _FakeResponse(500)])
run(_point_client._fetch_forecast(_point_session))
run(_point_client._fetch_observed(_point_session))
_point_sent = [(p["latitude"], p["longitude"]) for p in _point_session.params]
check(
    "the forecast and satellite requests send the coordinate at two decimal places",
    _point_sent == [("12.35", "-45.68"), ("12.35", "-45.68")],
    repr(_point_sent),
)
fc2 = om.OpenMeteoSolar(hass=None, latitude=PLACE_LAT, longitude=PLACE_LON)
hourly_series = run(fc2._fetch_forecast(_FakeSession([_FakeResponse(200, {"hourly": hourly_body})])))
check(
    "_fetch_forecast falls back to the hourly block with no minutely_15",
    len(hourly_series.times) == 6 and hourly_series.resolution == timedelta(hours=1),
)
# The two side series must be told apart by VALUE, not by length. Both fixture
# blocks carry six samples, so a check asserting only len(...) == 6 stays green
# when production parses _humidity from the snowfall key -- and vice versa --
# which is the "test that cannot fail" class again, and the same shape as the
# forecast getter and observed count repaired above: a name asserting WHICH series lands
# on WHICH attribute, backed by a fixture that cannot tell the two apart.
#
# Each expectation is read back out of the fixture by the fixture's OWN literal
# key rather than through om._VARIABLE_HUMIDITY / om._VARIABLE_SNOWFALL. Going
# via the production constants would make the expectation follow production
# into whichever block it read -- a check supplying the value it then asserts.
# With literal keys, mutating either constant fails the check.
expect_humidity = tuple(hourly_body["relative_humidity_2m"])
expect_snowfall = tuple(hourly_body["snowfall"])
# A fixture precondition, deliberately an assert and not a check(): it guards
# the two checks below from degenerating back into an interchangeable pair if
# the fixture is ever edited so the two series carry the same values. It is not
# a check because no single-line production mutation can make it fail, and a
# check whose firing cannot be demonstrated is the defect being fixed.
assert (
    expect_humidity != expect_snowfall
), "side-series fixture degenerated: humidity and snowfall are indistinguishable"
check(
    "_fetch_forecast parses the humidity side series onto the client (#21)",
    fc2._humidity.values == expect_humidity,
    f"got {fc2._humidity.values}",
)
check(
    "_fetch_forecast parses the snowfall side series onto the client (#30)",
    fc2._snowfall.values == expect_snowfall,
    f"got {fc2._snowfall.values}",
)

# minutely_15 present and spanning close to the hourly block's own horizon:
# the finer series must win.
fine_times = [
    (datetime(2026, 8, 21, 0, 0, tzinfo=UTC) + timedelta(minutes=15 * i)).strftime(
        "%Y-%m-%dT%H:%M"
    )
    for i in range(24)
]
fc3 = om.OpenMeteoSolar(hass=None, latitude=PLACE_LAT, longitude=PLACE_LON)
fine_series = run(
    fc3._fetch_forecast(
        _FakeSession(
            [
                _FakeResponse(
                    200,
                    {
                        "hourly": hourly_body,
                        "minutely_15": {"time": fine_times, "shortwave_radiation": [50.0] * 24},
                    },
                )
            ]
        )
    )
)
check(
    "_fetch_forecast prefers the 15 minute series when it spans the horizon",
    fine_series.resolution == timedelta(minutes=15),
)

# minutely_15 present but covering only the first 15 minutes of a 30 HOUR
# hourly horizon -- far short of "close to the end" -- so the hourly block,
# not the sparse fine one, must win.
hourly_times_long = [
    (datetime(2026, 8, 21, 0, 0, tzinfo=UTC) + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M")
    for h in range(30)
]
hourly_body_long = {
    "time": hourly_times_long,
    "shortwave_radiation": [0.0] * 30,
    "relative_humidity_2m": [70.0] * 30,
    "snowfall": [0.0] * 30,
}
fc4 = om.OpenMeteoSolar(hass=None, latitude=PLACE_LAT, longitude=PLACE_LON)
short_series = run(
    fc4._fetch_forecast(
        _FakeSession(
            [
                _FakeResponse(
                    200,
                    {
                        "hourly": hourly_body_long,
                        "minutely_15": {"time": fine_times[:2], "shortwave_radiation": [50.0, 60.0]},
                    },
                )
            ]
        )
    )
)
check(
    "_fetch_forecast falls back to hourly when the 15 minute series is too short",
    short_series.resolution == timedelta(hours=1),
)

# _fetch_observed: the request fails, and the happy path.
check(
    "_fetch_observed returns the empty series when the request fails",
    not run(fc._fetch_observed(_FakeSession([_FakeResponse(500, None)]))),
)
obs_series = run(fc._fetch_observed(_FakeSession([_FakeResponse(200, {"hourly": hourly_body})])))
check("_fetch_observed parses the satellite hourly block", len(obs_series.times) == 6)


print("\n== async_refresh orchestration ==")

_orig_get_session = om.async_get_clientsession


class _StubHass:
    pass


def _patch_session(fake):
    om.async_get_clientsession = lambda hass: fake


good_body = {"hourly": hourly_body}
now_refresh = datetime(2026, 8, 21, 12, 0, tzinfo=UTC)

class _LogTap(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.INFO)
        self.messages: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.messages.append(record.getMessage())


# Both endpoints succeed: last_success is set and a pre-existing failure
# streak clears (the "recovered" log branch needs _failures already nonzero).
_patch_session(_FakeSession([_FakeResponse(200, good_body), _FakeResponse(200, good_body)]))
refresh_client = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
refresh_client._failures = 2
_tap = _LogTap()
_prev_level = om._LOGGER.level
om._LOGGER.addHandler(_tap)
om._LOGGER.setLevel(logging.INFO)
try:
    ok = run(refresh_client.async_refresh(now_refresh, force=True))
    _patch_session(_FakeSession([_FakeResponse(200, good_body), _FakeResponse(200, good_body)]))
    ok_clean = run(refresh_client.async_refresh(now_refresh + timedelta(minutes=25), force=True))
finally:
    om._LOGGER.removeHandler(_tap)
    om._LOGGER.setLevel(_prev_level)
check(
    "a successful refresh reports available, logs recovery only after failures, and clears a prior failure streak",
    ok is True
    and ok_clean is True
    and refresh_client._failures == 0
    and refresh_client._last_success == now_refresh + timedelta(minutes=25)
    and _tap.messages == ["Open-Meteo solar irradiance recovered after 2 failure(s)"],
    f"available={ok}/{ok_clean} failures={refresh_client._failures} last_success={refresh_client._last_success} messages={_tap.messages!r}",
)

# Both endpoints fail, twice in a row: never raises, the previous series
# survives untouched, and the streak counts 1 then 2 (the first-failure
# warning and the subsequent-failure debug branches).
_patch_session(_FakeSession([_FakeResponse(500, None), _FakeResponse(500, None)]))
fail_client = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
fail_client._forecast = hourly_series  # simulate a previously successful refresh
first_ok = run(fail_client.async_refresh(now_refresh, force=True))
check(
    "a failed refresh does not raise and keeps the previous series",
    first_ok is True and fail_client._forecast is hourly_series and fail_client._failures == 1,
    f"ok={first_ok} failures={fail_client._failures}",
)
_patch_session(_FakeSession([_FakeResponse(500, None), _FakeResponse(500, None)]))
run(fail_client.async_refresh(now_refresh + timedelta(minutes=25), force=True))
check(
    "a second consecutive failure keeps counting rather than resetting",
    fail_client._failures == 2,
    str(fail_client._failures),
)

# Throttling: a call inside the minimum refresh interval, without force,
# must not touch the network at all.
_patch_session(_FakeSession([_FakeResponse(200, good_body), _FakeResponse(200, good_body)]))
throttle_client = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
run(throttle_client.async_refresh(now_refresh, force=True))
throttled_session = _FakeSession([])  # any .get() call here would IndexError
_patch_session(throttled_session)
throttle_result = run(throttle_client.async_refresh(now_refresh + timedelta(minutes=1), force=False))
check(
    "a refresh inside the minimum interval is skipped without touching the network",
    throttle_result is True and throttled_session.calls == [],
    f"result={throttle_result} calls={throttled_session.calls}",
)

print("\n== hostile response shapes, per member (#1519) ==")

# Valid JSON of the wrong shape: a schema change, a proxy flattening objects,
# a truncated body. ``async_refresh`` promises never to raise, and a raise
# here failed the whole coordinator cycle. ``{"time": 5}`` is the shape the
# finder's block-level isinstance guard alone still raised on.
_HOSTILE_SHAPES = {
    "list": [1, 2, 3],
    "empty-list": [],
    "string": "shortwave_radiation",
    "int": 42,
    "scalar-time": {"time": 5, "shortwave_radiation": [1.0, 2.0]},
    "scalar-values": {"time": ["2026-08-21T00:00", "2026-08-21T01:00"], "shortwave_radiation": 7},
    "string-values": {"time": ["2026-08-21T00:00", "2026-08-21T01:00"], "shortwave_radiation": "ab"},
}
for _shape, _value in _HOSTILE_SHAPES.items():
    try:
        _parsed = om._parse_block(_value, "shortwave_radiation")
        _raised = ""
    except Exception as exc:  # noqa: BLE001 - the raise is what is counted
        _parsed, _raised = None, type(exc).__name__
    check(
        f"_parse_block returns no data for the {_shape} block shape rather than raising",
        _parsed is not None and not _parsed,
        _raised or repr(_parsed),
    )
    for _member, _forecast_body in (
        ("hourly", {"hourly": _value}),
        ("minutely_15", {"hourly": hourly_body, "minutely_15": _value}),
    ):
        _patch_session(
            _FakeSession([_FakeResponse(200, _forecast_body), _FakeResponse(200, {"hourly": _value})])
        )
        _client = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
        _client._observed = hourly_series
        try:
            _ok, _err = run(_client.async_refresh(now_refresh, force=True)), ""
        except Exception as exc:  # noqa: BLE001
            _ok, _err = None, type(exc).__name__
        check(
            f"the {_shape} shape in the {_member} member does not raise out of async_refresh",
            _ok is True and _client._observed is hourly_series,
            _err or f"available={_ok}",
        )

# The fence, pinned apart from the guards above: a parse that raises for a
# reason no guard names is still a failed refresh, never an exception.
_real_parse = om._parse_block


def _raising_parse(*_a, **_k):
    raise RuntimeError("a shape nobody guarded")


om._parse_block = _raising_parse
_patch_session(_FakeSession([_FakeResponse(200, good_body), _FakeResponse(200, good_body)]))
_fenced = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
try:
    _fenced_ok, _fenced_err = run(_fenced.async_refresh(now_refresh, force=True)), ""
except Exception as exc:  # noqa: BLE001
    _fenced_ok, _fenced_err = None, type(exc).__name__
finally:
    om._parse_block = _real_parse


async def _raising_fetch():
    raise RuntimeError("a body nobody guarded")


check(
    "the fence hands back the empty series, not None, for a raising fetch",
    run(om.OpenMeteoSolar._fenced(_raising_fetch())) is om._EMPTY,
)
check(
    "a parse that raises is fenced into a counted failure, not an exception",
    _fenced_ok is False and _fenced._failures == 1,
    _fenced_err or f"available={_fenced_ok} failures={_fenced._failures}",
)

om.async_get_clientsession = _orig_get_session


def _om_samples_kept(*samples):
    """The values the parser keeps of an hourly block."""
    times = [f"2026-08-21T{10 + i}:00" for i in range(len(samples))]
    return om._parse_block({"time": times, "x": list(samples)}, "x").values


check(
    "a boolean sample is no irradiance (D1-s3-84); null: numeric text and numbers are kept, a null and NaN are not, and the plausible maximum is the last value kept",
    len(_om_samples_kept(True, False)) == 0
    and [float(v) for v in _om_samples_kept("1.5", "2")] == [1.5, 2.0]
    and [float(v) for v in _om_samples_kept(1.0, 0, None, float("nan"))] == [1.0, 0.0]
    and [float(v) for v in _om_samples_kept(1.0, om._MAX_PLAUSIBLE_GHI, om._MAX_PLAUSIBLE_GHI + 0.1)] == [1.0, om._MAX_PLAUSIBLE_GHI],
    f"{_om_samples_kept(True, False)}",
)

_due = om.OpenMeteoSolar(hass=None, latitude=PLACE_LAT, longitude=PLACE_LON)
_due._last_attempt = datetime(2026, 8, 21, 10, 0, tzinfo=UTC)
_dues = [
    _due._should_refresh(_due._last_attempt + timedelta(minutes=m), False)
    for m in (-60, 0, om.OPEN_METEO_MIN_REFRESH_MINUTES - 1, om.OPEN_METEO_MIN_REFRESH_MINUTES)
]
check(
    "an attempt stamped ahead of the clock refreshes at once; null: age 0 waits, until the minimum interval",
    _dues == [True, False, False, True],
    f"{_dues}",
)



print("\n== survivor boundary pins ==")
import logging as _omb3_logging

_omb3_t0 = datetime(2026, 8, 21, 10, 0, tzinfo=UTC)
_omb3_ghi_block = {
    "time": [(_omb3_t0 + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(3)],
    "shortwave_radiation": [100.0, 1500.0, 200.0],
}
_omb3_ghi = om._parse_block(_omb3_ghi_block, "shortwave_radiation")
check(
    "_parse_block rejects GHI above 1400 W/m2 (e.g. 1500 W/m2)",
    _omb3_ghi.values == (100.0, 200.0),
    f"got {_omb3_ghi.values!r}",
)

_omb3_s = om.IrradianceSeries(
    times=(_omb3_t0, _omb3_t0),
    values=(100.0, 900.0),
    resolution=timedelta(hours=1),
)
check(
    "latest_before accepts exact t==when, keeps first on duplicate timestamp, and accepts exact max_age",
    _omb3_s.latest_before(_omb3_t0, timedelta(0)) == 100.0
    and _omb3_s.latest_before(_omb3_t0 + timedelta(minutes=10), timedelta(minutes=10)) == 100.0,
    f"eq={_omb3_s.latest_before(_omb3_t0, timedelta(0))!r} age={_omb3_s.latest_before(_omb3_t0 + timedelta(minutes=10), timedelta(minutes=10))!r}",
)

_omb3_half = om.IrradianceSeries(
    times=(_omb3_t0 + timedelta(hours=1),),
    values=(250.0,),
    resolution=timedelta(hours=1),
)
check(
    "mean_over accepts exactly half coverage (50% of requested window)",
    _omb3_half.mean_over(_omb3_t0, _omb3_t0 + timedelta(hours=2)) == 250.0,
    f"got {_omb3_half.mean_over(_omb3_t0, _omb3_t0 + timedelta(hours=2))!r}",
)

_omb3_coarse_times = [(_omb3_t0 + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(13)]
_omb3_fine_times = [(_omb3_t0 + timedelta(minutes=15 * i)).strftime("%Y-%m-%dT%H:%M") for i in range(25)]
_omb3_fc_edge = om.OpenMeteoSolar(hass=None, latitude=0.0, longitude=10.0)
_omb3_edge_series = run(
    _omb3_fc_edge._fetch_forecast(
        _FakeSession([
            _FakeResponse(
                200,
                {
                    "hourly": {
                        "time": _omb3_coarse_times,
                        "shortwave_radiation": [10.0] * 13,
                        "relative_humidity_2m": [50.0] * 13,
                        "snowfall": [float(i) for i in range(13)],
                    },
                    "minutely_15": {
                        "time": _omb3_fine_times,
                        "shortwave_radiation": [20.0] * 25,
                    },
                },
            )
        ])
    )
)
check(
    "_fetch_forecast keeps minutely_15 when fine.end equals coarse.end - 6h",
    _omb3_edge_series.resolution == timedelta(minutes=15),
    f"got {_omb3_edge_series.resolution!r}",
)
check(
    "snowfall_for returns the parsed snowfall window mean",
    _omb3_fc_edge.snowfall_for(_omb3_t0, timedelta(hours=1)) == 1.0,
    f"got {_omb3_fc_edge.snowfall_for(_omb3_t0, timedelta(hours=1))!r}",
)

check(
    "matches treats an exact 1e-6 degree delta on latitude or longitude as distinct",
    om.OpenMeteoSolar(hass=None, latitude=0.0, longitude=10.0).matches(1e-6, 10.0) is False
    and om.OpenMeteoSolar(hass=None, latitude=10.0, longitude=0.0).matches(10.0, 1e-6) is False,
)


class _Omb3LogCap(_omb3_logging.Handler):
    def __init__(self):
        super().__init__()
        self.records = []

    def emit(self, record):
        self.records.append((record.levelno, record.getMessage()))


_omb3_cap = _Omb3LogCap()
_omb3_prev_level = om._LOGGER.level
_omb3_prev_prop = om._LOGGER.propagate
om._LOGGER.addHandler(_omb3_cap)
om._LOGGER.setLevel(_omb3_logging.DEBUG)
om._LOGGER.propagate = False
try:
    _omb3_fc_only = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
    _patch_session(_FakeSession([_FakeResponse(200, good_body), _FakeResponse(500, None)]))
    run(_omb3_fc_only.async_refresh(now_refresh, force=True))
    _omb3_no_rec_msgs = [m for lvl, m in _omb3_cap.records if lvl == _omb3_logging.INFO and "recovered" in m]

    _omb3_cap.records.clear()
    _omb3_obs_only = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
    _omb3_obs_only._failures = 1
    _patch_session(_FakeSession([_FakeResponse(500, None), _FakeResponse(200, good_body)]))
    run(_omb3_obs_only.async_refresh(now_refresh, force=True))
    _omb3_rec_msgs = [m for lvl, m in _omb3_cap.records if lvl == _omb3_logging.INFO and "recovered after 1 failure(s)" in m]

    _omb3_cap.records.clear()
    _omb3_fail_log = om.OpenMeteoSolar(hass=_StubHass(), latitude=PLACE_LAT, longitude=PLACE_LON)
    _patch_session(_FakeSession([_FakeResponse(500, None), _FakeResponse(500, None)]))
    run(_omb3_fail_log.async_refresh(now_refresh, force=True))
    _omb3_w1 = [m for lvl, m in _omb3_cap.records if lvl == _omb3_logging.WARNING]
    _omb3_cap.records.clear()
    _patch_session(_FakeSession([_FakeResponse(500, None), _FakeResponse(500, None)]))
    run(_omb3_fail_log.async_refresh(now_refresh + timedelta(minutes=25), force=True))
    _omb3_w2 = [m for lvl, m in _omb3_cap.records if lvl == _omb3_logging.WARNING]
finally:
    om._LOGGER.removeHandler(_omb3_cap)
    om._LOGGER.setLevel(_omb3_prev_level)
    om._LOGGER.propagate = _omb3_prev_prop

check(
    "async_refresh stores forecast-only and observed-only responses",
    bool(_omb3_fc_only.forecast) and not _omb3_fc_only._observed
    and bool(_omb3_obs_only._observed) and not _omb3_obs_only.forecast,
    f"fc_only=({bool(_omb3_fc_only.forecast)},{bool(_omb3_fc_only._observed)}) obs_only=({bool(_omb3_obs_only._observed)},{bool(_omb3_obs_only.forecast)})",
)
check(
    "async_refresh logs INFO recovery only after failures, and WARNING only on the first failure",
    not _omb3_no_rec_msgs and len(_omb3_rec_msgs) == 1
    and len(_omb3_w1) == 1 and not _omb3_w2,
    f"no_rec={_omb3_no_rec_msgs!r} rec={_omb3_rec_msgs!r} w1={_omb3_w1!r} w2={_omb3_w2!r}",
)

if os.environ.get("HEATPUMP_LIVE"):
    print("\n== live API ==")
    import json
    import ssl
    import urllib.parse
    import urllib.request

    # Home Assistant's aiohttp stack has a working trust store; a bare
    # python.org interpreter on macOS often does not, so use certifi's bundle
    # when it is available rather than disabling verification.
    try:
        import certifi

        ssl_context = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ssl_context = ssl.create_default_context()

    lat, lon = PLACE_LAT, PLACE_LON

    def q(params: dict) -> str:
        return "?" + urllib.parse.urlencode(params)

    # Each fetch is spelled with its production endpoint directly in the
    # request expression -- the live check must not be pointable anywhere
    # but the endpoints the module under test itself uses.
    with urllib.request.urlopen(
        om.OPEN_METEO_FORECAST_URL + q(
            {
                "latitude": lat,
                "longitude": lon,
                "minutely_15": "shortwave_radiation",
                "hourly": "shortwave_radiation",
                "daily": "sunrise,sunset",
                "timezone": "UTC",
                "forecast_days": 2,
            }
        ),
        timeout=20,
        context=ssl_context,
    ) as resp:
        fc = json.load(resp)
    fine = om._parse_block(fc.get("minutely_15", {}), "shortwave_radiation")
    coarse = om._parse_block(fc.get("hourly", {}), "shortwave_radiation")
    check("live forecast returns hourly data", bool(coarse))
    check("live forecast still offers 15 minute data", bool(fine))
    check("live 15 minute resolution is as expected", fine.resolution == timedelta(minutes=15))

    # Re-verify the timestamp convention against the sun itself: the first
    # non-zero sample must be the one whose interval contains sunrise.
    sunrise = datetime.fromisoformat(fc["daily"]["sunrise"][0]).replace(tzinfo=UTC)
    day = sunrise.date()
    first = next(
        (t for t, v in zip(coarse.times, coarse.values) if v > 0 and t.date() == day),
        None,
    )
    check("live data has daylight", first is not None)
    if first is not None:
        check(
            "timestamps still mark the END of the interval",
            first - timedelta(hours=1) <= sunrise <= first,
            f"sunrise={sunrise} first_nonzero={first}",
        )

    with urllib.request.urlopen(
        om.OPEN_METEO_SATELLITE_URL + q(
            {
                "latitude": lat,
                "longitude": lon,
                "hourly": "shortwave_radiation",
                "models": om.OPEN_METEO_SATELLITE_MODEL,
                "timezone": "UTC",
                "temporal_resolution": "native",
            }
        ),
        timeout=20,
        context=ssl_context,
    ) as resp:
        sat = json.load(resp)
    observed = om._parse_block(sat.get("hourly", {}), "shortwave_radiation")
    check("live satellite archive returns data", bool(observed))
    if observed:
        age = datetime.now(UTC) - observed.end
        check(
            "satellite archive is current enough to represent 'now'",
            age < timedelta(minutes=om.OPEN_METEO_OBSERVED_MAX_AGE_MINUTES),
            f"age={age}",
        )


print("\n" + ("%d CHECK(S) FAILED" % FAILS if FAILS else "ALL OPEN-METEO CHECKS PASSED"))
sys.exit(1 if FAILS else 0)
