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

import ast as _sp_ast
import ast as _r9p3_ast
import asyncio as _asyncio
import inspect as _sp_inspect
import sys
from datetime import timedelta
from pathlib import Path as _sp_Path
from pathlib import Path as _R9P3Path
from types import SimpleNamespace
from unittest import mock as _ek_mock

from homeassistant.config_entries import ConfigEntryState as _OU_State
from homeassistant.util import dt as _fh_dt
from homeassistant.exceptions import (
    ConfigEntryAuthFailed as _OU_AuthFailed,
    ConfigEntryNotReady as _OU_NotReady,
)

from harness import with_learners, learners_of, LEARNERS_CODE, _LC_DATA, FakeEntry, FakeHass, FakeState, Results
from harness import ha_setup_entry as _ha_setup_entry, ha_unload_entry as _ha_unload_entry
from plants import (  # the shared fixture plants, not local copies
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

from heatpump_optimizer.const import DOMAIN as _DOMAIN, MODE_OFF as _MODE_OFF

R = Results("Feature modules: the cycle seam")

R.section("Batch D: what the coordinator carries, learns and settles over one interval")

from dataclasses import replace as _br_replace

import numpy as _br_np

from heatpump_optimizer import const as _br_const
from heatpump_optimizer import step_pass as _step_pass  # noqa: E402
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
    span = LEARNERS_CODE.FabricInterval("opening", _br_min(-30), _br_min(0), 0.5, 1.0)

    async def replay(_coord, _interval, *_args):
        replays.append(1)
        return "replayed"

    coord = _bb_ns(_last_house_sample="opening" if opened else None, _last_house_sample_time=_br_min(-30), _thermal_model=None,
                   _current_weather=lambda: (0.0, 0.0), _ctx=_bb_ns(
                       _thermal_params=_bb_ns(nzone_active=groups, two_zone_enabled=floors), _current_state="now",
                       _config=_bb_ns(lower_floor_temp_entity=sensor)))

    def close():
        learners_of(coord)._last_house_sample = "now"
        return span if closed else None

    learners_of(coord)._close_interval = close
    with _BrSwap(LEARNERS_CODE, _space_interval=lambda *_args, **_kw: span if spaced else None, _replay_fabric=replay, _replay_interval=replay, measured_heat_kw=lambda _coord: None, learner_room_unread=lambda _config: None, opening_lower_interval=lambda interval, *_args: interval, carried_lower_zone=lambda now, _opening, end, _model: (now, end)), \
            _BrSwap(_br_co.zone_learning, watch_of=lambda *_args: _bb_ns(read=()), carried=lambda _params, now, end, _read: (now, end)):
        got = _br_at_noon(lambda: learners_of(coord)._closed_interval())
    return got if got is None else (got.dt_h, got.replayed), learners_of(coord)._last_house_sample, len(replays)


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
    with _BrSwap(LEARNERS_CODE, _longest_h=lambda _coord: 1.5), _BrSwap(_br_co.heat_energy, meter_of=lambda _coord: meter), \
            _BrSwap(_br_co.draw_range, space_draw_kw=lambda *_args, **_kw: metered), \
            _BrSwap(_br_co.cycle_draw, mean_kw=lambda _coord, reading_kw: reading_kw):
        got = _br_at_noon(lambda: learners_of(coord)._space_interval("opening", _br_min(-30), planned=planned))
    return None if got is None else got.power


_br_table("an interval counts the metered draw where there is one, the plan's share only where one may stand in, else nothing",
          _bb_space_kw, ((1.5, True), 1.5), ((None, True), 1.0), ((1.5, False), 1.5), ((None, False), None))


def _bb_slab(params, lower=None):
    """The slab after half an hour that warms it to half a degree over the lower zone it opened at."""
    coord = _br_coord("bb_slab")
    learners_of(coord)._last_house_sample = _bb_air
    coord._ctx = _br_replace(coord._ctx, _thermal_params=params)
    closed = None if lower is None else _bb_ns(state=_bb_ns(lower_floor_temperature=lower))

    async def replay(_coord, since, *_args):
        return _bb_ns(slab_temperature=since.state.lower_floor_temperature + since.dt_h)

    with _BrSwap(_br_co, _open_loop_plan_value=lambda *_args: "the plan's"), \
            _BrSwap(LEARNERS_CODE, _replay_interval=replay, _space_interval=lambda _coord, opening, at: LEARNERS_CODE.FabricInterval(opening, at, _br_min(0), 0.5, 1.0)):
        return _br_at_noon(lambda: learners_of(coord)._propagated_slab(_br_replace(_br_start, lower_floor_temperature=19.0), _br_min(-30), closed))["slab_temperature"]


_br_table("the slab opens at the lower zone the closed interval did, at its own without one, and is the carried one in a house of groups",
          _bb_slab, ((_bb_floors, 17.0), 17.5), ((_bb_floors,), 19.5), ((_bb_groups, 17.0), 26.0))


def _bb_fabric_replay(held):
    with _BrSwap(LEARNERS_CODE, _async_earn_basis=_bb_later(None), _replay_interval=_bb_later("replayed")):
        return _br_at_noon(lambda: learners_of(None)._replay_fabric(_bb_ns(replayed=held), None, "x"))


_br_table("a learner reads the replay the carry already made, and has one made only where there is none",
          _bb_fabric_replay, (("carried",), "carried"), ((None,), "replayed"))


# What reaches the disk without waiting for another learner.
def _bb_saves(before, after=None, latched_h=None):
    """How often the document is saved by an interval that takes the COP samples from ``before`` to ``after``, or by a latch last fed ``latched_h`` ago."""
    coord, saves = _br_coord(f"bb_saves_{before}_{after}_{latched_h}"), []
    learned = learners_of(coord)

    async def save():
        saves.append(learned.cop_samples)

    learned.cop_samples = before
    with _BrSwap(learned, async_save=save, _learn_cop=lambda _draw: setattr(learned, "cop_samples", after)):
        if latched_h is None:
            _br_at_noon(lambda: learned.async_learn(coord._ctx._current_state, slab_unsensed=False))
        else:
            learned.vent_cusum.tripped, learned.vent_cusum.last_fed = True, _br_min(-60 * latched_h)
            _br_at_noon(lambda: learned.async_release_vent(_br_min(0)))
    return saves, learned.vent_cusum.tripped


_br_table("the COP is saved when its samples pass a ten, however many one interval folds, and not between",
          _bb_saves, ((8, 9), ([], False)), ((9, 10), ([10], False)), ((9, 12), ([12], False)), ((10, 11), ([], False)))
_br_table("an open-window latch nothing feeds is let go and that is saved; one fed an hour ago holds",
          _bb_saves, ((0, None, 1000), ([0], False)), ((0, None, 1), ([], True)))


# The order of the learners, and what a snapshot clears.
def _bb_order():
    """The learners one interval asks, in turn."""
    coord, asked = _br_coord("bb_order"), []
    learned = learners_of(coord)

    def later(name):
        async def ask(*_args):
            asked.append(name)
            return False
        return ask

    with _BrSwap(learned, _async_learn_splits=later("splits"), _async_learn_house=later("house"), _async_learn_span=later("span"), _learn_cop=lambda _draw: asked.append("cop")):
        _br_at_noon(lambda: learned.async_learn(coord._ctx._current_state, slab_unsensed=False))
    return asked


def _bb_moments(ask):
    """Whether the joint moments of the loss and the gains outlive ``ask``."""
    learned = learners_of(_br_coord(f"bb_moments_{ask}"))
    _bb_kept = LEARNERS_CODE.reset_joint_gains_moments.__globals__["_JOINT_MOMENTS"]
    _bb_kept[learned] = object()
    if ask:
        learned.restore({})
    return learned in _bb_kept


_br_table("the zones learn before the house, the house before the COP, and a heat counter's span last", _bb_order, ((), ["splits", "house", "cop", "span"]))
_br_table("a snapshot's loss does not go on from the joint moments of the one it replaces", _bb_moments, ((True,), False), ((False,), True))


# The house's own loss.
def _bb_residual(outdoor=0.0, params=_bb_floors, read=(), air=21.5):
    """The residuals one interval of a house replayed to 21 °C told the window detector."""
    told = []
    began = _br_replace(_br_start, room_temperature=20.0, upper_floor_temperature=20.0, zone_temperatures=(20.0, 20.0), outdoor_temperature=outdoor)
    ended = lambda t: _br_replace(began, room_temperature=t, upper_floor_temperature=t, zone_temperatures=(t, 5.0))
    house = _bb_ns(_ctx=_bb_ns(_current_state=_br_replace(ended(air), room_temperature=99.0 if read else air), _thermal_params=params, _config=None),
                   _learning_frozen=lambda *_args, **_kw: None, _commanded_split=lambda: None,
                   _vent_cusum=_bb_ns(update=lambda _now, residual, _drivers: told.append(_bb_nine(residual))))
    span = LEARNERS_CODE.FabricInterval(began, _br_min(-30), _br_min(0), 0.5, 1.0)
    with _BrSwap(LEARNERS_CODE, learner_room_unread=lambda *_args: None, space_evidence=lambda *_args, **_kw: None, _replay_gate=lambda *_args: (None, True, None, False), _replay_fabric=_bb_later(ended(21.0))), \
            _BrSwap(_br_co.rooms, whole_since=lambda *_args: None), \
            _BrSwap(_br_co.zone_learning, watch_of=lambda *_args: _bb_ns(over=lambda *_span: ((), read))):
        return _br_at_noon(lambda: learners_of(house)._async_learn_house(span)), told


_br_table("the house's loss is read from six degrees over the outdoor air on, in the groups whose thermometers read, and not at all where none did",
          lambda case: _bb_residual(**case),
          (({},), (True, [0.5])), (({"outdoor": 14.0},), (True, [0.5])), (({"outdoor": 14.1},), (True, [])),
          (({"params": _bb_groups, "read": (True, False)},), (True, [0.5])), (({"params": _bb_groups, "read": (False, False)},), (True, [])))


def _bb_seeded(unsensed, params):
    """The state's fields one interval's learners give back."""
    house = _bb_ns(_last_house_sample_time=None, _last_house_sample=_bb_air, _async_learn_house_heat_loss=_bb_later(True), _cop_samples=0,
                   _learn_measured_cop=lambda _draw: None, _accuracy=_bb_ns(draw=None), _measured_cop=_bb_ns(refusal=None), effective_config=None,
                   _ctx=_bb_ns(_thermal_params=params))
    with _BrSwap(_br_co, _observe_hybrid_interval=_bb_later(None)), \
            _BrSwap(LEARNERS_CODE, _closed_interval=_bb_later(None), _async_learn_splits=_bb_later(True), _async_learn_span=_bb_later(None), _propagated_slab=lambda _self, _p, _a, _i=None, u=True: _br_answer({"slab_temperature": 25.0} if u else {})), \
            _BrSwap(_br_co.boost, persist_room_source=_bb_later(None)):
        return _br_at_noon(lambda: learners_of(house).async_learn(None, slab_unsensed=unsensed))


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
            _BrSwap(LEARNERS_CODE, _apply_split=lambda _coord, zone, split: put.append((zone, split.ratio))), \
            _BrSwap(_br_co.zone_learning, swapped=lambda *_args: ([], []), reanchored=lambda *_args: new):
        return learners_of(house)._reanchor({}), put, learners_of(house).house_heat_loss_samples


_br_table("a loss that needs no new anchor stays, changed only where a sensor was swapped; one that does is put in force with its groups'",
          _bb_reanchored, ((False, None), (False, [], 0)), ((True, None), (True, [], 0)),
          ((False, ((1.2, 7), {"r": _br_co.zone_learning.Split(1.4, 3)})), (True, [1.2, ("r", 1.4)], 7)))
_bb_house_loss, _bb_floor_loss = _br_const.HEAT_LOSS_LEARNERS


def _bb_voided(learners, groups):
    put = []
    house = _bb_ns(_apply_house_heat_loss_scale=put.append)
    with _BrSwap(LEARNERS_CODE, _apply_split=lambda _coord, zone, split: put.append((zone, split.ratio, split.samples)), reset_joint_gains_moments=lambda _coord: None):
        return learners_of(house)._void(learners, groups, "a test"), put


_br_table("voiding a loss puts each one named back to 1 and says whether any was named",
          _bb_voided, (([], []), (False, [])), (([_bb_house_loss], []), (True, [1.0])), (([], ["r"]), (True, [("r", 1.0, 0)])),
          (([_bb_floor_loss], ["r"]), (True, [(_br_co.LOWER, 1.0, 0), ("r", 1.0, 0)])))


def _bb_reset(learners):
    asked = []
    house = _bb_ns(_thermal_learning_store=_bb_ns(async_wait_for_read=_bb_later(None)), _splits={_br_co.LOWER: None, "r": None},
                   _void_heat_loss_learners=lambda _learners, groups, _why: asked.append(groups), _async_save_thermal_learning=_bb_later(None))
    _br_at_noon(lambda: _bb_co.async_reset_heat_loss_learners(with_learners(house), learners))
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
          lambda mode, value, minutes: _br_co.GridFeeSchedule(mode=mode, fixed=0.25).interval_fee(
              _R9F13_NOW, _br_min(minutes or 0), value),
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


# Home Assistant sets no limit on a service call and starts no cycle before the last one ended, so behind a hung cycle
# the minute tick hands back.
async def _fh_hung_scn(hung="reads", *, stale=True, in_flight=True, off=False, ticks=1, cfg=None, before=None,
                       duties="dd" + "-" * 30):
    """(the four entities after, writes to them) of ``ticks`` minute ticks behind a cycle whose call never returns;
    ``before(coordinator, now)`` is awaited between the last good cycle and the hung one."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data={**_r11ar_config(), **(cfg or {})}, entry_id=f"fhhung_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c, duties=duties)
    now, never, real, tasks = _R11AR_T0 + timedelta(minutes=61), _asyncio.Event(), hass.services.async_call, []
    _fh_dt.freeze(now)

    async def _reads():
        if hung == "reads":
            await never.wait()

    async def _call(domain, service, data=None, **kw):
        if hung == "displace" and "topic" in (data or {}):
            await never.wait()
        return await real(domain, service, data, **kw)

    async def _start(coro):
        tasks.append(_asyncio.ensure_future(coro))
        for _ in range(50):
            await _asyncio.sleep(0)

    async def _solved():
        c._cut_action()

    c._async_read_inputs, c.async_run_optimization, hass.services.async_call = _reads, _solved, _call
    c.data, told, c.async_update_listeners = {"plan_stale": False}, [], lambda: told.append(c.data.get("plan_stale"))
    try:
        c._last_optimization = now - (timedelta(hours=10) if stale else timedelta(minutes=5))
        if before is not None:
            await before(c, now)
        if in_flight:
            await _start(c._async_update_data())
        if off:
            await _start(c.async_set_mode(_MODE_OFF))
        held = _fh_coordinator.pump_arbiter.state_for(c)
        for _ in range(ticks):
            if held.supply_unsub is not None:  # the tick stands until the supply is handed back
                await _start(_step_pass.supply_tick(held, held.wiring))
        calls = _r11ar_settle(hass)
        for _ in range(3):  # three minutes more of the hand-back alone
            await _start(_fh_coordinator._async_owed_back(c))
        return {e: hass.states.get(e).state for e in _R11AR_FOUR}, [_r11ar_n(calls, e) for e in _R11AR_FOUR], told, held.ticks()
    finally:
        for task in tasks:
            task.cancel()
        await _asyncio.gather(*tasks, return_exceptions=True)
        _fh_dt.freeze(None)


_fh_hung = _asyncio.run(_fh_hung_scn())
R.check(
    "a cycle whose reads never return, the plan stale: the next minute's tick returns the supply switch to on and the "
    "frequency and valve to their pre-write readings 70 and 22, one write each",
    (_fh_hung[0]["switch.hp"], _fh_hung[0]["number.freq"], _fh_hung[0]["number.valve"]) == ("on", "70", "22")
    and _fh_hung[1][:3] == [1, 1, 1], f"{_fh_hung!r}",
)
_fh_hung_null = (_asyncio.run(_fh_hung_scn(stale=False)), _asyncio.run(_fh_hung_scn(in_flight=False)))
R.check(
    "... null control: with the plan five minutes old, or with no cycle in flight (the next cycle hands back itself), "
    "the same tick writes neither the supply nor the frequency, and the supply stays off",
    all(r[0]["switch.hp"] == "off" and r[1][:2] == [0, 0] for r in _fh_hung_null), f"{_fh_hung_null!r}",
)
R.check(
    "... and the hand-back publishes that the plan is too old, once in four minutes, and the arbiter's row keeps a ticker; null control: "
    "nothing is published with the plan five minutes old or with no cycle in flight",
    _fh_hung[2:] == ([True], True) and [r[2] for r in _fh_hung_null] == [[], []], f"{_fh_hung[2:]} {[r[2:] for r in _fh_hung_null]}",
)
_fh_hung_off = [_asyncio.run(_fh_hung_scn("displace", stale=False, off=True, ticks=n))[0] for n in (0, 2)]
R.check(
    "... an Off behind a displace command that never returns gives back at once what has no call in flight: the supply on, the "
    "frequency 70 and the valve 22; the minute ticks after it change none of them",
    [(r["switch.hp"], r["number.freq"], r["number.valve"]) for r in _fh_hung_off] == [("on", "70", "22")] * 2, f"{_fh_hung_off!r}",
)


# With pump duty off only the cycle read the fault alarm, and a hung one reads nothing: the hand-back reads it itself.
_FH_ALARM = {"pump_duty_mode": "off", "heat_pump_fault_entity": "binary_sensor.fault"}


def _fh_alarm(minutes, cleared=False, arm=False):
    """``before``: the alarm on since ``minutes`` ago; ``cleared``: the last good cycle held for it, and it is off now;
    ``arm``: a frequency an earlier release wrote is still owed."""
    async def before(c, now):
        c.hass.states.set("binary_sensor.fault", FakeState("on", last_updated=now - timedelta(minutes=minutes)))
        if cleared:
            assert _fh_coordinator.fault_hold.consult(c.entry, c.arbiter_inputs(), now - timedelta(minutes=30))
            c.hass.states.set("binary_sensor.fault", FakeState("off", last_updated=now))
        if arm:
            assert await _fh_restore.async_arm(c.hass, c.entry, c._config, "compressor_frequency")
            c.hass.states.get("number.freq").state = "45"
    return before


_fh_faults = [_asyncio.run(_fh_hung_scn(cfg=_FH_ALARM, before=_fh_alarm(*a))) for a in ((42,), (5,), (90, True))]
R.check(
    "... duty off, a fault alarm that came on behind the hung cycle and has been on for 42 minutes: the tick starts no "
    "pump and writes neither number; null control: on for 5 minutes, under the hold's 10, it hands all three back",
    _fh_faults[0][0]["switch.hp"] == "off" and _fh_faults[0][1][:3] == [0, 0, 0]
    and _fh_faults[1][0]["switch.hp"] == "on" and _fh_faults[1][1][:3] == [1, 1, 1], f"{_fh_faults!r}",
)
R.check(
    "... duty off, an alarm the last good cycle held for, cleared behind the hung one: the tick hands all three back",
    _fh_faults[2][0]["switch.hp"] == "on" and _fh_faults[2][1][:3] == [1, 1, 1], f"{_fh_faults[2]!r}",
)
_fh_onoff = [_asyncio.run(_fh_hung_scn(stale=False, cfg={**_FH_ALARM, "compressor_modulation": "on_off"},
                                       before=_fh_alarm(m, arm=True)))[0]["number.freq"] for m in (42, 5)]
R.check(
    "... and on a fresh plan the frequency owed on an on/off compressor waits for the same alarm; null control: on for 5 "
    "minutes, it goes back to 70",
    _fh_onoff == ["45", "70"], f"{_fh_onoff!r}",
)


# #5816: a frost hold stands in for the plan's OFF. No write comes to end it once the plan is let go. The
# hand-back ends it, and the arbiter's next pass serves the pump's own control. #5817: Comfort and Boost ask no
# price, so a cycle whose prices fail carries them out. Behind a cycle that hangs a stale plan, or Off's action, is let
# go in them. The plant reads no outdoor sensor, which sets the frost latch.
from heatpump_optimizer.const import MODE_BOOST as _LG_BOOST, MODE_COMFORT as _LG_COMFORT  # noqa: E402
_LG_PINS = _fh_coordinator.pump_arbiter.manual_plan


async def _lg_scn(mode=None, *, frost=True, stale=True, hung=False, off=False, pause=None):
    """An idle plan step, then ``mode`` chosen, one cycle whose prices fail (or whose reads never return, and the
    minute tick runs), and one pass: the pump's switch, mode and flow read, the hold and its last noted run. ``off``:
    Off is chosen before it and carried out. ``pause``: the mode's action was adopted under a pause of these
    channels, which has ended."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(frost=frost), entry_id=f"fhlg_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c, duties="dd" + "-" * 30)
    arb, held, now = _fh_coordinator.pump_arbiter, _fh_coordinator.pump_arbiter.state_for(c), _R11AR_T0 + timedelta(minutes=61)
    _fh_coordinator.boost.adopt_plan(c, c._current_action)
    _fh_dt.freeze(now)
    tasks = []

    async def _start(coro):
        tasks.append(_asyncio.ensure_future(coro))
        for _ in range(50):
            await _asyncio.sleep(0)

    async def _reads():
        if hung:
            await _asyncio.Event().wait()
        raise _fh_update_failed("no price covers now")

    c._async_read_inputs = _reads
    try:
        c._last_optimization = now - (timedelta(hours=10) if stale else timedelta(minutes=5))
        for m in [_MODE_OFF] * off + [mode] * (mode is not None):
            await c.async_set_mode(m, refresh=False)
            if m == _MODE_OFF:
                _fh_coordinator.boost.adopt_plan(c, c._fixed_mode_action(), m)
                await c._actuate_plan()
        if pause is not None:
            dhw = _LG_PINS.PIN_OFF if pause == "both" else None
            row = _LG_PINS.apply_fixed_pin(c._fixed_mode_action(), _LG_PINS.FixedPins(_LG_PINS.PIN_OFF, dhw, dhw is None), 0.0, 2.0)
            _fh_coordinator.boost.adopt_plan(c, row, mode)
            await c._actuate_plan()
        await _start(c._async_update_data())
        if hung:
            await _start(_step_pass.supply_tick(held, held.wiring))
        _r11ar_settle(hass)
        _fh_dt.freeze(now + timedelta(minutes=1))
        await arb.apply(c)
        _r11ar_settle(hass)
        ran = None if held.frost is None else held.frost.ran_at
        return (tuple(hass.states.get(e).state for e in ("switch.hp", "select.pump_mode", "number.water_set")),
                held.frost_holding, ran is not None and ran == now)
    finally:
        for task in tasks:
            task.cancel()
        await _asyncio.gather(*tasks, return_exceptions=True)
        _fh_dt.freeze(None)


