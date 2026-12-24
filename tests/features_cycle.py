"""Feature checks of the cycle seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_cycle.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span naming no production module
outside ``const``, ``coordinator`` and the package ``__init__`` has the cycle
seam as its home, and runs here, in its own process.

The first span is D1-s1-02 (R11-REINTAKE-test-barriers): the harness's entry
lifecycle (``harness.ha_setup_entry``, ``harness.ha_unload_entry``) runs the
``async_on_unload`` callbacks in Home Assistant's order.
"""
from __future__ import annotations

import asyncio as _asyncio
import sys
from datetime import timedelta
from types import SimpleNamespace

from homeassistant.config_entries import ConfigEntryState as _OU_State
from homeassistant.util import dt as _fh_dt
from homeassistant.exceptions import (
    ConfigEntryAuthFailed as _OU_AuthFailed,
    ConfigEntryNotReady as _OU_NotReady,
)

from harness import FakeEntry, FakeHass, Results
from harness import ha_setup_entry as _ha_setup_entry, ha_unload_entry as _ha_unload_entry
from plants import (  # the shared fixture plants, not local copies
    _LC_DATA,
    _R9F13_NOW,
    _R11AR_FOUR,
    _R11AR_IDS,
    _R11AR_T0,
    _r11ar_config,
    _r11ar_coord,
    _r11ar_drive,
    _r11ar_hass,
    _r11ar_n,
    _r11ar_settle,
    _r9f13_make,
)

from heatpump_optimizer.const import DOMAIN as _DOMAIN

R = Results("Feature modules: the cycle seam")

R.section("D1-s1-02: the harness runs on_unload callbacks in Home Assistant's order")

# Home Assistant's order (``ConfigEntry._async_process_on_unload``): last
# registered first, a returned coroutine awaited -- the coordinator's own
# shutdown is one such coroutine -- and after a ConfigEntryNotReady or
# ConfigEntryAuthFailed setup as well as after an unload. A FIFO,
# fire-and-forget harness ran the shutdown once where Home Assistant runs it
# twice, and leaked a failed attempt's registrations into the next one.


def _ou_integration(order, fail=None):
    async def _awaited(tag):
        # Eagerly started: runs to its first suspension before the next
        # callback is popped, and the unload waits for its end. A timer, not
        # ``sleep(0)``: a step already queued would still run before
        # ``asyncio.run`` stops, so an unload that did not wait would pass.
        order.append(f"{tag} started")
        await _asyncio.sleep(0.01)
        order.append(f"{tag} done")

    async def setup_entry(hass, entry):
        for tag in ("first", "second", "third"):
            entry.async_on_unload(lambda tag=tag: order.append(tag))
        entry.async_on_unload(lambda: _awaited("coroutine"))
        if fail is not None:
            raise fail
        return True

    async def unload_entry(hass, entry):
        return True

    return SimpleNamespace(DOMAIN=_DOMAIN, async_setup_entry=setup_entry,
                           async_unload_entry=unload_entry)


#: upstream's order over the four registrations above
_OU_HA_ORDER = ["coroutine started", "third", "second", "first", "coroutine done"]
_ou_order: list = []
_ou_entry = FakeEntry(data=_LC_DATA)
_ou_hass = FakeHass()
_ou_integ = _ou_integration(_ou_order)
_asyncio.run(_ha_setup_entry(_ou_integ, _ou_hass, _ou_entry))
_asyncio.run(_ha_unload_entry(_ou_integ, _ou_hass, _ou_entry))
R.check(
    "the harness's unload runs on_unload callbacks last-registered first and "
    "awaits a returned coroutine, as Home Assistant does (D1-s1-02)",
    _ou_order == _OU_HA_ORDER
    and _ou_entry._on_unload == [],
    f"ran {_ou_order}, left {len(_ou_entry._on_unload)}",
)
for _ou_err, _ou_state in ((_OU_NotReady("not yet"), _OU_State.SETUP_RETRY),
                           (_OU_AuthFailed("token"), _OU_State.SETUP_ERROR)):
    _ou_order = []
    _ou_entry = FakeEntry(data=_LC_DATA)
    _ou_raised = None
    try:
        _asyncio.run(_ha_setup_entry(_ou_integration(_ou_order, _ou_err), FakeHass(), _ou_entry))
    except type(_ou_err) as _err:
        _ou_raised = _err
    R.check(
        f"a setup raising {type(_ou_err).__name__} through the harness runs the "
        "attempt's on_unload callbacks, re-raises and leaves the entry "
        f"{_ou_state.name}, as Home Assistant does (D1-s1-02)",
        _ou_raised is _ou_err
        and _ou_order == _OU_HA_ORDER
        and _ou_entry._on_unload == [] and _ou_entry.state == _ou_state,
        f"raised {_ou_raised!r}, ran {_ou_order}, left {len(_ou_entry._on_unload)}, "
        f"state {_ou_entry.state}",
    )

R.section("#4489: price reply covering no step at now fails instead of replacing held prices")
from datetime import datetime as _dt_489, timedelta as _td_489
from homeassistant.util import dt as _dtu_489
from harness import FakeState as _FakeState_489, UTC as _UTC_489
from heatpump_optimizer import const as _const_489, coordinator as _cm_489

_now_489 = _dt_489(2026, 12, 10, 12, 7, tzinfo=_UTC_489)
_day0_489 = _now_489.replace(hour=0, minute=0, second=0, microsecond=0)
_today_489 = [
    {"start": (_day0_489 + _td_489(hours=h)).isoformat(), "value": 1.0 + 0.1 * h}
    for h in range(24)
]
_stale_489 = [
    {"start": (_day0_489 - _td_489(hours=26) + _td_489(hours=h)).isoformat(), "value": 2.0}
    for h in range(24)
]
_h_489 = FakeHass()
_h_489.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=_now_489))
_h_489.states.set("sensor.price", _FakeState_489("1.0", last_updated=_now_489, unit="SEK/kWh", attributes={
    "raw_today": _today_489, "unit_of_measurement": "SEK/kWh"
}))
_c_489 = _cm_489.HeatPumpOptimizerCoordinator(_h_489, FakeEntry(data={
    _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    _const_489.CONF_PRICE_SOURCE: _const_489.PRICE_SOURCE_ENTITY,
    _const_489.CONF_PRICE_ENTITY: "sensor.price",
}))
_dtu_489.freeze(_now_489)
try:
    _asyncio.run(_c_489._fetch_tibber_prices())
    _held_489 = len(_c_489._prices)
    _h_489.states.set("sensor.price", _FakeState_489("2.0", last_updated=_now_489, unit="SEK/kWh", attributes={
        "raw_today": _stale_489, "unit_of_measurement": "SEK/kWh"
    }))
    _asyncio.run(_c_489._fetch_tibber_prices())
    _after_stale_489 = (len(_c_489._prices), _c_489._tibber_outage_cycles,
                        any(i[1] == "price_feed_stale" for i in _h_489.issues))
    _dtu_489.freeze(_now_489 + _td_489(days=2))
    _raised_489 = False
    try:
        _asyncio.run(_c_489._fetch_tibber_prices())
    except _cm_489.UpdateFailed:
        _raised_489 = True
    _issue_489 = any(i[1] == "price_feed_stale" for i in _h_489.issues)
finally:
    _dtu_489.freeze(None)
