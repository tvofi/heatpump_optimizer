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
    _R11AR_FOUR,
    _R11AR_IDS,
    _R11AR_T0,
    _r11ar_config,
    _r11ar_coord,
    _r11ar_drive,
    _r11ar_hass,
    _r11ar_n,
    _r11ar_settle,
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

# -- R12-SEAM money: a settled interval books its own prices, month and PV cover ------

from datetime import datetime as _ms_dt, timezone as _ms_tz
from zoneinfo import ZoneInfo as _MsZone

import numpy as _ms_np

from heatpump_optimizer import ledger as _ms_l, pv as _ms_pv, scenario_savings as _ms_ss
from heatpump_optimizer.accuracy import AccuracySample as _MsSample
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _MsCoord

_MS_Z = _MsZone("Europe/Stockholm")


def _ms_at(month, day, hour, minute=0):
    return _ms_dt(2026, month, day, hour, minute, tzinfo=_MS_Z)


def _ms_coord(**extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
           "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", **extra}
    return _MsCoord(FakeHass(), FakeEntry(data=cfg))


def _ms_pending(when, rows=None, **extra):
    spot = rows[0][1] if rows else extra.get("spot_price", 1.0)
    out = {"when": when, "spot_price": spot, "grid_fee": rows[0][2] if rows else 0.25,
           "price": None, "space_power": 1.5, "dhw_power": 0.5, "power": 2.0,
           "space_reason": "cheap_price", "dhw_reason": "dhw_preheat", **extra}
    if rows:
        out["price_steps"] = [r if len(r) == 5 else (*r, extra.get("pv_surplus_kw")) for r in rows]
    return out


def _ms_settle(pending, hours, kw=2.0, coord=None):
    coord = coord or _ms_coord()
    coord._accumulate_energy(_MsSample(when=pending["when"], actual_power_kw=kw), hours, pending)
    return coord


def _ms_line(coord, name, month="2026-01"):
    return coord._ledger.line(month, name)


def _ms_close(a, b):
    return abs(a - b) < 1e-9


R.section("R12: what a kWh costs at a draw (pv.paid_price)")
R.check(
    "full, part and no cover price the covered share at export, either sign of the margin",
    [_ms_pv.paid_price(2.0, 0.5, 2.0, s) for s in (3.0, 1.0, 0.0, None)] == [0.5, 1.25, 2.0, 2.0]
    and _ms_pv.paid_price(-1.0, 0.5, 2.0, 1.0) == -0.25 and _ms_pv.covered_share(0.0, 1.0) == 0.0,
)
_ms_arr = _ms_pv.paid_price(_ms_np.array([2.0, float("nan"), 0.1]), 0.5, _ms_np.array([2.0, 2.0, 0.0]),
                            _ms_np.array([1.0, 0.0, 4.0]))
R.check(
    "it is elementwise, an uncovered price is itself and NaN stays NaN",
    _ms_arr[0] == 1.25 and bool(_ms_np.isnan(_ms_arr[1])) and _ms_arr[2] == 0.1,
    repr(_ms_arr),
)

R.section("R12: an interval is cut at price rows and the month start (ledger.interval_parts)")
_ms_t = _ms_at(1, 10, 10, 50)
_ms_hourly = [(_ms_t, 1.0, 0.2, None), (_ms_at(1, 10, 11), 3.0, 0.2, None)]
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_t, _ms_hourly), 0.5)
R.check(
    "a price step inside the interval weighs each price by its own minutes",
    len(_ms_parts) == 1 and _ms_close(_ms_parts[0].spot, 1.0 / 3 + 3.0 * 2 / 3)
    and _ms_parts[0].fee == 0.2 and _ms_parts[0].hours == 0.5,
    repr(_ms_parts),
)
_ms_q = [(_ms_at(1, 10, 10, m), v, f, None) for m, v, f in ((0, 1.0, 0.1), (15, 2.0, 0.1), (30, 4.0, 0.7))]
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_at(1, 10, 10), _ms_q), 0.75)
R.check(
    "quarter prices and a fee step each fold at their own minutes",
    _ms_close(_ms_parts[0].spot, 7.0 / 3) and _ms_close(_ms_parts[0].fee, 0.3),
    repr(_ms_parts),
)
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_at(1, 31, 23, 52), [(_ms_at(1, 31, 23, 52), 1.0, 0.2, None)]), 0.5)
R.check(
    "23:52 to 00:22 is 8 minutes of January and 22 of February",
    [_ms_l.month_key(p.when) for p in _ms_parts] == ["2026-01", "2026-02"]
    and _ms_close(_ms_parts[0].hours, 8 / 60) and _ms_close(_ms_parts[1].hours, 22 / 60),
    repr(_ms_parts),
)
# Spring forward: 01:45 to 03:15 wall is half an hour, the 03:00 row a quarter hour in.
_ms_dst = [(_ms_at(3, 29, 1, 45), 1.0, 0.0, None), (_ms_at(3, 29, 3), 5.0, 0.0, None)]
_ms_parts = _ms_l.interval_parts(_ms_pending(_ms_at(3, 29, 1, 45), _ms_dst), 0.5)
R.check("the DST night is cut in real minutes", _ms_parts[0].spot == 3.0, repr(_ms_parts))

