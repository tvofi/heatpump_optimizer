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

from harness import FakeEntry, FakeHass, FakeState, Results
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

R.section("R12-SEAM-actuation-feedback part 1b: the cycle's mean draw (cycle_draw)")

# One power-meter reading at the cycle's end stood for the whole half hour in
# the slab estimate, the fabric learners' interval power and the settled cost.
# The real refresh runs here on a minute-by-minute pump: ``draw(minute)`` is
# its kW, ``None`` a meter that reads nothing, and only a change is an event,
# as Home Assistant sends them. ``base`` is the reading alone, as before.
from heatpump_optimizer import cycle_draw as _cd  # noqa: E402
from heatpump_optimizer import coordinator as _cd_coordinator  # noqa: E402

_CD_IDS = iter(range(10_000))


def _cd_minutes(draw, cycles):
    """What the pump drew in each cycle, kWh over its metered hours, kW: the trace's own mean."""
    out = []
    for k in range(cycles):
        metered = [kw for m in range(30 * k, 30 * k + 30) if (kw := draw(m)) is not None]
        out.append(sum(metered) / len(metered) if metered else None)
    return out


async def _cd_drive(draw, cycles, config, states, asked, solve, unit, events):
    hass, _entry, c = _r9f13_make(f"cycle_draw_{next(_CD_IDS)}", {
        _ff_const.CONF_POWER_ENTITY: "sensor.p", **config})
    slabs, intervals, told = [], [], []
    closing = c._close_fabric_interval
    c._close_fabric_interval = lambda: intervals.append(closing()) or intervals[-1]
    if not solve:
        async def _no_solve():
            return None
        c.async_run_optimization = _no_solve
    held = object()
    for minute in range(30 * cycles + 1):
        now = _R9F13_NOW + timedelta(minutes=minute)
        _fh_dt.freeze(now)
        kw = draw(minute)
        if kw != held:
            held = kw
            text = "unavailable" if kw is None else str(kw * 1000.0 if unit == "W" else kw)
            hass.states.set("sensor.p", FakeState(text, unit=unit, last_updated=now))
            for ids, heard in list(getattr(hass, "state_listeners", ())) if events else ():
                if "sensor.p" in ids:
                    heard(SimpleNamespace(data={"entity_id": "sensor.p", "new_state": hass.states.get("sensor.p")}))
        hass.states.get("sensor.p").last_reported = now
        if minute % 30:
            continue
        for entity, value in {"sensor.indoor": ("21.0", None), "sensor.outdoor": ("-3.0", None), **states}.items():
            text = value[0](minute / 60.0) if callable(value[0]) else value[0]
            hass.states.set(entity, FakeState(text, unit=value[1], last_updated=now))
        if asked is not None:
            c._current_action = {"power": asked, "dhw_power": 0.0, "mode": "space_heating"}
        await c._async_update_data()
        slabs.append(c._ctx._current_state.slab_temperature)
        told.append(_cd.mean_kw(c, c._measured_power))
    samples = list(c._accuracy.samples)
    result = c._optimization_result
    return SimpleNamespace(
        coord=c, hass=hass, slabs=slabs, told=told[1:], powers=[None if i is None else i.power for i in intervals[1:]],
        drawn=[s.actual_power_kw for s in samples], costs=[s.actual_cost for s in samples],
        kwh=c._energy_totals["total_energy_kwh"],
        plan=None if result is None else (list(result.power_schedule), list(result.room_temp_trajectory)))


def _cd_run(draw, cycles=2, *, config=None, states=None, asked=None, solve=False, unit="kW", events=True):
    """One coordinator through ``cycles`` refreshes; ``solve`` runs the real plan, else ``asked`` kW stands."""
    try:
        return _asyncio.run(_cd_drive(draw, cycles, config or {}, states or {}, asked, solve, unit, events))
    finally:
        _fh_dt.freeze(None)


def _cd_near(got, want, tol=1e-9):
    return len(got) == len(want) and all(g is not None and w is not None and abs(g - w) <= tol for g, w in zip(got, want))


#: The pump runs the first 20 minutes of each half hour and rests at the read; and the reverse.
def _cd_rests(minute):
    return 2.0 if minute % 30 < 20 and minute % 30 else 0.05


def _cd_rises(minute):
    return 2.0 if minute % 30 >= 20 or not minute % 30 else 0.05