R.check(
    "stale price reply is rejected, bridges when covered, and raises when uncovered (#4489)",
    _held_489 == 24
    and _after_stale_489 == (24, 1, True)
    and _raised_489
    and _issue_489,
    f"held={_held_489} after_stale={_after_stale_489} raised={_raised_489} issue={_issue_489}",
)

R.section("#4663: live peak guard, _power_headroom, and peak_threshold_kw respect today_peak")
from types import SimpleNamespace as _NS_4663
from unittest.mock import patch as _patch_4663
from zoneinfo import ZoneInfo as _ZI_4663

_tz_4663 = _ZI_4663("Europe/Stockholm")
_today_4663 = _dt_489(2026, 1, 14, 0, 0, tzinfo=_tz_4663)
_now_4663 = _today_4663.replace(hour=12, minute=10)
_tmr_4663 = _dt_489(2026, 1, 15, 12, 10, tzinfo=_tz_4663)

def _mk_coord_4663(distinct_days: bool, when: _dt_489):
    h = FakeHass()
    h.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=when))
    c = _cm_489.HeatPumpOptimizerCoordinator(h, FakeEntry(data={
        _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        _const_489.CONF_PEAK_TARIFF_ENABLED: True,
        _const_489.CONF_PEAK_TARIFF_PRICE: 60.0,
        _const_489.CONF_PEAK_TARIFF_COUNT: 3,
        _const_489.CONF_PEAK_TARIFF_WINDOW: 60,
        _const_489.CONF_PEAK_TARIFF_DISTINCT_DAYS: distinct_days,
        _const_489.CONF_PEAK_GUARD_MARGIN_KW: 0.0,
        _const_489.CONF_ECL110_COMMAND_TOPIC: "test/displace",
    }))
    ct = c._capacity_tariff()
    for d, kw in ((3, 5.0), (5, 4.5), (8, 4.0)):
        t0 = _dt_489(2026, 1, d, 9, 0, tzinfo=_tz_4663)
        for m in range(0, 61, 5):
            c._peak_tracker.observe(t0 + _td_489(minutes=m), kw if m < 60 else 0.5, ct)
    for m in range(0, 6 * 60, 5):
        c._peak_tracker.observe(
            _today_4663.replace(hour=6) + _td_489(minutes=m),
            6.0 if m < 60 else 1.0,
            ct,
        )
    c._measured_house_power = 5.0
    c._ctx._current_state.room_temperature = 22.0
    c._ctx._current_state.upper_floor_temperature = 22.0
    c._spawn = lambda coro: coro.close()
    return c

def _feed_guard_4663(c, kw: str, start: _dt_489) -> bool:
    for i in range(2):
        ts = start + _td_489(seconds=15 * i)
        _dtu_489.freeze(ts)
        c._on_power_event(_NS_4663(data={"new_state": _FakeState_489(kw, unit="kW", last_updated=ts)}))
    _dtu_489.freeze(start)
    return c._peak_guard.suppressing

_dtu_489.freeze(_now_4663)
try:
    _c_d1 = _mk_coord_4663(True, _now_4663)
    _attr_d1 = _c_d1._grid_view()["peak_threshold_kw"]
    _hr_d1 = _c_d1._power_headroom()
    _sup_52_d1 = _feed_guard_4663(_c_d1, "5.2", _now_4663)

    _c_d1_hi = _mk_coord_4663(True, _now_4663)
    _sup_65_d1 = _feed_guard_4663(_c_d1_hi, "6.5", _now_4663)

    # Null control 1: distinct_days=False stays at k-th peak (4.5 kW).
    _c_d0 = _mk_coord_4663(False, _now_4663)
    _attr_d0 = _c_d0._grid_view()["peak_threshold_kw"]
    _hr_d0 = _c_d0._power_headroom()
    _sup_52_d0 = _feed_guard_4663(_c_d0, "5.2", _now_4663)

    # Null control 2: distinct_days=True on tomorrow (no peak yet) stays at 4.5 kW.
    _dtu_489.freeze(_tmr_4663)
    _c_tmr = _mk_coord_4663(True, _tmr_4663)
    _attr_tmr = _c_tmr._grid_view()["peak_threshold_kw"]
    _hr_tmr = _c_tmr._power_headroom()
finally:
    _dtu_489.freeze(None)
R.check(
    "live guard, headroom, and peak_threshold_kw use 6.0 kW today and 4.5 kW otherwise (#4663)",
    _attr_d1 == 6.0
    and _hr_d1.get("limit_kw") == 6.0
    and _hr_d1.get("headroom_kw") == 1.0
    and not _sup_52_d1
    and _sup_65_d1
    and _attr_d0 == 4.5
    and _hr_d0.get("limit_kw") == 4.5
    and _sup_52_d0
    and _attr_tmr == 4.5
    and _hr_tmr.get("limit_kw") == 4.5,
    f"d1=({_attr_d1}, {_hr_d1}, {_sup_52_d1}, {_sup_65_d1}) d0=({_attr_d0}, {_hr_d0}, {_sup_52_d0}) tmr=({_attr_tmr}, {_hr_tmr})",
)

R.section("#4502: coordinator._fetch_tibber_prices forwards instance currency")
_h_vnd_e = FakeHass()
_h_vnd_e.config.currency = "VND"
_h_vnd_e.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=_now_489))
_h_vnd_e.states.set("sensor.price", _FakeState_489("2500", last_updated=_now_489, attributes={
    "raw_today": [{"start": (_day0_489 + _td_489(hours=h)).isoformat(), "value": 2500.0} for h in range(24)],
}))
_c_vnd_e = _cm_489.HeatPumpOptimizerCoordinator(_h_vnd_e, FakeEntry(data={
    _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    _const_489.CONF_PRICE_SOURCE: _const_489.PRICE_SOURCE_ENTITY,
    _const_489.CONF_PRICE_ENTITY: "sensor.price",
}))
_h_vnd_t = FakeHass()
_h_vnd_t.config.currency = "VND"
_h_vnd_t.states.set("sensor.indoor", _FakeState_489("21.0", last_updated=_now_489))
_c_vnd_t = _cm_489.HeatPumpOptimizerCoordinator(_h_vnd_t, FakeEntry(data={
    _const_489.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    _const_489.CONF_TIBBER_TOKEN: "tok",
}))
class _VndResp_4502:
    status = 200
    async def __aenter__(self):
        return self
    async def __aexit__(self, *_a):
        return False
    async def json(self):
        return {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {"today": [
            {"startsAt": (_day0_489 + _td_489(hours=h)).isoformat(), "total": 2500.0 + h}
            for h in range(24)
        ]}}}]}}}
class _VndSess_4502:
    def post(self, *_a, **_kw):
        return _VndResp_4502()
import logging as _log_4502  # noqa: E402
class _Cap_4502(_log_4502.Handler):
    def __init__(self):
        super().__init__(level=_log_4502.INFO)
        self.records = []
    def emit(self, record):
        self.records.append((record.levelno, record.getMessage()))
