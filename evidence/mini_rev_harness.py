"""Entity and platform tests for the new features.

    PYTHONPATH=tests/hastub python tests/entities.py

The entities are thin readers over ``coordinator.data``, so they are exercised
against a data dict rather than a live coordinator. That is deliberate: the
existing ``solar_alignment.py`` fixture has to know exactly which private
attributes a coordinator method touches, and it broke on every new attribute.
Testing the entities against their actual input — the published data — does not
have that problem.

What this catches that nothing else does:

* a platform added to ``PLATFORMS`` but not to ``PLATFORM_LIST``, or vice
  versa, which loads nothing and reports no error;
* an options menu entry with no handler behind it, which renders a menu row
  that does nothing;
* ``strings.json`` drifting from the translations, which had already happened
  twice by v2.7.0;
* an accumulating sensor declared ``MEASUREMENT``, which silently keeps it out
  of the Energy dashboard — the one place the integration's central claim
  should be visible.
"""
from __future__ import annotations

import itertools
import subprocess
import ast
import asyncio
import json
import pathlib
import re
import os
import string
import sys
import tempfile
import threading
from datetime import UTC, datetime, timedelta
from pathlib import Path

from layout import canon as _layout_canon, locate as _layout_locate, repo_path as _layout_repo_path
from throwaway_git import throwaway_git_clone, throwaway_git_env, throwaway_git_environ, throwaway_git_init

# Dynamic import of a moved instrument. The string is the path while the file
# is still there, otherwise the path the move map records, so a module import
# follows the same file the `node <locate>` invocations already run.
_PL_IMPORT = "import('./" + _layout_locate(".claude/workflows/policy_lint.mjs") + "')"
_COUNTS_IMPORT = "import('./" + _layout_locate(".claude/workflows/counts.mjs") + "')"
from harness import (
    SHIPPED_LANGS,
    TRANSLATED_LANGS,
    EagerHass,
    FakeCoordinator,
    FakeEntry,
    FakeHass,
    FakeState,
    Results,
    ha_setup_component,
    ha_setup_entry,
    ha_unload_entry,
)

# #1495: the Mold Floor Breach sensor reads its floor from the coordinator's
# own _mold_floor_series. A FakeCoordinator stands for an install at the
# default (mold guard off), where that series is None; the arms that need a
# floor use a real coordinator after one input-read cycle. Set here rather
# than in harness.py for the reason the next comment gives.
FakeCoordinator._mold_floor_series = lambda self, outdoor, target_cap=None: None

# #924: the fixed first refresh fetches through the base class, and a token
# config has no HTTP under the stub. The entity feed is a real production
# source that works offline. Local rather than shared through harness.py:
# harness.py is a capture source, and a diff touching it makes every
# inherited claim list this branch's to rewrite -- the corner card_drift
# reports and the claims bot refuses to repair (#743/#747).
# The light first refresh CONSUMES ``_skip_solve_once`` at setup -- arm it
# after setup if a test wants it.
_OFFLINE_PRICES = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
}


def _seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(
        entity_id,
        FakeState(
            str(base),
            attributes={
                "raw_today": [
                    {
                        "start": (now + timedelta(hours=h)).isoformat(),
                        "value": round(base + 0.1 * (h % 4), 3),
                    }
                    for h in range(hours)
                ]
            },
        ),
    )


from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass

import heatpump_optimizer as integration
from homeassistant import const as ha_const
from heatpump_optimizer import (
    binary_sensor,
    button,
    config_flow,
    const,
    mixing_valve,
    sensor,
    settings_index,
    topology,
)
from golden import (  # noqa: E402
    _nested_schema,
    _presented_fields,
    empty_section_payload,
    nest_flat,
)

R = Results("Entities and platforms")
from heatpump_optimizer import coordinator as coordinator_module
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.tariff import CapacityTariff, PeakTracker
from heatpump_optimizer.thermal_model import ThermalState
# The solve delivers that setback (repair (a)): the owner's numbers, minimum
# 19.5 and a holiday pair of 19.5 day / 18 night, on a fast house that can
# cool to it overnight. One row per D12 axis the floor reaches: one zone, two
# zones (the coldest zone), a mold floor of 18.6 (held above the setback) and a
# 0.5 K room lift (rides on it). The null control is the same horizon with no
# holiday date, which keeps the everyday floor. Each is read over the second
# holiday night, 02:00-06:00 on 26 December.
import numpy as _hs_np
from heatpump_optimizer.optimizer import HeatPumpOptimizer as _HsOpt, OptimizationConfig as _HsCfg
from heatpump_optimizer.slot_drivers import away_floor_drops as _hs_drops
from heatpump_optimizer.thermal_model import ThermalModel as _HsModel, ThermalParameters as _HsParams
from profiles import solve_inputs as _hs_inputs
from unittest import mock as _hs_mock

_HS_START, _HS_N = datetime(2026, 12, 24, 12, 0), 192
_HS_HOL = frozenset({datetime(2026, 12, 25).date(), datetime(2026, 12, 26).date()})


def _hs_cfg(holiday=True):
    return _HsCfg(
        horizon_hours=48, time_step_minutes=15, target_temp=21.0, min_temp=19.5, max_temp=23.0,
        comfort_temp_day=21.0, comfort_temp_night=19.5, holiday_comfort_day=19.5,
        holiday_comfort_night=18.0, holiday_dates=_HS_HOL if holiday else frozenset())