R.section("R12: the coordinator books what each stretch cost")
_ms_c = _ms_settle(_ms_pending(_ms_t, _ms_hourly), 0.5)
_ms_mean = 1.0 / 3 + 3.0 * 2 / 3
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

R.section("R12: kWh under PV surplus are booked at the export price")
for _ms_spot in (1.0, -1.0):
    for _ms_sur, _ms_share in ((3.0, 1.0), (1.0, 0.5), (0.0, 0.0)):
        _ms_c = _ms_settle(_ms_pending(_ms_t, [(_ms_t, _ms_spot, 0.2, None)], baseline_kw=4.0,
                                       pv_surplus_kw=_ms_sur, pv_export_price=0.5,
                                       space_reason="solar_surplus", dhw_reason="solar_surplus"), 0.5)
        _ms_total = (1 - _ms_share) * (_ms_spot + 0.2) + _ms_share * 0.5
        _ms_lines = sum(_ms_line(_ms_c, n)["sek"] for n in ("spot", "grid_fee"))
        _ms_bought = _ms_c._ledger.metered_energy("2026-01")
        _ms_solar = _ms_line(_ms_c, "reason:solar_surplus")["kwh"]
        _ms_base = 2.0 * ((1 - min(4.0, _ms_sur) / 4) * (_ms_spot + 0.2) + min(4.0, _ms_sur) / 4 * 0.5)
        R.check(
            f"spot {_ms_spot}, surplus {_ms_sur}: cost, lines, contracts, reasons and savings take the cover",
            _ms_close(_ms_c._energy_totals["total_cost"], _ms_total) and _ms_close(_ms_lines, _ms_total)
            and _ms_close(_ms_bought["kwh"], 1.0 - _ms_share)
            and _ms_close(_ms_bought["sek"], (1 - _ms_share) * _ms_spot)
            and _ms_close(_ms_solar, _ms_share)
            and _ms_close(_ms_line(_ms_c, "reason:scheduled")["kwh"], 1.0 - _ms_share)
            and _ms_close(_ms_line(_ms_c, "savings_baseline")["sek"], _ms_base)
            and _ms_close(_ms_line(_ms_c, "savings_actual")["sek"], _ms_total)
            and _ms_close(_ms_c._score_day["sek"], _ms_total - (1 - _ms_share) * 0.2)
            and (_ms_l.SURPLUS_LINE in _ms_c._ledger.months["2026-01"]["lines"]) == bool(_ms_share)
            and _ms_l.SURPLUS_LINE not in _ms_l.billed_total(_ms_c._ledger.month_summary("2026-01"))[1],
            repr((_ms_c._ledger.months["2026-01"]["lines"], _ms_c._energy_totals)),
        )

_ms_led = _ms_l.MonthlyLedger()
_ms_cfg = SimpleNamespace(scenario_savings_enabled=True, scenario_source="template", scenario_template="flat",
                          scenario_flat_price=2.0, scenario_scale=1.0, scenario_offset=0.0, scenario_entity=None)
_ms_keep = _ms_ss.scenario_basis
_ms_ss.scenario_basis = lambda cfg: 1  # input: the basis hash reads a whole EntryConfig
_ms_ss.book_interval(_ms_led, _ms_t, _ms_cfg, {"baseline_kw": 4.0, "scenario_price": 2.0, "grid_fee": 0.0,
                                              "pv_surplus_kw": 2.0, "pv_export_price": 0.5},
                     1.0, 0.5, True, utc_now=_ms_t.astimezone(_ms_tz.utc))