_cap_4502 = _Cap_4502()
_lg_4502 = _log_4502.getLogger("heatpump_optimizer.log_latch")
_prev_lvl_4502 = _lg_4502.level
_lg_4502.addHandler(_cap_4502)
_lg_4502.setLevel(_log_4502.INFO)
_dtu_489.freeze(_now_489)
try:
    _asyncio.run(_c_vnd_e._fetch_tibber_prices())
    with _patch_4663.object(_cm_489, "async_get_clientsession", return_value=_VndSess_4502()):
        _asyncio.run(_c_vnd_t._fetch_tibber_prices())
    _clean_warns_4502 = [m for lvl, m in _cap_4502.records if lvl == _log_4502.WARNING]
    _cap_4502.records.clear()
    _pm_4502 = _cm_489.pull_prices.__globals__["_keep_plausible_rows"]
    _bad_4502 = [{"total": 1e300, "starts_at": _day0_489.isoformat()}]
    _good_4502 = [{"total": 1.5, "starts_at": _day0_489.isoformat()}]
    _pm_4502(_bad_4502, 1000.0, owner=_c_vnd_t.entry)
    _pm_4502(_bad_4502, 1000.0, owner=_c_vnd_t.entry)
    _pm_4502(_good_4502, 1000.0, owner=_c_vnd_t.entry)
    _pm_4502(_bad_4502, 1000.0, owner=_c_vnd_t.entry)
    _latch_lvls_4502 = [lvl for lvl, _ in _cap_4502.records]
finally:
    _lg_4502.setLevel(_prev_lvl_4502)
    _lg_4502.removeHandler(_cap_4502)
    _dtu_489.freeze(None)
R.check(
    "VND coordinator keeps unitless entity and Tibber prices above 1000 and latches dropped-row warnings (#4502)",
    len(_c_vnd_e._prices) == 24 and _c_vnd_e._prices[0]["total"] == 2500.0
    and len(_c_vnd_t._prices) == 24 and _c_vnd_t._prices[0]["total"] == 2500.0
    and not _clean_warns_4502
    and _latch_lvls_4502 == [_log_4502.WARNING, _log_4502.INFO, _log_4502.WARNING],
    f"ent={len(_c_vnd_e._prices)} tib={len(_c_vnd_t._prices)} clean_warns={_clean_warns_4502!r} lvls={_latch_lvls_4502!r}",
)

R.section("#4398: a cycle that fails in its reads still hands back a stale plan's writes (coordinator, off_restore)")
# The update-failure hold (``_fail_update_held``) and the price latch both
# raise inside ``_async_read_inputs``, before ``_apply_action``. The stale half
# of ``off_restore.async_cycle`` must still run: otherwise a plan gone stale
# under the outage keeps its last writes until a cycle succeeds. The plant is
# tests/plants.py's R11-SEAM-actuation-release one; its drive leaves the supply off.
from homeassistant.helpers.update_coordinator import UpdateFailed as _fh_update_failed  # noqa: E402
from heatpump_optimizer import coordinator as _fh_coordinator  # noqa: E402

_fh_restore = _fh_coordinator.off_restore


async def _fh_scn(raiser, *, fresh=False, released=False):
    """(supply before, stale, raised class, calls, the four entities after) for one failing cycle."""
    hass = _r11ar_hass()
    entry = FakeEntry(data=_r11ar_config(), entry_id=f"fh4398_{next(_R11AR_IDS)}")
    c = _r11ar_coord(hass, entry)
    await _r11ar_drive(c)
    supply_before = hass.states.get("switch.hp").state
    now = _R11AR_T0 + timedelta(minutes=61)
    _fh_dt.freeze(now)
    try:
        c._last_optimization = now - (timedelta(minutes=5) if fresh else timedelta(hours=10))
        c._entry_released = released
        stale = c._plan_is_stale()

        async def _reads_fail():
            raise raiser

        c._async_read_inputs = _reads_fail
        raised = None
        try:
            await c._async_update_data()
        except Exception as err:  # noqa: BLE001 -- the class is the measurement
            raised = type(err).__name__
        calls = _r11ar_settle(hass)
    finally:
        _fh_dt.freeze(None)
    return supply_before, stale, raised, calls, {e: hass.states.get(e).state for e in _R11AR_FOUR}


def _fh_run(*args, **kw):
    try:
        return _asyncio.run(_fh_scn(*args, **kw))
    except Exception as err:  # noqa: BLE001 -- a raise fails each check by name
        return err


def _fh_handed_back(r):
    return (not isinstance(r, BaseException) and r[0] == "off" and r[1] is True and r[2] == "UpdateFailed"
            and r[4]["switch.hp"] == "on" and r[4]["number.freq"] == "70" and r[4]["number.valve"] == "22"
            and all(_r11ar_n(r[3], e) == 1 for e in ("switch.hp", "number.freq", "number.valve")))


def _fh_untouched(r, stale):
    return (not isinstance(r, BaseException) and r[1] is stale and r[2] == "UpdateFailed"
            and r[4]["switch.hp"] == "off" and all(_r11ar_n(r[3], e) == 0 for e in _R11AR_FOUR))


_fh_upd = _fh_run(RuntimeError("injected read failure"))
_fh_price = _fh_run(_fh_update_failed("Price entity is empty"))
_fh_fresh = _fh_run(RuntimeError("injected read failure"), fresh=True)
_fh_rel = _fh_run(RuntimeError("injected read failure"), released=True)
R.check(
    "#4398 (D16-k1-1): a cycle failing in its reads under the update-failure hold, the plan stale, returns the "
    "supply switch to on and the frequency and valve to their pre-write readings 70 and 22, one write each",
    _fh_handed_back(_fh_upd), f"{_fh_upd!r}",
)
R.check(
    "#4398 (D16-k3-1): a cycle failing in its reads with UpdateFailed (the price latch), the plan stale, hands "
    "back the same three writes",
    _fh_handed_back(_fh_price), f"{_fh_price!r}",
)
R.check(
    "#4398 null control: the same failing cycle on a fresh plan (solved five minutes ago) writes nothing to the "
    "four entities and the supply stays off",
    _fh_untouched(_fh_fresh, False), f"{_fh_fresh!r}",
)
R.check(
    "#4398 null control: the same failing cycle, the plan stale, on an entry already released (a reload or "
    "unload mid-cycle) writes nothing to the four entities: the instance that replaced it owns them",
    _fh_untouched(_fh_rel, True), f"{_fh_rel!r}",
)


async def _fh_count_scn(overlay_raises):
    """How many times one cycle whose reads succeed runs the hand-back, and what it raised."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"fh4398n_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    now = _R11AR_T0 + timedelta(minutes=61)
    c._last_optimization = now - timedelta(hours=10)
    seen, real = [], _fh_restore.async_cycle

    async def _count(*args, **kw):
        seen.append(1)
        return await real(*args, **kw)

    async def _reads_ok():
        return None

    def _raise():
        raise RuntimeError("injected overlay failure")

    c._async_read_inputs = _reads_ok
    if overlay_raises:
        c._overlay_boost = _raise
    _fh_dt.freeze(now)
    _fh_restore.async_cycle = _count
    raised = None
    try:
        await c._async_update_data()
    except Exception as err:  # noqa: BLE001 -- the class is the measurement
        raised = type(err).__name__
    finally:
        _fh_restore.async_cycle = real
        _fh_dt.freeze(None)
    return len(seen), raised


_fh_once = [_asyncio.run(_fh_count_scn(raises)) for raises in (False, True)]
R.check(
    "#4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally "
    "where the plan overlay raised before it",
    _fh_once == [(1, None), (1, "UpdateFailed")], f"{_fh_once!r}",
)


async def _fh_answer_scn(fresh):
    """What the hand-back answers after a driven cycle."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"fh4398a_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    now = _R11AR_T0 + timedelta(minutes=61)
    _fh_dt.freeze(now)
    try:
        c._last_optimization = now - (timedelta(minutes=5) if fresh else timedelta(hours=10))
        return await _fh_coordinator._async_hand_back(c)
    finally:
        _fh_dt.freeze(None)