def _hs_night(two_zone=False, holiday=True, **limits):
    params = _HsParams(
        two_zone_enabled=two_zone, room_thermal_mass=2.0, slab_thermal_mass=1.0,
        heat_loss_coefficient=0.3, upper_floor_thermal_mass=1.0, lower_floor_thermal_mass=2.0,
        upper_floor_heat_loss=0.15, lower_floor_heat_loss=0.15)
    plan = _HsOpt(_HsModel(params), _hs_cfg(holiday)).optimize(inputs=_hs_inputs(
        initial_state=ThermalState(room_temperature=20.0, slab_temperature=21.0, outdoor_temperature=-5.0),
        prices=_hs_np.ones(_HS_N), outdoor_temps=_hs_np.full(_HS_N, -5.0), start_time=_HS_START, **limits))
    zones = (plan.upper_temp_trajectory, plan.lower_temp_trajectory) if two_zone else (plan.room_temp_trajectory,)
    return round(min(min(z[152:168]) for z in zones), 2)


_hs_rows = {
    "one zone": (_hs_night(), 18.0, 18.2),
    "two zones": (_hs_night(two_zone=True), 18.0, 18.2),
    "mold floor 18.6": (_hs_night(min_temp_floors=_hs_np.full(_HS_N, 18.6)), 18.55, 18.7),
    "room lift 0.5": (_hs_night(min_temp_margins=_hs_np.full(_HS_N, 0.5)), 18.45, 18.7),
    "no holiday (null control)": (_hs_night(holiday=False), 19.0, 19.5),
}
R.check(
    "a holiday night is planned down to the saved 18 C setback under a 19.5 minimum, one zone and two; "
    "a mold floor above it holds, a room lift rides on it, and a working night keeps the everyday floor "
    "(R11-OWNER-COMFORT-HOLIDAY-BAND)",
    all(lo <= got <= hi for got, lo, hi in _hs_rows.values()),
    f"{ {k: v[0] for k, v in _hs_rows.items()} }",
)
# The why-now attribution names the floor the setback took off: 1.0 K at a
# holiday 04:00 (19.0 everyday night floor less 18), 0 at a holiday noon
# (19.5 both), none on a working day.
_hs_drop = _hs_drops(
    _hs_cfg(), _hs_np.array([4.0, 12.0]), [datetime(2026, 12, 25, 4, 0), datetime(2026, 12, 25, 12, 0)], None)
R.check(
    "away_floor_drops reads a holiday setback below the floor as 1.0 K at night and 0 by day, and None "
    "with no holiday date (R11-OWNER-COMFORT-HOLIDAY-BAND)",
    _hs_drop is not None and list(_hs_drop) == [1.0, 0.0]
    and _hs_drops(_hs_cfg(False), _hs_np.array([4.0]), [datetime(2026, 12, 25, 4, 0)], None) is None,
    f"{_hs_drop}",
)
# A holiday target above the floor leaves it: a 21 C holiday day at noon keeps
# the 19.5 floor, never raises it to the target.
_hs_warm = _HsCfg(min_temp=19.5, max_temp=23.0, holiday_comfort_day=21.0, holiday_dates=_HS_HOL)
_hs_warm_b = _hs_warm.get_temp_bounds(12.0, when=datetime(2026, 12, 25, 12, 0))
R.check(
    "a holiday target above the floor leaves the floor: (19.5, 23.0) at a 21 C holiday noon "
    "(R11-OWNER-COMFORT-HOLIDAY-BAND)",
    _hs_warm_b == (19.5, 23.0),
    f"{_hs_warm_b}",
)
# The curve learner's comfort evidence reads the floor the solve held at that
# instant: 18 at a holiday 04:00, so a delivered setback is no comfort miss;
# 19.0 at 04:00 on a working day (null control).
_hs_floors = []
_hs_coord = HeatPumpOptimizerCoordinator(
    FakeHass({"sensor.indoor": FakeState("18.0", unit="°C")}),
    FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
                    "indoor_temp_entity": "sensor.indoor", "curve_learning_enabled": True,
                    "ecl110_displace_set_topic": "ecl/set"}))
_hs_coord._opt_config = _hs_cfg()
with _hs_mock.patch.object(coordinator_module, "worst_zone_margin_k", lambda temps, floor: _hs_floors.append(floor)), \
     _hs_mock.patch.object(_hs_coord, "_learning_frozen", lambda *a, **k: None), \
     _hs_mock.patch.object(coordinator_module, "learner_room_unread", lambda cfg, whole=None: None):
    for _hs_at in (datetime(2026, 12, 25, 4, 0, tzinfo=UTC), datetime(2026, 12, 23, 4, 0, tzinfo=UTC)):
        _hs_coord._track_curve_comfort(_hs_at)
R.check(
    "the curve learner's comfort floor is 18 at a holiday night hour and 19.0 on a working night "
    "(R11-OWNER-COMFORT-HOLIDAY-BAND)",
    _hs_floors == [18.0, 19.0],
    f"{_hs_floors}",
)
sys.exit(R.close("MINI"))
