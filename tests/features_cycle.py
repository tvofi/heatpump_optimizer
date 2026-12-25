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

R.section("Batch D: what the coordinator carries, learns and settles over one interval")

from dataclasses import replace as _br_replace

import numpy as _br_np

from heatpump_optimizer import const as _br_const
from heatpump_optimizer import coordinator as _br_co
from plants import (  # the shared fixture plants, not local copies
    _BrSwap, _br_answer, _br_at_noon, _br_coord, _br_min, _br_rads, _br_slab, _br_start, _br_tables, _br_two)

_br_table = _br_tables(R)
_bb_floors = _br_replace(_br_two, mixing_valve_mode="manual", buffer_tank_volume=750.0)
_bb_groups = _br_replace(_br_two, two_zone_enabled=False, mixing_valve_mode="manual", buffer_tank_volume=750.0, zone_groups=(
    _br_replace(_br_slab, sensor_entity="sensor.s", rooms=("climate.a", "climate.b")), _br_replace(_br_rads, sensor_entity="sensor.r", rooms=("climate.c", "sensor.d"))))
_bb_air = _br_replace(_br_start, zone_temperatures=(21.0, 19.0), zone_slab_temperatures=(26.0, 19.0))


def _bb_nine(value):
    return round(float(value), 9)


_bb_co = _br_co.HeatPumpOptimizerCoordinator
_bb_ns = SimpleNamespace
from plants import _bb_later

# One interval, closed and carried.
def _bb_closed(groups=False, floors=False, sensor=None, closed=True, spaced=True, opened=True):
    """What the learners get of an interval, the baseline left behind and how many replays it took."""
    replays = []
    span = _br_co.FabricInterval("opening", _br_min(-30), _br_min(0), 0.5, 1.0)

    async def replay(_coord, _interval, *_args):
        replays.append(1)
        return "replayed"

    coord = _bb_ns(_last_house_sample="opening" if opened else None, _last_house_sample_time=_br_min(-30), _thermal_model=None,
                   _current_weather=lambda: (0.0, 0.0), _ctx=_bb_ns(
                       _thermal_params=_bb_ns(nzone_active=groups, two_zone_enabled=floors), _current_state="now",
                       _config=_bb_ns(lower_floor_temp_entity=sensor)))

    def close():
        coord._last_house_sample = "now"
        return span if closed else None

    coord._close_fabric_interval = close
    with _BrSwap(_br_co, _space_interval=lambda *_args, **_kw: span if spaced else None, _replay_fabric=replay, _replay_interval=replay,
                 _interval_measured_heat_kw=lambda _coord: None, learner_room_unread=lambda _config: None,
                 opening_lower_interval=lambda interval, *_args: interval, carried_lower_zone=lambda now, _opening, end, _model: (now, end)), \
            _BrSwap(_br_co.zone_learning, watch_of=lambda *_args: _bb_ns(read=()), carried=lambda _params, now, end, _read: (now, end)):
        got = _br_at_noon(lambda: _br_co._closed_carrying_lower_zone(coord))
    return got if got is None else (got.dt_h, got.replayed), coord._last_house_sample, len(replays)


_br_table("a house of groups carries every interval's replay and hands it to the learners; a floor without a sensor is carried through a closed one",
          lambda case: _bb_closed(**case),
          (({"groups": True},), ((0.5, "replayed"), ("now", "replayed"), 1)), (({"groups": True, "closed": False},), (None, ("now", "replayed"), 1)),
          (({"groups": True, "closed": False, "spaced": False},), (None, ("now", None), 0)),
          (({"floors": True},), ((0.5, None), ("now", "replayed"), 1)), (({"floors": True, "closed": False},), (None, ("now", None), 0)),
          (({"floors": True, "sensor": "sensor.l"},), ((0.5, None), "now", 0)), (({"floors": True, "opened": False},), ((0.5, None), "now", 0)),
          (({},), ((0.5, None), "now", 0)))