_fh_answers = [_asyncio.run(_fh_answer_scn(fresh)) for fresh in (False, True)]
R.check(
    "#4398: the hand-back answers True on a stale plan, which is what stops _apply_action writing it; null "
    "control: False on a fresh one",
    _fh_answers == [True, False], f"{_fh_answers!r}",
)


async def _fh_order_scn():
    """Each step of a failing cycle's finally, with whether the refresh handle is still this task there."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"fh4398o_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    now = _R11AR_T0 + timedelta(minutes=61)
    c._last_optimization = now - timedelta(hours=10)
    seen, follower, gate = [], c._legionella.follower, _fh_coordinator.solve_gate
    real_back, real_follow, real_trail = _fh_restore.async_cycle, follower.async_follow_missed, gate.take_trailing

    def _note(step):
        seen.append((step, c._refresh_task is _asyncio.current_task()))

    async def _back(*args, **kw):
        _note("hand-back")
        await _asyncio.sleep(0)
        return await real_back(*args, **kw)

    async def _follow(*args, **kw):
        _note("follower")
        return await real_follow(*args, **kw)

    def _trail(*args, **kw):
        _note("take_trailing")
        return real_trail(*args, **kw)

    async def _reads_fail():
        raise RuntimeError("injected read failure")

    c._async_read_inputs = _reads_fail
    follower.async_follow_missed = _follow
    _fh_dt.freeze(now)
    _fh_restore.async_cycle, gate.take_trailing = _back, _trail
    try:
        await c._async_update_data()
    except _fh_update_failed:
        seen.append(("raised", c._refresh_task is not None))
    finally:
        _fh_restore.async_cycle, gate.take_trailing = real_back, real_trail
        _fh_dt.freeze(None)
    return seen


_fh_order = _asyncio.run(_fh_order_scn())
R.check(
    "#4398 with #4548: a failing cycle hands back, then follows the disinfection, both with its refresh handle "
    "still set, and clears it before take_trailing",
    _fh_order == [("hand-back", True), ("follower", True), ("take_trailing", False), ("raised", False)],
    f"{_fh_order!r}",
)

R.section("#4492: an unavailable weather entity at the first fetch fabricates nothing")
# D1-k2-13. Home Assistant refuses weather.get_forecasts with a
# HomeAssistantError while the weather entity is unavailable (boot, reload,
# outage). With no forecast held, the fetch fabricated 48 constant rows from
# that state, which has no temperature attribute, so every row was an invented
# 5.0 C that replaced _weather_series's no-forecast path, the measured outdoor
# temperature, for the whole horizon. Driven through the production fetch and
# series. Null control: an available entity at -8.0 C under the same refusal
# still fabricates its constant trajectory, stale from birth.
from homeassistant.exceptions import HomeAssistantError as _FF_HAError  # noqa: E402
from harness import FakeState as _FF_State  # noqa: E402
from datetime import datetime, timezone as _ff_tz  # noqa: E402
from heatpump_optimizer import const as _ff_const  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _FF_Coord  # noqa: E402

_FF_WX = "weather.home"


def _ff_first_fetch(weather_state):
    """A coordinator whose first forecast fetch is refused, thermometer at -15 C."""
    async def _refused(domain, service, data=None, **kwargs):
        raise _FF_HAError("Service call requested response data but did not match any entities")

    coord = _FF_Coord(FakeHass(), FakeEntry(data={_ff_const.CONF_WEATHER_ENTITY: _FF_WX}))
    coord.hass.services.async_call = _refused
    coord.hass.states.set(_FF_WX, weather_state)
    _asyncio.run(coord._fetch_weather_forecast())
    coord._ctx._current_state.outdoor_temperature = -15.0
    return coord, list(coord._weather_series(8, datetime.now(), 0)[0])


_ff_unav, _ff_unav_series = _ff_first_fetch(_FF_State("unavailable"))
R.check(
    "an unavailable weather entity at the first fetch fabricates nothing: the "
    "solve plans on the measured outdoor temperature, marked stale (#4492)",
    not _ff_unav._weather_forecast and not _ff_unav._solar_radiation_forecast
    and _ff_unav._weather_stale_since is not None and _ff_unav_series == [-15.0] * 8,
    f"entries {len(_ff_unav._weather_forecast)}, series {_ff_unav_series}",
)
_ff_live, _ff_live_series = _ff_first_fetch(
    _FF_State("cloudy", attributes={"temperature": -8.0, "temperature_unit": "°C"}))
R.check(
    "null control: an entity with a temperature still fabricates its constant "
    "trajectory under the same refusal, stale from birth (#4492)",
    len(_ff_live._weather_forecast) == 48 and _ff_live._solar_radiation_forecast == [0.0] * 48
    and _ff_live._weather_stale_since is not None and set(_ff_live_series) == {-8.0},
    f"entries {len(_ff_live._weather_forecast)}, series {_ff_live_series}",
)

R.section("#4446: no-forecast solar sensor supplies only step 0, never night steps")
_s0_coord = _FF_Coord(FakeHass(), FakeEntry(data={
    _ff_const.CONF_WEATHER_ENTITY: _FF_WX,
    _ff_const.CONF_SOLAR_RADIATION_ENTITY: "sensor.ghi",
}))
_s0_coord._ctx._current_state.solar_radiation = 600.0
_s0_coord._solar_radiation = 600.0
_s0_t0 = datetime(2026, 6, 1, 12, 0, tzinfo=_ff_tz.utc)
_s0_none = list(_s0_coord._weather_series(8, _s0_t0, 0)[3])
_s0_empty = list(_s0_coord._weather_series(0, _s0_t0, 0)[3])
R.check(
    "without a forecast, the pyranometer fills step 0 only and later steps carry 0.0 (#4446)",
    _s0_none == [600.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] and _s0_empty == [],
    f"series {_s0_none!r}, empty {_s0_empty!r}",
)
# Null controls: forecast present ignores live sensor across later steps; sensor unset stays 0.0.
_s0_coord._weather_forecast = [
    {"datetime": (_s0_t0.replace(hour=12 + i)).isoformat(), "temperature": 15.0}
    for i in range(4)
]
_s0_coord._solar_radiation_forecast = [120.0, 0.0, 0.0, 0.0]
_s0_fc = list(_s0_coord._weather_series(8, _s0_t0, 0)[3])
_s0_unset = _FF_Coord(FakeHass(), FakeEntry(data={_ff_const.CONF_WEATHER_ENTITY: _FF_WX}))
_s0_unset_ser = list(_s0_unset._weather_series(4, _s0_t0, 0)[3])
R.check(
    "null controls: forecast present keeps forecast solar and unset sensor stays 0.0 (#4446)",
    _s0_fc[0] == 120.0 and _s0_fc[4:] == [0.0, 0.0, 0.0, 0.0] and _s0_unset_ser == [0.0, 0.0, 0.0, 0.0],
    f"forecast {_s0_fc!r}, unset {_s0_unset_ser!r}",
)

R.section("R12: the coordinator books what each stretch cost")
from plants import _ms_at, _ms_close, _ms_coord, _ms_hourly, _ms_line, _ms_mean, _ms_pending, _ms_settle, _ms_t  # noqa: E402
_ms_c = _ms_settle(_ms_pending(_ms_t, _ms_hourly), 0.5)
R.check(
    "spot, fee and total cost follow the price step",
    _ms_close(_ms_line(_ms_c, "spot")["sek"], _ms_mean) and _ms_close(_ms_line(_ms_c, "grid_fee")["sek"], 0.2)
    and _ms_close(_ms_c._energy_totals["total_cost"], _ms_mean + 0.2),
    repr((_ms_line(_ms_c, "spot"), _ms_c._energy_totals)),
)
_ms_c = _ms_settle(_ms_pending(_ms_at(1, 31, 23, 52), [(_ms_at(1, 31, 23, 52), 1.0, 0.2, None),
                                                       (_ms_at(2, 1, 0), 2.0, 0.2, None)]), 0.5)
_ms_jan = _ms_c._month_reports.get("2026-01", {}).get("lines", {}).get("spot", {})
R.check(
    "a month boundary books each month its own kWh and price, the closed receipt holding its part",
    _ms_close(_ms_line(_ms_c, "spot")["kwh"], 16 / 60) and _ms_close(_ms_line(_ms_c, "spot", "2026-02")["sek"], 2 * 44 / 60)
    and _ms_jan.get("kwh") == round(16 / 60, 3),
    repr((_ms_jan, _ms_c._ledger.months)),
)
_ms_c = _ms_coord()
_ms_c._prices = [{"total": 4.0, "starts_at": _ms_at(1, 10, 11).isoformat()}]
_ms_settle(_ms_pending(_ms_t, [(_ms_t, 1.0, 0.0, None), (_ms_at(1, 10, 11), None, 0.0, None)]), 0.5, coord=_ms_c)
R.check(
    "a price unpublished at capture is read at settlement",
    _ms_close(_ms_line(_ms_c, "spot")["sek"], 1.0 / 3 + 4.0 * 2 / 3),
    repr(_ms_line(_ms_c, "spot")),
)
_ms_c = _ms_settle(_ms_pending(_ms_t, [(_ms_t, None, 0.2, None)]), 0.5)
R.check(
    "an interval still unpriced takes its kWh and no cost",
    _ms_c._energy_totals["total_energy_kwh"] == 1.0 and _ms_c._energy_totals["total_cost"] == 0.0
    and _ms_line(_ms_c, "spot")["kwh"] == 0.0,
)

_ms_flat = [(_ms_t, 0.3, 0.1, None), (_ms_at(1, 10, 11), 0.3, 0.1, None)]
_ms_a = _ms_settle(_ms_pending(_ms_t, _ms_flat, baseline_kw=1.7, pv_surplus_kw=None), 0.3137, kw=1.9)
_ms_b = _ms_settle(_ms_pending(_ms_t, spot_price=0.3, grid_fee=0.1, baseline_kw=1.7), 0.3137, kw=1.9)
R.check(
    "null control: no PV and a constant price book bit for bit what one price does",
    _ms_a._ledger.months == _ms_b._ledger.months and _ms_a._energy_totals == _ms_b._energy_totals
    and _ms_a._energy_totals["total_cost"] == 1.9 * 0.3137 * (0.3 + 0.1),
    repr(_ms_a._energy_totals),
)

R.section("R12: each quarter is covered by its own surplus, never by their average")


def _ms_surplus_rows(surpluses, first=0):
    return [(_ms_at(1, 10, 10, 15 * (first + i)), 1.0 + first + i, 0.2, None, s) for i, s in enumerate(surpluses)]


def _ms_quarters(groups):
    coord = _ms_coord()
    for rows, hours in groups:
        _ms_settle(_ms_pending(rows[0][0], rows, baseline_kw=2.0, pv_export_price=0.5), hours, coord=coord)
    return {name: (round(v["kwh"], 9), round(v["sek"], 9))
            for name, v in coord._ledger.months["2026-01"]["lines"].items()}


_ms_steps = (0.0, 1.0, 2.0, 3.0)
_ms_whole = _ms_quarters([(_ms_surplus_rows(_ms_steps), 1.0)])
_ms_four = _ms_quarters([(_ms_surplus_rows([s], i), 0.25) for i, s in enumerate(_ms_steps)])
R.check(
    "one hour over surpluses 0, 1, 2, 3 kW books what its four quarters book",
    all(_ms_whole.get(n) == v for n, v in _ms_four.items() if not n.startswith("reason:"))
    and _ms_whole.get("surplus_covered") == (1.25, 0.625),
    f"whole {_ms_whole} quarters {_ms_four}",
)

R.section("R12: the operation score grades when the pump ran, never what the sun covered")


def _ms_day_score(draw_kw, solar_kw):
    """The grade of one whole day at ``draw_kw(hour)``, spot 0.5 by night and 1.5 by day, ``solar_kw`` over 10-16."""
    coord = _ms_coord()
    for half in range(49):  # the last one opens the next day and closes this one
        hour = half / 2.0 % 24
        pending = _ms_pending(_ms_at(1, 10 + half // 48, int(hour), 30 * (half % 2)),
                              spot_price=0.5 if hour < 12 else 1.5, grid_fee=0.2, pv_export_price=0.3)
        pending["price_steps"] = [(pending["when"], pending["spot_price"], 0.2, None, solar_kw if 10 <= hour < 16 else None)]
        _ms_settle(pending, 0.5, kw=draw_kw(hour), coord=coord)
    return coord._operation_score


_ms_flat = [_ms_day_score(lambda hour: 1.0, solar) for solar in (None, 3.0)]
_ms_shift = [_ms_day_score(lambda hour: 1.2 if hour < 12 else 0.8, solar) for solar in (None, 3.0)]
R.check("a constant draw scores 0, with and without solar cover", _ms_flat == [0.0, 0.0], repr(_ms_flat))
R.check("a draw moved to the cheap half scores the same with and without solar cover",
        _ms_shift[0] is not None and _ms_shift[0] > 0.0 and _ms_shift[1] == _ms_shift[0], repr(_ms_shift))


R.section("D3-s1-02: the fuse guard's wiring into the scheduled solve")

# The real ``_solve_record`` with a 22 A one-phase fuse (5.06 kW): the lowest
# per-step ceiling handed to the solver is what the fuse leaves beside the house.


def _fg_lowest_cap(guard, house_kw):
    _fh_dt.freeze(_R9F13_NOW)
    try:
        coord = _r9f13_make(f"fuse_{guard}_{house_kw}", {
            _ff_const.CONF_FUSE_GUARD_ENABLED: guard,
            _ff_const.CONF_MAIN_FUSE_A: 22,
            _ff_const.CONF_MAIN_FUSE_PHASES: 1,
        })[2]
        coord._measured_house_power, coord._measured_power = house_kw, 0.0
        now = _fh_dt.now()  # 06:00, a quarter's start: the step the solve is anchored at
        caps = coord._solve_record(now, coord._forecast_arrays(now)).inputs.limits.power_caps_extra
        return None if caps is None else round(float(min(caps)), 2)
    finally:
        _fh_dt.freeze(None)


for _fg_name, _fg_guard, _fg_house, _fg_want in (
    ("a house drawing more than the fuse leaves the pump 0 kW, never a negative ceiling", True, 8.0, 0.0),
    ("a house below the fuse leaves the pump the rest, 5.06 less 2 kW", True, 2.0, 3.06),
    ("with the guard off the same fuse and house set no ceiling", False, 8.0, None),
):
    _fg_got = _fg_lowest_cap(_fg_guard, _fg_house)
    R.check(f"D3-s1-02: {_fg_name}", _fg_got == _fg_want, f"lowest ceiling {_fg_got!r}, want {_fg_want!r}")

R.section("R12-NZONE-LEARNER: zone groups learn their level and their shares on the coordinator's own cycle")

import math as _zn_math  # noqa: E402
from dataclasses import replace as _zn_replace  # noqa: E402
from unittest import mock as _zn_mock  # noqa: E402

import numpy as np  # noqa: E402

from heatpump_optimizer import coordinator as _zn_cm  # noqa: E402
from heatpump_optimizer import room_record as _zn_rr  # noqa: E402
from heatpump_optimizer import zone_groups as _zn_zg  # noqa: E402
from heatpump_optimizer import zone_learning as _zn_zl  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel as _ZnModel, ThermalState as _ZnState  # noqa: E402

_ZN_OFF, _ZN_RIGHT = (1.0, 0.7, 1.4, 1.0), (1.0,) * 4


def _zn_groups(k=4, kinds=("direct", "slab"), **last):
    """``k`` groups of one house, each with a thermostat and a thermometer, joined in a row; ``last`` edits the last one."""
    out = [_zn_zg.ZoneGroupSpec(
        f"g{i}", f"Label {i}", rooms=(f"climate.r{i}",), thermal_mass_kwh_per_k=8.0 / k, emitter_kind=kind,
        slab_mass_kwh_per_k=8.0 / k if kind == "slab" else 0.0, slab_transfer_kw_per_k=2.0 / k if kind == "slab" else 0.0,
        sensor_entity=f"sensor.g{i}", adjacency=((f"g{i + 1}", 0.05),) if i + 1 < k else (),
    ) for i, kind in enumerate((kinds * k)[:k])]
    return (*out[:-1], _zn_replace(out[-1], **last))


def _zn_house(groups, rooms=(), **more):
    """A coordinator with ``groups`` (none: the two floors ``more`` names) and their rooms, or ``rooms``."""
    return _FF_Coord(FakeHass({}), FakeEntry(data={
        "tibber_token": "x", "weather_entity": _FF_WX, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_loss_coefficient": 0.2, "internal_gains": 0.3, "room_temperature_entities": [r for g in groups for r in g.rooms] or list(rooms),
        **({"zone_groups": _zn_zg.serialize_zone_groups(groups)} if groups else {}), **more}))


def _zn_open(params, calls):
    """The plant itself: a closed loop takes nothing, and behind a valve the tank then sees the open ones alone."""
    part = np.maximum(calls if calls.any() else np.ones(len(calls)), 1e-9)
    shares = np.array([g.emitter_share for g in params.zone_groups])
    valved = params.mixing_valve_mode != "none"
    return _zn_replace(
        params, emitter_design_delta_t=params.emitter_design_delta_t * (float(shares.sum() / (shares * part).sum()) if valved else 1.0),
        zone_groups=tuple(_zn_replace(g, emitter_share=float(kw)) for g, kw in zip(params.zone_groups, shares * part)))


async def _zn_inline(_hass, job, *args):
    return job(*args)


def _zn_run(coord, true, days=4, seed=1, sets=None, known=lambda day: True, verdict="separable", window=None, dead=(), apart=True, worker=False):
    """The cycle over a plant of the model's own step: ``(ratio errors, level error, the days the detector was open, each day's ratios)``.

    ``sets``: a set-point per group, whose thermostat opens its own loop; without
    it each group calls at random, by a duty of its own, or, not ``apart``, all the time. ``dead`` sensors do not read.
    The replays run in place unless ``worker``: the pipe to the process costs more than the job.
    """
    params = coord._thermal_params
    if not params.zone_groups:
        params = _zn_replace(params, zone_groups=_zn_zg.legacy_zone_groups(params), zone_loss_ratios=())
    keys = [g.group_id if coord._thermal_params.zone_groups else _zn_cm.LOWER for g in params.zone_groups]
    k, rng = len(keys), np.random.default_rng(seed)
    plant = _zn_replace(params, zone_loss_ratios=tuple(true[:k]))
    state = _ZnState(room_temperature=21.0, outdoor_temperature=0.0, buffer_tank_temperature=32.0,
                     zone_temperatures=tuple(sets or [21.0] * k), zone_slab_temperatures=(24.0,) * k)
    calls, walk, tripped, course = np.ones(k), 0.0, set(), []
    report = {"groups": {g.group_id: {"verdict": verdict} for g in params.zone_groups}}
    process, cycles = _zn_cm._await_process if worker else _zn_inline, int(days * 48)
    with _zn_mock.patch.object(_zn_rr, "report_of", lambda _coord: report), _zn_mock.patch.object(_zn_cm, "_await_process", process), _asyncio.Runner() as loop:
        for i in range(cycles):
            _fh_dt.freeze(datetime(2026, 1, 1, tzinfo=_ff_tz.utc) + timedelta(minutes=30 * i))
            hour, air = (i / 2) % 24, np.array(state.zone_temperatures)
            walk = 0.99 * walk + rng.normal(0, 0.35)
            out, seen = -2 + 4 * _zn_math.sin(2 * _zn_math.pi * (hour - 9) / 24) + walk, air + rng.normal(0, 0.05, k)
            if sets:
                calls = (air < np.array(sets)).astype(float)
            elif apart and i % 3 == 0:
                calls = (rng.random(k) < np.resize((0.5, 0.3, 0.7, 0.5), k)).astype(float)
            heat = 5.2 / k * calls.sum() if sets else min(6.0, max(0.0, 0.2 * (21 - out) - 0.3 + 1.5 * (21 - air.mean())))
            if params.mixing_valve_mode != "none":
                heat = min(9.0, heat + max(0.0, 0.3 * (32 - state.buffer_tank_temperature)))
            coord.hass.states._states.update({
                name: _FF_State("unavailable" if name in dead else str(value), unit=unit) for name, value, unit in (
                    ("sensor.indoor", seen[0], "°C"), ("sensor.outdoor", out, "°C"), ("sensor.tank", state.buffer_tank_temperature, "°C"),
                    *((f"sensor.g{z}", t, "°C") for z, t in enumerate(seen)))})
            coord.hass.states._states.update({f"climate.r{z}": _FF_State("heat", attributes={
                "current_temperature": float(seen[z]), "temperature": 21.0,
                **({"hvac_action": "heating" if calls[z] else "idle"} if known(i / 48) else {})}) for z in range(k)})
            loop.run(coord._update_current_state())
            # The cycle after reads the heat of the interval between the two, as a meter does.
            coord.hass.states._states["sensor.heat"] = _FF_State(str(heat), unit="kW")
            power = heat / coord._thermal_model.compute_cop(out)
            coord.hass.states._states["sensor.power"] = _FF_State(str(power), unit="kW")
            coord._current_action = {"power": power}
            now = plant
            if window is not None and i in range(164, 170):
                now = _zn_replace(plant, zone_loss_ratios=tuple(r * (8.0 if z == window else 1.0) for z, r in enumerate(plant.zone_loss_ratios)))
            state = _ZnModel(_zn_open(now, calls)).simulate_step(
                state, 0.0, out, 0.0, 0.0, 0.0, 0.5, hour_of_day=hour, measured_heat_kw=heat)
            if coord._vent_cusum.tripped:
                tripped.add(i // 48)
            if i % 48 == 47 or i == cycles - 1:
                course.append(tuple(coord._splits[key].ratio for key in keys[1:]))
    _fh_dt.freeze(None)
    return np.array(course[-1]) - np.array(true[1:k]), coord._house_heat_loss_scale - 1.0, tripped, course


def _zn_worst(run):
    return round(float(np.abs(run[0]).max()), 3)


_zn_apart = {name: _zn_run(_zn_house(groups), true) for name, groups, true in (
    ("four groups, ratios off", _zn_groups(), _ZN_OFF),
    ("radiators", _zn_groups(kinds=("direct",)), _ZN_OFF), ("slabs", _zn_groups(kinds=("slab",)), _ZN_OFF),
    ("null control, the configuration right", _zn_groups(), _ZN_RIGHT))}
R.check("rooms that call apart: every ratio within 0.05 and the level within 0.04 after four days, on radiators, slabs and both",
        all(_zn_worst(run) < 0.05 and abs(run[1]) < 0.04 for run in _zn_apart.values()),
        f"{ {n: (_zn_worst(r), round(r[1], 3)) for n, r in _zn_apart.items()} }")
_zn_eight = _zn_house(_zn_groups(8))
_zn_wide = _zn_run(_zn_eight, _ZN_OFF * 2, days=3)
R.check("eight groups: every ratio within 0.05 after three days, and what is configured of a group, its conductances too, stays as it was",
        _zn_worst(_zn_wide) < 0.05 and _zn_eight._thermal_params.zone_groups == _zn_groups(8), f"{_zn_worst(_zn_wide)} {_zn_wide[1]:.3f}")
with _zn_mock.patch.object(_zn_zl, "replay_params", lambda params, _calls: params):
    _zn_fixed = _zn_run(_zn_house(_zn_groups()), _ZN_OFF, days=2)
R.check("... null control: with the heat split as configured whoever calls, the same house is over 0.25 wrong",
        _zn_worst(_zn_fixed) > 0.25, f"{_zn_worst(_zn_fixed)}")

_zn_silent = {name: _zn_run(_zn_house(_zn_groups()), _ZN_RIGHT, sets=sets, days=3, known=lambda day: False) for name, sets in (
    ("first group 2.5 K warmer", [23.5, 21.0, 21.0, 21.0]), ("first group 2.5 K cooler", [18.5, 21.0, 21.0, 21.0]))}
R.check("own thermostats that report no calling: the level stays within 0.04 of the truth whatever the first group's set-point, "
        "the open-window detector stays shut, and every ratio stays exactly 1.0",
        all(abs(run[1]) < 0.04 and not run[2] and _zn_worst(run) == 0.0 for run in _zn_silent.values()),
        f"{ {n: (round(r[1], 3), r[2], _zn_worst(r)) for n, r in _zn_silent.items()} }")
_zn_real_mean = _zn_cm._learned_zone_temperature


def _zn_first_alone(state, params, read=None, by_loss=False):
    return _zn_real_mean(state, params, read and (True, False, False, False), by_loss=by_loss)


with _zn_mock.patch.object(_zn_cm, "_learned_zone_temperature", _zn_first_alone):
    _zn_first = _zn_run(_zn_house(_zn_groups()), _ZN_RIGHT, sets=[23.5, 21.0, 21.0, 21.0], known=lambda day: False)
R.check("... null control: read on the first group alone, the level of the warmer house is over 0.12 wrong",
        abs(_zn_first[1]) > 0.12, f"{_zn_first[1]:.3f}")

_zn_joint = {name: _zn_run(_zn_house(_zn_groups()), true, sets=[23.5, 21.0, 21.0, 21.0], days=3) for name, true in (
    ("ratios off", _ZN_OFF), ("null control, right", _ZN_RIGHT))}
R.check("first group warmer, calling reported: the level within 0.08 and the ratios within 0.15, learned together with the slabs carried",
        all(abs(run[1]) < 0.08 and _zn_worst(run) < 0.15 for run in _zn_joint.values()),
        f"{ {n: (round(r[1], 3), _zn_worst(r)) for n, r in _zn_joint.items()} }")

_zn_gap = _zn_run(_zn_house(_zn_groups()), _ZN_OFF, known=lambda day: not 143 / 48 <= day < 4, days=5)
_zn_course = _zn_gap[3]
R.check("a day without calling reports: the ratios stand still through it, and learn on undisturbed after it",
        _zn_course[3] == _zn_course[2] != _zn_course[1] and _zn_course[4] != _zn_course[3] and _zn_worst(_zn_gap) < 0.06,
        f"{_zn_course[1:]} {_zn_worst(_zn_gap)}")

_zn_draughts = {z: _zn_run(_zn_house(_zn_groups()), _ZN_RIGHT, sets=[21.0] * 4, window=z) for z in (2, None)}
R.check("a window open for three hours in one group trips the detector; null control, no window does not",
        _zn_draughts[2][2] and not _zn_draughts[None][2], f"{[r[2] for r in _zn_draughts.values()]}")


def _zn_still(groups=None, days=1, **how):
    """The ratios, their counts and the level's count after a day, why each ratio stood still, and the coordinator."""
    coord = _zn_house(groups or _zn_groups())
    ratios = _zn_run(coord, _ZN_OFF, days=days, **how)[3][-1]
    counts = [coord._splits[f"g{z}"].samples for z in (1, 2, 3)]
    return ratios, counts, coord._house_heat_loss_samples, _zn_zl.watch_of(coord, coord._thermal_params).held, coord


