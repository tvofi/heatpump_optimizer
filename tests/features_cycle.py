"""Feature checks of the cycle seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).

    PYTHONPATH=tests/hastub python tests/features_cycle.py

The frozen feature script takes no new span and no new line
(dev/audit/harnesses/features_freeze.py). A span naming no production module
outside ``const``, ``coordinator`` and the package ``__init__`` has the cycle
seam as its home, and runs here, in its own process.

The first span is D1-s1-02 (R11-REINTAKE-test-barriers): the harness's entry
lifecycle (``harness.ha_setup_entry``, ``harness.ha_unload_entry``) runs the
``async_on_unload`` callbacks in Home Assistant's order.

The second is R9-P3's source census: one floor per thermal parameter, in every
spelling a floor takes (#4567). It parses the package's files and imports none.
"""
from __future__ import annotations

import ast as _r9p3_ast
import asyncio as _asyncio
import sys
from datetime import timedelta
from pathlib import Path as _R9P3Path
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

R.section("R9-P3: one floor per thermal parameter, read off the package source")

# Class P3 (a capacity floor or divisor applied inconsistently across sibling
# formulas) recurred in seven of nine audit rounds. Each fix enumerated its
# siblings with a rule keyed on its own instance's text, such as a grep for
# max(...thermal_mass...) or a humidity keyword. That rule lived in the pull
# request's body, so a sibling of another spelling was in none: round 9's on/off
# power_normalized (four inline copies of one floored range, one unclipped)
# and the halved two-zone floor price. This is arm (a), over the source; arm (b),
# over the behaviour, is in tests/features.py.
#
# (a) Every positive floor max(E, c) on a ThermalParameters quantity lives in
# ONE function, with one constant, and nothing divides by E raw. E is resolved
# through single-assignment locals and cut to attribute leaves, so `p_range`
# in one method and `p_max - p_min` in another are the same key. This encodes
# a design choice (fixer.md step 11): a floor two sites need is a helper, not
# two copies, because two copies are how one of them loses its clip.


def _r9p3_const(n, consts=None):
    if isinstance(n, _r9p3_ast.Constant) and isinstance(n.value, (int, float)) \
            and not isinstance(n.value, bool):
        return float(n.value)
    if isinstance(n, _r9p3_ast.UnaryOp) and isinstance(n.op, _r9p3_ast.USub):
        v = _r9p3_const(n.operand, consts)
        return -v if isinstance(v, float) else None
    if isinstance(n, _r9p3_ast.Name):
        if consts and n.id in consts:
            return consts[n.id]
        if n.id.isupper():
            return n.id
    return None


def _r9p3_np_call(func, attr):
    return (isinstance(func, _r9p3_ast.Attribute) and func.attr == attr
            and isinstance(func.value, _r9p3_ast.Name) and func.value.id in ("np", "numpy"))


def _r9p3_max_args(n):
    """What ``n`` is the largest of: ``max``, ``np.maximum``, or the conditional
    expression that yields the larger side of its own comparison; else None."""
    if isinstance(n, _r9p3_ast.Call) and not n.keywords and (
            isinstance(n.func, _r9p3_ast.Name) and n.func.id == "max"
            or _r9p3_np_call(n.func, "maximum")):
        return n.args
    if (isinstance(n, _r9p3_ast.IfExp) and isinstance(n.test, _r9p3_ast.Compare)
            and len(n.test.ops) == 1):
        sides = [n.test.left, n.test.comparators[0]]
        larger_first = {_r9p3_ast.Gt: sides, _r9p3_ast.GtE: sides,
                        _r9p3_ast.Lt: sides[::-1], _r9p3_ast.LtE: sides[::-1]}.get(type(n.test.ops[0]), [])
        if [_r9p3_ast.unparse(x) for x in larger_first] == [
                _r9p3_ast.unparse(n.body), _r9p3_ast.unparse(n.orelse)]:
            return sides
    return None


