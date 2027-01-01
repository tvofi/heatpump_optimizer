"""Shared builder: the production coordinator on the test suite's fake hass (tests/plants.py:_t2_coord's two-liner)."""
import _pin  # noqa: F401
import asyncio
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

BASE = {"tibber_token": "t", "weather_entity": "weather.home"}

def coord(states=None, **cfg):
    return HeatPumpOptimizerCoordinator(FakeHass(states) if states else FakeHass(), FakeEntry(data={**BASE, **cfg}))

run, freeze = asyncio.run, dt_util.freeze