_zn_every = {
    "a group without rooms": (_zn_still(_zn_groups(rooms=())), "calling_unknown:g3"),
    "a group with a plain sensor only": (_zn_still(_zn_groups(rooms=("sensor.g3",))), "calling_unknown:g3"),
    "no thermostat reports": (_zn_still(known=lambda day: False), "calling_unknown:g0"),
    **{code: (_zn_still(verdict=code), f"{code}:") for code in ("collinear", "short_history")}}
R.check("one group whose calling is unknown, or a verdict other than separable: every ratio stays exactly 1.0 with no sample, "
        "each says why, and the level learns on",
        all(got[0] == (1.0,) * 3 and got[1] == [0, 0, 0] and got[2] > 40 and len(got[3]) == 3
            and all(why.startswith(want) for why in got[3].values()) for got, want in _zn_every.values()),
        f"{ {n: (*g[:4], w) for n, (g, w) in _zn_every.items()} }")
_zn_reported = _zn_still(worker=True)
R.check("... null control: the same house, every group reporting and separable, learns all three",
        min(_zn_reported[1]) > 40 and _zn_reported[3] == {} and 1.0 not in _zn_reported[0], f"{_zn_reported[:4]}")
_zn_dead, _zn_none = _zn_still(dead=("sensor.g3",)), _zn_still(_zn_groups(sensor_entity=None))
R.check("a thermometer that does not read, or none at all, holds its own group and the neighbour that borders it; the third learns",
        _zn_dead[0][1:] == _zn_none[0][1:] == (1.0, 1.0) and min(_zn_dead[1][0], _zn_none[1][0]) > 40
        and _zn_dead[3] == {"g2": "neighbour_unread:g3", "g3": "unread:g3"} and _zn_none[3] == {"g2": "neighbour_unread:g3", "g3": "no_sensor:g3"},
        f"{_zn_dead[:4]} {_zn_none[:4]}")