_lg = lambda *a, **k: _asyncio.run(_lg_scn(*a, **k))  # noqa: E731
_LG_OWN, _LG_HELD = ("on", "Heating + DHW", "35"), ("on", "Heating", "25")
for _lg_name, _lg_got, _lg_want in (
    ("#5816: an idle step held on for frost, the plan gone stale behind a price outage: the cycle ends the hold, notes its "
     "run for the learners, and the next pass serves the pump's own control", _lg(), (_LG_OWN, False, True)),
    ("#5816: ... behind a cycle that never returns, the minute tick does the same", _lg(hung=True), (_LG_OWN, False, True)),
    ("... null control: the plan five minutes old, the hold stays and so does its floor", _lg(stale=False), (_LG_HELD, True, False)),
    ("... null control: with the frost hold off, the switch the plan turned off comes back on", _lg(frost=False), (_LG_OWN, False, False)),
    ("#5817: Comfort chosen in a price outage, the plan's step five minutes old and the pump switched off by it: the failed "
     "cycle carries Comfort out", _lg(_LG_COMFORT, frost=False, stale=False), (_LG_OWN, False, False)),
    ("#5817: ... held on for frost, the hold ends", _lg(_LG_COMFORT, stale=False), (_LG_OWN, False, False)),
    ("#5817: ... Boost chosen gets Boost's own flow", _lg(_LG_BOOST, stale=False), (("on", "Heating + DHW", "63"), False, False)),
    ("#5817: ... Off and then Comfort chosen: the hold Off left set does not come back", _lg(_LG_COMFORT, off=True), (_LG_OWN, False, False)),
    ("#5817: ... a pause of heating and hot water ends in Comfort: the pump runs again", _lg(_LG_COMFORT, pause="both", frost=False), (_LG_OWN, False, False)),
    ("#5817: ... a pause of heating alone ends in Comfort: heating is back", _lg(_LG_COMFORT, pause="heating", frost=False), (_LG_OWN, False, False)),
    ("#5817: behind a cycle that never returns, Comfort chosen on a stale plan: the minute tick brings the switch on",
     _lg(_LG_COMFORT, frost=False, hung=True), (_LG_OWN, False, False)),
    ("#5817: ... Off and then Comfort chosen: the tick ends the hold", _lg(_LG_COMFORT, off=True, hung=True), (_LG_OWN, False, True)),
    ("... null control: on a plan five minutes old the tick lets nothing go",
     _lg(_LG_COMFORT, frost=False, stale=False, hung=True), (("off", "DHW (Hot Water)", "25"), False, False)),
):
    R.check(_lg_name, _lg_got == _lg_want, f"{_lg_got!r} != {_lg_want!r}")


async def _lg_gone_scn(mode, adopted):
    """Whether the plan is let go in ``mode``, its solve ten hours old and the action adopted last ``adopted``'s."""
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"fhlg_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    _fh_coordinator.boost.adopt_plan(c, c._current_action)
    c._last_optimization = _fh_dt.now() - timedelta(hours=10)
    if adopted is not None:
        c._mode = adopted
        _fh_coordinator.boost.adopt_plan(c, c._fixed_mode_action(), adopted)
    c._mode = mode
    return _fh_coordinator._plan_let_go(c)


_lg_gone = [[_asyncio.run(_lg_gone_scn(m, k)) for k in (None, _MODE_OFF, _LG_COMFORT, _LG_BOOST)] for m in (_LG_COMFORT, _LG_BOOST, _MODE_OFF, "auto")]
R.check(
    "#5817: in Comfort and Boost a stale plan's action and Off's are let go; null controls: neither Comfort's nor "
    "Boost's own is, and in Off nothing, which hands back by itself; in Auto whatever is in hand",
    _lg_gone == [[True, True, False, False]] * 2 + [[False] * 4, [True] * 4], f"{_lg_gone!r}",
)


async def _lg_base_scn(way):
    """The mode the base is noted under: after a cycle, a solve in which it was chosen, and a cycle whose reads failed."""
    c = _r11ar_coord(_r11ar_hass(), FakeEntry(data=_r11ar_config(), entry_id=f"fhlg_{next(_R11AR_IDS)}"))
    await _r11ar_drive(c)
    c._pipeline.effects.adopt(c._current_action, _R11AR_T0)
    plan = _fh_coordinator.boost.base_mode(c)
    await c.async_set_mode(_LG_COMFORT, refresh=False)

    async def _reads():
        if way == "failed":
            raise _fh_update_failed("no price covers now")

    c._async_read_inputs = _reads
    try:
        c._pipeline.effects.fixed_mode() if way == "solve" else await c._async_update_data()
    except _fh_update_failed:
        pass
    return plan, _fh_coordinator.boost.base_mode(c)


_lg_bases = {w: _asyncio.run(_lg_base_scn(w)) for w in ("cycle", "solve", "failed")}
R.check(
    "#5817: a plan's action is noted under no fixed mode, and Comfort's own under Comfort on each way it is adopted",
    _lg_bases == dict.fromkeys(("cycle", "solve", "failed"), (None, _LG_COMFORT)), f"{_lg_bases!r}",
)
_lg_calls = []
_fh_coordinator.frost_hold.let_go(_fh_coordinator.pump_arbiter.ArbiterState(), lambda: _lg_calls.append(1), True)
R.check("... with no hold on, letting go reads nothing", _lg_calls == [], f"{_lg_calls!r}")


# R13-SEAM-STEP-PASS + R13-HOLD-LEDGER join checks: (a) never-made overdue plan publish, (b) async_begin tick handoff,
# (c) frost_hold.let_go ordering ahead of wiring.row inside supply_tick.
async def _join_watch_a():
    """With no plan ever made and plan_overdue True, _async_tell_let_go must not publish every minute; with a stale plan it publishes once."""
    out = {}
    for label, never in (("never made, overdue", True), ("stale plan", False)):
        hass = _r11ar_hass()
        c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"jwa_{next(_R11AR_IDS)}"))
        now = _R11AR_T0 + timedelta(hours=10)
        _fh_dt.freeze(now)
        try:
            c._mode = "auto"
            c._last_optimization = None if never else now - timedelta(hours=10)
            c.data, told = {"plan_stale": False}, []
            c.async_update_listeners = lambda told=told, c=c: told.append(c.data.get("plan_stale"))
            real_overdue = _fh_restore.plan_overdue
            _fh_restore.plan_overdue = lambda *_a, **_k: never
            try:
                let_go, stale = _fh_coordinator._plan_let_go(c), c._plan_is_stale()
                for _ in range(3):
                    await _fh_coordinator._async_tell_let_go(c)
            finally:
                _fh_restore.plan_overdue = real_overdue
            out[label] = (let_go, stale, told)
        finally:
            _fh_dt.freeze(None)
    return out


_jwa = _asyncio.run(_join_watch_a())
R.check(
    "join (a): an overdue never-made plan sets _plan_let_go without publishing every minute; null control: a stale plan publishes once",
    _jwa == {"never made, overdue": (True, False, []), "stale plan": (True, True, [True])}, f"{_jwa!r}",
)