_ms_ss.scenario_basis = _ms_keep
R.check(
    "the scenario rows price their covered kWh at export too",
    _ms_led.line("2026-01", "scenario_baseline")["sek"] == 2.0 * 1.25
    and _ms_led.line("2026-01", "scenario_actual")["sek"] == 1.0 * 0.5,
    repr(_ms_led.months),
)

R.section("R12: the pending snapshot carries the interval's prices and surplus")
_ms_c = _ms_coord(pv_enabled=True, pv_peak_kw=5.0, pv_export_price=0.5, grid_fee_mode="rules",
                  grid_fee_rules="09:55-23:00 = 0.4")
_ms_c._prices = [{"total": 1.0, "starts_at": _ms_at(1, 10, h).isoformat()} for h in (10, 11)]
_ms_c._pv_surplus = (_ms_at(1, 10, 10, 30), _ms_np.array([9.0, 0.7]))
_fh_dt.freeze(_ms_t)
try:
    _ms_c._record_accuracy()
finally:
    _fh_dt.freeze(None)
_ms_snap = _ms_c._pending_prediction
_ms_rows = _ms_snap.get("price_steps") or []
R.check(
    "rows run from now over quarter edges two hours on, fee piecewise, the unpublished hour unknown",
    len(_ms_rows) == 9 and _ms_rows[0][0] == _ms_t and _ms_rows[-1][0] >= _ms_at(1, 10, 12, 45)
    and _ms_rows[0][1] == 1.0 and _ms_close(_ms_rows[0][2], 0.2) and _ms_rows[1][2] == 0.4 and _ms_rows[-1][1] is None,
    repr(_ms_rows),
)
R.check(
    "it holds the surplus of the step containing now and the export price; PV off holds neither",
    ([r[4] for r in _ms_rows[:3]], _ms_snap.get("pv_export_price")) == ([0.7, None, None], 0.5)
    and _ms_pv.step_snapshot([(_ms_t,)], _ms_c._pv_surplus, _ms_pv.PVConfig())["price_steps"][0][1] is None,
    repr(_ms_rows[:3]),
)
_ms_c = _ms_coord()
_ms_c._measured_power = 2.0
_ms_c._pending_prediction = _ms_pending(_ms_t, _ms_hourly, power=4.0, pv_surplus_kw=1.0, pv_export_price=0.0,
                                       predicted_temp=None, outdoor=None)
_fh_dt.freeze(_ms_at(1, 10, 11, 20))
try:
    _ms_c._record_accuracy()
finally:
    _fh_dt.freeze(None)
_ms_smp = _ms_c._accuracy.samples[-1]
R.check(
    "predicted and actual cost take the interval's mean price at each one's own draw",
    _ms_close(_ms_smp.predicted_cost, 4.0 * 0.5 * (_ms_mean + 0.2) * 0.75)
    and _ms_close(_ms_smp.actual_cost, 2.0 * 0.5 * (_ms_mean + 0.2) * 0.5),
    repr((_ms_smp.predicted_cost, _ms_smp.actual_cost)),
)

R.section("R12: the savings row, fuel accounting and receipts")


def _ms_row(baseline_kwh, actual_kwh, names):
    led = _ms_l.MonthlyLedger()
    led.add_savings_settlement(_ms_t, baseline_kw=2.0, actual_kwh=2.0, spot=1.0, dt=1.0)
    for name, kwh in zip(names, (baseline_kwh, actual_kwh)):
        led.add(_ms_t, name, kwh=kwh, sek=kwh)
    led.add(_ms_t, "savings_actual", kwh=8.0, sek=8.0)
    return led


def _ms_below(led):
    return _ms_l.build_savings_row(led, "2026-01", _ms_at(3, 1, 0), baseline_name="ref",
                                   actual_name="used")["below_meter_floor"]


R.check(
    "the meter floor judges the rows the row publishes, not the literal savings lines (#4571)",
    _ms_below(_ms_row(2.0, 8.0, ("ref", "used"))) is True
    and _ms_below(_ms_row(8.0, 8.0, ("ref", "used"))) is False,
)