_zn_blind = _zn_still(dead=("sensor.outdoor",))
R.check("no outdoor reading freezes level and ratios by the lower floor's own reason",
        _zn_blind[0] == (1.0,) * 3 and _zn_blind[2] == 0 and dict(_zn_blind[4]._learner_freezes).get("lower", "").endswith(":outdoor_temp_entity"),
        f"{_zn_blind[:4]} {dict(_zn_blind[4]._learner_freezes)}")

_zn_valve = {"mixing_valve_mode": "manual", "mixing_valve_target": 22.0, "buffer_tank_volume": 500, "buffer_tank_temp_entity": "sensor.tank"}
_zn_valved = _zn_run(_zn_house(_zn_groups(), thermal_power_entity="sensor.heat", **_zn_valve), _ZN_OFF, days=3)
R.check("behind a mixing valve with the pump's heat metered, the ratios are within 0.05",
        _zn_worst(_zn_valved) < 0.05, f"{_zn_worst(_zn_valved)} level {_zn_valved[1]:.3f}")

_ZN_FLOORS = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "lower_floor_temp_entity": "sensor.g1",
              "heat_pump_power_entity": "sensor.power"}
_zn_stated = tuple(_zn_replace(g, rooms=(f"climate.r{z}",), sensor_entity=f"sensor.g{z}")
                   for z, g in enumerate(_zn_zg.legacy_zone_groups(_zn_house((), **_ZN_FLOORS)._thermal_params)))