async def _join_watch_b():
    """async_begin's minute tick stays live while supply is None and ends on the next tick once note_supply arms the minute pass with its row."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(), entry_id=f"jwb_{next(_R11AR_IDS)}"))
    held = _fh_coordinator.pump_arbiter.state_for(c)
    ticks, unsubbed, calls = [], [], []
    real_track = _fh_restore.async_track_time_interval
    real_open = _fh_restore._async_open
    real_hb = _fh_coordinator._async_hand_back
    real_each = _step_pass.each_minute
    _fh_restore.async_track_time_interval = lambda _h, cb, _iv: (ticks.append(cb), lambda: unsubbed.append("begin"))[1]
    _step_pass.each_minute = lambda _h, cb: (lambda: unsubbed.append("pass"))

    async def _fake_open(*_a, **_k):
        return SimpleNamespace(armed={"k": object()}, left={})

    async def _fake_hb(_c):
        calls.append("hb")
        return False

    _fh_restore._async_open = _fake_open
    _fh_coordinator._async_hand_back = _fake_hb
    try:
        await _fh_coordinator.async_begin(c)
        after_begin = (len(ticks), len(calls), list(unsubbed), held.supply is not None, held.supply_unsub is not None)
        await ticks[0](_R11AR_T0)
        before_note = (len(calls), list(unsubbed), held.supply_unsub is not None)
        held.row_unsub = lambda: unsubbed.append("row")
        held.unsubs.append(held.row_unsub)
        wiring = _step_pass.SupplyWiring(c.arbiter_inputs, _fh_coordinator.boost.held_for(c), c._write_supply, c.tasks.run, row=lambda: _asyncio.sleep(0))
        _step_pass.note_supply(held, wiring, True, _R11AR_T0)
        after_note = (list(unsubbed), held.supply is not None, held.supply_unsub is not None, held.wiring.row is not None)
        await ticks[0](_R11AR_T0 + timedelta(minutes=1))
        after_second = (len(calls), list(unsubbed), held.supply_unsub is not None)
        return after_begin, before_note, after_note, after_second
    finally:
        _fh_restore.async_track_time_interval = real_track
        _fh_restore._async_open = real_open
        _fh_coordinator._async_hand_back = real_hb
        _step_pass.each_minute = real_each


_jwb = _asyncio.run(_join_watch_b())
R.check(
    "join (b): async_begin's minute tick does not end before note_supply arms the minute pass with its row, and ends on the next tick after",
    _jwb == ((1, 1, [], False, False), (2, [], False), (["row"], True, True, True), (2, ["row", "begin"], True)), f"{_jwb!r}",
)


async def _join_watch_c():
    """Inside supply_tick, _async_owed_back (frost_hold.let_go) runs ahead of wiring.row, clearing frost_holding before the row reads it."""
    hass = _r11ar_hass()
    c = _r11ar_coord(hass, FakeEntry(data=_r11ar_config(frost=True), entry_id=f"jwc_{next(_R11AR_IDS)}"))
    held, now, seen = _fh_coordinator.pump_arbiter.state_for(c), _R11AR_T0 + timedelta(hours=10), []
    _fh_dt.freeze(now)
    try:
        c._mode, c._last_optimization, c._refresh_task = "auto", now - timedelta(hours=10), object()
        held.frost_holding = True
        held.supply = (_R11AR_T0, False)
        held.step_cut = _step_pass.plan_step_start(now)
        c._entry_released = False

        async def _row():
            seen.append(("row", held.frost_holding, None if held.frost is None else held.frost.ran_at))

        async def _owed():
            await _fh_coordinator._async_owed_back(c)
            seen.append(("owed_back", held.frost_holding, None if held.frost is None else held.frost.ran_at))

        wiring = _step_pass.SupplyWiring(c.arbiter_inputs, _fh_coordinator.boost.held_for(c), c._write_supply, c.tasks.run, row=_row, owed_back=_owed)
        await _step_pass.supply_tick(held, wiring, now)
        return seen
    finally:
        _fh_dt.freeze(None)


_jwc = _asyncio.run(_join_watch_c())
R.check(
    "join (c): inside supply_tick, frost_hold.let_go runs inside owed_back ahead of wiring.row and clears frost_holding with ran_at noted",
    len(_jwc) == 2 and [x[0] for x in _jwc] == ["owed_back", "row"] and _jwc[0][1] is False and _jwc[1][1] is False and _jwc[0][2] == _R11AR_T0 + timedelta(hours=10),
    f"{_jwc!r}",
)



async def _fh_raise(*_a, **_k):
    raise RuntimeError("injected hand-back failure")


async def _fh_break(*_a):
    _fh_restore.async_cycle = _fh_raise


_fh_whole, _fh_hung_raises = _fh_restore.async_cycle, []
for _fh_n in (0, 1):
    try:
        _fh_hung_raises.append(_asyncio.run(
            _fh_hung_scn(stale=False, duties="dd--" + "s" * 28, before=_fh_break, ticks=_fh_n))[0]["switch.hp"])
    finally:
        _fh_restore.async_cycle = _fh_whole
R.check(
    "... a hand-back that raises costs the tick nothing else: the fresh plan's step, which heats, still starts the pump",
    _fh_hung_raises == ["off", "on"], f"{_fh_hung_raises!r}",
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


import json  # noqa: E402


def _ms_books(coord):
    """The coordinator's books at twelve decimals: a mean of equal prices is that price to rounding."""
    return json.loads(json.dumps([coord._ledger.months, coord._energy_totals]), parse_float=lambda v: round(float(v), 12))


R.check(
    "null control: no PV and a constant price book what one price does",
    _ms_books(_ms_a) == _ms_books(_ms_b)
    and _ms_close(_ms_a._energy_totals["total_cost"], 1.9 * 0.3137 * (0.3 + 0.1)),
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

R.section("R12-NZONE-CYCLE-SURFACE: a short room lifts the plan's floor for its own zone group")

import numpy as np  # noqa: E402

from heatpump_optimizer import coordinator as _zl_cm  # noqa: E402

#: Four groups in a row, every other one with a slab, each with a room and a thermometer.
_ZL_FOUR = [{"group_id": f"g{z}", "label": f"Label {z}", "rooms": [f"climate.r{z}"], "sensor_entity": f"sensor.g{z}", "thermal_mass_kwh_per_k": 2.0,
             **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 2.0, "slab_transfer_kw_per_k": 0.5} if z % 2 else {}),
             **({"adjacency": [[f"g{z + 1}", 0.05]]} if z < 3 else {})} for z in range(4)]


def _zl_limits(groups, short="climate.r1", **more):
    """One real cycle's reading and solve record, every room at 21 but ``short`` at 19: ``(held lift, the solve's limits)``."""
    _fh_dt.freeze(datetime(2026, 1, 15, 12, 0, tzinfo=_ff_tz.utc))
    coord = _FF_Coord(FakeHass({}), FakeEntry(data={
        "tibber_token": "x", "weather_entity": _FF_WX, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "heat_loss_coefficient": 0.2, "internal_gains": 0.3, "room_lift_enabled": True, "target_temperature": 21.0,
        "room_temperature_entities": [f"climate.r{z}" for z in range(4 if groups else 3)], **({"zone_groups": groups} if groups else {}), **more}))
    coord.hass.states._states.update({
        **{name: _FF_State(value, unit="°C") for name, value in (
            ("sensor.indoor", "21.0"), ("sensor.outdoor", "0.0"), *((f"sensor.g{z}", "21.0") for z in range(4)))},
        **{f"climate.r{z}": _FF_State("heat", attributes={"current_temperature": 19.0 if f"climate.r{z}" == short else 21.0, "temperature": 21.0})
           for z in range(4)}})
    with _asyncio.Runner() as loop:
        loop.run(coord._update_current_state())
    now, n = _fh_dt.now(), 16
    horizon = _zl_cm.ForecastArrays(np.ones(n), *[np.zeros(n)] * 4, np.ones(n, dtype=bool), np.zeros(n))
    record = coord._solve_record(now, horizon)
    _fh_dt.freeze(None)
    return _zl_cm.rooms.lift_of(coord), record.inputs.limits


_zl_four, _zl_all_warm = _zl_limits(_ZL_FOUR), _zl_limits(_ZL_FOUR, short=None)
_zl_rows = [None if limits.zone_lifts is None else np.asarray(limits.zone_lifts).max(axis=1).round(3).tolist() for _held, limits in (_zl_four, _zl_all_warm)]
R.check("a room short in the second of four groups lifts that group's floor and no other; with every room at its target nothing is lifted",
        _zl_rows[0] is not None and _zl_rows[0][1] > 0.5 and _zl_rows[0][:1] + _zl_rows[0][2:] == [0.0] * 3
        and _zl_four[0].entity_id == "climate.r1" and _zl_rows[1] is None, f"{_zl_rows} {_zl_four[0]}")
_zl_floors = _zl_limits((), two_zone_mode="on", lower_floor_temp_entity="sensor.g1")
R.check("null control: the same rooms in a house of two floors without groups stay gated, by the reason two_zone",
        _zl_floors[0].gate == "two_zone" and _zl_floors[1].zone_lifts is None and _zl_floors[1].room_lifts is None, f"{_zl_floors[0]}")
_zl_marked = _zl_limits(_ZL_FOUR, two_zone_mode="on")
R.check("a house of groups whose old two-floor setting is still on is lifted like any house of groups",
        _zl_marked[0] == _zl_four[0], f"{_zl_marked[0]}")


R.section("R12-MOVE-M2-SOLVE-PIPELINE: the solve pipeline and its write buffer")

import logging as _sp_log  # noqa: E402
import os as _sp_os  # noqa: E402
import subprocess as _sp_proc  # noqa: E402
from dataclasses import dataclass as _sp_dataclass, replace as _sp_replace  # noqa: E402
from unittest import mock as _sp_mock  # noqa: E402

import numpy as _sp_np  # noqa: E402

from plants import _r9f13_inline  # noqa: E402
from heatpump_optimizer.solve_pipeline import SolveEffects, SolvePipeline, SolveReads  # noqa: E402

_SP_PLAN: list = []


async def _sp_drive(name, c):
    """One ``async_run_optimization`` with the disturbance ``name``; the answer and the solves started."""
    n = [0]

    async def solve(hass, optimizer, inputs):
        n[0] += 1
        if name == "solver raises":
            raise RuntimeError("no plan")
        if name == "cancelled in the solve":
            _asyncio.current_task().cancel()
            await _asyncio.sleep(0)
        if not _SP_PLAN:
            _SP_PLAN.append(await _r9f13_inline(hass, optimizer, inputs))
        if name == "result two steps late":
            _fh_dt.freeze(_R9F13_NOW + timedelta(minutes=31))
        if name == "entry released in the solve":
            c._entry_released = True
        if name == "fixed mode in the solve":
            c._mode = "comfort"
        if name == "request in the solve" and n[0] == 1:
            await c.async_run_optimization()
        if name == "solver answers failed":
            return _sp_replace(_SP_PLAN[0], status="failed (blown)")
        return _SP_PLAN[0]

    async def experiment(_prices):
        if name == "experiment raises after the commit":
            raise RuntimeError("experiment")
        if name == "cancelled after the commit":
            _asyncio.current_task().cancel()
            await _asyncio.sleep(0)

    c._run_system_identification = experiment
    with _sp_mock.patch.object(_fh_coordinator, "_await_optimize", solve):
        try:
            answer = await _asyncio.ensure_future(c.async_run_optimization())
        except _asyncio.CancelledError:
            answer = "cancelled"
    return answer, n[0]


def _sp_coord(name):
    _fh_dt.freeze(_R9F13_NOW)
    return _r9f13_make("sp_" + name.replace(" ", "_"), {"dhw_enabled": True})[2]


def _sp_life(name):
    c = _sp_coord(name)
    try:
        answer, solves = _asyncio.run(_sp_drive(name, c))
    finally:
        _fh_dt.freeze(None)
    cut = _fh_coordinator.pump_arbiter.state_for(c).step_cut
    return (name, answer, c._optimization_result is not None, c._solve_failures,
            None if cut is None else round((cut - _R9F13_NOW).total_seconds() / 60),
            not _fh_coordinator.solve_gate.gate_for(c).solving, solves)


# (case, answer, plan taken, failures, step the action was cut for in minutes, gate free, solves)
_SP_LIFE = [
    ("plain", None, True, 0, 0, True, 1),
    ("solver raises", "solve_failed", False, 1, None, True, 1),
    ("result two steps late", None, True, 0, 30, True, 1),
    ("entry released in the solve", "shutdown", False, 0, None, True, 1),
    ("fixed mode in the solve", None, False, 0, None, True, 1),
    ("request in the solve", None, True, 0, 0, True, 1),
    ("cancelled in the solve", "cancelled", False, 0, None, True, 1),
    ("experiment raises after the commit", "solve_failed", True, 1, 0, True, 1),
    ("cancelled after the commit", "cancelled", True, 0, 0, True, 1),
]
_sp_got = [_sp_life(row[0]) for row in _SP_LIFE]
R.check("the life table: answer, plan, failures, cut step, gate and solves of nine solve lives",
        _sp_got == _SP_LIFE, f"differing rows (got, want): {[(g, w) for g, w in zip(_sp_got, _SP_LIFE) if g != w]}")


def _sp_seeded(name):
    """The hub before and after one disturbed solve, over a plan, instants and a count already held."""
    c = _sp_coord(name)
    old = _sp_replace(_SP_PLAN[0])
    c._optimization_result, c._solve_failures = old, 2
    c._last_optimization, c._next_optimization = (_R9F13_NOW - timedelta(hours=1), _R9F13_NOW + timedelta(hours=1))
    c._current_action = {"mode": "seeded"}
    before = (c._optimization_result, c._last_optimization, c._next_optimization, c._current_action)
    try:
        _asyncio.run(_sp_drive(name, c))
    finally:
        _fh_dt.freeze(None)
    after = (c._optimization_result, c._last_optimization, c._next_optimization, c._current_action)
    return [b is a for b, a in zip(before, after)], c._solve_failures


for _sp_name, _sp_fails in (("entry released in the solve", 2), ("fixed mode in the solve", 2), ("solver raises", 3),
                            ("solver answers failed", 3), ("cancelled in the solve", 2)):
    _sp_same, _sp_count = _sp_seeded(_sp_name)
    # fixed mode replaces the running action and nothing else
    _sp_ok = _sp_same[:2] == [True, True] and _sp_count == _sp_fails
    if _sp_name == "fixed mode in the solve":
        _sp_ok = _sp_ok and _sp_same == [True, True, True, False]
    elif _sp_fails == 2:
        _sp_ok = _sp_ok and _sp_same[2]
    R.check(f"buffer untouched: {_sp_name} keeps the plan and its instant", _sp_ok,
            f"same (result, solved_at, next_at, action) {_sp_same}, failures {_sp_count}")
_sp_same, _sp_count = _sp_seeded("plain")
R.check("null control: a plain solve replaces the plan and zeroes the failures",
        _sp_same[:2] == [False, False] and _sp_count == 0, f"same {_sp_same}, failures {_sp_count}")


@_sp_dataclass
class _SpResult:
    status: str = "optimal"
    power_schedule: object = None
    solve_band: object = None
    savings_percentage: float = 0.0
    predicted_cost: float = 0.0
    compressor_starts: int = 0
    projected_peak_kw: float = 0.0
    work_budget: float | None = None
    work_spent: float = 0.0
    work_dropped: object = None
    solve_time_ms: float = 0.0


class _SpOwner:
    """What the gate is keyed on."""