for _cd_name, _cd_draw in (("rests at every read", _cd_rests), ("runs at every read", _cd_rises)):
    _cd_true = _cd_minutes(_cd_draw, 2)
    _cd_got = _cd_run(_cd_draw, asked=round(_cd_true[0], 2))
    _cd_even = _cd_run(lambda _m, kw=_cd_true[0]: kw, asked=round(_cd_true[0], 2))
    R.check(f"the settled interval of a pump that {_cd_name} holds the cycle's mean draw, not the one reading",
            _cd_near(_cd_got.drawn, _cd_true), f"{_cd_got.drawn} against {_cd_true}, read {_cd_draw(30)}")
    R.check(f"its kWh and its cost are that mean's over the cycle ({_cd_name})",
            abs(_cd_got.kwh - 0.5 * sum(_cd_true)) < 1e-9 and _cd_near(_cd_got.costs, _cd_even.costs),
            f"{_cd_got.kwh} kWh, {_cd_got.costs} against {_cd_even.costs}")
    R.check(f"the fabric learners replay that mean as the interval's power ({_cd_name})",
            _cd_near(_cd_got.powers, _cd_true), f"{_cd_got.powers} against {_cd_true}")
    R.check(f"the slab estimate advances as under a steady meter of the same energy ({_cd_name})",
            # Not bit for bit: the COP learner judges the reading itself, so the steady pump may teach it a sample.
            _cd_near(_cd_got.slabs, _cd_even.slabs, 1e-3), f"{_cd_got.slabs} against {_cd_even.slabs}")

# The reviewer's count (design-verdict, part 2): of 96 one-hour runs, each read
# at six places in its half hour, 4 to 5 had under half their draw told to the
# solver. Four one-hour runs of a pump that ramps, runs and cycles, sixteen
# offsets: told is what the readers get, summed over the cycles the run touches.
_CD_RUNS = (  # (kW, minutes) legs of one run, the last a rest
    ((1.8, 60),), ((2.6, 22), (0.1, 38)), ((3.0, 12), (0.1, 18), (3.0, 12), (0.1, 18)), ((2.2, 40), (0.1, 20)))


def _cd_one_run(legs, offset):
    ends, at = [], offset
    for kw, minutes in legs:
        at += minutes
        ends.append((at, kw))
    return lambda m: 0.0 if m < offset else next((kw for end, kw in ends if m < end), 0.0)


def _cd_told(legs, offset, reading_only):
    """(kWh told, kWh drawn) of one run across the three cycles after ``offset`` minutes into the first."""
    draw = _cd_one_run(legs, offset)
    cycle = _cd.CycleDraw()
    told, held = 0.0, object()
    for minute in range(121):
        at, kw = _R9F13_NOW + timedelta(minutes=minute), draw(minute)
        if kw != held and not reading_only:
            cycle.note(at, kw)
        held = kw
        if minute % 30 == 0:
            cycle.close(at, kw)
            told += 0.0 if minute == 0 else 0.5 * (kw if reading_only else cycle.closed[1])
    return told, sum(draw(m) for m in range(120)) / 60.0


def _cd_wrong(reading_only):
    rows = [_cd_told(legs, offset, reading_only) for legs in _CD_RUNS for offset in range(0, 48, 2)]
    return len(rows), sum(told < 0.5 * drew for told, drew in rows), max(abs(told - drew) for told, drew in rows)


_cd_before, _cd_after = _cd_wrong(True), _cd_wrong(False)
R.check("of 96 one-hour runs none has under half its draw told, and each is told whole",
        _cd_after[0] == 96 and _cd_after[1] == 0 and _cd_after[2] < 1e-9, f"{_cd_after}")
R.check("null control: the closing reading alone tells under half of some of the same 96 runs",
        _cd_before[0] == 96 and _cd_before[1] > 0, f"{_cd_before}")

# Gaps, an unread meter, a cycle's first reading and a clock put back.


def _cd_gap(minute):
    return None if 5 <= minute % 30 < 25 else 1.0 if minute % 30 < 5 else 3.0


_cd_gapped = _cd_run(_cd_gap, asked=2.0)
R.check("a meter silent for 20 of 30 minutes: the mean is of the metered ten, the gap neither zero nor the last value",
        _cd_near(_cd_gapped.drawn, [2.0, 2.0]), f"{_cd_gapped.drawn}")
_cd_dead = _cd_run(lambda m: None if m >= 30 else 2.0, asked=2.0)
R.check("an unread meter behaves as before: a cycle whose closing read fails has no measured draw and no cost",
        _cd_dead.drawn == [None, None] and _cd_dead.costs == [None, None] and _cd_dead.powers == [None, None],
        f"{_cd_dead.drawn} {_cd_dead.costs} {_cd_dead.powers}")