_zn_two = {true: [_zn_run(_zn_house(groups, **_ZN_FLOORS), (1.0, true), apart=False, days=days)[3][-1][0] for groups in ((), _zn_stated)]
           for true, days in ((1.15, 5), (1.0, 2))}
R.check("two floors stated as two groups that report calling learn the lower floor's own ratio to 0.06, off by 1.15 and right",
        all(abs(floors - groups) < 0.05 and abs(groups - true) < 0.06 for true, (floors, groups) in _zn_two.items()), f"{_zn_two}")

_zn_facts = _zn_cm._freeze_facts


def _zn_frozen(groups, more=(), **facts):
    """(ratios, their counts, the reason noted) after half a day whose cycles all carry ``facts``."""
    coord = _zn_house(groups, **{**(_ZN_FLOORS if not groups else {}), **dict(more)})
    with _zn_mock.patch.object(_zn_cm, "_freeze_facts", lambda c: _zn_replace(_zn_facts(c), **facts)):
        _zn_run(coord, _ZN_OFF, days=0.5, apart=bool(groups))
    learned = [split for zone, split in coord._splits.items() if (zone == _zn_cm.LOWER) is not bool(groups)]
    return {s.ratio for s in learned}, {s.samples for s in learned}, dict(coord._learner_freezes).get("lower")