def _sp_rig(*, stopping=False, enough=True, during=None, release=None):
    """A pipeline over fakes; ``calls`` collects the effects by name. ``during`` runs inside the first solve
    and may flip ``state``."""
    calls, got, owner = [], {}, _SpOwner()
    state = {"released": False, "mode": "auto", "solves": 0}
    record = SimpleNamespace(
        optimizer=lambda: SimpleNamespace(get_current_action=lambda r, now: {"by": "record"}),
        inputs=SimpleNamespace(limits=SimpleNamespace(held_kw=None)), band=SimpleNamespace(as_dict=lambda: {"top": 1.0}),
        params=SimpleNamespace(dhw_enabled=False))
    horizon = SimpleNamespace(has_min_prices=lambda: enough, prices=_sp_np.zeros(4), price_known=_sp_np.ones(4),
                              wind_speeds=[0.0], precipitation=[0.0], solar_radiation=[0.0])

    def note(name):
        return lambda *a: calls.append(name)

    async def prepare():
        calls.append("prepare")

    async def solve(optimizer, inputs):
        calls.append("solve")
        state["solves"] += 1
        if during is not None and state["solves"] == 1:
            await during(pipeline, state)
        return got.setdefault("result", _SpResult())

    def releasing(result, pinned):
        calls.append("release")
        if release is not None:
            release()

    async def experiment(prices):
        await _asyncio.sleep(0)
        calls.append("experiment")
        got["prices"] = prices

    async def tail(record_):
        calls.append("tail")
        got["tail"] = record_

    pipeline = SolvePipeline(SolveReads(
        clock=lambda: _R9F13_NOW, gate=lambda: _fh_coordinator.solve_gate.gate_for(owner),
        mode=lambda: state["mode"], released=lambda: state["released"], stopping=lambda: stopping,
        horizon=lambda now: horizon, provenance=lambda: None, pinned=lambda: None,
        build_record=lambda start, h: record, optimizer=lambda r: r.optimizer(),
        cutter=lambda: SimpleNamespace(get_current_action=lambda r, now: {"by": "cutter"}),
    ), SolveEffects(
        announce=note("announce"), prepare=prepare, planning=note("planning"), run_solver=solve,
        fixed_mode=note("fixed_mode"), note_release=releasing, issued=note("issued"), landed=note("landed"),
        adopt=lambda action, now: (calls.append("adopt"), got.__setitem__("action", action)),
        stamp=note("stamp"), overlay=note("overlay"), experiment=experiment, tail=tail, failed=note("failed")))
    got["given"] = (horizon.prices, record)
    return pipeline, calls, state, got


_SP_ORDER = ["announce", "prepare", "planning", "solve", "release", "issued", "landed", "adopt", "stamp",
             "experiment", "tail", "announce"]
_sp_later: list = []
_sp_p, _sp_calls, _, _sp_seen = _sp_rig(
    release=lambda: _asyncio.get_running_loop().call_soon(lambda: _sp_later.append(list(_sp_calls))))
_sp_answer = _asyncio.run(_sp_p.run_solve())
R.check("order: one plain run causes its effects in the one order, cut by the solving optimizer",
        _sp_answer is None and _sp_calls == _SP_ORDER and _sp_seen.get("action") == {"by": "record"},
        f"{_sp_answer!r} {_sp_calls} {_sp_seen.get('action')}")
R.check("order: the experiment is given the horizon's prices and the tail the record",
        _sp_seen["prices"] is _sp_seen["given"][0] and _sp_seen["tail"] is _sp_seen["given"][1], repr(_sp_seen))
R.check("order: nothing else runs between the release and the step stamp (no await between commit and cut)",
        len(_sp_later) == 1 and "stamp" in _sp_later[0], f"the queued callback saw {_sp_later}")
R.check("band: the committed plan carries the record's band, the solver's own result untouched",
        _sp_p.hub.result.solve_band == {"top": 1.0} and _sp_seen["result"].solve_band is None,
        f"{_sp_p.hub.result.solve_band} {_sp_seen['result'].solve_band}")


def _sp_boom():
    raise RuntimeError("release")


_sp_p, _sp_calls, _, _ = _sp_rig(release=_sp_boom)
_sp_old = _sp_p.hub.result = _SpResult()
_sp_answer = _asyncio.run(_sp_p.run_solve())
R.check("a release that raises leaves the old plan: nothing adopted or stamped, gate free",
        _sp_answer == "solve_failed" and _sp_p.hub.result is _sp_old and "failed" in _sp_calls
        and not {"adopt", "stamp"} & set(_sp_calls)
        and not _sp_p.reads.gate().solving, f"{_sp_answer!r} {_sp_calls}")


def _sp_request(**flip):
    """A run with a second request inside the solve, then ``flip`` applied to the hub; last, whether a refresh trails it."""
    inner = []

    async def during(pipeline, state):
        inner.append(await pipeline.run_solve())
        state.update(flip)

    pipeline, calls, state, _ = _sp_rig(during=during)
    answer = _asyncio.run(pipeline.run_solve())
    trails = _fh_coordinator.solve_gate.take_trailing(pipeline.reads.gate())
    return answer, inner, state["solves"], calls.count("announce"), calls.count("fixed_mode"), trails


R.check("request: one made during the solve is no second solve inside it; one refresh trails it",
        _sp_request() == (None, [None], 1, 2, 0, True), repr(_sp_request()))
R.check("request: an entry released during the solve gets no second announce",
        _sp_request(released=True) == ("shutdown", [None], 1, 1, 0, True), repr(_sp_request(released=True)))
R.check("request: a fixed mode set during the solve drops the request, and still announces",
        _sp_request(mode="comfort") == (None, [None], 1, 2, 1, False), repr(_sp_request(mode="comfort")))


async def _sp_raise(pipeline, state):
    raise RuntimeError("worker gone")


_sp_p, _sp_calls, _, _ = _sp_rig(during=_sp_raise, stopping=True)
_sp_answer = _asyncio.run(_sp_p.run_solve())
R.check("a solve the stop killed answers shutdown and counts no failure",
        _sp_answer == "shutdown" and "failed" not in _sp_calls, f"{_sp_answer!r} {_sp_calls}")
_sp_p, _sp_calls, _, _ = _sp_rig()


def _sp_listener():
    raise RuntimeError("listener")


_sp_first = iter([_sp_listener])
_sp_p.effects = _sp_replace(_sp_p.effects, announce=lambda: next(_sp_first, lambda: None)())
_sp_answer = _asyncio.run(_sp_p.run_solve())
R.check("a listener raising on the first announce is a failed solve and still frees the gate",
        _sp_answer == "solve_failed" and not _sp_p.reads.gate().solving, f"{_sp_answer!r} {_sp_calls}")
_sp_p, _sp_calls, _, _ = _sp_rig(enough=False)
_sp_answer = _asyncio.run(_sp_p.run_solve())
R.check("too few published prices answers no_prices before anything is prepared or solved",
        _sp_answer == "no_prices" and _sp_calls == ["announce", "announce"], f"{_sp_answer!r} {_sp_calls}")

_sp_p, _sp_calls, _, _sp_seen = _sp_rig()
_sp_p.cut()
_sp_empty = list(_sp_calls)
_sp_calls.clear()
_sp_p.hub.result = _SpResult()
_sp_p.cut()
R.check("a re-cut stamps and re-lays the boost; it adopts only where a plan is held, cut by the hub's cutter",
        _sp_empty == ["stamp", "overlay"] and _sp_calls == ["adopt", "stamp", "overlay"]
        and _sp_seen["action"] == {"by": "cutter"}, f"{_sp_empty} {_sp_calls} {_sp_seen.get('action')}")

_sp_record = SimpleNamespace(optimizer=SimpleNamespace)
_sp_p = _sp_rig()[0]
_sp_cold = hasattr(_sp_p._optimizer(_sp_record), "_prev_shipped_plan")
_sp_p.hub.result = _SpResult(power_schedule=_sp_np.array([1.0, 2.0]))
_sp_seed = _sp_p._optimizer(_sp_record)._prev_shipped_plan
_sp_was = _sp_seed.tolist()
_sp_seed[0] = 9.0
R.check("warm start: a held plan seeds the optimizer with a copy; a cold one is left unset",
        not _sp_cold and _sp_was == [1.0, 2.0] and _sp_p.hub.result.power_schedule.tolist() == [1.0, 2.0],
        f"cold set {_sp_cold}, seed {_sp_was}, plan {_sp_p.hub.result.power_schedule}")


def _sp_child(code):
    env = dict(_sp_os.environ, PYTHONPATH=_sp_os.pathsep.join(_sp_os.path.abspath(p) for p in sys.path if p))
    run = _sp_proc.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=60)
    return run.returncode, (run.stdout + run.stderr).strip()[-600:]


_sp_rc, _sp_out = _sp_child("""
import sys
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
c = object.__new__(C)
for name in ("_optimization_result", "_last_optimization", "_solve_failures", "_next_optimization",
             "_current_action", "_fuse_advisor", "_fuse_advisor_due"):
    try:
        setattr(c, name, None)
    except AttributeError:
        continue
    print("writable", name)
c.ordinary = 1
print(c.ordinary, "solve_state" in sys.modules)
""")
R.check("read-only: production's names for what a solve leaves take no assignment (an ordinary one does)",
        _sp_rc == 0 and _sp_out.splitlines()[-1:] == ["1 False"] and "writable" not in _sp_out, f"{_sp_rc} {_sp_out}")
for _sp_module in ("solve_pipeline", "fuse_advisor"):
    _sp_rc, _sp_out = _sp_child(f"import sys, heatpump_optimizer.{_sp_module}\n"
                                "print('heatpump_optimizer.coordinator' in sys.modules)")
    R.check(f"imports: {_sp_module} loads without the coordinator", (_sp_rc, _sp_out) == (0, "False"),
            f"{_sp_rc} {_sp_out}")


R.section("R12-MOVE-M2-SOLVE-PIPELINE: the fuse advisor")

from heatpump_optimizer.fuse_advisor import FuseQuestion, FuseWatch  # noqa: E402
import json as _fa_json  # noqa: E402
from homeassistant.helpers import storage as _fa_storage  # noqa: E402

_FA_OK = {"power_cap_breach_c": 0.0, "projected_peak_kw": 3.0, "min_room_temperature": 20.0,
          "baseline_min_room_temperature": 20.0}
_FA_COLD = {**_FA_OK, "power_cap_breach_c": 2.0, "min_room_temperature": 18.5}
_FA_OLD = {"candidate_kw": 3.68, "feasible": True, "month": "2020-01"}
_FA_THIS = {**_FA_OLD, "month": "2026-01"}


def _fa_house(name, answer, verdict=None, age=0, *, amps=22, blocked=False, admit=True, stored=None):
    """One ``_maybe_run_fuse_advisor``: (verdict, days until it is due, caps asked, loads). ``age``: days since asked."""
    _fh_dt.freeze(_R9F13_NOW)
    c = _r9f13_make("fa_" + name.replace(" ", "_").replace(",", ""), {
        "fuse_guard_enabled": True, "main_fuse_amperes": amps, "main_fuse_phases": 1})[2]
    c._measured_house_power, c._measured_power = 1.0, 0.0
    asked, loads = [], []

    async def simulate(overrides, **_kw):
        asked.append(round(overrides["power_cap_kw"], 3))
        return {"overrides": dict(overrides), **answer}

    async def load(_store):
        loads.append(1)
        return None if stored is None else (dict(stored[0]), _R9F13_NOW + timedelta(days=7 - stored[1]))

    c._simulate_against = simulate
    if verdict is not None:
        c._fuse_advisor, c._fuse_advisor_due = dict(verdict), _R9F13_NOW + timedelta(days=7 - age)
    if blocked:
        c._pump_signals = SimpleNamespace(space_blocked=True, dhw_blocked=False, mode=c._pump_signals.mode)
    try:
        with _sp_mock.patch.object(_fh_coordinator, "_stored_fuse_advisor", load), \
                _sp_mock.patch.object(_fh_coordinator.solve_gate, "admit_background", lambda _gate, _name: _fh_coordinator.solve_gate.Turn() if admit else None):
            _asyncio.run(c._maybe_run_fuse_advisor(None))
    finally:
        _fh_dt.freeze(None)
    at = c._fuse_advisor_due
    return c._fuse_advisor, None if at is None else (at - _R9F13_NOW) / timedelta(days=1), asked, len(loads)


def _fa_verdict(feasible=True, shortfall=0.0):
    return {"candidate_fuse_a": 20, "candidate_kw": 4.6, "comfort_shortfall_c": shortfall,
            "cost_delta_sek_month": None, "current_fuse_a": 22, "feasible": feasible, "month": "2026-01",
            "worst_margin_kw": 1.6}


_FA_FAILED = {"candidate_fuse_a": 20, "error": "boom", "month": "2026-01"}
_FA_CASES = [  # name, arguments, (verdict, days until due, caps asked)
    ("first, feasible", (_FA_OK,), {}, (_fa_verdict(), 7, [3.6])),
    ("first, too cold", (_FA_COLD,), {}, (_fa_verdict(False, 1.5), 7, [3.6])),
    ("first, fails", ({"error": "boom"},), {}, (_FA_FAILED, 1, [3.6])),
    ("fails with a verdict in hand", ({"error": "boom"}, _FA_OLD, 8), {}, (_FA_OLD, 1, [3.6])),
    ("cap not echoed", ({**_FA_OK, "overrides": {}}, _FA_OLD, 8), {}, (_FA_OLD, 1, [3.6])),
    ("fresh this month", (_FA_OK, _FA_THIS, 2), {}, (_FA_THIS, 5, [])),
    ("a week old", (_FA_OK, _FA_THIS, 8), {}, (_fa_verdict(), 7, [3.6])),
    ("month turned", (_FA_OK, _FA_OLD, 2), {}, (_fa_verdict(), 7, [3.6])),
    ("channel blocked", (_FA_OK, _FA_OLD, 8), {"blocked": True}, (_FA_OLD, -1, [])),
    ("not admitted", (_FA_OK, _FA_OLD, 8), {"admit": False}, (_FA_OLD, -1, [])),
    ("stored verdict, fresh", (_FA_OK,), {"stored": (_FA_THIS, 1)}, (_FA_THIS, 6, [])),
    ("stored verdict, old", (_FA_OK,), {"stored": (_FA_OLD, 9)}, (_fa_verdict(), 7, [3.6])),
    ("no fuse", (_FA_OK,), {"amps": 0}, ({}, None, [])),
    ("smallest fuse", (_FA_OK,), {"amps": 6}, ({}, None, [])),
]
_fa_bad = [(name, got, want) for name, args, kw, want in _FA_CASES
           if (got := _fa_house(name, *args, **kw)[:3]) != want]
R.check("the fuse advisor's fourteen cases: verdict, due instant and caps asked", not _fa_bad,
        f"differing (case, got, want): {_fa_bad}")
_fa_got = _fa_house("no fuse stored", _FA_OK, amps=0, stored=(_FA_OLD, 9))
R.check("a house with no fuse asks nothing, not even the store", _fa_got == ({}, None, [], 0), repr(_fa_got))
_fa_got = _fa_house("verdict over store", _FA_OK, _FA_THIS, 2, stored=(_FA_OLD, 9))
R.check("a verdict in hand is not replaced from the store", _fa_got == (_FA_THIS, 5, [], 0), repr(_fa_got))


def _fa_stored(entry):
    """Days until due, read off a ledger file holding ``entry`` through the real store and reader."""
    _fh_dt.freeze(_R9F13_NOW)
    c = _r9f13_make("fa_disk_" + "_".join(entry), {})[2]
    _fa_storage._DISK[c._ledger_store._key] = _fa_json.dumps({"fuse_advisor": _FA_THIS, **entry})
    try:
        got = _asyncio.run(_fh_coordinator._stored_fuse_advisor(c._ledger_store))
    finally:
        _fh_dt.freeze(None)
        _fa_storage._DISK.clear()
    return None if got is None or got[1] is None else (got[1] - _R9F13_NOW) / timedelta(days=1)


_fa_days = [_fa_stored({key: (_R9F13_NOW + timedelta(days=d)).isoformat()})
            for key, d in (("fuse_advisor_due", 6), ("fuse_advisor_due", 30), ("fuse_advisor_at", -2),
                           ("fuse_advisor_at", 3))]
R.check("a stored due instant is kept a week ahead and no further; an older file's stamp is due a week after it",
        _fa_days == [6, 7, 5, 7], repr(_fa_days))