def _r9p3_floor(n, consts=None):
    """(E, c) for a positive floor on E (max, np.maximum, np.clip lower, IfExp), else None."""
    def is_pos(v):
        return v is not None and (isinstance(v, str) or v > 0)

    args = _r9p3_max_args(n)
    if args is not None:
        vals = [_r9p3_const(a, consts) for a in args]
        pos = [v for v in vals if is_pos(v)]
        non_c = [a for a, v in zip(args, vals) if v is None]
        if pos and len(non_c) == 1:
            strs = [v for v in pos if isinstance(v, str)]
            return non_c[0], strs[0] if strs else max(pos)
    elif isinstance(n, _r9p3_ast.Call) and _r9p3_np_call(n.func, "clip") and n.args:
        lo = (n.args[1] if len(n.args) >= 2
              else next((k.value for k in n.keywords if k.arg == "a_min"), None))
        cv = _r9p3_const(lo, consts)
        if is_pos(cv) and _r9p3_const(n.args[0], consts) is None:
            return n.args[0], cv
    return None


class _R9P3Resolve(_r9p3_ast.NodeTransformer):
    def __init__(self, alias, depth=0):
        self.alias, self.depth = alias, depth

    def visit_Attribute(self, n):
        return _r9p3_ast.Name(id=n.attr, ctx=_r9p3_ast.Load())

    def visit_Name(self, n):
        if n.id in self.alias and self.depth < 4:
            return _R9P3Resolve(self.alias, self.depth + 1).visit(
                _r9p3_ast.parse(_r9p3_ast.unparse(self.alias[n.id]), mode="eval").body
            )
        return n

    def visit_Call(self, n):
        if isinstance(n.func, _r9p3_ast.Name) and n.func.id in ("float", "int") \
                and len(n.args) == 1 and not n.keywords:
            return self.visit(n.args[0])
        return self.generic_visit(n)

    def visit_BinOp(self, n):
        # A commutative product or sum keys alike in either operand order:
        # coordinator._observe_compressor_start floored `0.5 * min_power`
        # beside the owner's `min_power * 0.5`, and the unsorted key read
        # them as two quantities (the fourth on-threshold copy, P2 RCA).
        n = self.generic_visit(n)
        if isinstance(n.op, (_r9p3_ast.Mult, _r9p3_ast.Add)):
            a, b = sorted((n.left, n.right), key=_r9p3_ast.unparse)
            n.left, n.right = a, b
        return n


