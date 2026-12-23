#!/usr/bin/env python3
"""D1-k3-pa0: an away return time that parses but whose UTC conversion overflows.

Metric: overflow_cycles = number of coordinator `_resolve_away` passes (out of
  CYCLES, after one accepted `set_away` service call carrying the return time,
  plus a store restore into a fresh coordinator) that raise OverflowError.
  Key: the exception the production seam `HeatPumpOptimizerCoordinator._resolve_away`
  raises; nothing here re-labels input.
Instrumented symbols: heatpump_optimizer.away.parse_return_time (the one parser),
  services.handle_set_away's admission rule (parse_return_time(raw) is not None),
  coordinator.HeatPumpOptimizerCoordinator.async_set_away / _resolve_away,
  away.restore_override, boost._parse_until via boost.restore (both via drift.stored_instant).
Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/pa0/away_return_overflow.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox):
  RESULT service_admits=1, RESULT overflow_cycles=5 (of 5), RESULT restored_overflow_cycles=5 (of 5),
  RESULT boost_restore_overflow=1 (of 1); null controls (return 2030-01-01T00:00:00-05:00,
  boost until 2000-01-01T00:00:00+05:00) all 0 overflow.
  --perturb (drift.stored_instant, as bound in away and boost, also refuses an
  instant whose UTC conversion overflows: `utc_instant(parsed)` tried, None on
  OverflowError): service_admits=0, overflow_cycles=0, restored_overflow_cycles=0,
  boost_restore_overflow=0. Tolerance: exact counts.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import sys
import tempfile
import time
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
_TMP = tempfile.mkdtemp(prefix="pa0_away_")
os.environ.setdefault("HPO_PLANDATA", _TMP)

_t0p, _t0t = time.process_time(), time.thread_time()

from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from heatpump_optimizer import const, away as away_mode, boost, drift  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from homeassistant.helpers import storage as _storage  # noqa: E402

PERTURB = "--perturb" in sys.argv
CYCLES = 5
HOSTILE = "9999-12-31T23:00:00-05:00"
NULL = "2030-01-01T00:00:00-05:00"

_orig_stored_instant = drift.stored_instant


def _perturbed_stored_instant(raw, naive_zone=drift.timezone.utc):
    """The one-line fix: an instant whose UTC conversion overflows does not parse."""
    parsed = _orig_stored_instant(raw, naive_zone)
    if parsed is None:
        return None
    try:
        drift.utc_instant(parsed)
    except OverflowError:
        return None
    return parsed


def _coordinator(hass=None, entry=None):
    hass = hass or FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    config = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
              const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
              const.CONF_DHW_TANK_VOLUME: 180.0}
    coord = HeatPumpOptimizerCoordinator(hass, entry or FakeEntry(data=config))
    return hass, coord


async def _cycles(coord):
    n = 0
    for _ in range(CYCLES):
        try:
            await coord._resolve_away()
        except OverflowError:
            n += 1
    return n


def _reader(*_a, **_k):
    return None, {}


async def _arm(raw):
    _storage._reset_store_disk()  # the stub's simulated disk; each arm starts empty
    hass, coord = _coordinator()
    # Setup's restore (boost.restore_session's away half): the one-off helper
    # migration runs once and marks the store migrated.
    await away_mode.restore_override(coord, coord._adopt_away_override, {}, _reader)
    await coord._update_current_state()
    # handle_set_away's admission rule, verbatim (services.py:748).
    admits = int(away_mode.clears_return_time(raw) or away_mode.parse_return_time(raw) is not None)
    if admits:
        await coord.async_set_away(active=True, return_time=raw, refresh=False)
    stored_iso = coord.away_state.override_return_iso
    overflow = await _cycles(coord)
    # A fresh coordinator restores the stored override (same FakeHass storage).
    _h2, coord2 = _coordinator(hass, coord.entry)
    await away_mode.restore_override(coord2, coord2._adopt_away_override, {}, _reader)
    await coord2._update_current_state()
    restored = await _cycles(coord2)
    return admits, stored_iso, overflow, restored, coord2.away_state.override_return_iso


BOOST_HOSTILE = "0001-01-01T00:00:00+05:00"  # a corrupt boost store leaf (past, so no lead bound)
BOOST_NULL = "2000-01-01T00:00:00+05:00"


async def _boost_arm(raw):
    """Seam 2 (store input): boost.restore over a store whose `until` leaves hold ``raw``."""
    _storage._reset_store_disk()
    _hass, coord = _coordinator()
    await boost._store(coord).async_save(
        {"space": {"until": raw}, "block_space": {"until": raw}, "space_settle": {"until": raw}})
    try:
        await boost.restore(coord)
    except OverflowError:
        return 1
    return 0


def main():
    patches = ([mock.patch.object(away_mode, "stored_instant", _perturbed_stored_instant),
                mock.patch.object(boost, "stored_instant", _perturbed_stored_instant)]
               if PERTURB else [])
    for p in patches:
        p.start()
    try:
        for label, raw in (("", HOSTILE), ("null_", NULL)):
            admits, iso, overflow, restored, iso2 = asyncio.run(_arm(raw))
            print(f"# arm={label or 'hostile'} raw={raw} stored_iso={iso}")
            print(f"RESULT {label}service_admits={admits} count")
            print(f"RESULT {label}overflow_cycles={overflow} of {CYCLES}")
            print(f"RESULT {label}restored_overflow_cycles={restored} of {CYCLES}")
            print(f"# restored_iso={iso2}")
        for label, raw in (("boost_", BOOST_HOSTILE), ("null_boost_", BOOST_NULL)):
            print(f"RESULT {label}restore_overflow={asyncio.run(_boost_arm(raw))} of 1")
    finally:
        for p in patches:
            p.stop()
    proc, thr = time.process_time() - _t0p, time.thread_time() - _t0t
    print(f"RESULT perturb={int(PERTURB)}")
    print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            swp = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        swp = "0"
    print(f"RESULT swapins={swp}")


if __name__ == "__main__":
    main()