_cd_back = _cd_run(lambda m: None if m < 60 else 1.4, asked=1.4)
R.check("the first reading after a cycle with none stands for its cycle, as before",
        _cd_back.drawn == [None, 1.4], f"{_cd_back.drawn}")
_cd_clock = _cd.CycleDraw()
_cd_clock.note(_R9F13_NOW, 1.0)
_cd_clock.note(_R9F13_NOW - timedelta(minutes=10), 5.0)
_cd_clock.close(_R9F13_NOW - timedelta(minutes=5), 5.0)
_cd_clock.note(_R9F13_NOW - timedelta(minutes=4), 1.0)
_cd_clock.note(_R9F13_NOW - timedelta(minutes=9), 3.0)
_cd_clock.close(_R9F13_NOW - timedelta(minutes=8), 3.0)
R.check("a reading stamped before the last credits no time to it",
        _cd_near(_cd_clock.closed, [3.0, 4.0]), f"{_cd_clock.closed}")
_cd_brief = _cd.CycleDraw()
for _cd_at, _cd_kw in ((0.0, 1.0), (0.5, 3.0), (1.0, 9.0)):
    _cd_brief.note(_R9F13_NOW + timedelta(seconds=_cd_at), _cd_kw)
_cd_brief.close(_R9F13_NOW + timedelta(seconds=1), 9.0)
_cd_first = _cd.CycleDraw()
_cd_first.note(_R9F13_NOW, 0.05)
_cd_first.close(_R9F13_NOW + timedelta(minutes=30), 0.05)
R.check("one reading held all cycle is its own mean bit for bit, on a cycle just made too",
        _cd_first.closed == (0.05, 0.05), f"{_cd_first.closed}")
R.check("readings half a second apart are weighted by their half seconds", _cd_brief.closed == (9.0, 2.0),
        f"{_cd_brief.closed}")
_cd_Unread = type("_cd_Unread", (), {})  # a coordinator before its first cycle
R.check("a reading no cycle closed on is its own mean, and none stays none",
        _cd.mean_kw(_cd_gapped.coord, 7.5) == 7.5 and _cd.mean_kw(_cd_Unread(), 7.5) == 7.5 and _cd.mean_kw(_cd_gapped.coord, None) is None
        and _cd.mean_kw(_cd_gapped.coord, _cd_gapped.coord._measured_power) == _cd_gapped.drawn[-1],
        f"{_cd.mean_kw(_cd_gapped.coord, 7.5)}")
_cd_idle = _cd_run(_cd_rests, asked=0.0)
R.check("a cycle the plan asked nothing of has a predicted cost of nothing",
        [x.predicted_cost for x in _cd_idle.coord._accuracy.samples] == [0.0, 0.0],
        f"{[x.predicted_cost for x in _cd_idle.coord._accuracy.samples]}")