def _bb_space_kw(metered, planned):
    """The power an interval counts for the rooms, 2 kW asked for half of it."""
    coord = _bb_ns(_pump_signals=_bb_ns(space_heat=None, mode_observed=None, electric_heat=_bb_ns(resistive_heat=False)), _measured_power=None,
                   _commanded_split=lambda: (2.0, 0.0), _accuracy=_bb_ns(draw=None), _immersion_active=False,
                   _ctx=_bb_ns(_thermal_params=_bb_ns(dhw_store=_bb_ns(capacity_kwh_per_c=None))))
    meter = _bb_ns(slab_space_split=lambda *_args: _bb_ns(space=2.0, dhw=0.0, served=0.5))
    with _BrSwap(_br_co, _longest_h=lambda _coord: 1.5), _BrSwap(_br_co.heat_energy, meter_of=lambda _coord: meter), \
            _BrSwap(_br_co.draw_range, space_draw_kw=lambda *_args, **_kw: metered):
        got = _br_at_noon(lambda: _br_co._space_interval(coord, "opening", _br_min(-30), planned=planned))
    return None if got is None else got.power


_br_table("an interval counts the metered draw where there is one, the plan's share only where one may stand in, else nothing",
          _bb_space_kw, ((1.5, True), 1.5), ((None, True), 1.0), ((1.5, False), 1.5), ((None, False), None))


def _bb_slab(params, lower=None):
    """The slab after half an hour that warms it to half a degree over the lower zone it opened at."""
    coord = _br_coord("bb_slab", _last_house_sample=_bb_air)
    coord._ctx = _br_replace(coord._ctx, _thermal_params=params)
    closed = None if lower is None else _bb_ns(state=_bb_ns(lower_floor_temperature=lower))

    async def replay(_coord, since, *_args):
        return _bb_ns(slab_temperature=since.state.lower_floor_temperature + since.dt_h)

    with _BrSwap(_br_co, _replay_interval=replay, _open_loop_plan_value=lambda *_args: "the plan's",
                 _space_interval=lambda _coord, opening, at: _br_co.FabricInterval(opening, at, _br_min(0), 0.5, 1.0)):
        return _br_at_noon(lambda: _br_co._propagated_slab(
            coord, _br_replace(_br_start, lower_floor_temperature=19.0), _br_min(-30), closed))


_br_table("the slab opens at the lower zone the closed interval did, at its own without one, and is the carried one in a house of groups",
          _bb_slab, ((_bb_floors, 17.0), 17.5), ((_bb_floors,), 19.5), ((_bb_groups, 17.0), 26.0))


def _bb_fabric_replay(held):
    with _BrSwap(_br_co, _async_earn_heat_basis=_bb_later(None), _replay_interval=_bb_later("replayed")):
        return _br_at_noon(lambda: _br_co._replay_fabric(None, _bb_ns(replayed=held), None, "x"))


_br_table("a learner reads the replay the carry already made, and has one made only where there is none",
          _bb_fabric_replay, (("carried",), "carried"), ((None,), "replayed"))


# The house's own loss.
def _bb_residual(outdoor=0.0, params=_bb_floors, read=(), air=21.5):
    """The residuals one interval of a house replayed to 21 °C told the window detector."""
    told = []
    began = _br_replace(_br_start, room_temperature=20.0, upper_floor_temperature=20.0, zone_temperatures=(20.0, 20.0), outdoor_temperature=outdoor)
    ended = lambda t: _br_replace(began, room_temperature=t, upper_floor_temperature=t, zone_temperatures=(t, 5.0))
    house = _bb_ns(_ctx=_bb_ns(_current_state=_br_replace(ended(air), room_temperature=99.0 if read else air), _thermal_params=params, _config=None),
                   _learning_frozen=lambda *_args, **_kw: None, _commanded_split=lambda: None,
                   _vent_cusum=_bb_ns(update=lambda _now, residual, _drivers: told.append(_bb_nine(residual))))
    span = _br_co.FabricInterval(began, _br_min(-30), _br_min(0), 0.5, 1.0)
    with _BrSwap(_br_co, learner_room_unread=lambda *_args: None, _space_evidence=lambda *_args, **_kw: None,
                 _replay_gate=lambda *_args: (None, True, None, False), _replay_fabric=_bb_later(ended(21.0))), \
            _BrSwap(_br_co.rooms, whole_since=lambda *_args: None), \
            _BrSwap(_br_co.zone_learning, watch_of=lambda *_args: _bb_ns(over=lambda *_span: ((), read))):
        return _br_at_noon(lambda: _bb_co._async_learn_house_heat_loss(house, span)), told