def _ms_fuel(first, later, wood=True):
    led = _ms_l.MonthlyLedger()
    for i, snap in enumerate((first, later)):
        led.observe_spot_and_settle_savings(_ms_t + timedelta(hours=i), 1.0, {"baseline_kw": 2.0, **snap}, 1.0, 1.0)
    return led.savings_months(_ms_at(3, 1, 0), wood_configured=wood)[0]["savings_sek"]


_ms_wood = {"wood_heated": True, "fuel": {"wood": [1.0, 0.5]}}
R.check("a source added mid-month keeps the month's saving, its fuel charged",
        _ms_fuel({}, _ms_wood) == 1.5, repr(_ms_fuel({}, _ms_wood)))
R.check("a source held all month is charged the same way", _ms_fuel(_ms_wood, _ms_wood) == 1.0)
R.check("unpriced hours still state no saving",
        _ms_fuel({}, {"wood_heated": True, "fuel": {"wood": [1.0, None]}}) is None)
_ms_old = _ms_l.MonthlyLedger()
_ms_old.add(_ms_t, "savings_baseline", kwh=2.0, sek=2.0)
_ms_old.add(_ms_t, "savings_actual", kwh=1.0, sek=1.0)
_ms_old.observe_meta_mean(_ms_t, _ms_l.REFERENCE_BASIS_META, _ms_l.REFERENCE_BASIS)
_ms_old.observe_spot_and_settle_savings(_ms_t, 1.0, {"baseline_kw": 2.0, **_ms_wood}, 1.0, 1.0)
R.check(
    "a month booked before the fuel line still states no saving, also after a reload",
    _ms_l.MonthlyLedger.from_dict(_ms_old.as_dict()).savings_months(
        _ms_at(3, 1, 0), wood_configured=True)[0]["savings_sek"] is None,
)
R.check(
    "solar narrated only for the covered share; unknown cover leaves it whole",
    _ms_l.explain_metered(2.0, 0.0, space_reason="solar_surplus", dhw_reason=None, covered=0.25)
    == [("scheduled", 1.5), ("solar_surplus", 0.5)]
    and _ms_l.explain_metered(2.0, 0.0, space_reason="solar_surplus", dhw_reason=None) == [("solar_surplus", 2.0)],
)
_ms_led = _ms_l.MonthlyLedger()
_ms_led.add(_ms_t, "spot", kwh=1.0, sek=1.0)
_ms_led.add(_ms_t, "reason:cheap_price", kwh=1.0, sek=1.0)
_ms_rep = _ms_l.freeze_month_report(_ms_led, "2026-01", compressor_starts=0, contract_comparison={})
R.check("a frozen receipt's lines hold no reason: key (#4721)",
        list(_ms_rep["lines"]) == ["spot"] and list(_ms_rep["reasons"]) == ["cheap_price"], repr(_ms_rep["lines"]))
_ms_held = {f"{2000 + i // 12}-{i % 12 + 1:02d}": {} for i in range(_ms_l.KEEP_MONTHS)}
_ms_kept, _ms_closed = _ms_l.roll_receipts(_ms_led, _ms_held, "2026-02", lambda month: {"month": month})
R.check("one more closed month keeps KEEP_MONTHS receipts and drops the oldest (#4721)",
        _ms_closed and len(_ms_kept) == _ms_l.KEEP_MONTHS and "2000-01" not in _ms_kept and "2026-01" in _ms_kept)

R.section("R12: the backfilled scenario prices covered kWh as live booking does")
from heatpump_optimizer.entry_config import EntryConfig as _MsEntry
from heatpump_optimizer.grid_fee import GridFeeSchedule as _MsFees

_ms_scen = _MsEntry.from_mapping({"scenario_savings_enabled": True, "scenario_source": "template",
                                  "scenario_template": "flat", "scenario_flat_price": 2.0})
_ms_t0 = _ms_dt(2026, 1, 1, tzinfo=_ms_tz.utc)


def _ms_scen_month(surplus, live):
    led = _ms_l.MonthlyLedger()
    for h in range(4):
        when = _ms_t0 + timedelta(hours=h)
        snap = {"baseline_kw": 4.0, "comfort_kw": 1.0, "grid_fee": 0.0, "scenario_price": 2.0,
                "pv_surplus_kw": surplus, "pv_export_price": 0.6}
        led.observe_spot_and_settle_savings(when, 1.0, snap, 4.0, 1.0)
        if live:
            _ms_ss.book_interval(led, when, _ms_scen, snap, 4.0, 1.0, True, utc_now=_ms_t0)
    return led