def _r9p3_groups(sources: dict[str, str]) -> dict:
    """{key: (kinds, floors, raw divisors)} for every inconsistently floored key."""
    fields: set = set()
    for node in _r9p3_ast.walk(_r9p3_ast.parse(sources["thermal_model"])):
        if isinstance(node, _r9p3_ast.ClassDef) and node.name == "ThermalParameters":
            for b in node.body:
                if isinstance(b, _r9p3_ast.AnnAssign) and isinstance(b.target, _r9p3_ast.Name):
                    fields.add(b.target.id)
                elif isinstance(b, _r9p3_ast.FunctionDef) and any(
                    isinstance(d, _r9p3_ast.Name) and d.id == "property"
                    for d in b.decorator_list
                ):
                    fields.add(b.name)
    floored: dict = {}
    raw: dict = {}
    for mod, src in sources.items():
        tree = _r9p3_ast.parse(src)
        mod_assigns: dict = {}
        for st in tree.body:
            if isinstance(st, _r9p3_ast.Assign) and len(st.targets) == 1 \
                    and isinstance(st.targets[0], _r9p3_ast.Name):
                mod_assigns.setdefault(st.targets[0].id, []).append(st.value)
            elif isinstance(getattr(st, "target", None), _r9p3_ast.Name) and isinstance(
                st, (_r9p3_ast.AugAssign, _r9p3_ast.AnnAssign)
            ):
                val = st.value if isinstance(st, _r9p3_ast.AnnAssign) else None
                mod_assigns.setdefault(st.target.id, []).append(val)
        mod_consts = {}
        for k, vals in mod_assigns.items():
            if len(vals) == 1 and vals[0] is not None:
                cv = _r9p3_const(vals[0])
                if isinstance(cv, float):
                    mod_consts[k] = cv
        for fn in _r9p3_ast.walk(tree):
            if not isinstance(fn, (_r9p3_ast.FunctionDef, _r9p3_ast.AsyncFunctionDef)):
                continue
            assigns: dict = {}
            const_assigns: dict = {}
            for n in _r9p3_ast.walk(fn):
                if isinstance(n, _r9p3_ast.Assign) and len(n.targets) == 1 \
                        and isinstance(n.targets[0], _r9p3_ast.Name):
                    # a constant fallback (`if C < eps: C = 0.04`) leaves C
                    # the quantity it was read as
                    name_id = n.targets[0].id
                    cv = _r9p3_const(n.value, mod_consts)
                    if cv is None:
                        assigns.setdefault(name_id, []).append(n.value)
                        const_assigns.setdefault(name_id, []).append(None)
                    else:
                        const_assigns.setdefault(name_id, []).append(cv)
                elif isinstance(getattr(n, "target", None), _r9p3_ast.Name) and isinstance(
                    n, (_r9p3_ast.AugAssign, _r9p3_ast.AnnAssign, _r9p3_ast.For, _r9p3_ast.NamedExpr)
                ):
                    name_id = n.target.id
                    assigns.setdefault(name_id, []).append(None)
                    cv = (_r9p3_const(n.value, mod_consts)
                          if isinstance(n, _r9p3_ast.AnnAssign) and n.value is not None else None)
                    const_assigns.setdefault(name_id, []).append(cv)
            consts = dict(mod_consts)
            for k, vals in const_assigns.items():
                if len(vals) == 1 and isinstance(vals[0], float):
                    consts[k] = vals[0]
                else:
                    consts.pop(k, None)
            alias = {
                k: v[0] for k, v in assigns.items()
                if len(v) == 1 and v[0] is not None
                and k not in {x.id for x in _r9p3_ast.walk(v[0]) if isinstance(x, _r9p3_ast.Name)}
            }

            def key(e, alias=alias):
                r = _R9P3Resolve(alias).visit(
                    _r9p3_ast.parse(_r9p3_ast.unparse(e), mode="eval").body
                )
                names = {x.id for x in _r9p3_ast.walk(r) if isinstance(x, _r9p3_ast.Name)}
                if names & fields and all(x in fields or x.isupper() for x in names):
                    return _r9p3_ast.unparse(r)
                return None  # a local or a non-parameter quantity: out of class

            where = f"{mod}.{fn.name}"
            for n in _r9p3_ast.walk(fn):
                f = _r9p3_floor(n, consts)
                if f and key(f[0]):
                    floored.setdefault(key(f[0]), []).append((str(f[1]), where))
                if isinstance(n, _r9p3_ast.BinOp) and isinstance(
                    n.op, (_r9p3_ast.Div, _r9p3_ast.FloorDiv)
                ):
                    d = n.right
                    if _r9p3_floor(d, consts) or _r9p3_const(d, consts) is not None or _r9p3_floor(
                        _R9P3Resolve(alias).visit(
                            _r9p3_ast.parse(_r9p3_ast.unparse(d), mode="eval").body
                        ),
                        consts,
                    ):
                        continue
                    if key(d):
                        raw.setdefault(key(d), []).append(where)
    out = {}
    for k, fl in floored.items():
        kinds = [
            kind for kind, hit in (
                ("two constants", len({c for c, _ in fl}) > 1),
                ("floored in two functions", len({w for _, w in fl}) > 1),
                ("divided raw beside its floor", bool(raw.get(k))),
            ) if hit
        ]
        if kinds:
            out[k] = (kinds, sorted({w for _, w in fl}), sorted(set(raw.get(k, []))))
    return out