def _fa_saved(due):
    """The ``fuse_advisor_due`` the real ledger save writes for ``due``."""
    c = _r9f13_make(f"fa_save_{due is None}", {})[2]
    c._fuse_advisor_due = due
    try:
        _asyncio.run(c._async_save_ledger())
        return _fa_json.loads(_fa_storage._DISK[c._ledger_store._key])["fuse_advisor_due"]
    finally:
        _fa_storage._DISK.clear()


_fa_got = [_fa_saved(_R9F13_NOW), _fa_saved(None)]
R.check("the ledger saves the due instant as an ISO string, and null when there is none",
        _fa_got == [_R9F13_NOW.isoformat(), None], repr(_fa_got))


def _fa_run(answer=_FA_OK, verdict=None, age=None, *, baseline=1.0, blocked=None):
    """``FuseWatch.review`` alone: the watch and the caps asked. ``age`` is a timedelta."""
    watch, asked = FuseWatch(), []
    if verdict is not None:
        watch.verdict, watch.due = dict(verdict), _R9F13_NOW - age + timedelta(days=7)

    async def load():
        return None

    async def simulate(cap, _turn):
        asked.append(cap)
        return {"overrides": {"power_cap_kw": cap}, **answer}

    _asyncio.run(watch.review(FuseQuestion(
        now=_R9F13_NOW, amps=22, smaller=20, candidate_kw=4.6, stored=load, take_turn=lambda: _fh_coordinator.solve_gate.Turn(),
        baseline_kw=lambda: baseline, simulate=simulate, steady_key="steady"), blocked=blocked))
    return watch, asked


_fa_w = _fa_run({"error": "boom"}, _FA_OLD, timedelta(days=8))[0]
R.check("a failed what-if keeps the verdict in hand and moves only the due instant, to a day ahead",
        _fa_w.verdict == _FA_OLD and _fa_w.due == _R9F13_NOW + timedelta(days=1), f"{_fa_w.verdict} {_fa_w.due}")
_fa_w = _fa_run({"error": "again"}, _FA_FAILED, timedelta(days=8))[0]
R.check("a stored failure is no verdict: the next failure replaces it",
        _fa_w.verdict == {**_FA_FAILED, "error": "again"}, repr(_fa_w.verdict))
_fa_asks = [len(_fa_run(verdict=_FA_THIS, age=a)[1]) for a in (timedelta(days=7), timedelta(days=7, seconds=-1))]
R.check("a verdict of this month is fresh one second short of seven days and due at seven", _fa_asks == [1, 0],
        f"asks at 7 d and 7 d less 1 s: {_fa_asks}")
_fa_feasible = [_fa_run({"power_cap_breach_c": b})[0].verdict["feasible"] for b in (0.05, 0.0501)]
R.check("a breach of exactly 0.05 C is feasible, above it is not", _fa_feasible == [True, False], repr(_fa_feasible))
_fa_caps = _fa_run(baseline=6.0)[1]
R.check("a house alone above the candidate fuse is asked a cap of 0, never below", _fa_caps == [0.0], repr(_fa_caps))
_fa_short = [_fa_run({"power_cap_breach_c": b, "baseline_min_room_temperature": base, "min_room_temperature": low})
             [0].verdict["comfort_shortfall_c"]
             for b, base, low in ((2.0, 20.0, 19.5), (0.3, 20.0, 18.5), (2.0, 20.0, 20.5),
                                  (2.0, None, 19.5), (2.0, 20.0, None))]
R.check("the shortfall is the lesser of the breach and the extra cold, 0 when warmer, the breach unmeasured",
        _fa_short == [0.5, 0.3, 0.0, 2.0, 2.0], repr(_fa_short))


class _FaLog(_sp_log.Handler):
    lines: list = []

    def emit(self, record):
        self.lines.append((record.levelno, record.getMessage()))


_fa_logger = _sp_log.getLogger(FuseWatch.__module__)
_fa_handler, _fa_level = _FaLog(), _fa_logger.level
_fa_logger.addHandler(_fa_handler)
_fa_logger.setLevel(_sp_log.DEBUG)
try:
    _fa_asked = _fa_run(blocked="defrost")[1]
finally:
    _fa_logger.removeHandler(_fa_handler)
    _fa_logger.setLevel(_fa_level)
R.check("a blocked channel asks nothing and says at debug level which mode blocked it",
        not _fa_asked and any(lv == _sp_log.DEBUG and "defrost" in msg for lv, msg in _FaLog.lines),
        f"{_fa_asked} {_FaLog.lines}")


R.section("R12-MOVE-M2-SOLVE-PIPELINE: the solve record's pure rules")

from heatpump_optimizer.solve_record import band_fields, fuse_caps, tariff_fields  # noqa: E402


def _sr_caps(guard, fuse_kw, house):
    caps = fuse_caps(SimpleNamespace(fuse_guard_enabled=guard, fuse_kw=lambda: fuse_kw), _sp_np.array(house))
    return None if caps is None else caps.tolist()


_sr_caps_got = [_sr_caps(False, 5.0, [2.0]), _sr_caps(True, None, [2.0]), _sr_caps(True, 5.0, [8.0, 5.0]),
                _sr_caps(True, 5.0, [2.0, 1.5])]
R.check("fuse caps: none with the guard off or no fuse, else what the house leaves, never negative",
        _sr_caps_got == [None, None, [0.0, 0.0], [3.0, 3.5]], repr(_sr_caps_got))
_SR_MAP = {"peak_price_per_kw": "marginal_price_per_kw", "peak_window_minutes": "window_minutes",
           "peak_count": "peaks_averaged", "peak_distinct_days": "distinct_days", "peak_months": "months",
           "peak_hours": "peak_hours", "peak_weekdays_only": "weekdays_only",
           "peak_offpeak_factor": "offpeak_factor"}
_sr_tariff = SimpleNamespace(**{a: f"<{a}>" for a in _SR_MAP.values()})
_sr_got = tariff_fields(_sr_tariff, 3.5, (4, 2.5))
_sr_want = {**{k: f"<{a}>" for k, a in _SR_MAP.items()}, "peak_threshold_kw": 3.5, "peak_today": (4, 2.5)}
R.check("tariff fields: every tariff attribute under its own field, threshold and today's peak passed through",
        _sr_got == _sr_want and tariff_fields(_sr_tariff, 3.5)["peak_today"] is None, repr(_sr_got))
_sr_bands = [band_fields(SimpleNamespace(source=top, min_source=low, max_kw=3.0, min_kw=0.6))
             for top, low in (("configured", "configured"), ("learned", "configured"), ("configured", "learned"))]
_sr_both = {"max_electrical_power": 3.0, "min_electrical_power": 0.6}
R.check("band fields: none while both ends are configured, both keys once either is learned",
        _sr_bands == [{}, _sr_both, _sr_both], repr(_sr_bands))



def _sp_ladder(amps):
    """The candidate the advisor asks about on a house whose fuse is ``amps``."""
    _fh_dt.freeze(_R9F13_NOW)
    coord, seen = _r9f13_make(f"ladder_{amps}", {"main_fuse_amperes": amps, "main_fuse_phases": 3})[2], []

    async def review(ask, *, blocked):
        seen.append(ask.smaller)

    coord._fuse.review = review
    _asyncio.run(coord._maybe_run_fuse_advisor(None))
    return seen


R.check(
    "a fuse standing on a ladder rating is asked about the rating below it, never about itself; the smallest asks nothing",
    (_sp_ladder(25), _sp_ladder(22), _sp_ladder(16)) == ([20], [20], []),
    repr((_sp_ladder(25), _sp_ladder(22), _sp_ladder(16))),
)


# ``solve_state`` gives the suites a setter, so a production line that still assigned one of
# these names would pass every suite and raise in Home Assistant. The source is read instead.
_SP_VIEWS = {"_optimization_result", "_last_optimization", "_solve_failures", "_next_optimization",
             "_current_action", "_fuse_advisor", "_fuse_advisor_due"}


def _sp_view_stores(source):
    """Lines that store or delete a read-only name on an object, by attribute or by ``setattr``."""
    return [n.lineno for n in _sp_ast.walk(_sp_ast.parse(source))
            if (isinstance(n, _sp_ast.Attribute) and not isinstance(n.ctx, _sp_ast.Load) and n.attr in _SP_VIEWS)
            or (isinstance(n, _sp_ast.Call) and getattr(n.func, "id", "") in ("setattr", "delattr") and len(n.args) > 1
                and isinstance(n.args[1], _sp_ast.Constant) and n.args[1].value in _SP_VIEWS)]


_sp_pkg = _sp_Path(_sp_inspect.getfile(type(_r9f13_make("stores", {})[2]))).parent
_sp_stores = {f.name: lines for f in sorted(_sp_pkg.glob("*.py")) if (lines := _sp_view_stores(f.read_text()))}
R.check(
    "no production line assigns a name the write buffer or the fuse watch owns; five planted stores are each found",
    _sp_stores == {} and _sp_view_stores(
        "c._current_action = {}\nc._solve_failures += 1\nc._fuse_advisor: dict = {}\ndel c._last_optimization\n"
        "setattr(c, '_next_optimization', 1)\nx = c._current_action\nc._current_action_x = 1\n") == [1, 2, 3, 4, 5],
    repr(_sp_stores),
)


def _sp_run_time_imports(source):
    """Package modules ``source`` imports outside an ``if TYPE_CHECKING:`` body."""
    tree = _sp_ast.parse(source)
    typed = {id(n) for g in _sp_ast.walk(tree) if isinstance(g, _sp_ast.If) and getattr(g.test, "id", "") == "TYPE_CHECKING"
             for b in g.body for n in _sp_ast.walk(b)}
    return {m for n in _sp_ast.walk(tree) if isinstance(n, _sp_ast.ImportFrom) and n.level and id(n) not in typed
            for m in ([n.module] if n.module else [a.name for a in n.names])}