_br_table("the house's loss is read from six degrees over the outdoor air on, in the groups whose thermometers read, and not at all where none did",
          lambda case: _bb_residual(**case),
          (({},), (True, [0.5])), (({"outdoor": 14.0},), (True, [0.5])), (({"outdoor": 14.1},), (True, [])),
          (({"params": _bb_groups, "read": (True, False)},), (True, [0.5])), (({"params": _bb_groups, "read": (False, False)},), (True, [])))


def _bb_seeded(unsensed, params):
    """The state's fields one interval's learners give back."""
    house = _bb_ns(_last_house_sample_time=None, _last_house_sample=_bb_air, _async_learn_house_heat_loss=_bb_later(True), _cop_samples=0,
                   _learn_measured_cop=lambda _draw: None, _accuracy=_bb_ns(draw=None), _measured_cop=_bb_ns(refusal=None), effective_config=None,
                   _ctx=_bb_ns(_thermal_params=params))
    with _BrSwap(_br_co, _closed_carrying_lower_zone=_bb_later(None), _observe_hybrid_interval=_bb_later(None), _async_learn_splits=_bb_later(True),
                 _async_learn_heat_span=_bb_later(None), _propagated_slab=_bb_later(25.0)), \
            _BrSwap(_br_co.boost, persist_room_source=_bb_later(None)):
        return _br_at_noon(lambda: _bb_co._async_learn_interval(house, None, slab_unsensed=unsensed))


_br_table("an interval gives the state the slab nothing measures, and a house of groups its groups' temperatures",
          _bb_seeded, ((True, _bb_floors), {"slab_temperature": 25.0}), ((False, _bb_floors), {}),
          ((False, _bb_groups), {"zone_temperatures": (21.0, 19.0), "zone_slab_temperatures": (26.0, 19.0)}))


# What voids a learned loss, and what moves it.
def _bb_reanchored(swapped, new):
    """Whether the stored loss changed, and what was put in force."""
    put = []
    house = _bb_ns(_heat_loss_anchors=lambda: {}, _splits={}, _void_heat_loss_learners=lambda *_args: swapped, _house_heat_loss_scale=1.0,
                   _house_heat_loss_samples=0, _apply_house_heat_loss_scale=put.append)
    with _BrSwap(_br_co.heat_energy, meter_of=lambda _coord: _bb_ns(restore_basis=lambda _basis: None)), \
            _BrSwap(_br_co, _apply_split=lambda _coord, zone, split: put.append((zone, split.ratio))), \
            _BrSwap(_br_co.zone_learning, swapped=lambda *_args: ([], []), reanchored=lambda *_args: new):
        return _br_co._reanchor_heat_loss(house, {}), put, house._house_heat_loss_samples


_br_table("a loss that needs no new anchor stays, changed only where a sensor was swapped; one that does is put in force with its groups'",
          _bb_reanchored, ((False, None), (False, [], 0)), ((True, None), (True, [], 0)),
          ((False, ((1.2, 7), {"r": _br_co.zone_learning.Split(1.4, 3)})), (True, [1.2, ("r", 1.4)], 7)))
_bb_house_loss, _bb_floor_loss = _br_const.HEAT_LOSS_LEARNERS