_r9p3_dir = _R9P3Path(__file__).resolve().parents[1] / "custom_components" / "heatpump_optimizer"
_r9p3_src = {p.stem: p.read_text(encoding="utf-8") for p in sorted(_r9p3_dir.glob("*.py"))}
_r9p3_open = _r9p3_groups(_r9p3_src)
R.check(
    "R9-P3: every floor on a thermal parameter lives in one function with one "
    "constant, and nothing divides by that parameter raw",
    not _r9p3_open and len(_r9p3_src) > 30,
    f"{len(_r9p3_src)} modules; " + "; ".join(
        f"{k}: {', '.join(v[0])} (floored {v[1]}, raw {v[2]})"
        for k, v in sorted(_r9p3_open.items())
    ),
)
_r9p3_probe = {
    "thermal_model": "class ThermalParameters:\n    cap_a: float = 1.0\n    cap_b: float = 1.0\n",
    "one": "def f(p, q):\n    c = max(p.cap_a, 0.01)\n    return q / c\n",
    "two": (
        "def g(p, q):\n    r = p.cap_a - p.cap_b\n    return q / max(r, 0.1)\n"
        "def h(p, q):\n    return q / max(p.cap_a - p.cap_b, 0.1)\n"
        "def k(p, q):\n    return q / p.cap_a + q / max(p.cap_a, 0.02) + q / max(q, 0.5)\n"
    ),
    "three": (
        "def m(p):\n    return max(0.1, 0.5 * p.cap_b)\n"
        "def n(p):\n    return max(0.1, float(p.cap_b) * 0.5)\n"
    ),
}
R.check(
    "R9-P3: and the rule keys a range spelt two ways alike, a product in "
    "either operand order alike, a floor through a local, a second constant "
    "and a raw divisor, and passes a local's floor",
    {k: v[0] for k, v in _r9p3_groups(_r9p3_probe).items()} == {
        "cap_a": ["two constants", "floored in two functions", "divided raw beside its floor"],
        "cap_a - cap_b": ["floored in two functions"],
        "0.5 * cap_b": ["floored in two functions"],
    },
    f"{_r9p3_groups(_r9p3_probe)}",
)
_r9p3_spellings = {
    "max(E, 0.5)": ("", "max(params.cop_nominal, 0.5)"),
    "max(0.5, E)": ("", "max(0.5, params.cop_nominal)"),
    "np.maximum(E, 0.5)": ("", "float(np.maximum(params.cop_nominal, 0.5))"),
    "numpy.maximum(E, 0.5)": ("", "numpy.maximum(params.cop_nominal, 0.5)"),
    "max(E, 2)": ("", "max(params.cop_nominal, 2)"),
    "max(E, COP_MIN)": ("", "max(params.cop_nominal, COP_MIN)"),
    "max(E, COP_MIN, 0.5)": ("", "max(params.cop_nominal, COP_MIN, 0.5)"),
    "max(E, 0.5, 0.0)": ("", "max(params.cop_nominal, 0.5, 0.0)"),
    # a conditional expression: each comparison, the constant on either side
    **{f"IfExp {left} {op} {right}": ("", f"({left} if {left} {op} {right} else {right})" if op[0] == ">"
                                      else f"({right} if {left} {op} {right} else {left})")
       for left, right in (("params.cop_nominal", "0.5"), ("0.5", "params.cop_nominal"))
       for op in (">", ">=", "<", "<=")},
    "local_floor": ("    _cop_floor = 0.5\n", "max(params.cop_nominal, _cop_floor)"),
    "np.clip_pos": ("", "float(np.clip(params.cop_nominal, 0.5, None))"),
    "np.clip_kw": ("", "float(np.clip(params.cop_nominal, a_min=0.5, a_max=None))"),
    "local_annotated": ("    _cop_floor: float = 0.5\n", "max(params.cop_nominal, _cop_floor)"),
    "mod_const_lc": ("cop_min = 0.5\n", "max(params.cop_nominal, cop_min)"),
    "mod_const_annotated": ("cop_min: float = 0.5\n", "max(params.cop_nominal, cop_min)"),
}
_r9p3_missed = []
for _sp_name, (_sp_pre, _sp_expr) in _r9p3_spellings.items():
    _sp_src = {
        "thermal_model": "class ThermalParameters:\n    cop_nominal: float = 3.0\n"
                         "def owner(p):\n    return max(p.cop_nominal, 1.0)\n",
        "plant": (
            (_sp_pre if _sp_name.startswith("mod_const") else "")
            + "def f(params):\n"
            + ("" if _sp_name.startswith("mod_const") else _sp_pre)
            + f"    return {_sp_expr}\n"
        ),
    }
    if "cop_nominal" not in _r9p3_groups(_sp_src):
        _r9p3_missed.append(_sp_name)