_cd_quiet = _cd_run(lambda m: 1.0 + m // 30, asked=1.3, events=False)
R.check("a change the owner did not hear leaves the closing reading for its cycle, as before",
        _cd_quiet.drawn == [2.0, 3.0], f"{_cd_quiet.drawn}")

# The null controls on the real solve: what a constant meter says is what it said before.
_cd_reading = _cd_coordinator.cycle_draw


def _cd_solved(draw, **kw):
    """The solved plan with the mean, and with the closing reading alone, as before this owner."""
    with_mean = _cd_run(draw, 2, solve=True, **kw)
    _cd_coordinator.cycle_draw = SimpleNamespace(
        attach=lambda *_a: None, detach=lambda _c: None, draw_of=_cd.draw_of, mean_kw=lambda _c, reading: reading)
    try:
        return with_mean, _cd_run(draw, 2, solve=True, **kw)
    finally:
        _cd_coordinator.cycle_draw = _cd_reading


_cd_flat = _cd_solved(lambda _m: 1.37)
R.check("null control: a meter constant over the cycle gives the same plan, slab and cost bit for bit",
        _cd_flat[0].plan is not None and _cd_flat[0].plan == _cd_flat[1].plan
        and _cd_flat[0].slabs == _cd_flat[1].slabs and _cd_flat[0].costs == _cd_flat[1].costs,
        f"{_cd_flat[0].slabs} {_cd_flat[1].slabs}")
_cd_moved = _cd_solved(_cd_rests)
R.check("positive control: a pump that rests at the read is planned otherwise than on the reading alone",
        _cd_moved[0].plan != _cd_moved[1].plan and _cd_moved[0].slabs[-1] > _cd_moved[1].slabs[-1] + 0.3,
        f"{_cd_moved[0].slabs} {_cd_moved[1].slabs}")
_cd_heat = _cd_solved(_cd_rests, config={_ff_const.CONF_THERMAL_POWER_ENTITY: "sensor.q"},
                      states={"sensor.q": ("4.0", "kW")})
R.check("null control: a house whose heat is measured keeps its plan and slab bit for bit under a varying meter",
        _cd_heat[0].plan == _cd_heat[1].plan and _cd_heat[0].slabs == _cd_heat[1].slabs,
        f"{_cd_heat[0].slabs} {_cd_heat[1].slabs}")
_cd_floor = _cd_solved(_cd_rests, config={_ff_const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret"},
                       states={"sensor.ret": ("27.0", None)})
R.check("null control: a house with a floor-return sensor keeps its slab bit for bit under a varying meter",
        _cd_floor[0].slabs == _cd_floor[1].slabs, f"{_cd_floor[0].slabs} {_cd_floor[1].slabs}")

# D12's combination matrix over the axes the mean reaches: each house form with
# a pump resting at the read. The settled draw is the mean in every one.
_CD_HOUSES = {
    "one zone, no tank": ({}, {}),
    "two zones": ({_ff_const.CONF_TWO_ZONE_MODE: "on"}, {}),
    "hot water with a probe": ({_ff_const.CONF_DHW_ENABLED: True, _ff_const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"},
                              {"sensor.dhw": ("48.0", "°C")}),
    "two zones and hot water": ({_ff_const.CONF_TWO_ZONE_MODE: "on", _ff_const.CONF_DHW_ENABLED: True,
                                 _ff_const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"}, {"sensor.dhw": ("48.0", "°C")}),
    "a heat-energy counter": ({_ff_const.CONF_HEAT_ENERGY_ENTITY: "sensor.heat"},
                              {"sensor.heat": (lambda h: f"{1000.0 + 4.0 * h:.3f}", "kWh")}),
    "a floor-return sensor": ({_ff_const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.ret"}, {"sensor.ret": ("27.0", None)}),
    "a house meter beside the pump's": ({_ff_const.CONF_HOUSE_POWER_ENTITY: "sensor.house"}, {"sensor.house": ("3.0", "kW")}),
}
for _cd_name, (_cd_config, _cd_states) in _CD_HOUSES.items():
    _cd_got = _cd_run(_cd_rests, config=_cd_config, states=_cd_states, asked=1.3)
    R.check(f"matrix, {_cd_name}: the settled draw is the cycle's mean",
            _cd_near(_cd_got.drawn, _cd_minutes(_cd_rests, 2)), f"{_cd_got.drawn}")
_cd_watts = _cd_run(_cd_rests, asked=1.3, unit="W")
R.check("matrix, a meter in W: the mean is in kW", _cd_near(_cd_watts.drawn, _cd_minutes(_cd_rests, 2)), f"{_cd_watts.drawn}")
_cd_none = _cd_run(_cd_rests, asked=1.3, config={_ff_const.CONF_POWER_ENTITY: None})
R.check("matrix, no meter: no draw, no mean and no listener on one",
        _cd_none.drawn == [None, None] and _cd.draw_of(_cd_none.coord).unsub is None, f"{_cd_none.drawn}")
_cd_listening = [a for ids, a in _cd_watts.hass.state_listeners if "sensor.p" in ids]
_cd.attach(_cd_watts.coord, _cd_watts.hass, _cd_watts.coord._ctx._config)
_cd_twice = [a for ids, a in _cd_watts.hass.state_listeners if "sensor.p" in ids]
_cd_watts.coord._release_registrations()
_cd_watts.coord._release_registrations()
_cd_left = [a for ids, a in _cd_watts.hass.state_listeners if "sensor.p" in ids]
R.check("the meter is heard once however often it is attached, and a released entry hears nothing",
        len(_cd_listening) == len(_cd_twice) > 0 and _cd.draw_of(_cd_watts.coord).unsub is None
        and not any("cycle_draw" in a.__module__ for a in _cd_left),
        f"{len(_cd_listening)} {len(_cd_twice)} {[a.__module__ for a in _cd_left]}")

sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