_sp_reached = {f: _sp_run_time_imports((_sp_pkg / f"{f}.py").read_text()) for f in ("solve_pipeline", "solve_record", "solve_lead")}
R.check(
    "the pipeline and the record name the solver's types for the type checker only: a run-time import would load the solver",
    _sp_reached == {"solve_pipeline": {"issued_forecasts", "solve_gate", "solve_lead", "payload", "plan_step"},
                    "solve_lead": {"dhw_charges", "plan_step", "thermal_model"},
                    "solve_record": {"const", "draw_range", "entry_config", "payload", "quiet_windows", "rooms", "tariff", "thermal_model"}}
    and _sp_run_time_imports("if False:\n    from .optimizer import X\n") == {"optimizer"},
    repr(_sp_reached),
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


R.section("R12 survivor checks: cycle seam (__init__, const)")
import heatpump_optimizer as _r12c_init  # noqa: E402
from datetime import timezone as _r12c_tz  # noqa: E402
from homeassistant.util import dt as _r12c_dt  # noqa: E402
from heatpump_optimizer import const as _r12c_const  # noqa: E402

_r12c_t0 = datetime(2026, 6, 10, 12, 0, tzinfo=_r12c_tz.utc)
_r12c_orig_now = _r12c_dt.now
try:
    _r12c_dt.now = lambda: _r12c_t0
    _r12c_hass = FakeHass()
    _r12c_payload = {"plan": "exact-boundary"}
    _r12c_init._plan_handovers(_r12c_hass)["e1"] = _r12c_payload
    _r12c_init._handover_stamps(_r12c_hass)["e1"] = _r12c_t0 - timedelta(minutes=15)
    _r12c_exact = _r12c_init._take_fresh_handover(_r12c_hass, "e1", 15.0)
    _r12c_init._plan_handovers(_r12c_hass)["e2"] = _r12c_payload
    _r12c_init._handover_stamps(_r12c_hass)["e2"] = _r12c_t0 - timedelta(minutes=15, seconds=1)
    _r12c_stale = _r12c_init._take_fresh_handover(_r12c_hass, "e2", 15.0)
finally:
    _r12c_dt.now = _r12c_orig_now
R.check(
    "handover at exact update-interval age is still accepted; one second older is dropped",
    _r12c_exact is _r12c_payload and _r12c_stale is None,
    f"exact={_r12c_exact!r} stale={_r12c_stale!r}",
)
R.check(
    "buffer cooling bounds and default fall back on NaN tank volume",
    _r12c_const.buffer_cooling_rate_bounds(float("nan"))
    == (_r12c_const.BUFFER_COOLING_RATE_MIN, _r12c_const.BUFFER_COOLING_RATE_MAX)
    and _r12c_const.default_buffer_cooling_rate(float("nan"))
    == _r12c_const.DEFAULT_BUFFER_COOLING_RATE,
)
R.check(
    "topology_layout_valid returns False for unmodelled and unknown layouts",
    _r12c_const.topology_layout_valid("slab_shunt", throttling=True, two_zone=True, wood_probe=True) is False
    and _r12c_const.topology_layout_valid("no_such_layout", throttling=False, two_zone=False, wood_probe=False) is False,
)
R.section("#5184: an update puts a comfort weight on the currency's own scale, once")
import json as _cl_json  # noqa: E402
from unittest import mock as _cl_mock  # noqa: E402

import heatpump_optimizer as _cl_integ  # noqa: E402
from heatpump_optimizer import const as _cl_const  # noqa: E402
from heatpump_optimizer import coordinator as _cl_co  # noqa: E402
from homeassistant.helpers import storage as _cl_storage  # noqa: E402
from profiles import house as _cl_house  # noqa: E402

_CL_FEED = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home"}
_CL_EUR = 1.0 / 11.3465  # a euro was 11.3465 kronor on 15 December 2026
_CL_OLD = lambda c, l=None, **k: {"comfort": {"configured_weight": c, "learned_weight": l or c, "evidence": 0.0, "overrides": 0, **k}}  # noqa: E731


def _cl_home(name, unit="EUR/kWh", instance="EUR", **options):
    hass, entry = FakeHass(), FakeEntry(entry_id=f"cl_{name}", data=dict(_CL_FEED), options={**_cl_house(), **options})
    hass.config.currency = instance
    hass.states.set("sensor.prices", FakeState("0.2", unit=unit))
    entry.version, entry.minor_version = 7, 4
    return hass, entry


async def _cl_started(hass, entry, stored=None, unread=False):
    await _cl_integ.async_migrate_entry(hass, entry)
    c = _cl_co.HeatPumpOptimizerCoordinator(hass, entry)
    if stored is not None:
        _cl_storage._DISK[c._accuracy_store._store_key] = _cl_json.dumps(stored)
    if unread:
        async def _raise():
            raise OSError("unreadable")
        c._accuracy_store.async_load = _raise
    await c._async_load_accuracy()
    return c


def _cl_force(c):
    """(weight in the plan, its price in the plan, the entry's weight, the entry's mark)."""
    config = c._solve_hubs(4)[0]
    return (round(config.comfort_weight, 2), round(config.comfort_weight * config.money_level / _CL_EUR, 2),
            c.entry.options["comfort_weight"], "comfort_weight_old_scale" in c.entry.options)


async def _cl_update(name, weight, stored=None, *, prices=True, lose_entry=False, unread=False, learn=False, **home):
    """An updated home's first priced cycle and the reload after it: what each leaves, and the entry writes of both."""
    hass, entry = _cl_home(name, comfort_weight=weight, comfort_learning_enabled=learn, **home)
    c = await _cl_started(hass, entry, stored, unread)
    writes = len(hass.config_entries.updated)
    c._prices = [{"total": 0.2}] if prices else []
    if lose_entry:  # Home Assistant stops between the two writes
        hass.config_entries.async_update_entry = lambda *a, **k: None
    await _cl_co._async_restate_comfort(c)
    if lose_entry:
        del hass.config_entries.async_update_entry
    after = await _cl_started(hass, entry)
    after._prices = [{"total": 0.2}]
    await _cl_co._async_restate_comfort(after)
    last = await _cl_started(hass, entry)
    return _cl_force(last), len(hass.config_entries.updated) - writes


_CL_ROWS = {  # (weight, stored record, more) -> (plan weight, in euro terms, entry weight, mark), entry writes
    "turned down": ((0.5, _CL_OLD(0.5)), ((5.0, 5.0, 5.0, False), 1)),
    "far down": ((0.2, _CL_OLD(0.2)), ((2.3, 2.3, 2.3, False), 1)),
    "default": ((5.0, _CL_OLD(5.0)), ((5.0, 5.0, 5.0, False), 0)),
    "turned up": ((10.0, _CL_OLD(10.0)), ((10.0, 10.0, 10.0, False), 1)),
    "no store file": ((0.5,), ((5.0, 5.0, 5.0, False), 1)),
    "store unread": ((0.5, _CL_OLD(0.5), dict(unread=True)), ((5.0, 5.0, 5.0, False), 1)),
    "no comfort record": ((0.5, {"mode": "auto"}), ((5.0, 5.0, 5.0, False), 1)),
    "changed since the last save": ((0.5, _CL_OLD(5.0)), ((5.0, 5.0, 5.0, False), 1)),
    "stopped between the writes": ((0.5, _CL_OLD(0.5), dict(lose_entry=True)), ((5.0, 5.0, 5.0, False), 1)),
    "turned up, stopped between": ((10.0, _CL_OLD(10.0), dict(lose_entry=True)), ((10.0, 10.0, 10.0, False), 1)),
    "no prices yet": ((0.5, _CL_OLD(0.5), dict(prices=False)), ((5.0, 5.0, 5.0, False), 1)),
    "learned down": ((5.0, _CL_OLD(5.0, 1.0), dict(learn=True)), ((5.0, 5.0, 5.0, False), 0)),
    "learned up": ((5.0, _CL_OLD(5.0, 12.0), dict(learn=True)), ((12.0, 12.0, 5.0, False), 0)),
}


def _cl_row(name, weight, stored=None, more=None, **home):
    try:
        return _asyncio.run(_cl_update(name.replace(" ", "_"), weight, stored, **{**(more or {}), **home}))
    except Exception as err:  # noqa: BLE001 - the base has none of this: a raise is the row's answer
        return repr(err)


_cl_got = {name: _cl_row(name, *args) for name, (args, _) in _CL_ROWS.items()}
R.check("#5184: an updated euro home's weight costs what it did, up to the default, whatever its store holds; "
        "once, with one write of the entry, and none where the weight is the default",
        _cl_got == {name: want for name, (_, want) in _CL_ROWS.items()},
        repr({n: (v, _CL_ROWS[n][1]) for n, v in _cl_got.items() if v != _CL_ROWS[n][1]}))
_cl_sek = {w: _cl_row(f"krona {w}", w, _CL_OLD(w), unit="SEK/kWh", instance="SEK") for w in (0.5, 5.0, 10.0)}
R.check("#5184: null, a krona home keeps its weight and its entry is not written",
        all(isinstance(v, tuple) and v[0][0] == v[0][2] == w and v[1] == 0 for w, v in _cl_sek.items()), repr(_cl_sek))
async def _cl_at_once():
    """The plan's weight with learning on, at construction and right after the restating, before any reload."""
    hass, entry = _cl_home("at_once", comfort_weight=0.5, comfort_learning_enabled=True)
    await _cl_integ.async_migrate_entry(hass, entry)
    c = _cl_co.HeatPumpOptimizerCoordinator(hass, entry)
    first = c._solve_hubs(4)[0].comfort_weight
    c._prices = [{"total": 0.2}]
    await _cl_co._async_restate_comfort(c)
    return first, c._solve_hubs(4)[0].comfort_weight


try:
    _cl_now = _asyncio.run(_cl_at_once())
except Exception as _cl_err:  # noqa: BLE001 - as above
    _cl_now = repr(_cl_err)
R.check("#5184: with learning on and nothing stored the first plan has the learner's own floor, as before, "
        "and the next one the restated weight without waiting for the reload", _cl_now == (1.0, 5.0), repr(_cl_now))
_cl_feed = _cl_row("euro feed", 0.5, _CL_OLD(0.5), unit="EUR/kWh", instance="SEK")
R.check("#5184: the feed's own currency decides, not the instance's", _cl_feed == ((5.0, 5.0, 5.0, False), 1), repr(_cl_feed))


async def _cl_late_feed():
    """A euro feed on a krona instance, unavailable when the cycle read the currency and up when it fetched the prices."""
    hass, entry = _cl_home("late_feed", instance="SEK", comfort_weight=0.5)
    hass.states.set("sensor.prices", FakeState("unavailable"))
    c = await _cl_started(hass, entry, _CL_OLD(0.5))
    hass.states.set("sensor.prices", FakeState("0.2", unit="EUR/kWh"))
    c._prices = [{"total": 0.2}]
    await _cl_co._async_restate_comfort(c)
    first = c.currency, c._comfort_learner.per_currency
    c.currency = "EUR"  # the next cycle's own read
    await _cl_co._async_restate_comfort(c)
    return first, entry.options["comfort_weight"]


try:
    _cl_late = _asyncio.run(_cl_late_feed())
except Exception as _cl_err:  # noqa: BLE001 - as above
    _cl_late = repr(_cl_err)
R.check("#5184: nothing is restated while the feed says another currency than the plan uses; the next cycle does",
        _cl_late == (("SEK", False), 5.0), repr(_cl_late))


async def _cl_new_and_later():
    """A weight typed at the new scale: in a home set up on it, and after an update that restated nothing."""
    out = []
    for minor in (_cl_const.CONFIG_ENTRY_MINOR_VERSION, 4):
        hass, entry = _cl_home(f"typed_{minor}")
        entry.minor_version = minor
        if minor != 4:
            entry.options["comfort_weight"] = 0.5
        for _ in range(2):
            c = await _cl_started(hass, entry)
            c._prices = [{"total": 0.2}]
            await _cl_co._async_restate_comfort(c)
            entry.options["comfort_weight"] = 0.5
        out.append(_cl_force(await _cl_started(hass, entry)))
    hass, entry = _cl_home("undone", comfort_weight=0.5)
    entry.minor_version = _cl_const.CONFIG_ENTRY_MINOR_VERSION  # an undone reset puts an old record and weight back, unmarked
    c = await _cl_started(hass, entry, _CL_OLD(0.5))
    await _cl_co._async_restate_comfort(c)
    held = _cl_force(c)[0], c._comfort_learner.per_currency  # no prices held yet: nothing is restated
    c._prices = [{"total": 0.2}]
    await _cl_co._async_restate_comfort(c)
    out.append((held, entry.options["comfort_weight"]))
    hass, entry = _cl_home("unset")
    entry.options.pop("comfort_weight", None)
    c = await _cl_started(hass, entry, _CL_OLD(5.0))
    c._prices = [{"total": 0.2}]
    await _cl_co._async_restate_comfort(c)
    out.append("comfort_weight" in entry.options)
    hass, entry = _cl_home("rollback", unit="NOK/kWh")
    c = await _cl_started(hass, entry)
    c._apply_learner_payloads({"comfort": _CL_OLD(5.0, 3.0)["comfort"]})  # a snapshot from before the update
    c._prices = [{"total": 0.2}]
    await _cl_co._async_restate_comfort(c)
    learned = [c._comfort_learner.learned_weight]
    c._apply_learner_payloads({"comfort": _CL_OLD(5.0, 3.0, per_currency=True)["comfort"]})  # and one from after it
    return out, [*learned, c._comfort_learner.learned_weight]


try:
    _cl_typed = _asyncio.run(_cl_new_and_later())
except Exception as _cl_err:  # noqa: BLE001 - as above
    _cl_typed = repr(_cl_err)
async def _cl_rolled_back():
    """A weight typed again on the new scale, then the product's own rollback to a snapshot the release before took."""
    out = []
    for typed, learned in ((0.5, 3.0), (5.0, 3.0), (5.0, 12.0)):
        hass, entry = _cl_home(f"rolled_{typed}_{learned}", comfort_weight=0.5)
        c = await _cl_started(hass, entry, _CL_OLD(0.5, learned))
        c._prices = [{"total": 0.2}]
        before = {**c._learner_snapshot_payloads(), "comfort": _CL_OLD(0.5, learned)["comfort"]}
        await _cl_co._async_restate_comfort(c)
        entry.options["comfort_weight"] = typed
        c = await _cl_started(hass, entry)
        c._prices, c._snapshots_loaded = [{"total": 0.2}], True
        c._snapshot_ring.take(_fh_dt.now(), before, {"temperature_bias": 0.1}, True)
        restored = await c.async_restore_learned_snapshot()
        await _cl_co._async_restate_comfort(c)
        out.append((restored, entry.options["comfort_weight"], c._comfort_learner.configured_weight, c._comfort_learner.learned_weight))
    return out


try:
    _cl_roll = _asyncio.run(_cl_rolled_back())
except Exception as _cl_err:  # noqa: BLE001 - as above
    _cl_roll = repr(_cl_err)
R.check("#5184: a rollback to an older snapshot moves no setting; what was learned comes back where the weight still means the "
        "same, on the new scale, and not where it was typed anew",
        _cl_roll == [(True, 0.5, 0.5, 0.5), (True, 5.0, 5.0, 5.0), (True, 5.0, 5.0, 12.0)], repr(_cl_roll))


async def _cl_krona_cycles():
    """What a krona home's later cycles publish, and its weight typed since once the feed turns to euro."""
    hass, entry = _cl_home("krona_later", unit="SEK/kWh", instance="SEK", comfort_weight=0.5)
    c = await _cl_started(hass, entry, _CL_OLD(0.5))
    c._prices, seen = [{"total": 0.2}], []
    for _ in range(3):
        await _cl_co._async_restate_comfort(c)
        seen.append(c._ctx)
    entry.options["comfort_weight"] = 1.0
    for unit in ("SEK/kWh", "EUR/kWh"):
        hass.states.set("sensor.prices", FakeState("0.2", unit=unit))
        c = await _cl_started(hass, entry)
        c._prices = [{"total": 0.2}]
        await _cl_co._async_restate_comfort(c)
    return seen[1] is seen[0] and seen[2] is seen[0], entry.options["comfort_weight"], "comfort_weight_old_scale" in entry.options


try:
    _cl_krona = _asyncio.run(_cl_krona_cycles())
except Exception as _cl_err:  # noqa: BLE001 - as above
    _cl_krona = repr(_cl_err)
R.check("#5184: a krona home is restated in one cycle and not in every one, and a weight it typed since stands when its feed turns to euro",
        _cl_krona == (True, 1.0, False), repr(_cl_krona))
R.check("#5184: a weight set on the new scale is kept as typed; one an undone reset or an older snapshot brings back is "
        "restated once prices are held; a weight never stored stays unstored",
        _cl_typed == ([(0.5, 0.5, 0.5, False)] * 2 + [((0.5, False), 5.0), False], [3.1, 3.0]), repr(_cl_typed))


async def _cl_before_the_read():
    """What is restated when the startup read, or an older snapshot of another weight, lands first."""
    hass, entry = _cl_home("reading", comfort_learning_enabled=True)
    await _cl_integ.async_migrate_entry(hass, entry)
    c = _cl_co.HeatPumpOptimizerCoordinator(hass, entry)
    _cl_storage._DISK[c._accuracy_store._store_key] = _cl_json.dumps(_CL_OLD(5.0, 12.0))
    waited = c._accuracy_store.async_wait_for_read

    async def _landing():
        c._accuracy_store.async_wait_for_read = waited
        await c._async_load_accuracy()
    c._accuracy_store.async_wait_for_read, c._prices = _landing, [{"total": 0.2}]
    c._comfort_learner.per_currency = False
    await _cl_co._async_restate_comfort(c)
    read = c._comfort_learner.learned_weight, c._comfort_learner.per_currency
    hass, entry = _cl_home("rolled", comfort_weight=0.5)
    c = await _cl_started(hass, entry, _CL_OLD(0.5))
    c._apply_learner_payloads({"comfort": _CL_OLD(5.0)["comfort"]})
    c._prices = [{"total": 0.2}]
    await _cl_co._async_restate_comfort(c)
    return read, entry.options["comfort_weight"]


try:
    _cl_read = _asyncio.run(_cl_before_the_read())
except Exception as _cl_err:  # noqa: BLE001 - as above
    _cl_read = repr(_cl_err)
R.check("#5184: the restating waits for the record being read, and a rollback to another weight before it loses nothing",
        _cl_read == ((12.0, True), 5.0), repr(_cl_read))


def _cl_marked(minor, weight, known):
    """Whether the migration of a release whose minor version is ``known`` marks the weight of an entry at ``minor``."""
    hass, entry = _cl_home("marked", comfort_weight=weight)
    entry.minor_version, was = minor, _cl_integ.CONFIG_ENTRY_MINOR_VERSION
    _cl_integ.CONFIG_ENTRY_MINOR_VERSION = known
    try:
        _asyncio.run(_cl_integ.async_migrate_entry(hass, entry))
    finally:
        _cl_integ.CONFIG_ENTRY_MINOR_VERSION = was
    return "comfort_weight_old_scale" in entry.options


_cl_marks = [_cl_marked(*row) for row in ((4, 0.5, 5), (4, 5.0, 5), (4, 0.5, 6), (5, 0.5, 6))]
R.check("#5184: the migration marks a weight that is not the default, in an entry of before 7.5 only",
        _cl_marks == [True, False, True, False], repr(_cl_marks))


async def _cl_cycle():
    """The cycle itself restates, and the level reaches the plan and the card's what-if."""
    hass, entry = _cl_home("cycle", comfort_weight=0.5)
    c = await _cl_started(hass, entry, _CL_OLD(0.5))
    c._prices = [{"total": 0.2}]

    async def _none(*_a, **_k):
        return ()
    c._async_read_inputs, c._actuate_plan, c._mode = _none, _none, _cl_const.MODE_OFF
    await c._async_update_data()

    asked = []

    async def _keep(_hass, optimizer, _inputs):
        asked.append(optimizer.config.money_level)
        raise RuntimeError("the job is the measurement")

    now = _cl_co.dt_util.now()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    c._prices = [{"starts_at": (midnight + timedelta(hours=h)).isoformat(), "total": 0.2} for h in range(48)]
    record = c._solve_record(_cl_co.plan_step_start(now), c._forecast_arrays(now))
    with _cl_mock.patch.object(_cl_co, "_await_optimize", _keep), _cl_mock.patch.object(
            _cl_co.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: object())):
        await c.async_simulate({"target_temp": 20.5}, limited=False)
    return entry.options["comfort_weight"], [record.config.money_level, *asked]


try:
    _cl_cyc = _asyncio.run(_cl_cycle())
except Exception as _cl_err:  # noqa: BLE001 - as above
    _cl_cyc = repr(_cl_err)
R.check("#5184: the cycle restates the weight, and the plan and the what-if are handed the currency's level",
        _cl_cyc == (5.0, [_CL_EUR, _CL_EUR]), repr(_cl_cyc))

R.section("R12-OWNER-EMITTER-CONDUCTANCE part 2: the emitters an entry lists, at setup and in a cycle")

import heatpump_optimizer as _ek_integration