_r9p3_null_src = {
    "thermal_model": "class ThermalParameters:\n    cop_nominal: float = 3.0\n"
                     "def owner(p):\n    return max(p.cop_nominal, 1.0)\n",
    "ok": "def f(params, target):\n    return (max(params.cop_nominal, 0.0), "
          "np.clip(params.cop_nominal, None, 5.0), max(params.cop_nominal, target), "
          "np.clip(), np.minimum(params.cop_nominal, 0.5), other.maximum(params.cop_nominal, 0.5), "
          "params.np.clip(params.cop_nominal, 0.5), max(params.cop_nominal, target, 0.5), "
          "max(params.cop_nominal, 0.5, key=abs), np.maximum(params.cop_nominal, 0.5, where=target), "
          "params.cop_nominal if params.cop_nominal > 0.5 > target else 0.5, "
          "0.5 if params.cop_nominal > 0.5 else params.cop_nominal, "
          "params.cop_nominal if params.cop_nominal < 0.5 else 0.5, "
          "params.cop_nominal if params.cop_nominal > 0.5 else target, "
          "target if params.cop_nominal > 0.5 else 0.5, "
          "params.cop_nominal if params.cop_nominal > 0.0 else 0.0, "
          "params.cop_nominal if params.cop_nominal != 0.5 else 0.5)\n",
    # a name bound twice, in a function or at module level, is no constant
    "rebound": "lo = 0.5\nlo = pick()\nhi = 0.5\nhi += pick()\n"
               "def f(params):\n    return max(params.cop_nominal, lo), max(params.cop_nominal, hi)\n"
               "def g(params, target):\n    c = 0.5\n    c = target\n    return max(params.cop_nominal, c)\n"
               "def h(params, target):\n    c = 0.5\n    c += target\n    return max(params.cop_nominal, c)\n",
}
R.check(
    "R9-P3: every floor spelling (np.maximum, np.clip, n-ary max, IfExp, local/module const) "
    "is keyed while non-positive, upper-only clip, dynamic targets, and calls that floor nothing pass",
    not _r9p3_missed and not _r9p3_groups(_r9p3_null_src),
    f"missed={_r9p3_missed} null={_r9p3_groups(_r9p3_null_src)}",
)

# The named exception: optimizer._power_fraction normalises by the modulation
# band and BRANCHES on a band under _MIN_MODULATION_BAND_KW instead of flooring
# it, because a floored band is D12-s2-03 itself (a fixed-speed pump read a
# full-power step as 0). Arm (a) keys neither a branch nor a tuple-assigned
# local, so it cannot see this helper; this check pins the shape instead, and
# a plain max(band, 0.1) put back in the helper is its control.
_r9p3_pf = next(
    n for n in _r9p3_ast.walk(_r9p3_ast.parse(_r9p3_src["optimizer"]))
    if isinstance(n, _r9p3_ast.FunctionDef) and n.name == "_power_fraction"
)
_r9p3_pf_floors = [
    _r9p3_ast.unparse(f[0]) for f in map(_r9p3_floor, _r9p3_ast.walk(_r9p3_pf)) if f
]
_r9p3_pf_branch = any(
    isinstance(n, _r9p3_ast.Compare)
    and "_MIN_MODULATION_BAND_KW" in _r9p3_ast.unparse(n)
    for n in _r9p3_ast.walk(_r9p3_pf)
)
R.check(
    "R9-P3: the power-fraction helper is the named exception -- it branches "
    "on a sub-floor band and floors nothing",
    _r9p3_pf_branch and not _r9p3_pf_floors,
    f"branch={_r9p3_pf_branch}, floors={_r9p3_pf_floors}",
)

sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