def _bb_voided(learners, groups):
    put = []
    house = _bb_ns(_apply_house_heat_loss_scale=put.append)
    with _BrSwap(_br_co, _apply_split=lambda _coord, zone, split: put.append((zone, split.ratio, split.samples)), reset_joint_gains_moments=lambda _coord: None):
        return _bb_co._void_heat_loss_learners(house, learners, groups, "a test"), put


_br_table("voiding a loss puts each one named back to 1 and says whether any was named",
          _bb_voided, (([], []), (False, [])), (([_bb_house_loss], []), (True, [1.0])), (([], ["r"]), (True, [("r", 1.0, 0)])),
          (([_bb_floor_loss], ["r"]), (True, [(_br_co.LOWER, 1.0, 0), ("r", 1.0, 0)])))


def _bb_reset(learners):
    asked = []
    house = _bb_ns(_thermal_learning_store=_bb_ns(async_wait_for_read=_bb_later(None)), _splits={_br_co.LOWER: None, "r": None},
                   _void_heat_loss_learners=lambda _learners, groups, _why: asked.append(groups), _async_save_thermal_learning=_bb_later(None))
    _br_at_noon(lambda: _bb_co.async_reset_heat_loss_learners(house, learners))
    return asked


_br_table("a reset of the zones' losses takes every group with it, and one of the house's alone takes none",
          _bb_reset, ((_br_const.HEAT_LOSS_LEARNERS,), [["r"]]), (([_bb_floor_loss],), [["r"]]), (([_bb_house_loss],), [[]]))


# The energy of one interval.
def _bb_energy(draw_kw):
    """The energy half an hour at ``draw_kw`` adds, and what of it is booked as metered."""
    booked = []
    coord = _br_coord("bb_energy", _schedule_ledger_save=lambda: None)
    before = coord._energy_totals["total_energy_kwh"]
    with _BrSwap(_br_co, book_metered=lambda _ledger, _part, metered, _fraction, _pending: booked.append(_bb_nine(metered.energy_kwh)) or {}):
        _br_at_noon(lambda: coord._accumulate_energy(_bb_ns(actual_power_kw=draw_kw), 0.5, {"when": _br_min(-30), "space_power": 1.0, "spot_price": 1.0}))
    return _bb_nine(coord._energy_totals["total_energy_kwh"] - before), sorted(set(booked))


_br_table("an interval's energy is counted and booked where the pump drew any, and one that drew nothing books no line",
          _bb_energy, ((2.0,), (1.0, [1.0])), ((0.0,), (0.0, [])), ((1e-6,), (5e-7, [5e-7])))


R.section("Batch D: what the coordinator prices, publishes and sends")


_br_table("a fee from an entity is unknown while the entity says nothing, and nothing it says is a fee of its own",
          lambda mode, value, minutes: _br_co._current_grid_fee_value(
              _br_co.GridFeeSchedule(mode=mode, fixed=0.25), _R9F13_NOW, value, None if minutes is None else _br_min(minutes)),
          ((_br_co.MODE_ENTITY, None, None), None), ((_br_co.MODE_ENTITY, None, 30), None), ((_br_co.MODE_ENTITY, 0.0, None), 0.25),
          ((_br_co.MODE_ENTITY, 0.5, None), 0.75), ((_br_co.MODE_ENTITY, 0.5, 30), 0.75), (("rules", None, None), 0.25), (("rules", None, 30), 0.25))


def _bb_prices(fees):
    """Two steps' prices at 1 a kWh, the known ones marked, and their fees."""
    house = _bb_ns(_prices=[1], _known_prices_for=lambda steps: [1.0] * len(steps), _price_prior=lambda: None, _fee_series=lambda _steps: _br_np.array(fees))
    with _BrSwap(_br_co, log_held=lambda _owner, _key, active, *_args: active,
                 extend_price_series=lambda known, *_args: (_br_np.array(known), _br_np.ones(2), _br_np.zeros(2))):
        return [column.tolist() for column in _bb_co._price_series(house, 2, _R9F13_NOW, 0)]