def _ms_scen_lines(led):
    return [(led.line("2026-01", n)["kwh"], led.line("2026-01", n)["sek"])
            for n in ("scenario_baseline", "scenario_actual", "scenario_comfort")]


def _ms_backfill(surplus, analytical):
    led = _ms_scen_month(surplus, False)
    coord = _ms_coord()
    after = _ms_dt(2026, 2, 10, tzinfo=_ms_tz.utc)
    if analytical:
        _ms_ss.backfill_analytical(led, _ms_scen, _MsFees.from_config({}), after)
    else:
        ctx = _ms_ss.BackfillContext(_ms_scen, _MsFees.from_config({}), coord._ctx._opt_config, coord._thermal_model)
        hours = [int((_ms_t0 + timedelta(hours=h)).timestamp()) for h in range(4)]
        _ms_ss.backfill_from_hourly(led, ctx, {"actual_kwh": {t: 4.0 for t in hours},
                                               "outdoor_temp": {t: 0.0 for t in hours}},
                                    {"2026-01": after}, after)
    return led


for _ms_analytical in (True, False):
    _ms_live, _ms_back = _ms_scen_lines(_ms_scen_month(2.0, True)), _ms_scen_lines(_ms_backfill(2.0, _ms_analytical))
    R.check(
        f"half cover: the {'analytical' if _ms_analytical else 'hourly'} month equals the live one",
        all(_ms_close(a[0], b[0]) and _ms_close(a[1], b[1]) for a, b in zip(_ms_live, _ms_back))
        and _ms_close(_ms_live[1][1], 16.0 * (0.5 * 2.0 + 0.5 * 0.6)),
        f"live {_ms_live} backfilled {_ms_back}",
    )
    _ms_nopv = _ms_backfill(None, _ms_analytical)
    R.check(
        f"no PV: the {'analytical' if _ms_analytical else 'hourly'} month is its scenario price alone, no memo booked",
        all(_ms_close(sek, 2.0 * kwh) for kwh, sek in _ms_scen_lines(_ms_nopv))
        and not [n for n in _ms_nopv.months["2026-01"]["lines"] if n.endswith("_covered")],
        repr(_ms_nopv.months["2026-01"]["lines"]),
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

R.section("R12: a wholly covered month settles no contract on a float residue")
_ms_c = _ms_coord(contract_fixed_price=1.0)
for _ms_name, _ms_kwh in (("spot", 0.1), ("spot", 0.2), ("surplus_covered", 0.3)):
    _ms_c._ledger.add(_ms_t, _ms_name, kwh=_ms_kwh, sek=_ms_kwh * 0.5)
_ms_c._ledger.observe_meta_mean(_ms_t, "spot_price", 1.0)
_ms_cmp = _ms_c._contract_comparison("2026-01")
R.check(
    "no load profile value and no cheapest contract",
    _ms_cmp["kwh"] == 0.0 and "load_profile_value_per_kwh" not in _ms_cmp and "cheapest" not in _ms_cmp,
    repr(_ms_cmp),
)
R.check(
    "a surplus series with no start gives no surplus",
    _ms_pv.surplus_at((None, _ms_np.array([3.0])), _ms_t, _ms_pv.PVConfig(enabled=True)) is None,
)

R.section("R12 (D12): the settlement's conservation laws over the combination matrix")

from generality_matrix import TWO_ZONE_KEYS as _MX_TWO, generate_covering_array as _mx_pairs
from harness import FakeState as _MxState

from heatpump_optimizer import price_model as _mx_prices

# The full product is 5184 cells (tens of minutes), so it is pruned to the
# repository's pairwise covering array: every pair of levels meets in a cell.
_MX_AXES = {
    "source": ["tibber", "entity"], "fee": ["none", "fixed", "windows", "entity"],
    "pv": ["none", "part", "full"], "house": ["one_unvalved", "one_valved", "two_zone"],
    "water": ["none", "tank", "combi"], "second": ["none", "wood", "hybrid"],
    "meter": ["yes", "no"], "scenario": ["off", "on"], "baseline": ["yes", "no"],
}
_MX_CELLS = _mx_pairs(_MX_AXES)
_MX_T0, _MX_T1 = _ms_dt(2026, 1, 31, 23, 40, tzinfo=_ms_tz.utc), _ms_dt(2026, 2, 1, 0, 25, tzinfo=_ms_tz.utc)


def _mx_config(cell, flat):
    cfg = {"price_source": cell["source"], "price_entity": "sensor.price"}
    if cell["fee"] == "fixed":
        cfg.update(grid_fee_mode="rules", grid_fee_fixed=0.25)
    elif cell["fee"] == "windows":
        cfg.update(grid_fee_mode="rules", grid_fee_fixed=0.2,
                   grid_fee_rules="00:00-24:00 = 0.6" if flat else "00:00-06:00 = 0.6")
    elif cell["fee"] == "entity":
        cfg.update(grid_fee_mode="entity", grid_fee_entity="sensor.fee")
    if cell["pv"] != "none" and not flat:
        cfg.update(pv_enabled=True, pv_peak_kw=15.0, pv_export_price=0.5)
    if cell["house"] == "one_valved":
        cfg.update(mixing_valve_mode="smart_write", two_zone_mode="off")
    elif cell["house"] == "two_zone":
        cfg.update(_MX_TWO, two_zone_mode="on")
    cfg["dhw_enabled"] = cell["water"] != "none"
    if cell["water"] == "combi":
        cfg.update(dhw_combi_tank_enabled=True, dhw_combi_tank_type="custom")
    if cell["second"] == "wood":
        cfg.update(wood_furnace_enabled=True, wood_price_sek_m3=900.0, external_heat_detection_enabled=True)
    elif cell["second"] == "hybrid":
        cfg.update(hybrid_source_enabled=True, hybrid_source_cost=0.6)
    if cell["meter"] == "yes":
        cfg["heat_pump_power_entity"] = "sensor.hp_power"
    if cell["scenario"] == "on":
        cfg.update(scenario_savings_enabled=True, scenario_source="template", scenario_template="flat",
                   scenario_flat_price=2.0)
    return cfg


def _mx_published(source, t0, t1, p0, p1):
    rows = [(t0, p0), (t1, p1)]
    if source == "tibber":
        return _mx_prices.prices_from_tibber_payload({"data": {"viewer": {"homes": [{"currentSubscription": {
            "priceInfo": {"today": [{"total": v, "startsAt": t.isoformat()} for t, v in rows]}}}]}}})
    return _mx_prices.prices_from_entity_attributes(
        {"unit_of_measurement": "SEK/kWh", "raw_today": [{"start": t.isoformat(), "value": v} for t, v in rows]})


def _mx_coord(cell, flat):
    coord = _ms_coord(**_mx_config(cell, flat))
    coord.hass.states.set("sensor.fee", _MxState("0.3", attributes={"unit_of_measurement": "SEK/kWh"}))
    t0 = _MX_T0.replace(minute=0) if not flat else _ms_dt(2026, 1, 10, 10, tzinfo=_ms_tz.utc)
    coord._prices = _mx_published(cell["source"], t0, t0 + timedelta(hours=1), 1.0, 1.0 if flat else 2.0)
    if cell["pv"] != "none" and not flat:
        coord._pv_surplus = (_MX_T0.replace(minute=30), _ms_np.full(16, 0.8 if cell["pv"] == "part" else 10.0))
    coord._current_action = {"power": 1.5, "dhw_power": 0.0 if cell["water"] == "none" else 0.5,
                             "space_reason": "cheap_price", "dhw_reason": "dhw_preheat",
                             "baseline_kw": 3.0 if cell["baseline"] == "yes" else None}
    return coord


def _mx_drive(coord, cell, t0, t1, one_row=False):
    """Capture at ``t0`` and settle at ``t1``, both through ``_record_accuracy``."""
    coord._measured_power = None
    _fh_dt.freeze(t0)
    try:
        coord._record_accuracy()
        if one_row:
            coord._pending_prediction = {k: v for k, v in coord._pending_prediction.items() if k != "price_steps"}
        coord._measured_power = 2.4 if cell["meter"] == "yes" else None
        _fh_dt.freeze(t1)
        coord._record_accuracy()
    finally:
        _fh_dt.freeze(None)
    return coord


def _mx_broken(coord, cell):
    """The conservation laws ``coord``'s production totals break, by name."""
    broken, totals = [], coord._energy_totals
    months = {m: coord._ledger.months.get(m, {}).get("lines", {}) for m in ("2026-01", "2026-02")}

    def total(names, key, lines):
        return sum(lines.get(n, {}).get(key, 0.0) for n in names)

    def law(name, a, b):
        if abs(a - b) > 1e-9:
            broken.append((name, a, b))

    drawn_kw = 2.4 if cell["meter"] == "yes" else 1.5 + (0.0 if cell["water"] == "none" else 0.5)
    law("kWh", totals["total_energy_kwh"], drawn_kw * 0.75)
    law("channels kWh", totals["space_energy_kwh"] + totals["dhw_energy_kwh"], totals["total_energy_kwh"])
    law("channels cost", totals["space_cost"] + totals["dhw_cost"], totals["total_cost"])
    law("month costs", sum(total(("dhw", "space"), "sek", lines) for lines in months.values()), totals["total_cost"])
    for (month, lines), minutes in zip(months.items(), (20, 25)):
        law(f"{month} share", total(("dhw", "space"), "kwh", lines), drawn_kw * minutes / 60)
        law(f"{month} bill", total(_ms_l.BILLED_LINES, "sek", lines), total(("dhw", "space"), "sek", lines))
        reasons = [n for n in lines if n.startswith("reason:")]
        law(f"{month} reason kWh", total(reasons, "kwh", lines), total(("spot",), "kwh", lines))
        law(f"{month} reason sek", total(reasons, "sek", lines), total(("spot",), "sek", lines))
        if ("grid_fee" in lines) != (cell["fee"] != "none" and cell["pv"] != "full"):
            broken.append((f"{month} fee line", sorted(lines)))
        if ("surplus_covered" in lines) != (cell["pv"] != "none"):
            broken.append((f"{month} surplus memo", sorted(lines)))
        if cell["pv"] == "none":  # each month at its own price and fee: the cell did cross both steps
            price, fees = (1.0, 0.2) if month == "2026-01" else (2.0, 0.8)
            fee = {"none": 0.0, "fixed": 0.25, "windows": fees, "entity": 0.3}[cell["fee"]]
            law(f"{month} price", total(("spot",), "sek", lines), price * total(("spot",), "kwh", lines))
            law(f"{month} fee", total(("grid_fee",), "sek", lines), fee * total(("spot",), "kwh", lines))
        for name in ("savings_baseline", "savings_actual"):
            if (name in lines) != (cell["baseline"] == "yes"):
                broken.append((f"{month} {name}", sorted(lines)))
    return broken


_mx_bad, _mx_null, _mx_planted = [], [], []
for _mx_cell in _MX_CELLS:
    _mx_c = _mx_drive(_mx_coord(_mx_cell, False), _mx_cell, _MX_T0, _MX_T1)
    if _mx_found := _mx_broken(_mx_c, _mx_cell):
        _mx_bad.append((_mx_cell, _mx_found))
    if _mx_cell["fee"] != "none" and _mx_cell["pv"] != "full" and not _mx_planted:
        for _mx_month in _mx_c._ledger.months.values():
            _mx_month["lines"].pop("grid_fee", None)
        _mx_planted = _mx_broken(_mx_c, _mx_cell)
    _mx_at = _ms_dt(2026, 1, 10, 10, 0, tzinfo=_ms_tz.utc)
    _mx_a, _mx_b = (_mx_drive(_mx_coord(_mx_cell, True), _mx_cell, _mx_at, _mx_at + timedelta(minutes=45), one)
                    for one in (False, True))
    if (_mx_a._ledger.months != _mx_b._ledger.months or _mx_a._energy_totals != _mx_b._energy_totals
            or not _mx_a._energy_totals["total_cost"]):
        _mx_null.append((_mx_cell, _mx_a._ledger.months, _mx_b._ledger.months))
R.check(
    f"matrix: {len(_MX_CELLS)} pairwise cells keep kWh, cost, bill, reason, month-share and savings laws",
    not _mx_bad, f"{len(_mx_bad)} broken, first {_mx_bad[:1]}",
)
R.check(
    "matrix null control: flat price and fee, no PV, one month book what a one-row pending books, bit for bit",
    not _mx_null, f"{len(_mx_null)} differ, first {_mx_null[:1]}",
)
R.check(
    "matrix planted fault: a cell whose fee lines are dropped breaks the bill law",
    any(name.endswith("bill") for name, *_ in _mx_planted), repr(_mx_planted),
)

sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