def _ek_notices(stored):
    """The repair notices on unknown emitters after ``stored`` is set up, and again after a second setup."""
    day = _fh_dt.now().replace(hour=0, minute=0, second=0, microsecond=0)
    hass = FakeHass({"sensor.prices": FakeState("0.5", attributes={
        "raw_today": [{"start": (day + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]})})
    entry = FakeEntry(data={**_LC_DATA, _br_const.CONF_ZONE_EMITTERS: stored}, entry_id="ek")
    seen = []
    for _ in range(2):
        _asyncio.run(_ek_integration.async_setup_entry(hass, entry))
        seen.append([kw["translation_placeholders"] for _domain, key, kw in getattr(hass, "issues", []) if key == "emitter_kind_unknown"])
    return seen


_ek_odd = _ek_notices({"upper": [{"kind": "ceiling"}, {"kind": "floor"}], "lower": [{"kind": "ceiling"}]})
_ek_known = _ek_notices({"upper": [{"kind": "fan_convectors"}]})
R.check("an emitter kind this version does not know raises one repair notice naming it, however often it is stored; a known one none",
        [row[:1] for row in _ek_odd] == [[{"kinds": "ceiling"}]] * 2 and len(_ek_odd[0]) == 1 and _ek_known == [[], []], f"{_ek_odd} {_ek_known}")


def _ek_cycle(state):
    """A cycle of a two-floor house whose upper fan convectors' entity reads ``state``: the live model's still
    zones, those a solve plans with, and whether the emitters' evidence was refused."""
    fan = {} if state is None else {_br_const.CONF_UPPER_FAN_ENTITY: "binary_sensor.fan"}
    hass = FakeHass({} if state is None else {"binary_sensor.fan": FakeState(state)})
    coord = _br_co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={
        **_LC_DATA, _br_const.CONF_TWO_ZONE_MODE: "on", _br_const.CONF_UPPER_EMITTER: "radiators", _br_const.CONF_LOWER_EMITTER: "floor",
        _br_const.CONF_ZONE_EMITTERS: {"upper": [{"kind": "fan_convectors"}]}, "mixing_valve_mode": "manual", **fan}, entry_id=f"ek-{state}"))
    _ek_el = _br_co.thermal_learning.emitter_learning
    seen, observe = [], _ek_el.EmitterLearner.observe
    with _ek_mock.patch.object(_ek_el.EmitterLearner, "observe", lambda self, p, s: seen.append(not s.water_moves[0]) or observe(self, p, s)):
        _asyncio.run(coord._update_current_state())
    return coord._thermal_model.params.still_fans, coord._solve_hubs(4)[1].still_fans, seen


_ek_got = {state: _ek_cycle(state) for state in ("off", "on", "unavailable", None)}
R.check("a fan that reads off stands in the live model and voids the evidence, while the plan takes it as running; on, unread or without an entity it runs",
        _ek_got == {"off": (("upper",), (), [True]), **{state: ((), (), [False]) for state in ("on", "unavailable", None)}}, f"{_ek_got}")


R.section("R13-SOLVE-INPUTS: the plan and every what-if are bounded by one set of readings")
import asyncio as _osb_aio  # noqa: E402
import dataclasses as _osb_dc  # noqa: E402
from datetime import datetime as _osb_dt, timedelta as _osb_td  # noqa: E402
from unittest import mock as _osb_mock  # noqa: E402

from harness import FakeEntry as _OsbEntry, FakeHass as _OsbHass, FakeState as _OsbState  # noqa: E402
from homeassistant.util import dt as _osb_clock  # noqa: E402
from plants import _LC_DATA as _OSB_DATA  # noqa: E402

from heatpump_optimizer import coordinator as _osb_cm  # noqa: E402


def _osb_coord(extra={}):
    """A house at 21 °C in and -5 °C out with a day of published prices from ``_OSB_T0``."""
    hass = _OsbHass()
    hass.states.set("sensor.indoor", _OsbState("21.0"))
    hass.states.set("sensor.outdoor", _OsbState("-5.0"))
    coord = _osb_cm.HeatPumpOptimizerCoordinator(hass, _OsbEntry(data={
        **_OSB_DATA, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", **extra}))
    coord._prices = [{"starts_at": (_OSB_T0 + _osb_td(hours=h)).isoformat(), "total": 0.5 + 0.2 * (h % 4)} for h in range(24)]
    coord._ctx.publish(coord, _osb_cm.replace(_osb_cm._ctx_of(coord)._current_state, room_temperature=21.0, outdoor_temperature=-5.0))
    return coord


# One builder: an ask that changes nothing is solved from the plan's own inputs, in every kind of house.
def _osb_diff(a, b, path=""):
    """The dotted names of the fields in which two solves' records differ."""
    if _osb_dc.is_dataclass(a) and _osb_dc.is_dataclass(b):
        return [x for f in _osb_dc.fields(a) if not f.name.endswith("_cache")
                for x in _osb_diff(getattr(a, f.name), getattr(b, f.name), f"{path}.{f.name}")]
    if isinstance(a, np.ndarray) and isinstance(b, np.ndarray):
        return [] if a.shape == b.shape and repr(a.tolist()) == repr(b.tolist()) else [path]
    same = a.__dict__ if hasattr(a, "__dict__") else a, b.__dict__ if hasattr(b, "__dict__") else b
    return [] if repr(same[0]) == repr(same[1]) else [path]


def _osb_pins(c):
    start, end, expiry = ((_OSB_T0 + _osb_td(hours=h)).isoformat() for h in (2, 5, 12))
    c._manual_override = _osb_cm.ManualOverride.from_dict({"space_slots": [{"start": start, "end": end}], "dhw_slots": None, "expires_at": expiry})


def _osb_free_heat(c):
    c._external_heat_forecast = lambda n: np.r_[np.full(8, 1.5), np.zeros(n - 8)]


def _osb_away(hours):
    return lambda c: setattr(c, "_away_state", _osb_cm.away_mode.AwayState(
        active=True, setback_temperature=16.0, target_temperature=16.0, hours_until_return=hours,
        return_time=None if hours is None else _OSB_T0 + _osb_td(hours=hours)))


_OSB_T0 = _osb_dt(2026, 12, 15, 12, 0, tzinfo=_osb_clock.DEFAULT_TIME_ZONE)
_OSB_ROOM = {"room": False}
_OSB_FUSE = {"fuse_guard_enabled": True, "main_fuse_amperes": 16}
#: House: its options, what its live state holds, and the record field that state puts in the plan (None: a plain house).
_OSB_HOUSES = {
    "one zone": ({}, None, None),
    "two zones, hot water": ({"two_zone_mode": "on", "dhw_tank_volume": 200.0}, None, None),
    "buffer tank, manual valve": ({"buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}, None, None),
    "buffer tank, smart valve": ({"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_read"}, None, None),
    "manual pins": ({}, _osb_pins, "space_pins"),
    "fuse guard": (_OSB_FUSE, lambda c: setattr(c, "_measured_house_power", 8.0), "power_caps_extra"),
    "learned capacity": ({"capacity_curve_enabled": True},
                         lambda c: c._learned.capacity_envelope.update({b: [4.0, 500] for b in range(-6, 6)}), "power_caps_extra"),
    "free heat": ({}, _osb_free_heat, "external_heat_kw"),
    "room source": ({}, lambda c: _OSB_ROOM.update(room=True), "room_heat_kw"),
    "economy": ({}, lambda c: setattr(c, "_mode", _osb_cm.MODE_ECONOMY), "unwidened_min_temp"),
    "away": ({"dhw_tank_volume": 200.0}, _osb_away(None), "away_floor_drop_c"),
    "away, back in 6 h": ({"dhw_tank_volume": 200.0}, _osb_away(6.0), "away_floor_drop_c"),
}


async def _osb_jobs(extra, state, asks, based=(False, True)):
    """The live record of one house, and the job each ask hands the solver: the card's, then the background's."""
    coord, jobs = _osb_coord(extra), []
    _OSB_ROOM["room"] = False
    if state is not None:
        state(coord)
    room = _osb_cm.room_source.forecast

    async def _keep(_hass, optimizer, inputs):
        jobs.append((optimizer.config, optimizer.model.params, inputs))
        raise RuntimeError("the job is the measurement")

    with _osb_mock.patch.object(_osb_cm, "_await_optimize", _keep), _osb_mock.patch.object(
            _osb_cm.room_source, "forecast", lambda *a, **k: np.full((a[3], 1), 0.4) if _OSB_ROOM["room"] else room(*a, **k)), \
            _osb_mock.patch.object(_osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: object())):
        record = coord._solve_record(_osb_cm.plan_step_start(_OSB_T0), coord._forecast_arrays(_OSB_T0))
        for base in based:
            for ask in asks(record):
                await (coord._simulate_against(ask, base=record) if base else coord.async_simulate(ask, limited=False))
    return coord, record, jobs


def _osb_run(*args, **kwargs):
    _osb_clock.freeze(_OSB_T0)
    try:
        return _osb_aio.run(_osb_jobs(*args, **kwargs))
    finally:
        _osb_clock.freeze(None)


def _osb_same(record):
    return [{"comfort_weight": record.config.comfort_weight}]  # restated, so a background ask is solved too


_osb_wrong, _osb_idle = {}, []
for _osb_name, (_osb_extra, _osb_state, _osb_field) in _OSB_HOUSES.items():
    _, _osb_rec, _osb_got = _osb_run(_osb_extra, _osb_state, _osb_same)
    _osb_live = (_osb_rec.config, _osb_rec.params, _osb_rec.inputs)
    _osb_wrong[_osb_name] = [_osb_diff(live, job) for got in _osb_got for live, job in zip(_osb_live, got)]
    if _osb_field is not None and all(getattr(o, _osb_field, None) is None for o in (
            _osb_rec.config, _osb_rec.inputs.limits, _osb_rec.inputs.forecast)):
        _osb_idle.append(_osb_name)
R.check(
    "an ask that changes nothing is solved from the plan's own configuration, house and inputs, for the card and for a "
    "background ask, in every kind of house; each house with a limit of its own has it in the plan (precondition)",
    not _osb_idle and all(len(w) == 6 and not any(w) for w in _osb_wrong.values()),
    f"no limit in the plan: {_osb_idle}; differing: { {k: w for k, w in _osb_wrong.items() if any(w) or len(w) != 6} }",
)

# An ask tightens or moves a limit the plan has; it never starts from empty.
_, _osb_rec, ((_, _, _osb_low), (_, _, _osb_high)) = _osb_run(
    _OSB_FUSE, lambda c: setattr(c, "_measured_house_power", 8.0), lambda _r: [{"power_cap_kw": 1.0}, {"power_cap_kw": 5.0}], (False,))
_osb_fuse = _osb_rec.inputs.limits.power_caps_extra
_osb_wood = {"wood_slots": [{"start": (_OSB_T0 + _osb_td(hours=1)).isoformat(), "end": (_OSB_T0 + _osb_td(hours=2)).isoformat(),
                             "liters": 40.0}],
             "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 700.0, "wood_furnace_efficiency": 70.0}
_osb_burn = [_osb_run({}, state, lambda _r: [_osb_wood], (False,))[2] for state in (None, _osb_free_heat)]
_osb_heat = [None if not got else got[0][2].forecast.external_heat_kw for got in _osb_burn]
R.check(
    "an asked power cap under the fuse's ceiling takes its place and one over it changes nothing; asked firewood is "
    "added to the heat already forecast",
    1.0 < float(np.min(_osb_fuse)) < 5.0 and np.array_equal(_osb_low.limits.power_caps_extra, np.minimum(_osb_fuse, 1.0))
    and np.array_equal(_osb_high.limits.power_caps_extra, _osb_fuse)
    and all(h is not None for h in _osb_heat) and float(np.max(_osb_heat[0])) > 0.0
    and np.allclose(_osb_heat[1] - _osb_heat[0], np.r_[np.full(8, 1.5), np.zeros(len(_osb_heat[0]) - 8)]),
    f"fuse {_osb_fuse[:1]} low {_osb_low.limits.power_caps_extra[:1]} high {_osb_high.limits.power_caps_extra[:1]} "
    f"wood {[None if h is None else h[:10].round(2).tolist() for h in _osb_heat]}",
)

# A floor asked for is the one a house configured with it plans, whatever floor the 15 °C limit has already cut.
def _osb_modes(*modes):
    def state(c):
        if "economy" in modes:
            c._mode = _osb_cm.MODE_ECONOMY
        c._learned.vent_cusum.tripped = "window" in modes
    return state


_osb_floor = []
for _osb_mode in ((), ("economy",), ("window",), ("economy", "window")):
    _osb_as = {v: _osb_run({"min_temperature": v, "open_window_relax_enabled": True}, _osb_modes(*_osb_mode), lambda _r: [
        {"min_temp": a} for a in (16.0, 17.0, 20.0)]) for v in (16.0, 17.0, 20.0)}
    _osb_floor += [(_osb_mode, had, ask, (job[0].min_temp, job[0].unwidened_min_temp), (_osb_as[ask][1].config.min_temp, _osb_as[ask][1].config.unwidened_min_temp))
                   for had, (_, _, jobs) in _osb_as.items() for ask, job in zip((16.0, 17.0, 20.0) * 2, jobs)]
R.check(
    "a minimum temperature asked for is widened by economy and an open window as the same figure configured is, from any floor in force, for the card and for a background ask; with neither it is the one asked for (null)",
    len(_osb_floor) == 72 and all(got == want for *_, got, want in _osb_floor)
    and {got for mode, _, ask, got, _ in _osb_floor if ask == 20.0} == {(20.0, None), (18.5, 20.0), (19.0, 20.0), (17.5, 20.0)},
    f"{[row for row in _osb_floor if row[3] != row[4]]} {sorted({row[3][0] for row in _osb_floor if row[2] == 20.0})}",
)


# A month's figure is solved without what ends within the horizon, whatever the house does this minute; the horizon's own is solved with it.
async def _osb_months(state, asks):
    coord = _osb_coord({"dhw_tank_volume": 200.0, "fuse_guard_enabled": True, "main_fuse_amperes": 16, "main_fuse_phases": 3})
    coord._measured_house_power = 0.5
    if state is not None:
        state(coord)
    record = coord._solve_record(_osb_cm.plan_step_start(_OSB_T0), coord._forecast_arrays(_OSB_T0))
    plan = _osb_cm.optimize_in_process(_osb_cm.HeatPumpOptimizer(_osb_cm.ThermalModel(record.params), record.config), record.inputs)
    solves = []

    def _solved(*job):
        solves.append(1)
        return plan_of(*job)

    async def _solve(_hass, *job):
        return _solved(*job)

    async def _here(_hass, fn, *args):
        return fn(*args)

    plan_of, out = _osb_cm.optimize_in_process, {}
    with _osb_mock.patch.multiple(_osb_cm, _await_optimize=_solve, _await_off_loop=_here, optimize_in_process=_solved), _osb_mock.patch.object(
            _osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: plan)):
        for name, ask in asks.items():
            solves.clear()
            got = await coord.async_simulate(ask, limited=False, steady=True)
            out[name] = (got[_osb_cm.whatif.STEADY_KEY], got.get(_osb_cm.price_tiles.SHIFTED_KEY)), got["cost_delta"], len(solves)
    return out


_osb_clock.freeze(_OSB_T0)
try:
    _osb_month = {name: _osb_aio.run(_osb_months(state, {"floor": {"min_temp": 18.0}, "cap": {"power_cap_kw": 3.0}, "schedule": {"target_temp": 22.0, "comfort_temp_day": 22.0}}))
                  for name, state in {"quiet": None, "a car on charge": lambda c: setattr(c, "_measured_house_power", 9.0),
                                      "manual plan": _osb_pins, "a fire": _osb_free_heat}.items()}
finally:
    _osb_clock.freeze(None)
R.check(
    "the month's figure of a floor, of a cap and of a schedule, both ends of its range, is the same with a car on charge, a manual plan or a fire as in a quiet house, and the plan's own difference is not (null)",
    all({ask: got[0] for ask, got in house.items()} == {ask: got[0] for ask, got in _osb_month["quiet"].items()} for house in _osb_month.values())
    and None not in _osb_month["quiet"]["schedule"][0] and all(got[0][0] for got in _osb_month["quiet"].values())
    and all(any(got[1] != _osb_month["quiet"][ask][1] for ask, got in house.items()) for name, house in _osb_month.items() if name != "quiet"),
    repr(_osb_month),
)
R.check(
    "the far end of a schedule's range takes a solve of its own only where something that ends today bounds the plan",
    {name: house["schedule"][2] for name, house in _osb_month.items()} == {"quiet": 1, "a car on charge": 2, "manual plan": 2, "a fire": 2},
    repr({name: house["schedule"][2] for name, house in _osb_month.items()}),
)


# The pins of an ask stand on the grid its solve starts on, though a quarter turns while the ask is read.
def _osb_turned():
    coord = _osb_coord()
    _osb_pins(coord)
    horizon = coord._forecast_arrays(_OSB_T0)
    want = coord._manual_pins(_OSB_T0, len(horizon.prices))[0]
    _osb_clock.freeze(_OSB_T0 + _osb_td(minutes=15))
    return np.array_equal(want, _osb_cm._capture_whatif(coord, horizon, _osb_cm._ctx_of(coord)._thermal_params, _OSB_T0).space_pins, equal_nan=True)


_osb_clock.freeze(_OSB_T0)
try:
    _osb_grid = _osb_turned()
finally:
    _osb_clock.freeze(None)
R.check("an ask's pins stand on the grid of the solve's start when a quarter turns meanwhile", _osb_grid, repr(_osb_grid))


# A manual plan that has expired pins no ask, and an ask leaves it for the next solve to drop.
def _osb_expired(c):
    _osb_pins(c)
    c._manual_override.expires_at = _OSB_T0 - _osb_td(minutes=1)


async def _osb_late(state):
    coord = _osb_coord()
    state(coord)
    horizon = coord._forecast_arrays(_OSB_T0)
    got = _osb_cm._capture_whatif(coord, horizon, _osb_cm._ctx_of(coord)._thermal_params, _OSB_T0)
    return got.space_pins is not None, coord._manual_override is not None


_osb_clock.freeze(_OSB_T0)
try:
    _osb_kept = [_osb_aio.run(_osb_late(s)) for s in (_osb_expired, _osb_pins)]
finally:
    _osb_clock.freeze(None)
R.check("an expired manual plan pins no what-if and is not dropped by one; one in force pins it (null)",
        _osb_kept == [(False, True), (True, True)], repr(_osb_kept))


# D1-s3-82: the slot a failed ask spent holds its failure, never the answer before it.
async def _osb_fail(limited):
    coord = _osb_coord()
    held = _osb_cm.whatif.state_for(coord)
    held.answer = {"cost_delta": -1.0}

    async def _boom(*_a, **_k):
        raise RuntimeError("worker exploded")

    with _osb_mock.patch.object(_osb_cm, "_await_optimize", _boom), _osb_mock.patch.object(
            _osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: object())):
        first = await coord.async_simulate({}, limited=limited)
        if not limited:
            return first, held.answer
        return first, await coord.async_simulate({}, limited=True)


_osb_clock.freeze(_OSB_T0)
try:
    _osb_user, _osb_back = (_osb_aio.run(_osb_fail(limited)) for limited in (True, False))
finally:
    _osb_clock.freeze(None)
R.check(
    "D1-s3-82: the call after a failed what-if answers that failure, rate-limited; a background ask's failure leaves the card's answer (null)",
    _osb_user == ({"error": "worker exploded", "rate_limited": False}, {"error": "worker exploded", "rate_limited": True})
    and _osb_back == ({"error": "worker exploded", "rate_limited": False}, {"cost_delta": -1.0}),
    repr((_osb_user, _osb_back)),
)


# A refused ask starts no solve, so it spends no slot and leaves the answer held; a background ask hands its answer back.
async def _osb_edges():
    coord = _osb_coord()
    held = _osb_cm.whatif.state_for(coord)
    held.answer = {"cost_delta": -1.0}

    async def _boom(*_a, **_k):
        raise RuntimeError("worker exploded")

    record = coord._solve_record(_osb_cm.plan_step_start(_OSB_T0), coord._forecast_arrays(_OSB_T0))
    unplanned = await coord._simulate_against({"power_cap_kw": 1.0}, base=record)
    with _osb_mock.patch.object(_osb_cm, "_await_optimize", _boom), _osb_mock.patch.object(
            _osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: object())):
        refused = await coord.async_simulate({"dhw_windows": "nonsense"})
        kept = held.last_at, dict(held.answer)
        failed = await coord._simulate_against({"power_cap_kw": 1.0}, base=record)
    return unplanned.get("error"), "error" in refused, kept, failed.get("error")


_osb_clock.freeze(_OSB_T0)
try:
    _osb_edge = _osb_aio.run(_osb_edges())
finally:
    _osb_clock.freeze(None)
R.check(
    "a refused what-if spends no slot and leaves the held answer; a background ask answers no_plan before a plan and its failure after",
    _osb_edge == ("no_plan", True, (None, {"cost_delta": -1.0}), "worker exploded"),
    repr(_osb_edge),
)


# The card's ask is refused without a plan and without prices, and one that a newer ask overtook solves nothing.
async def _osb_queue():
    unplanned, unpriced, coord = _osb_coord(), _osb_coord(), _osb_coord()
    held, solved, release = _osb_cm.whatif.state_for(coord), [], _osb_aio.Event()

    async def _slow(_hass, optimizer, _inputs):
        solved.append(optimizer.config.target_temp)
        await release.wait()
        raise RuntimeError("worker exploded")

    unpriced._prices = []
    release.set()  # only the overlapping asks wait
    with _osb_mock.patch.object(_osb_cm, "_await_optimize", _slow), _osb_mock.patch.object(
            _osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda c: None if c is unplanned else object())):
        errors = [(await c.async_simulate({})).get("error") for c in (unplanned, unpriced)]
        release.clear()
        asks = []
        for target in (20.0, 20.5, 22.0):
            held.last_at = None  # a solve longer than the limiter's interval reopens the slot
            asks.append(_osb_aio.ensure_future(coord.async_simulate({"target_temp": target})))
            for _ in range(5):  # to where it waits
                await _osb_aio.sleep(0)
        release.set()
        return errors, [(await a)["rate_limited"] for a in asks], solved


_osb_clock.freeze(_OSB_T0)
try:
    _osb_queued = _osb_aio.run(_osb_queue())
finally:
    _osb_clock.freeze(None)
R.check(
    "the card's what-if answers no_plan before a plan and no_prices without prices; of three overlapping asks the one in the middle is overtaken and solves nothing",
    _osb_queued == (["no_plan", "no_prices"], [False, True, False], [20.0, 22.0]),
    repr(_osb_queued),
)


# What a background ask answers: a paced degree tile the thermostat's side alone, another the whole figure, the month's only when asked.
async def _osb_answers():
    coord = _osb_coord()
    record = coord._solve_record(_osb_cm.plan_step_start(_OSB_T0), coord._forecast_arrays(_OSB_T0))
    plan = _osb_cm.optimize_in_process(_osb_cm.HeatPumpOptimizer(_osb_cm.ThermalModel(record.params), record.config), record.inputs)
    solves = []

    async def _solve(_hass, optimizer, inputs):
        solves.append(1)
        return _osb_cm.optimize_in_process(optimizer, inputs)

    async def _here(_hass, fn, *args):
        return fn(*args)

    out = {}
    with _osb_mock.patch.multiple(_osb_cm, _await_optimize=_solve, _await_off_loop=_here), _osb_mock.patch.object(
            _osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: plan)), \
            _osb_mock.patch.object(_osb_cm, "_publish_uncycled", _osb_mock.AsyncMock()):
        for name, paced, steady in (("paced", True, False), ("whole", False, False), ("month", False, True)):
            with _osb_mock.patch.object(_osb_cm.solve_gate, "turn_for", lambda *_a, paced=paced: _osb_cm.solve_gate.Turn(paced=paced)):
                solves.clear()
                got = await coord._simulate_against({"power_cap_kw": 2.0}, base=record, steady=steady) or {}
                out[name] = (len(solves), "monthly_held_cost_delta" in got, "cost_delta" in got, _osb_cm.whatif.STEADY_KEY in got)
    return out