_br_table("the planning prices carry the grid fee where one is active, and are the published ones without",
          _bb_prices, (([0.25, 0.5],), [[1.25, 1.5], [1.0, 1.0], [0.0, 0.0], [0.25, 0.5]]), (([],), [[1.0, 1.0], [1.0, 1.0], [0.0, 0.0], []]))


def _bb_fees(active):
    house = _bb_ns(_grid_fee_schedule=lambda: _bb_ns(active=active, fee_vector=lambda steps, value: _br_np.full(len(steps), value)), hass=None,
                   _ctx=_bb_ns(_config=None), _audit_grid_fee=lambda *_args: None)
    with _BrSwap(_br_co, _grid_fee_entity_value=lambda *_args: 0.5):
        return _bb_co._fee_series(house, [_br_min(0), _br_min(15)]).tolist()


_br_table("an active fee layer has a fee for every step, and one turned off has none", _bb_fees, ((True,), [0.5, 0.5]), ((False,), []))


def _bb_unsolved():
    """Whether a coordinator without a plan publishes the inert half of its payload."""
    coord = _br_coord("bb_unsolved", _optimization_result=None)
    data = _br_at_noon(coord._build_data_dict)
    inert = _br_co.published_plan.unsolved_payload(coord._current_action)
    return len(inert) > 0 and {key: data.get(key, "missing") for key in inert} == inert


_br_table("without a plan every key of a plan is published, each with nothing in it", _bb_unsolved, ((), True))


# What is sent.
def _bb_displace(asked):
    """The displacement sent where the command may go from -5 to 5 K."""
    sent = []

    async def publish(_hass, _entry, _config, displace, *_args, **_kw):
        sent.append(displace)

    house = _bb_ns(_ctx=_bb_ns(_config=_bb_ns(curve_learning_enabled=False)), _ecl110_displace_min=-5.0, _ecl110_displace_max=5.0, _current_action=None,
                   hass=None, entry=None, _mode="auto", _entry_released=False)
    with _BrSwap(_br_co.heat_curve, ecl110_legacy_payload=lambda *_args: {}, publish=publish):
        _br_at_noon(lambda: _bb_co.async_publish_ecl110_command(house, asked, True))
    return sent


_br_table("a curve displacement is sent within its configured limits, both included",
          _bb_displace, ((3.0,), [3]), ((5.0,), [5]), ((9.0,), [5]), ((-5.0,), [-5]), ((-9.0,), [-5]))
_br_table("a value is sent only where the restore is armed and its step still runs",
          lambda armed, running: _br_at_noon(lambda: _bb_co._arm_step(_bb_ns(_in_step=lambda: running), _br_answer(armed))),
          ((True, True), True), ((True, False), False), ((False, True), False), ((False, False), False))


_br_table("a plan's age is the minutes since its solve, and there is none before the first",
          lambda minutes: _br_at_noon(lambda: _bb_co._plan_age_minutes(_bb_ns(_last_optimization=None if minutes is None else _br_min(-minutes)))),
          ((30,), 30.0), ((0,), 0.0), ((None,), None))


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
for _ms_spot, _ms_paid, _ms_what in (
        (1.0, 1.0, "a price known at capture is what the interval pays, whatever is quoted at settlement"),
        (None, 4.0, "null control: the same interval without a price at capture pays that quote")):
    _ms_c = _ms_coord()
    _ms_c._prices = [{"total": 4.0, "starts_at": _ms_at(1, 10, hour).isoformat()} for hour in (10, 11)]
    _ms_settle(_ms_pending(_ms_t, [(_ms_t, _ms_spot, 0.0, None)]), 0.5, coord=_ms_c)
    R.check(_ms_what, _ms_close(_ms_line(_ms_c, "spot")["sek"], _ms_paid), repr(_ms_line(_ms_c, "spot")))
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