_zn_whys = {name: [_zn_frozen(groups, **facts) for groups in ((), _zn_groups())] for name, facts in (
    ("defrost", {"defrosting": True}), ("a stove", {"external_heat": True}), ("a window", {"ventilation": True}), ("cooling", {"signals": "cooling"}))}
R.check("what freezes the lower floor's ratio freezes every group's, by the same reason: defrost, a stove, a window, cooling",
        all(floors == groups == ({1.0}, {0}, floors[2]) and floors[2] for floors, groups in _zn_whys.values()), f"{_zn_whys}")
_zn_free = {name: [_zn_frozen(groups, more, **facts) for groups in ((), _zn_groups())] for name, more, facts in (
    ("nothing", (), {}), ("away", (), {"away": True}), ("a valve, no meter", {**_zn_valve, "heat_pump_power_entity": None}, {}))}
R.check("... null control: a day without any of them teaches both, and so does one that stops neither: away, or a valve on the commanded heat",
        all(1.0 not in ratios and 0 not in counts and why is None for pair in _zn_free.values() for ratios, counts, why in pair), f"{_zn_free}")

R.section("R12-NZONE-CYCLE-SURFACE: a short room lifts the plan's floor for its own zone group")


def _zl_limits(groups, short="climate.r1", **more):
    """One real cycle's reading and solve record, every room at 21 but ``short`` at 19: ``(held lift, the solve's limits)``."""
    _fh_dt.freeze(datetime(2026, 1, 15, 12, 0, tzinfo=_ff_tz.utc))
    coord = _zn_house(groups, rooms=("climate.r0", "climate.r1", "climate.r2"), room_lift_enabled=True, target_temperature=21.0, **more)
    coord.hass.states._states.update({
        **{name: _FF_State(value, unit="°C") for name, value in (
            ("sensor.indoor", "21.0"), ("sensor.outdoor", "0.0"), *((f"sensor.g{z}", "21.0") for z in range(4)))},
        **{f"climate.r{z}": _FF_State("heat", attributes={"current_temperature": 19.0 if f"climate.r{z}" == short else 21.0, "temperature": 21.0})
           for z in range(4)}})
    with _asyncio.Runner() as loop:
        loop.run(coord._update_current_state())
    now, n = _fh_dt.now(), 16
    horizon = _zn_cm.ForecastArrays(np.ones(n), *[np.zeros(n)] * 4, np.ones(n, dtype=bool), np.zeros(n))
    record = coord._solve_record(now, horizon)
    _fh_dt.freeze(None)
    return _zn_cm.rooms.lift_of(coord), record.inputs.limits


_zl_four, _zl_all_warm = _zl_limits(_zn_groups()), _zl_limits(_zn_groups(), short=None)
_zl_rows = [None if limits.zone_lifts is None else np.asarray(limits.zone_lifts).max(axis=1).round(3).tolist() for _held, limits in (_zl_four, _zl_all_warm)]
R.check("a room short in the second of four groups lifts that group's floor and no other; with every room at its target nothing is lifted",
        _zl_rows[0] is not None and _zl_rows[0][1] > 0.5 and _zl_rows[0][:1] + _zl_rows[0][2:] == [0.0] * 3
        and _zl_four[0].entity_id == "climate.r1" and _zl_rows[1] is None, f"{_zl_rows} {_zl_four[0]}")
_zl_floors = _zl_limits((), two_zone_mode="on", lower_floor_temp_entity="sensor.g1")
R.check("null control: the same rooms in a house of two floors without groups stay gated, by the reason two_zone",
        _zl_floors[0].gate == "two_zone" and _zl_floors[1].zone_lifts is None and _zl_floors[1].room_lifts is None, f"{_zl_floors[0]}")
_zl_marked = _zl_limits(_zn_groups(), two_zone_mode="on")
R.check("a house of groups whose old two-floor setting is still on is lifted like any house of groups",
        _zl_marked[0] == _zl_four[0], f"{_zl_marked[0]}")

sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