_osb_clock.freeze(_OSB_T0)
try:
    _osb_answer = _osb_aio.run(_osb_answers())
finally:
    _osb_clock.freeze(None)
R.check(
    "a paced background ask solves nothing and answers the thermostat's figure alone; an unpaced one solves and answers all but the month's figure, which only a steady ask adds",
    _osb_answer == {"paced": (0, True, False, False), "whole": (1, True, True, False), "month": (1, True, True, True)},
    repr(_osb_answer),
)


# The live plan reads the silent-mode sensors as it always did: a slot an older release stored as a list is unset, and hass remembers who polls.
_OSB_SILENT = {"quiet_silent_windows": "13:00-20:00", "silent_mode_power_fraction": 0.9}
_OSB_SLOTS = ("heat_pump_capacity_limited_entity", "heat_pump_power_entity", "compressor_freq_entity", "compressor_freq_sensor")


def _osb_cap(extra, state=None):
    record = _osb_run({**_OSB_SILENT, **extra}, state, lambda _r: [])[1]
    caps = record.inputs.limits.power_caps_extra
    return None if caps is None else caps.tolist()


def _osb_died(polled):
    """A pump drawing 4.2 kW whose silent flag went quiet on ``on`` 7 h ago; ``polled``: its source had been seen polling."""
    def state(c):
        if polled:  # the live reader sees it repeat its state an hour before the last
            c.hass.states.set("switch.silent", _OsbState("on", last_updated=_OSB_T0 - _osb_td(hours=8), last_reported=_OSB_T0 - _osb_td(hours=7)))
            _osb_cm._live_reader(c).read_bool("heat_pump_capacity_limited_entity")
        for eid, value, hours, unit in (("switch.silent", "on", 7, None), ("sensor.kw", "4.2", 0, "kW")):
            at = _OSB_T0 - _osb_td(hours=hours)
            c.hass.states.set(eid, _OsbState(value, last_updated=at, last_reported=at, unit=unit))
    return state


_osb_flag = {"heat_pump_capacity_limited_entity": "switch.silent"}
_osb_unset = _osb_cap(_osb_flag)
_osb_listed = {(slot, type(bad).__name__): _osb_cap({**_osb_flag, slot: bad}) == (_osb_cap({}) if slot in _osb_flag else _osb_unset)
               for slot in _OSB_SLOTS for bad in (["sensor.x"], {"entity": "sensor.x"})}
_osb_ceiling = {polled: min(_osb_cap({**_osb_flag, "heat_pump_power_entity": "sensor.kw"}, _osb_died(polled))) for polled in (True, False)}
R.check(
    "a silent-mode slot stored as a list or a dict plans as one not set; the draw under a silent flag whose polling source died is no ceiling, and under one pushed on change it is (null)",
    len(_osb_listed) == 8 and all(_osb_listed.values()) and min(_osb_unset) < 5.0 and _osb_ceiling == {True: min(_osb_unset), False: 4.2},
    f"{[k for k, same in _osb_listed.items() if not same]} unset {min(_osb_unset)} {_osb_ceiling}",
)


# An integration that repeats an unchanged state moves ``last_reported`` on the same State object, here between the plan's solve and the ask.
async def _osb_repeated():
    coord, jobs = _osb_coord({**_OSB_SILENT, **_osb_flag, "heat_pump_power_entity": "sensor.kw"}), []
    _osb_died(False)(coord)

    async def _keep(_hass, _optimizer, inputs):
        jobs.append(inputs.limits.power_caps_extra)
        raise RuntimeError("the job is the measurement")

    with _osb_mock.patch.object(_osb_cm, "_await_optimize", _keep), _osb_mock.patch.object(_osb_cm, "_publish_uncycled", _osb_mock.AsyncMock()), \
            _osb_mock.patch.object(_osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: object())):
        record = coord._solve_record(_osb_cm.plan_step_start(_OSB_T0), coord._forecast_arrays(_OSB_T0))
        _osb_clock.freeze(_OSB_T0 + _osb_td(seconds=40))
        for eid in ("switch.silent", "sensor.kw"):
            coord.hass.states.get(eid).last_reported = _OSB_T0 + _osb_td(seconds=40)
        await coord._simulate_against({"comfort_weight": record.config.comfort_weight}, base=record)
    return [None if caps is None else float(min(caps)) for caps in (record.inputs.limits.power_caps_extra, *jobs)]


_osb_clock.freeze(_OSB_T0)
try:
    _osb_repeat = _osb_aio.run(_osb_repeated())
finally:
    _osb_clock.freeze(None)
R.check("a background ask keeps the plan's silent ceiling when the sensors repeat their state after the plan's solve",
        _osb_repeat == [4.2, 4.2], repr(_osb_repeat))


# The fuse advice is about the house and stands for a week: a stove warm today is not in its ask, and it is in a tile's.
async def _osb_advice():
    coord, jobs = _osb_coord({"fuse_guard_enabled": True, "main_fuse_amperes": 20, "main_fuse_phases": 1}), {}
    coord._measured_house_power = 2.0
    _osb_pins(coord)
    _osb_free_heat(coord)

    async def _keep(_hass, _optimizer, inputs):
        jobs.setdefault(asker, inputs)
        raise RuntimeError("the job is the measurement")

    with _osb_mock.patch.object(_osb_cm, "_await_optimize", _keep), _osb_mock.patch.object(_osb_cm, "_publish_uncycled", _osb_mock.AsyncMock()), \
            _osb_mock.patch.object(_osb_cm.room_source, "forecast", lambda *a, **k: np.full((a[3], 1), 0.4)), \
            _osb_mock.patch.object(_osb_cm.HeatPumpOptimizerCoordinator, "_optimization_result", property(lambda _c: object())):
        record = coord._solve_record(_osb_cm.plan_step_start(_OSB_T0), coord._forecast_arrays(_OSB_T0))
        for asker, ask in (("advice", lambda: coord._maybe_run_fuse_advisor(record)),
                           ("tile", lambda: coord._simulate_against({"target_temp": 20.0}, base=record))):
            _osb_cm.solve_gate.gate_for(coord).background_taken = False
            await ask()
    return {name: (*(v is not None for v in (job.limits.space_pins, job.forecast.external_heat_kw, job.forecast.room_heat_kw)),
                   round(float(np.min(job.limits.power_caps_extra)), 2)) for name, job in jobs.items()}


_osb_clock.freeze(_OSB_T0)
try:
    _osb_advised = _osb_aio.run(_osb_advice())
finally:
    _osb_clock.freeze(None)
R.check(
    "the fuse advice is solved without the manual plan, the fire and the stove's heat, under the smaller fuse alone; a tile's ask has all three and the plan's own ceiling (null)",
    _osb_advised == {"advice": (False, False, False, 1.68), "tile": (True, True, True, 2.6)},
    repr(_osb_advised),
)


sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