_ms_lit, _ms_part = _ms_quarters([(_ms_surplus_rows([2.0]), 0.25)]), _ms_quarters([(_ms_surplus_rows([1.0]), 0.25)])
R.check(
    "a quarter the sun covers whole buys nothing and books no grid fee; half covered it pays the fee on the other half",
    "grid_fee" not in _ms_lit and _ms_lit.get("surplus_covered") == (0.5, 0.25) and _ms_part.get("grid_fee", (0, 0))[0] == 0.25,
    f"covered {_ms_lit} half {_ms_part}",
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

R.section("R12-OWNER-EMITTER-CONDUCTANCE: the emitters' evidence through the coordinator's own cycle")

from datetime import datetime as _oy_datetime, timezone as _oy_tz

from harness import FakeState as _oy_State
from heatpump_optimizer import emitter_evidence as _oy_ev, valve_store as _oy_vs
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _oy_Coord
from heatpump_optimizer.diagnostics import _VIEWS as _oy_views

_oy_t0 = _oy_datetime(2026, 1, 10, 0, 0, tzinfo=_oy_tz.utc)
_oy_entry = {
    "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.up", "lower_floor_temp_entity": "sensor.low",
    "outdoor_temp_entity": "sensor.out", "buffer_tank_temp_entity": "sensor.tank", "heat_pump_power_entity": "sensor.power",
    "valve_outlet_temp_entity": "sensor.outlet", "mixing_valve_mode": "manual", "min_temperature": 20.0, "max_temperature": 23.0, "target_temperature": 21.0,
    "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.08, "heat_pump_max_power": 5.0, "heat_pump_cop_nominal": 4.0, "buffer_tank_volume": 500.0,
    "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor", "wood_furnace_enabled": False, "two_zone_enabled": True,
}


def _oy_coord(name="oy", drop=(), **extra):
    data = {k: v for k, v in {**_oy_entry, **extra}.items() if k not in drop}
    return _oy_Coord(FakeHass({}), FakeEntry(data=data, entry_id=name))


def _oy_run(coord, hours=36, rooms=(19.0, 19.0), before=None, start=0, watts="1500"):
    """Half-hour cycles of a house with weak emitters behind an open valve: its sensors through ``_update_current_state``."""
    tank, slab = 36.0, 21.0

    async def cycles():
        nonlocal tank, slab
        for i in range(start * 2, (start + hours) * 2):
            at, on = _oy_t0 + timedelta(minutes=30 * i), i % 12 < 6
            _fh_dt.freeze(at)
            unit = {"unit_of_measurement": "°C"}
            for key, value in (("up", rooms[0]), ("low", rooms[1]), ("out", -5.0), ("tank", round(tank, 1)), ("outlet", round(tank, 1))):
                coord.hass.states._states[f"sensor.{key}"] = _oy_State(str(value), attributes=unit, last_updated=at)
            coord.hass.states._states["sensor.power"] = _oy_State(watts if on else "0", attributes={"unit_of_measurement": "W"}, last_updated=at)
            coord._current_action = {"power": 1.5 if on else 0.0, "space_power": 1.5 if on else 0.0, "dhw_power": 0.0, "mode": "heat"}
            if before:
                before(coord, i)
            await coord._update_current_state()
            for _ in range(30):
                up, down = 0.09 * max(0.0, tank - rooms[0]), 0.24 * max(0.0, tank - slab)
                slab += (down - 0.8 * (slab - rooms[1])) / 5.0 / 60.0
                tank += ((4.8 if on else 0.0) - up - down - 0.05) / 0.5815 / 60.0

    try:
        _asyncio.run(cycles())
    finally:
        _fh_dt.freeze(None)
    return coord


def _oy_shown(coord):
    return dict(_oy_views)["emitters"](coord)


_oy_cold = _oy_run(_oy_coord())
_oy_moved = _oy_cold._ctx._thermal_params.emitter_evidence
R.check("a cold house's own sensors move its emitters, in the parameters the plan reads and in diagnostics",
        _oy_moved > 0.5 and _oy_cold._thermal_model.params.emitter_evidence == _oy_moved == _oy_shown(_oy_cold)["position"], f"{_oy_shown(_oy_cold)}")
R.check("null: a house at its minimum keeps the nameplate figure, and says why",
        (lambda c: (_oy_shown(c)["stands_still"], c._ctx._thermal_params.emitter_evidence))(_oy_run(_oy_coord("oy-warm"), rooms=(20.0, 21.0))) == ("no_cold_floor", 0.0))
R.check("without the outlet's thermometer, the tank's or the pump's power it says which is missing",
        [_oy_shown(_oy_run(_oy_coord(f"oy-{i}", drop=(key,)), hours=6))["stands_still"] for i, key in enumerate(
            ("valve_outlet_temp_entity", "buffer_tank_temp_entity", "heat_pump_power_entity"))] == ["no_outlet", "no_tank", "no_pump_heat"])


def _oy_widened(coord, _i):
    coord._opt_config = _br_replace(coord._opt_config, min_temp=17.0)


R.check("cold is under the user's own minimum: a band widened for economy to 17 degC leaves a floor at 19.5 cold",
        _oy_run(_oy_coord("oy-away"), rooms=(19.5, 21.0), before=_oy_widened)._ctx._thermal_params.emitter_evidence > 0.0)
_oy_saved = _oy_cold._thermal_learning_payload()
_oy_next = _oy_coord("oy-next")
_oy_next._load_t4b_learners(_oy_saved)
R.check("the store carries it over a restart; a snapshot from before the learner restores the nameplate figure",
        _oy_next._ctx._thermal_params.emitter_evidence == _oy_moved and _oy_ev.record_of(_oy_next).windows == _oy_ev.record_of(_oy_cold).windows
        and (_oy_next._apply_learner_payloads({"thermal_learning": {k: v for k, v in _oy_saved.items() if k != "emitter_evidence"}}),
             _oy_next._ctx._thermal_params.emitter_evidence, _oy_ev.record_of(_oy_next).windows)[1:] == (0.0, 0))
R.check("a space circulation pump that reads off, and a defrost, void the draw",
        all(_oy_ev.record_of(c).windows == 0 for c in (
            _oy_run(_oy_coord("oy-stand", space_circulation_pump_entity="switch.pump"), hours=12, before=lambda c, i: c.hass.states._states.update(
                {"switch.pump": _oy_State("off", last_updated=_oy_t0 + timedelta(minutes=30 * i))})),
            _oy_run(_oy_coord("oy-frost", heat_pump_defrost_entity="binary_sensor.frost"), hours=12, before=lambda c, i: c.hass.states._states.update(
                {"binary_sensor.frost": _oy_State("on", last_updated=_oy_t0 + timedelta(minutes=30 * i))})))) and _oy_ev.record_of(_oy_cold).windows > 5)

R.check("an immersion element on the pump's meter voids the draw: its heat is no pump's",
        (lambda c: (_oy_ev.record_of(c).windows, c._immersion_active))(_oy_run(_oy_coord("oy-element"), hours=3, watts="9000")) == (0, True)
        and _oy_ev.record_of(_oy_run(_oy_coord("oy-pump"), hours=3)).windows > 0)
_oy_saves, _oy_writer = [], _oy_coord("oy-save")


async def _oy_save():
    _oy_saves.append(_oy_ev.record_of(_oy_writer).windows)


_oy_writer._async_save_thermal_learning = _oy_save
_oy_run(_oy_writer, hours=6)
R.check("each closed window is saved", set(range(1, _oy_ev.record_of(_oy_writer).windows + 1)) <= set(_oy_saves) and len(_oy_saves) > 1, f"{_oy_saves}")


sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
