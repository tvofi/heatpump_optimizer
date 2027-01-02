#!/usr/bin/env python3
"""The block-switch mutants, driven without a solve.

``tests/features.py`` already states these checks. This script states them
again so a mutation drive can kill the new sites without that script's
solves: each check is the predicate one operator flips.

    PYTHONPATH=tests/hastub python3 tests/block_duty.py
"""
from __future__ import annotations

import asyncio
import sys
from datetime import datetime, timedelta, timezone
from dataclasses import replace
from functools import partial
from types import SimpleNamespace

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import SEPARATE_TANK, EndedTask, FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from heatpump_optimizer import boost as boost_mod  # noqa: E402
from heatpump_optimizer import duty_ledger  # noqa: E402
from heatpump_optimizer import entity as entity_mod  # noqa: E402
from heatpump_optimizer import pump_arbiter as arb  # noqa: E402
from heatpump_optimizer import duty_ledger  # noqa: E402
from heatpump_optimizer import setpoint_check  # noqa: E402
from heatpump_optimizer import switch as switch_mod  # noqa: E402
from heatpump_optimizer.const import (  # noqa: E402
    ECONOMY_ABSOLUTE_FLOOR,
    MODE_AUTO,
    SPACE_PUMP_FLOOR_MARGIN_C,
)
from heatpump_optimizer.dhw_schedule import parse_windows  # noqa: E402
from heatpump_optimizer.entry_tasks import EntryTasks  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

UTC = timezone.utc
R = Results("block duty")
NOW = datetime(2026, 7, 1, 12, 0, tzinfo=UTC)
entity_mod.publish_then_refresh = lambda _ent: None


def check(name: str, fn) -> None:
    try:
        ok = fn()
        detail = "" if ok else "predicate false"
    except Exception as exc:  # noqa: BLE001 - a mutant that raises is a kill
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    R.check(name, bool(ok), detail)


class _Coord:
    def __init__(self, snap=None, data=None):
        self._snap = snap
        self.data = data if data is not None else {}
        self.hass = FakeHass()
        self._current_action = {}
        self.refreshed = 0
        self.held_applies = 0
        self.entry = SimpleNamespace(entry_id="block-duty")
        self.tasks = EntryTasks(self.hass, self.entry)

    def arbiter_inputs(self):
        return self._snap

    def adopt_action(self, action):
        self._current_action = action

    async def async_request_refresh(self):
        self.refreshed += 1

    async def async_apply_held(self):
        self.held_applies += 1


def _snap(**kw):
    return arb.ArbiterInputs(
        hass=None,
        config=kw.get("config") or {},
        mode=kw.get("mode", MODE_AUTO),
        plan=kw.get("plan"),
        plan_stale=kw.get("stale", False),
        entry_released=False,
        state=kw.get("state") or SimpleNamespace(
            room_temperature=21.0, outdoor_temperature=5.0, dhw_temperature=50.0,
        ),
        thermal=None,
        params=kw.get("params") or SimpleNamespace(
            dhw_store=SimpleNamespace(store_temp_for_tap=float), dhw_min_temp=40.0, dhw_demand_windows=[],
        ),
        action=kw.get("action") or {},
        measured_power_kw=None,
        disinfecting=kw.get("disinfecting", False),
    )


# --- R11-OWNER-HEAT-BLOCK: the card's block panel (design c8db6534) ---------

H = timedelta(hours=1)
_BASE = {
    "mode": "heating", "power": 3.0, "power_normalized": 0.5, "heat_pump_on": True,
    "setpoint": 22.0, "displace_value": 2.0, "dhw_power": 1.5, "dhw_heating_active": True,
    "valve_target": 45.0, "space_reason": "cheap_price", "dhw_reason": "dhw_window",
}
_SPECS = boost_mod.BoostOverlay(6.0, 24.0, 8.0, ecl_min=-10.0)


def _panel_coord(*, dhw=True, snap=None, config=None, states=None):
    coord = _Coord(snap if snap is not None else _snap(config=config), {"dhw_enabled": dhw})
    if states is not None:
        coord.hass.states = type(coord.hass.states)(states)
    if snap is None:
        coord._snap = _snap(config=config or {})
        coord._snap = replace(coord._snap, hass=coord.hass)
    coord.persists = []
    coord.hass.async_create_task = lambda coro: (coord.persists.append(1), coro.close(), EndedTask())[2]
    return coord


def _applied(coord, base=None):
    boost_mod._PLAN_BASES[coord] = dict(base or _BASE)
    boost_mod.apply(coord, _SPECS)
    return coord._current_action


def _press_all(coord, hours=6, active=True, **kw):
    real = boost_mod.persist

    async def _no_persist(_c):
        return None

    boost_mod.persist = _no_persist
    try:
        asyncio.run(boost_mod.set_block(coord, boost_mod.CHANNEL_ALL, active, refresh=False,
                                        duration=timedelta(hours=hours), **kw))
    finally:
        boost_mod.persist = real


def _verdict(coord, held, snap, now):
    """``boost.apply``'s hold-off call, on a given snapshot and instant."""
    boost_mod.hold_off(held, partial(boost_mod.block_release_reason, coord, now=now, snap=snap), now)


def _link(coord, switch: str | None, value=None):
    """The supply gate's block link over the coordinator's real readings,
    the switch set to ``switch`` first (``None``: left as it is)."""
    from heatpump_optimizer import supply_hold  # noqa: PLC0415
    if switch is not None:
        coord.hass.states.set("switch.hp", FakeState(switch))
    return supply_hold.block_link(coord, coord.arbiter_inputs(), None, value)


#: Per domain the supply switch slot accepts: state -> (on, off or unread; whether the early cut-off may cut it).
#: A climate's words are Home Assistant's ``HVACMode`` members and one no release has.
_FLAG_STATES = {"on": (True, True), "off": (False, False)}
_NO_READING_STATES = {s: (None, False) for s in ("unknown", "unavailable", "", "none")}
_SUPPLY_STATES = {
    "switch": {**_FLAG_STATES, **_NO_READING_STATES},
    "input_boolean": {**_FLAG_STATES, **_NO_READING_STATES},
    "climate": {**{m: (True, m == "heat") for m in ("heat", "cool", "auto", "heat_cool", "dry", "fan_only", "eco")},
                "off": (False, False), **_NO_READING_STATES},
}


def _supply_switch_census() -> tuple[list, int]:
    """Drive each reader of the supply switch over ``_SUPPLY_STATES``, each state in four spellings.

    The switch has held its state two minutes, inside both minimums. Returns
    the disagreements and the number of states driven; a domain the slot
    gains without a row here raises.
    """
    from heatpump_optimizer import early_cutoff, frost_hold, setup_slots, supply_hold  # noqa: PLC0415
    now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
    wrong, driven = [], 0
    for domain in setup_slots.ASSIGNABLE_KEYS["heat_pump_switch_entity"]:
        for word, (on, cut) in _SUPPLY_STATES[domain].items():
            for state in (word, word.upper(), word.title(), f" {word} "):
                entity = f"{domain}.hp"

                def snap(age):
                    hass = FakeHass({entity: FakeState(state, last_updated=now - age)})
                    return replace(_snap(config={"heat_pump_switch_entity": entity, "frost_hold": True}),
                                   hass=hass, outdoor_c=-10.0)
                inp, old = snap(timedelta(minutes=2)), snap(H)
                quiet = SimpleNamespace(active=lambda *_a: False, full_block=lambda *_a: False)
                block = _panel_coord(config={"heat_pump_mode_entity": "select.mode", "heat_pump_switch_entity": entity},
                                     states={"select.mode": FakeState("cool"), entity: FakeState(state)})
                _press_all(block)
                _applied(block)
                supply_hold.block_link(block, block.arbiter_inputs(), None, None)
                held = {v: supply_hold.hold_supply(arb.ArbiterState(), lambda: inp, quiet, v, now) for v in (True, False)}
                aged = supply_hold.hold_supply(arb.ArbiterState(), lambda: old, quiet, False, now)
                cutoff = early_cutoff.CutoffState(cycle_end=now + H)
                got = (arb.supply_on(inp), held[False], held[True], aged, boost_mod.held_for(block).cool_off, arb._pump_off(inp, arb.ArbiterState()),
                       frost_hold.gate(arb.ArbiterState(), lambda: inp, False),
                       early_cutoff._cycle_guard(old, cutoff, now))
                want = (on, None if on else False, None if on is False else True, False, on is True, on is False,
                        True if on is False else None, None if cut else "switch_not_on")
                driven += 1
                if got != want:
                    wrong.append((entity, state, got, want))
    return wrong, driven


def _heat_block_panel() -> None:
    now = boost_mod.dt_util.now
    # Evidence 3: the DHW arm of a six-hour general block.
    c = _panel_coord()
    _press_all(c)
    t = now()
    held = boost_mod.held_for(c)
    act = _applied(c)
    check("a six-hour panel block zeroes hot water and space, tagged as a block",
          lambda: act["dhw_power"] == 0.0 and not act["dhw_heating_active"] and act["power"] == 0.0
          and act["dhw_reason"] == act["space_reason"] == "block")
    check("the arbiter drops hot water and space at +3 h of a six-hour block (past the switches' two)",
          lambda: boost_mod.unblocked(boost_mod.held_for(c), "both", t + 3 * H) == "idle"
          and boost_mod.unblocked(boost_mod.held_for(c), "dhw", t + 3 * H) == "idle")
    _press_all(c, active=False)
    check("cancel clears both channels", lambda: held.blocked == {})

    # Evidence 6: the full block switches the supply; a single-channel block does not.
    full = _panel_coord()
    _press_all(full)
    act = _applied(full)
    fh = boost_mod.held_for(full)
    plan_snap = _snap(plan=SimpleNamespace(timestamps=[NOW], power_schedule=[3.0]))
    check("a full block: heat_pump_on false, mode idle, and step_supply off",
          lambda: act["heat_pump_on"] is False and act["mode"] == "idle"
          and arb.step_supply(plan_snap, fh, now()) is False)
    one = _panel_coord()
    asyncio.run(boost_mod.set_block(one, "space", True, refresh=False))
    act1 = _applied(one)
    check("invariant: a single-channel space block keeps heat_pump_on and the plan's mode",
          lambda: act1["heat_pump_on"] is True and act1["mode"] == "heating"
          and not boost_mod.held_for(one).full_block())
    # Evidence 7: ECL displace follows the zeroed action.
    check("a blocked space step publishes the ECL displace minimum; null control: unblocked keeps the plan's",
          lambda: act1["displace_value"] == -10.0
          and _applied(_panel_coord())["displace_value"] == 2.0)
    check("setpoint-row: a block leaves the planned setpoint (record_setpoint_override's baseline)",
          lambda: act1["setpoint"] == 22.0 and act["setpoint"] == 22.0)
    check("valve-target: a blocked step keeps the plan's valve target",
          lambda: act["valve_target"] == 45.0)

    # Evidence 8: a floor holds the block off, it resumes, and expiry ends it.
    cold_room = SimpleNamespace(room_temperature=ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C,
                                outdoor_temperature=5.0, dhw_temperature=50.0)
    rf = _panel_coord(snap=_snap(state=cold_room))
    _press_all(rf)
    rh = boost_mod.held_for(rf)
    t0 = now()
    _verdict(rf, rh, rf._snap, t0)
    check("the room at its floor holds the space block off and keeps it",
          lambda: rh.held_off["space"][0] == boost_mod.RELEASE_ROOM and "space" in rh.blocked
          and not rh.full_block(t0))
    check("held off, the arbiter serves space again while hot water stays blocked",
          lambda: boost_mod.unblocked(boost_mod.held_for(rf), "both", t0) == "space")
    act_rf = _applied(rf)
    check("held off, the space duty is the plan's and the supply follows the plan",
          lambda: act_rf["power"] == 3.0 and act_rf["heat_pump_on"] is True)
    warm_room = replace(rf._snap, state=SimpleNamespace(
        room_temperature=ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C + 0.6,
        outdoor_temperature=5.0, dhw_temperature=50.0))
    _verdict(rf, rh, warm_room, t0 + timedelta(minutes=30))
    check("recovered +0.6 K inside the 60 min minimum: still held off",
          lambda: "space" in rh.held_off)
    _verdict(rf, rh, warm_room, t0 + timedelta(minutes=61))
    check("recovered +0.6 K after 60 min: the block resumes",
          lambda: "space" not in rh.held_off and rh.block_in_force("space", t0 + timedelta(minutes=61)))
    rh.expire(rh.blocked["space"])
    check("at its end the block is gone, its verdict with it",
          lambda: "space" not in rh.blocked and "space" not in rh.held_off)

    # Evidence 9: hysteresis. Room oscillating +-0.1 K at the plan line, cold.
    def resumes(margins: bool) -> list[int]:
        plan = SimpleNamespace(timestamps=[NOW + i * timedelta(minutes=15) for i in range(40)],
                               optimal_setpoints=[21.0] * 40)
        cc = _panel_coord(snap=_snap(plan=plan))
        ch = boost_mod.held_for(cc)
        ch.set("space", True, NOW, block=True, duration=6 * H)
        saved = boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K, boost_mod.HOLD_OFF_MIN
        if not margins:
            boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K, boost_mod.HOLD_OFF_MIN = 0.0, 0.0, timedelta(0)
        out, was = [], False
        try:
            for i in range(16):
                at = NOW + i * timedelta(minutes=15)
                state = SimpleNamespace(room_temperature=21.0 + (0.1 if i % 2 else -0.1),
                                        outdoor_temperature=-15.0, dhw_temperature=50.0)
                _verdict(cc, ch, replace(cc._snap, state=state), at)
                off = "space" in ch.held_off
                if was and not off:
                    out.append(i)
                was = off
        finally:
            boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K, boost_mod.HOLD_OFF_MIN = saved
        return out

    flaps, damped = resumes(False), resumes(True)

    def flaps_min() -> list[int]:
        # Margins zeroed, the 60 min minimum kept: the minimum alone bounds the rate.
        saved = boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K
        boost_mod.RESUME_ROOM_K = boost_mod.RESUME_OUTDOOR_K = 0.0
        try:
            return resumes(True)
        finally:
            boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K = saved
    check("hysteresis: a room +-0.1 K at the plan line never clears the +0.5 K resume margin in 4 h; "
          "null control (margins and minimum zeroed) flaps",
          lambda: damped == [] and len(flaps) >= 6)
    check("a block held off resumes at most once per 60 min (the minimum), whatever the reading",
          lambda: len(flaps_min()) >= 2 and all(b - a >= 4 for a, b in zip(flaps_min(), flaps_min()[1:])))

    # Evidence 4: the cooling arm.
    cfg = {"heat_pump_mode_entity": "select.mode", "heat_pump_switch_entity": "switch.hp"}
    cool = _panel_coord(config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("on")})
    _press_all(cool)
    _applied(cool)
    ch = boost_mod.held_for(cool)
    inp = cool.arbiter_inputs()
    cooling = arb.cooling_mode(inp) is not None
    check("precondition: the select reads cooling and the switch reads on",
          lambda: cooling and arb.supply_on(inp) is True)
    from heatpump_optimizer.inputs import parse_bool as _bd_parse_bool  # noqa: PLC0415
    _bd_probes = ["on", "off", "ON", "Off", " on", "true", "false", "1", "0", "", "unknown", "unavailable"]
    def _bd_flags_agree():
        for p in _bd_probes:
            c_p = _panel_coord(config={"heat_pump_switch_entity": "switch.hp", "heat_pump_capacity_limited_entity": "switch.silent"},
                               states={"switch.hp": FakeState(p), "switch.silent": FakeState(p)})
            i_p = c_p.arbiter_inputs()
            want = _bd_parse_bool(p)
            if arb.supply_on(i_p) != want:
                return False
            if arb._observed(i_p, "silent") != want:
                return False
            if arb._pump_off(i_p, arb.state_for(c_p)) != (want is False):
                return False
        return True
    check("pump_arbiter.supply_on, _observed[silent] and _pump_off agree with inputs.parse_bool (#4704)",
          _bd_flags_agree)
    wrong, driven = _supply_switch_census()
    check("every reader of the supply switch agrees on every state of every domain the slot accepts: the minimum run and "
          "pause, the block's mark, the set-point pause, the frost hold; the cut-off cuts heat only (#4704)",
          lambda: wrong == [] and driven >= 96)
    out = _link(cool, None)
    check("a full block over cooling writes the supply OFF, marks it and persists the mark",
          lambda: out is False and ch.cool_off is True and len(cool.persists) >= 1)
    check("null control: with no block and no mark the link passes cooling's None",
          lambda: _link(_panel_coord(config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("on")}), None) is None)
    # cooling-holdoff-resume: a DHW hold-off ends the full block; ON once resumes cooling.
    ch.held_off["dhw"] = (boost_mod.RELEASE_LEGIONELLA, now())
    resumed = _link(cool, "off")
    check("a DHW hold-off during a full block in cooling writes ON once (R-B), mark kept until it lands",
          lambda: resumed is True and ch.cool_off is True)
    landed = _link(cool, "on")
    check("the ON landed: the mark clears and the link writes nothing more",
          lambda: landed is None and ch.cool_off is False)
    ch.held_off.pop("dhw")
    rearmed = _link(cool, "on")
    check("the block resumes: OFF again and the mark re-armed",
          lambda: rearmed is False and ch.cool_off is True)
    _press_all(cool, active=False)
    ended = _link(cool, "off")
    check("the block ends: ON once over cooling", lambda: ended is True)
    off_first = _panel_coord(config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("off")})
    _press_all(off_first)
    _applied(off_first)
    out_off = _link(off_first, None)
    oh = boost_mod.held_for(off_first)
    _press_all(off_first, active=False)
    check("marker-only-if-on: a switch already off is not marked, and nothing turns it on at the end",
          lambda: out_off is False and oh.cool_off is False
          and _link(off_first, None) is None)

    # Evidence 5: cooling with no supply switch cannot be stopped; the switch says so.
    no_sw = _panel_coord(config={"heat_pump_mode_entity": "select.mode"},
                         states={"select.mode": FakeState("cool")})
    _press_all(no_sw)
    attrs = switch_mod.BlockSpaceSwitch(no_sw, no_sw.entry).extra_state_attributes
    attrs_sw = switch_mod.BlockSpaceSwitch(cool, cool.entry)
    _press_all(cool)
    check("cooling with no supply switch: the space block switch reports cooling not blocked; null control: with one, absent",
          lambda: attrs.get("cooling_not_blocked") is True
          and "cooling_not_blocked" not in (attrs_sw.extra_state_attributes or {}))

    # Evidence 10: a frost hold acts past the block link.
    import inspect  # noqa: PLC0415
    from heatpump_optimizer import coordinator as coord_mod  # noqa: PLC0415
    from heatpump_optimizer import frost_hold  # noqa: PLC0415
    src = inspect.getsource(coord_mod.HeatPumpOptimizerCoordinator._write_supply)
    from heatpump_optimizer import supply_hold  # noqa: PLC0415
    chain = inspect.getsource(supply_hold.gated)
    chain = chain[chain.index("gates:"):]
    check("the block link sits after supply_write and inside hold_supply, the frost gate and the fault gate",
          lambda: "supply_hold.block_link" in src
          and chain.index("supply_write(") < chain.index("link)") < chain.index("hold_supply(")
          < chain.index("frost)") < chain.index("fault_hold.gate"))
    real_active = frost_hold._active
    frost_hold._active = lambda _h, _i: True
    try:
        fsnap = _snap(config=cfg)
        fsnap = replace(fsnap, hass=FakeHass({"switch.hp": FakeState("off")}))
        forced = frost_hold.gate(arb.state_for(_Coord()), lambda: fsnap, False)
    finally:
        frost_hold._active = real_active
    check("a latched frost hold turns the block link's OFF into ON", lambda: forced is True)

    # Evidence 11: the learners freeze inside a space block, with a tail after.
    lc = _panel_coord()
    _press_all(lc, hours=4)
    frozen_in = boost_mod.space_learning_frozen(lc)
    lh = boost_mod.held_for(lc)
    _press_all(lc, active=False)
    check("a space block freezes the learners and its cancel leaves a settling tail",
          lambda: frozen_in and lh.space_settle_until is not None and boost_mod.space_learning_frozen(lc))
    check("null control: no block, no freeze", lambda: not boost_mod.space_learning_frozen(_panel_coord()))

    _survivor_kills()
    _d12_matrix()


def _survivor_kills() -> None:
    """One check per site the diff's mutation pass left alive."""
    rail = arb.COLD_RAIL_C
    near = _snap(state=SimpleNamespace(room_temperature=None, outdoor_temperature=rail + 0.5, dhw_temperature=50.0))
    clear = _snap(state=SimpleNamespace(room_temperature=None, outdoor_temperature=rail + 1.5, dhw_temperature=50.0))
    check("the outdoor resume margin: 0.5 K above the rail still holds off, 1.5 K resumes; null: no margin, none",
          lambda: boost_mod.block_release_reason(None, "space", NOW, near, resume=True) == boost_mod.RELEASE_COLD
          and boost_mod.block_release_reason(None, "space", NOW, clear, resume=True) is None
          and boost_mod.block_release_reason(None, "space", NOW, near) is None)
    real_window = boost_mod._window_open
    boost_mod._window_open = lambda _s, _n: True
    try:
        tank = lambda t: _snap(state=SimpleNamespace(room_temperature=21.0, outdoor_temperature=5.0, dhw_temperature=t))  # noqa: E731
        held_tank = boost_mod.block_release_reason(None, "dhw", NOW, tank(41.5), resume=True)
        free_tank = boost_mod.block_release_reason(None, "dhw", NOW, tank(42.5), resume=True)
        plain = boost_mod.block_release_reason(None, "dhw", NOW, tank(41.5))
    finally:
        boost_mod._window_open = real_window
    check("the tank resume margin: 1.5 K above its minimum still holds off, 2.5 K resumes; null: no margin, none",
          lambda: held_tank == boost_mod.RELEASE_TANK and free_tank is None and plain is None)
    fe = boost_mod.BoostState()
    fe.set("space", True, NOW, block=True, duration=4 * H)
    check("a space block projects the learners' freeze to its end plus the tail of its length",
          lambda: fe.freeze_end() == NOW + 4 * H + boost_mod.settle_tail(4 * H))
    at_floor = ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C
    room_snap = _snap(state=SimpleNamespace(room_temperature=at_floor + 0.3, outdoor_temperature=5.0, dhw_temperature=50.0))
    check("the room resume margin: 0.3 K above the floor still holds off; null: no margin, none",
          lambda: boost_mod.block_release_reason(None, "space", NOW, room_snap, resume=True) == boost_mod.RELEASE_ROOM
          and boost_mod.block_release_reason(None, "space", NOW, room_snap) is None)
    dc = _panel_coord()
    _press_all(dc)
    boost_mod.held_for(dc).held_off["dhw"] = (boost_mod.RELEASE_LEGIONELLA, NOW)
    check("a held-off DHW block: the arbiter serves hot water again while space stays blocked",
          lambda: boost_mod.unblocked(boost_mod.held_for(dc), "both", boost_mod.dt_util.now()) == "dhw")
    from heatpump_optimizer import payload as payload_mod  # noqa: PLC0415
    check("a blocked channel's reason is an idle code: the settlement books no planned heat on it",
          lambda: payload_mod.REASON_BLOCK in payload_mod.IDLE_REASONS)
    import inspect  # noqa: PLC0415
    from heatpump_optimizer import coordinator as coord_mod  # noqa: PLC0415
    check("the coordinator hands the overlay the ECL displace minimum a space block writes",
          lambda: "ecl_min=float(self._ecl110_displace_min)"
          in inspect.getsource(coord_mod.HeatPumpOptimizerCoordinator._overlay_boost))
    sc = _panel_coord()
    _press_all(sc)
    real_leg = arb.duty_switch.served_leg
    arb.duty_switch.served_leg = lambda *_a, **_k: "leg"
    try:
        t = boost_mod.dt_util.now()
        plan_snap = _snap(plan=SimpleNamespace(timestamps=[t - timedelta(minutes=1)], power_schedule=[3.0]))
        in_force = arb._share(sc, plan_snap, "both", t)
        boost_mod.held_for(sc).held_off["space"] = (boost_mod.RELEASE_ROOM, t)
        boost_mod.held_for(sc).held_off["dhw"] = (boost_mod.RELEASE_TANK, t)
        held = arb._share(sc, plan_snap, "both", t)
    finally:
        arb.duty_switch.served_leg = real_leg
    check("a block in force keeps the step's duty; held off, duty_switch's leg order applies again",
          lambda: in_force == "both" and held == "leg")
    tail_only = boost_mod.BoostState()
    tail_only.space_settle_until = NOW + H
    check("null control: no boost and no block project no freeze, a running tail projects itself",
          lambda: boost_mod.BoostState().freeze_end() is None and tail_only.freeze_end() == NOW + H)
    spent = boost_mod.BoostState()
    spent.space_settle_until, spent.space_boosted = NOW - H, 3 * H
    spent.set("space", True, NOW, block=True)
    check("a space block pressed after a spent tail starts the boosted sum afresh",
          lambda: spent.space_boosted == timedelta(0))
    pc = _panel_coord()
    boost_mod.held_for(pc).blocked["space"] = boost_mod.dt_util.now() - timedelta(seconds=1)
    _applied(pc)
    check("a space block ending at a cycle persists its learner tail; null control: no block, no write",
          lambda: len(pc.persists) == 1 and (_applied(_panel_coord()) is not None)
          and boost_mod.held_for(pc).space_settle_until is not None)
    stray = boost_mod.BoostState()
    stray.held_off["dhw"] = (boost_mod.RELEASE_TANK, NOW)
    boost_mod.hold_off(stray, lambda _c, resume=False: None, NOW)
    check("a verdict whose block is gone is dropped", lambda: stray.held_off == {})
    edge = boost_mod.BoostState()
    edge.set("space", True, NOW, block=True, duration=6 * H)
    edge.held_off["space"] = (boost_mod.RELEASE_ROOM, NOW)
    boost_mod.hold_off(edge, lambda _c, resume=False: None, NOW + boost_mod.HOLD_OFF_MIN)
    check("a held-off block resumes at exactly the 60 min minimum", lambda: edge.held_off == {})
    warm = boost_mod.BoostState()
    warm.set("space", True, NOW, block=True)
    warm.set("dhw", True, NOW, block=True)
    warm.channels = boost_mod.CHANNELS
    check("a full block outside cooling passes a held-back None: no OFF written over a write the gate withheld",
          lambda: boost_mod.supply_link(warm, None, cooling=False, switch_on=True, now=NOW) is None
          and not warm.cool_off)
    held_sw = _panel_coord(snap=_snap(state=SimpleNamespace(
        room_temperature=ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C, outdoor_temperature=5.0, dhw_temperature=50.0)))
    _press_all(held_sw)
    _applied(held_sw)
    attrs = switch_mod.BlockSpaceSwitch(held_sw, held_sw.entry).extra_state_attributes
    check("a held-off block's switch keeps its window and says why it is held off",
          lambda: attrs.get("block_release") == boost_mod.RELEASE_ROOM and "finishes_at" in attrs)


def _d12_matrix() -> None:
    """D12: per setup, what the full block suppresses and what still acts.

    Each row builds the setup's action keys, applies a full block and the
    null control (no block): the null action must equal the plan base byte
    for byte, the blocked one must carry the row's suppression.
    """
    rows = [
        # (setup, has_dhw, base overrides, predicate on the blocked action)
        ("supply switch only", True, {}, lambda a: a["heat_pump_on"] is False),
        ("ECL displace", True, {}, lambda a: a["displace_value"] == -10.0 and a["heat_pump_on"] is False),
        ("setpoint writers (attributes only)", True, {}, lambda a: a["setpoint"] == 22.0),
        ("compressor frequency", True, {}, lambda a: a["power"] == 0.0 and a["power_normalized"] == 0.0),
        ("DHW tank or combi", True, {}, lambda a: a["dhw_power"] == 0.0 and not a["dhw_heating_active"]),
        ("tankless", False, {"dhw_power": 0.0, "dhw_heating_active": False},
         lambda a: a["heat_pump_on"] is False and a["power"] == 0.0),
        ("buffer / mixing valve", True, {}, lambda a: a["valve_target"] == 45.0),
        ("no power_normalized key (fixed-mode row)", True, {"power_normalized": None},
         lambda a: a["power"] == 0.0 and "power_normalized" not in a),
    ]
    for setup, dhw, over, pred in rows:
        base = {k: v for k, v in {**_BASE, **over}.items() if v is not None}
        null = _applied(_panel_coord(dhw=dhw), base)
        c = _panel_coord(dhw=dhw)
        _press_all(c)
        blocked = _applied(c, base)
        check(f"D12 {setup}: the full block suppresses its write; null control byte-identical",
              lambda: null == base and pred(blocked))
    # Duty control: the arbiter's idle row past a full block, the plan's duty without one.
    dc = _panel_coord()
    _press_all(dc)
    check("D12 duty control: a full block serves the idle row; null control keeps the duty",
          lambda: boost_mod.unblocked(boost_mod.held_for(dc), "both", boost_mod.dt_util.now()) == "idle"
          and boost_mod.unblocked(boost_mod.held_for(_panel_coord()), "both", NOW) == "both")
    # Sensors absent: the room floor cannot fire, the cold lease counts an unknown room; no outdoor, no lease.
    no_room = SimpleNamespace(room_temperature=None, outdoor_temperature=-15.0, dhw_temperature=50.0)
    no_out = SimpleNamespace(room_temperature=None, outdoor_temperature=None, dhw_temperature=50.0)
    check("D12 room sensor absent: cold lease holds the block off; outdoor absent too: nothing does",
          lambda: boost_mod.block_release_reason(None, "space", NOW, _snap(state=no_room)) == boost_mod.RELEASE_COLD
          and boost_mod.block_release_reason(None, "space", NOW, _snap(state=no_out)) is None)
    # D12 E9: cooling x tankless, the row the extend filter protects: with the
    # space block freed, an extension starts no full block, so the link writes
    # no OFF over cooling. Null control: the same extension over a live block keeps it OFF.
    cfg = {"heat_pump_mode_entity": "select.mode", "heat_pump_switch_entity": "switch.hp"}
    links = {}
    for row, free in (("freed", True), ("live", False)):
        c = _panel_coord(dhw=False, config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("on")})
        _press_all(c, hours=4)
        _applied(c)
        first = _link(c, None)
        if free:
            asyncio.run(boost_mod.set_block(c, "space", False, refresh=False))
            _applied(c)
            first = (first, _link(c, "off"), _link(c, "on"))
        _press_all(c, extend=H)
        _applied(c)
        links[row] = (first, _link(c, "off" if not free else "on"))
    check("D12 E9 cooling, tankless, space block freed: extend writes no OFF over cooling; "
          "null control: over a live block the supply stays OFF",
          lambda: links["freed"] == ((False, True, None), None) and links["live"] == (False, False))


def main() -> int:
    check("BLOCK_HOURS is 2", lambda: boost_mod.BLOCK_HOURS == 2)
    check(
        "the store's lead is the longest boost; a block's own lead stays two hours",
        lambda: boost_mod._MAX_LEAD == boost_mod.BOOST_MAX == timedelta(hours=8)
        and boost_mod._BLOCK_LEAD == timedelta(hours=2),
    )

    life = boost_mod.BoostState()
    life.set("space", True, NOW, block=True)
    check(
        "a block is live until its own end and not after",
        lambda: life.block_active(boost_mod.CHANNEL_SPACE, NOW)
        and life.block_active(
            "space", NOW + timedelta(hours=2) - timedelta(seconds=1)
        )
        and not life.block_active("space", NOW + timedelta(hours=2)),
    )
    ended = boost_mod.BoostState()
    ended.blocked["space"] = NOW
    ended.expire(NOW)
    check(
        "expiry at the end drops a space block and settles its learner tail",
        lambda: "space" not in ended.blocked and ended.space_settle_until is not None,
    )

    far = boost_mod.BoostState()
    far.blocked["space"] = NOW + timedelta(hours=5)
    far.expire(NOW)
    check(
        "a block dated more than two hours ahead is clamped to two hours",
        lambda: far.blocked.get("space") == NOW + timedelta(hours=2),
    )

    space_boost = boost_mod.BoostState()
    space_boost.set("space", True, NOW)
    space_boost.set("space", True, NOW, block=True)
    check(
        "a space block replacing a live boost sets the settling tail and clears the boost",
        lambda: space_boost.until == {}
        and "space" in space_boost.blocked
        and space_boost.space_settle_until is not None,
    )
    dhw_only = boost_mod.BoostState()
    dhw_only.set("dhw", True, NOW)
    dhw_only.set("dhw", True, NOW, block=True)
    check(
        "a DHW block replacing a boost does not set the space settling tail",
        lambda: dhw_only.space_settle_until is None and "dhw" in dhw_only.blocked,
    )
    back = boost_mod.BoostState()
    back.set("space", True, NOW, block=True)
    back.set("space", True, NOW)
    check(
        "a later boost clears the block",
        lambda: back.blocked == {} and "space" in back.until,
    )

    base = {
        "power": 1.2, "dhw_power": 0.4, "dhw_heating_active": True,
        "heat_pump_on": True, "mode": "normal", "power_normalized": 0.3,
    }
    plain = dict(base)
    boost_mod.overlay(plain, boost_mod.BoostState(), max_power=6.0, max_temp=24.0, ecl_max=8.0)
    check("no block leaves the action unchanged", lambda: plain == base)
    space_held = boost_mod.BoostState()
    space_held.set("space", True, NOW, block=True)
    space_action = dict(base)
    boost_mod.overlay(space_action, space_held, max_power=6.0, max_temp=24.0, ecl_max=8.0)
    check(
        "a space block zeroes space power and not the supply switch",
        lambda: space_action["power"] == 0.0
        and space_action["power_normalized"] == 0.0
        and space_action["heat_pump_on"] is True
        and space_action["dhw_power"] == 0.4,
    )
    no_norm = {"power": 1.2, "dhw_power": 0.4, "heat_pump_on": True}
    no_norm_held = boost_mod.BoostState()
    no_norm_held.set("space", True, NOW, block=True)
    boost_mod.overlay(no_norm, no_norm_held, max_power=6.0, max_temp=24.0, ecl_max=8.0)
    check(
        "a space block does not invent power_normalized",
        lambda: "power_normalized" not in no_norm and no_norm["power"] == 0.0,
    )
    dhw_action = dict(base)
    dhw_held = boost_mod.BoostState()
    dhw_held.set("dhw", True, NOW, block=True)
    boost_mod.overlay(dhw_action, dhw_held, max_power=6.0, max_temp=24.0, ecl_max=8.0)
    check(
        "a DHW block zeroes hot water",
        lambda: dhw_action["dhw_power"] == 0.0
        and dhw_action["dhw_heating_active"] is False
        and dhw_action["power"] == 1.2,
    )

    warm = _snap()
    check(
        "no floor is a reason",
        lambda: boost_mod.block_release_reason(_Coord(warm), "dhw", NOW, warm) is None
        and boost_mod.block_release_reason(_Coord(warm), "space", NOW, warm) is None,
    )
    due = _Coord(warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0})
    overdue = _Coord(warm, {"dhw_legionella_due_in_hours": -2.0, "horizon_hours": 24.0})
    check(
        "a due or overdue cycle inside the horizon releases DHW",
        lambda: boost_mod.block_release_reason(due, "dhw", NOW) == boost_mod.RELEASE_LEGIONELLA
        and boost_mod.block_release_reason(overdue, "dhw", NOW) == boost_mod.RELEASE_LEGIONELLA,
    )
    edge = _Coord(warm, {"dhw_legionella_due_in_hours": 24.0, "horizon_hours": 24.0})
    check(
        "a cycle exactly at the horizon does not release",
        lambda: boost_mod.block_release_reason(edge, "dhw", NOW) is None,
    )
    hold = _snap(disinfecting=True)
    check(
        "a live disinfection hold releases DHW",
        lambda: boost_mod.block_release_reason(_Coord(hold), "dhw", NOW, hold)
        == boost_mod.RELEASE_DISINFECTION,
    )
    tank_params = SimpleNamespace(
        dhw_store=SimpleNamespace(store_temp_for_tap=float), dhw_min_temp=45.0, dhw_demand_windows=parse_windows("00:00-23:59"),
    )
    tank = _snap(
        state=SimpleNamespace(room_temperature=21.0, outdoor_temperature=5.0, dhw_temperature=45.0),
        params=tank_params,
    )
    check(
        "the tank at its minimum inside a window releases DHW",
        lambda: boost_mod.block_release_reason(_Coord(tank), "dhw", NOW, tank)
        == boost_mod.RELEASE_TANK,
    )
    closed_params = SimpleNamespace(
        dhw_store=SimpleNamespace(store_temp_for_tap=float), dhw_min_temp=45.0, dhw_demand_windows=parse_windows("00:00-01:00"),
    )
    closed = _snap(
        state=SimpleNamespace(room_temperature=21.0, outdoor_temperature=5.0, dhw_temperature=45.0),
        params=closed_params,
    )
    check(
        "the tank at its minimum outside a demand window does not release",
        lambda: boost_mod.block_release_reason(_Coord(closed), "dhw", NOW, closed) is None,
    )
    room_at = ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C
    room = _snap(state=SimpleNamespace(room_temperature=room_at, outdoor_temperature=5.0))
    above = _snap(state=SimpleNamespace(
        room_temperature=room_at + 0.1, outdoor_temperature=5.0,
    ))
    check(
        "the room floor releases at the margin and not above it",
        lambda: boost_mod.block_release_reason(_Coord(room), "space", NOW, room)
        == boost_mod.RELEASE_ROOM
        and boost_mod.block_release_reason(_Coord(above), "space", NOW, above) is None,
    )
    plan = SimpleNamespace(timestamps=[NOW], optimal_setpoints=[21.0], predictive_info={})
    cold = _snap(
        state=SimpleNamespace(room_temperature=18.0, outdoor_temperature=-11.0),
        plan=plan,
    )
    check(
        "the cold rail releases a space block",
        lambda: boost_mod.block_release_reason(_Coord(cold), "space", NOW, cold)
        == boost_mod.RELEASE_COLD,
    )
    rail = _snap(state=SimpleNamespace(
        outdoor_temperature=arb.COLD_RAIL_C, room_temperature=18.0,
    ), plan=plan)
    below = _snap(state=SimpleNamespace(
        outdoor_temperature=arb.COLD_RAIL_C - 0.1, room_temperature=18.0,
    ), plan=plan)
    check(
        "the cold rail is strict below its threshold",
        lambda: arb.block_cold_lease(rail, NOW) is False
        and arb.block_cold_lease(below, NOW) is True,
    )
    missing = _snap(state=SimpleNamespace(
        outdoor_temperature=-11.0, room_temperature=None,
    ), plan=plan)
    check(
        "a missing room below the rail counts",
        lambda: arb.block_cold_lease(missing, NOW) is True,
    )
    sysid = _snap(action={"mode": "system_identification"})
    stale = _snap(stale=True)
    check(
        "sysid and a stale plan release a block",
        lambda: boost_mod.block_release_reason(_Coord(sysid), "space", NOW, sysid)
        == boost_mod.RELEASE_SYSID
        and boost_mod.block_release_reason(_Coord(stale), "dhw", NOW, stale)
        == boost_mod.RELEASE_STALE,
    )
    check(
        "no snapshot is not a reason",
        lambda: boost_mod.block_release_reason(_Coord(None), "dhw", NOW) is None,
    )

    apply_c = _Coord(
        warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0, "dhw_enabled": True},
    )
    boost_mod.adopt_plan(apply_c, {"power": 1.0, "dhw_power": 0.5, "heat_pump_on": True})
    boost_mod.held_for(apply_c).set("dhw", True, boost_mod.dt_util.now(), block=True)
    saved = []

    async def _save(_data):
        saved.append(_data)

    real_store = boost_mod._store

    def _mem_store(_coord):
        return SimpleNamespace(async_save=_save, async_load=lambda: None)

    scheduled = []

    def _schedule(coro):
        scheduled.append(coro)
        coro.close()
        return EndedTask()

    apply_c.hass.async_create_task = _schedule
    boost_mod._store = _mem_store
    try:
        boost_mod.apply(apply_c, boost_mod.BoostOverlay(6.0, 24.0, 8.0))
    finally:
        boost_mod._store = real_store
    check(
        "a due cycle holds the block off before the overlay, keeps it, and persists nothing",
        lambda: "dhw" in boost_mod.held_for(apply_c).blocked
        and boost_mod.held_for(apply_c).held_off["dhw"][0] == boost_mod.RELEASE_LEGIONELLA
        and apply_c._current_action["dhw_power"] == 0.5
        and len(scheduled) == 0,
    )

    bare = SimpleNamespace(data={}, hass=FakeHass())
    check(
        "a coordinator with no arbiter inputs has no release reason",
        lambda: boost_mod.block_release_reason(bare, "space", NOW) is None,
    )
    unmapped = SimpleNamespace(data=None, hass=FakeHass(), arbiter_inputs=lambda: warm)
    check(
        "a non-mapping payload is not a legionella reason",
        lambda: boost_mod.block_release_reason(unmapped, "dhw", NOW, warm) is None,
    )
    planned = _snap(plan=SimpleNamespace(
        timestamps=[NOW], optimal_setpoints=[21.0],
        predictive_info={"dhw_windows": "00:00-23:59"},
    ), params=SimpleNamespace(dhw_store=SimpleNamespace(store_temp_for_tap=float), dhw_min_temp=45.0, dhw_demand_windows=[]),
        state=SimpleNamespace(room_temperature=21.0, outdoor_temperature=5.0, dhw_temperature=45.0),
    )
    check(
        "a planned demand window releases the tank floor",
        lambda: boost_mod.block_release_reason(_Coord(planned), "dhw", NOW, planned)
        == boost_mod.RELEASE_TANK,
    )

    clock = boost_mod.dt_util.now()
    loaded = _Coord(warm)
    loaded.entry = SimpleNamespace(entry_id="restore-block")

    class _Mem:
        def __init__(self, *a, **k):
            pass

        async def async_load(self):
            return {
                "dhw": {"until": (clock + timedelta(hours=1)).isoformat()},
                "block_space": {"until": (clock + timedelta(hours=1)).isoformat()},
                "block_dhw": {"until": clock.isoformat()},
            }

        async def async_save(self, data):
            return None

    real = boost_mod.QuarantiningStore
    boost_mod.QuarantiningStore = _Mem
    try:
        asyncio.run(boost_mod.restore(loaded))
    finally:
        boost_mod.QuarantiningStore = real
    held = boost_mod.held_for(loaded)
    check(
        "restore keeps a future block and a future boost, not one dated now",
        lambda: "dhw" in held.until and "space" in held.blocked and "dhw" not in held.blocked,
    )
    exact = _Coord(warm)
    exact.entry = SimpleNamespace(entry_id="restore-exact")
    fixed_now = datetime(2026, 8, 1, 12, 0, tzinfo=UTC)
    real_now = boost_mod.dt_util.now

    class _Exact:
        def __init__(self, *a, **k):
            pass

        async def async_load(self):
            return {"block_dhw": {"until": fixed_now.isoformat()}}

        async def async_save(self, data):
            return None

    boost_mod.dt_util.now = lambda: fixed_now
    boost_mod.QuarantiningStore = _Exact
    try:
        asyncio.run(boost_mod.restore(exact))
    finally:
        boost_mod.dt_util.now = real_now
        boost_mod.QuarantiningStore = real
    check(
        "a block dated at this instant is not still live",
        lambda: "dhw" not in boost_mod.held_for(exact).blocked,
    )

    stale_block = _Coord(warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0})
    boost_mod.held_for(stale_block).blocked["dhw"] = clock - timedelta(hours=3)
    _verdict(stale_block, boost_mod.held_for(stale_block), warm, clock)
    check(
        "an already-expired block is not held off",
        lambda: boost_mod.held_for(stale_block).held_off == {} and "dhw" in boost_mod.held_for(stale_block).blocked,
    )
    live = _Coord(warm)
    boost_mod.held_for(live).set("space", True, clock, block=True)
    _verdict(live, boost_mod.held_for(live), warm, clock)
    check(
        "a live block with no floor is kept in force",
        lambda: boost_mod.held_for(live).held_off == {}
        and boost_mod.held_for(live).block_in_force("space", clock),
    )

    refresh = _Coord(warm)
    asyncio.run(boost_mod.set_block(refresh, "dhw", True))
    check(
        "turning a block on refreshes",
        lambda: refresh.refreshed == 1 and "dhw" in boost_mod.held_for(refresh).blocked,
    )
    refused = _Coord(warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0})
    asyncio.run(boost_mod.set_block(refused, "dhw", True, refresh=False))
    _verdict(refused, boost_mod.held_for(refused), refused.arbiter_inputs(), boost_mod.dt_util.now())
    check(
        "a due cycle holds the on-press off and keeps it (R-B: the block resumes)",
        lambda: "dhw" in boost_mod.held_for(refused).blocked
        and not boost_mod.held_for(refused).block_in_force("dhw"),
    )

    entry = FakeEntry()
    sw_coord = _Coord(warm)
    sw_coord.data = {"dhw_enabled": True}
    block_sw = switch_mod.BlockDhwSwitch(sw_coord, entry)
    boost_sw = switch_mod.BoostDhwSwitch(sw_coord, entry)
    boost_mod.held_for(sw_coord).set("dhw", True, boost_mod.dt_util.now(), block=True)
    check("a block switch reads the block channel", lambda: block_sw.is_on is True)
    check("a boost switch does not read the block channel", lambda: boost_sw.is_on is False)
    boost_mod.held_for(sw_coord).blocked.clear()
    boost_mod.held_for(sw_coord).set("dhw", True, boost_mod.dt_util.now())
    check("a boost switch reads the boost channel", lambda: boost_sw.is_on is True)
    why_coord = _Coord(warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0})
    why = switch_mod.BlockDhwSwitch(why_coord, entry)
    boost_why = switch_mod.BoostDhwSwitch(why_coord, entry)
    check(
        "the block switch says why and the boost switch does not",
        lambda: why.extra_state_attributes == {"block_release": boost_mod.RELEASE_LEGIONELLA}
        and boost_why.extra_state_attributes is None,
    )
    quiet = switch_mod.BlockSpaceSwitch(_Coord(warm), entry)
    check("a block with no floor publishes no attribute", lambda: quiet.extra_state_attributes is None)

    def switch_says(data):
        return switch_mod.OptimizerEnableSwitch.extra_state_attributes.fget(
            SimpleNamespace(coordinator=SimpleNamespace(data=data, mode="economy")))

    check("the optimizer switch names the mode and the last solve's status, and nothing before the first refresh",
          lambda: switch_says({"optimization_status": "optimal"}) == {"mode": "economy", "optimization_status": "optimal"}
          and switch_says(None) == {})
    press = _Coord(warm)
    press_sw = switch_mod.BlockSpaceSwitch(press, entry)
    asyncio.run(press_sw.async_turn_on())
    check(
        "the block press holds the block channel",
        lambda: "space" in boost_mod.held_for(press).blocked
        and "space" not in boost_mod.held_for(press).until,
    )

    none_duty = boost_mod.unblocked(boost_mod.held_for(_Coord(warm)), None, NOW)
    both = boost_mod.unblocked(boost_mod.held_for(_Coord(warm)), "both", NOW)
    c = _Coord(warm)
    boost_mod.held_for(c).set("space", True, NOW, block=True)
    check(
        "no block leaves the duty, including None",
        lambda: none_duty is None and both == "both",
    )
    dhw_only_block = _Coord(warm)
    boost_mod.held_for(dhw_only_block).set("dhw", True, NOW, block=True)
    check(
        "a space block turns both into dhw, space into idle, and idle stays idle",
        lambda: boost_mod.unblocked(boost_mod.held_for(c), "both", NOW) == "dhw"
        and boost_mod.unblocked(boost_mod.held_for(c), "space", NOW) == "idle"
        and boost_mod.unblocked(boost_mod.held_for(c), "idle", NOW) == "idle"
        and boost_mod.unblocked(boost_mod.held_for(c), None, NOW) == "dhw",
    )
    check(
        "a DHW block turns both into space",
        lambda: boost_mod.unblocked(boost_mod.held_for(dhw_only_block), "both", NOW) == "space",
    )
    equal = _snap(
        state=SimpleNamespace(outdoor_temperature=-11.0, room_temperature=21.0),
        plan=SimpleNamespace(timestamps=[NOW], optimal_setpoints=[21.0]),
    )
    check(
        "the cold lease is strict: a room at the plan is not below it",
        lambda: arb.block_cold_lease(equal, NOW) is False,
    )
    arb_coord = _Coord(
        warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0, "dhw_enabled": True},
    )
    boost_mod.held_for(arb_coord).set("dhw", True, boost_mod.dt_util.now(), block=True)
    arb_held = arb.state_for(arb_coord)
    asyncio.run(arb._arbitrate(arb_coord, arb_held, warm, "observe", boost_mod.dt_util.now()))
    check(
        "the arbiter pops no block a floor forbids: the verdict is boost.apply's, the block kept",
        lambda: "dhw" in boost_mod.held_for(arb_coord).blocked,
    )
    both_off = _Coord(warm)
    boost_mod.held_for(both_off).set("space", True, NOW, block=True)
    boost_mod.held_for(both_off).set("dhw", True, NOW, block=True)
    check(
        "both channels blocked is idle",
        lambda: boost_mod.unblocked(boost_mod.held_for(both_off), "both", NOW) == "idle",
    )

    disinfection_checks()
    hysteresis_checks()
    try:
        _heat_block_panel()
    except Exception as exc:  # noqa: BLE001 - a section that raises is red
        R.check("_heat_block_panel runs", False, f"{type(exc).__name__}: {exc}")
    _dhw_evidence()
    _ledger_kept()
    return R.close("BLOCK DUTY CHECKS")


def _dhw_snap(*, action=None, disinfecting=False, configured=55.0, cycle=True,
              disinfection=60.0, attrs=None, entity="number.dhw", reading=55.0):
    """A control snapshot over a hot water set-point number, 30 to 65 degC by default.

    ``params`` are the production ``ThermalParameters``, so the cycle's
    temperature is the one its owner states, never a copy in this script.
    """
    snap = _snap(
        config={"pump_duty_mode": "control", "dhw_setpoint_entity": entity},
        params=ThermalParameters(dhw_setpoint=configured, dhw_legionella_temp=disinfection,
                                 dhw_legionella_enabled=cycle, dhw_min_temp=40.0),
        action=action, disinfecting=disinfecting,
    )
    states = {} if entity is None else {
        "number.dhw": FakeState(str(reading), attributes=attrs or {"min": 30, "max": 65, "step": 1}),
    }
    return replace(snap, hass=FakeHass(states))


def _combi_snap(force, **booking):
    """``_dhw_snap`` on an active combi store holding 2 L of potable water, under the limit."""
    snap = _dhw_snap(**booking)
    return replace(snap, params=replace(
        snap.params, dhw_enabled=True, one_store=True, combi_potable_volume_l=2.0,
        dhw_combi_legionella_force=force, mixing_valve_mode="manual", buffer_tank_volume=300.0,
    ))


def _written(snap, duty):
    return arb.desired(_Coord(snap), snap, duty, NOW).dhw_setpoint


#: Every row of ``desired`` and every way a step books a cycle: the grid the
#: null controls drive, so a row that bypasses the cycle's answer is in it.
_DUTIES = (None, "idle", "space", "dhw", "both")
_BOOKINGS = ({}, {"action": {"dhw_reason": "legionella"}}, {"disinfecting": True},
             {"action": {"dhw_reason": "legionella"}, "disinfecting": True})


def _fix_value(snap, *, arbiter=True):
    """The hot-water repair once the arbiter wrote this step's answer (none
    with ``arbiter`` false), the pump reading the snapshot's value: ``None``
    when it stands down, else the value its Fix writes."""
    coord = _Coord(snap)
    own = arb.desired(coord, snap, "dhw", NOW).dhw_setpoint
    if arbiter and own is not None:
        arb.state_for(coord).written["dhw_setpoint"] = (own, NOW)
    hass = snap.hass
    setpoint_check._dhw(hass, snap.config, snap.params, lambda pump: arb.dhw_gated(coord, pump))
    raised = [i for i in getattr(hass, "issues", []) if i[1] == setpoint_check.ISSUE_DHW]
    return raised[0][2]["data"]["value"] if raised else None


def _step(step):
    """The hot-water entity's attributes, 30 to 80 degC, on ``step``."""
    return {"min": 30, "max": 80, "step": step}


#: The census of ``_dhw_write``'s cycle rounding paths: every step size an
#: entity states here, and everyday/disinfection pairs below, at and above
#: each other, on and off each step, up to the 70 degC cap.
_GRID_STEPS = (0.1, 0.5, 1, 2, 5)
_GRID_TEMPS = (50.0, 55.0, 57.0, 58.0, 60.0, 60.2, 60.3, 60.4, 60.7, 62.0, 69.6, 70.0, 72.0)


def _cycle_grid_over_hard_max():
    """Every (step, everyday, disinfection) whose cycle write exceeds the hard
    maximum the same parameters state, or is no write at all; asserts the
    grid holds all three orderings first, so a narrowed grid refuses."""
    pairs = [(e, d) for e in _GRID_TEMPS[:-1] for d in _GRID_TEMPS]
    assert {(d > e) - (d < e) for e, d in pairs} == {-1, 0, 1}
    bad = []
    for step in _GRID_STEPS:
        for e, d in pairs:
            snap = _dhw_snap(disinfecting=True, configured=e, disinfection=d, attrs=_step(step))
            w = _written(snap, "dhw")
            if w is None or w > snap.params.dhw_hard_max_temp + 1e-9:
                bad.append((step, e, d, w, snap.params.dhw_hard_max_temp))
    return bad


#: The no-cycle arms of the census: the cycle enabled and not running (no
#: booking, the switch not held), and the cycle disabled (switch held).
_NOCYCLE_ARMS = {"idle": dict(cycle=True), "disabled": dict(cycle=False, disinfecting=True)}


def _nocycle_grid_over_limit(arm):
    """Every (step, everyday, disinfection) whose no-cycle write in ``arm``
    exceeds the charge limit (``dhw_max_temp``) the same parameters state, or
    is no write at all. Asserts its preconditions first: every row is one no
    cycle runs on, and every step size but the finest holds an off-step
    everyday set-point, so a narrowed grid refuses."""
    kw = _NOCYCLE_ARMS[arm]
    pairs = [(e, d) for e in _GRID_TEMPS[:-1] for d in _GRID_TEMPS]
    assert all(any(abs(e / s - round(e / s)) > 1e-9 for e in _GRID_TEMPS[:-1]) for s in _GRID_STEPS[1:])
    bad = []
    for step in _GRID_STEPS:
        for e, d in pairs:
            snap = _dhw_snap(configured=e, disinfection=d, attrs=_step(step), **kw)
            assert (snap.params.dhw_cycle_temp is None) == (arm == "disabled") and not snap.action
            assert snap.params.dhw_cycle_temp is None or not snap.disinfecting
            w = _written(snap, "dhw")
            if w is None or w > snap.params.dhw_max_temp + 1e-9:
                bad.append((step, e, d, w, snap.params.dhw_max_temp))
    return bad


def _repair_grid_over_hard_max():
    """Every (step, everyday, disinfection) whose repair Fix, on an install the
    arbiter does not write and a pump reading of 30, exceeds the tank's hard
    maximum the repair's own parameters state."""
    bad = []
    for step in _GRID_STEPS:
        for e in _GRID_TEMPS[:-1]:
            for d in _GRID_TEMPS:
                snap = _dhw_snap(configured=e, disinfection=d, attrs=_step(step), reading=30.0)
                fix = _fix_value(snap, arbiter=False)
                if fix is None or fix > snap.params.dhw_hard_max_temp + 1e-9:
                    bad.append((step, e, d, fix, snap.params.dhw_hard_max_temp))
    return bad


def disinfection_checks() -> None:
    """A disinfection cycle holds its own temperature, not the everyday set-point."""
    written = _written
    check(
        "a commanded or held disinfection cycle writes its temperature, not the configured set-point",
        lambda: written(_dhw_snap(action={"dhw_reason": "legionella"}), "dhw") == 60.0
        and written(_dhw_snap(disinfecting=True), "both") == 60.0
        and written(_dhw_snap(), "dhw") == 55.0,
    )
    check(
        "a configured set-point above the disinfection temperature is never lowered to it",
        lambda: written(_dhw_snap(disinfecting=True, configured=62.0), "dhw") == 62.0,
    )
    check(
        "every row a cycle step can take writes the cycle's temperature, the idle and baseline rows too",
        lambda: all(written(_dhw_snap(action={"dhw_reason": "legionella"}), d) == 60.0
                    for d in (None, "idle", "dhw", "both")),
    )
    check(
        "the cycle's temperature is the thermal parameters' own answer, not a copy",
        lambda: written(_dhw_snap(disinfecting=True, disinfection=58.0), "dhw")
        == ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=58.0).dhw_cycle_temp == 58.0,
    )
    check(
        "a cycle never lowers the tank: an everyday set-point above the disinfection temperature is the cycle's and the ceiling's",
        lambda: ThermalParameters(dhw_setpoint=62.0, dhw_legionella_temp=60.0).dhw_cycle_temp == 62.0
        and ThermalParameters(dhw_setpoint=62.0, dhw_legionella_temp=60.0).dhw_hard_max_temp == 62.0
        and ThermalParameters(dhw_setpoint=62.0, dhw_legionella_enabled=False).dhw_cycle_temp is None,
    )
    check(
        "an off-step disinfection temperature above the everyday set-point is written on the step at or "
        "below it, never above the tank's hard maximum",
        lambda: written(_dhw_snap(disinfecting=True, disinfection=60.3), "dhw") == 60.0
        and written(_dhw_snap(disinfecting=True, disinfection=60.3, attrs=_step(5)), "dhw") == 60.0
        and written(_dhw_snap(disinfecting=True, disinfection=62.0, attrs=_step(5)), "dhw") == 60.0
        and written(_dhw_snap(disinfecting=True, disinfection=60.7, attrs=_step(0.5)), "dhw") == 60.5
        and written(_dhw_snap(disinfecting=True, disinfection=60.0, attrs=_step(5)), "dhw") == 60.0,
    )
    check(
        "a cycle whose temperature is an off-step everyday set-point (the disinfection temperature at or "
        "below it) writes the step at or below it, as 49a45dd8 and the same install's everyday step do",
        lambda: all(written(_dhw_snap(**b, configured=60.4, disinfection=60.2), "dhw") == 60.0
                    for b in _BOOKINGS)
        and all(written(_dhw_snap(**b, configured=57.0, disinfection=50.0, attrs=_step(5)), "dhw") == 55.0
                for b in _BOOKINGS)
        and written(_dhw_snap(disinfecting=True, configured=57.0, disinfection=57.0, attrs=_step(5)), "dhw") == 55.0
        and written(_dhw_snap(cycle=False, disinfecting=True, configured=57.0, disinfection=50.0,
                              attrs=_step(5)), "dhw") == 55.0,
    )
    check(
        "an everyday set-point the nearest step rounds up is held below it on a cycle: the tank's hard "
        "maximum is the everyday set-point there (the everyday step's own nearest write is main's)",
        lambda: written(_dhw_snap(disinfecting=True, configured=58.0, disinfection=50.0, attrs=_step(5)), "dhw") == 55.0
        and written(_dhw_snap(configured=58.0, disinfection=50.0, attrs=_step(5)), "dhw") == 55.0,
    )
    check(
        "no no-cycle write exceeds the charge limit (dhw_max_temp), the cycle enabled and not running "
        "or disabled, over every step size and everyday set-point on and off the step",
        lambda: _nocycle_grid_over_limit("idle") == [] and _nocycle_grid_over_limit("disabled") == [],
    )
    check(
        "an off-step everyday set-point is written on the step at or below it, never rounded up "
        "(everyday 58, step 5: 55, not 60; everyday 60.7, step 1: 60), the cycle idle or disabled",
        lambda: all(written(_dhw_snap(configured=58.0, attrs=_step(5), **kw), d) == 55.0
                    and written(_dhw_snap(configured=60.7, attrs=_step(1), **kw), d) == 60.0
                    and written(_dhw_snap(configured=60.3, attrs=_step(0.5), **kw), d) == 60.0
                    for kw in _NOCYCLE_ARMS.values() for d in (None, "idle", "dhw", "both")),
    )
    check(
        "a charge limit below the entity's minimum writes the entity's minimum, never a value it refuses",
        lambda: written(_dhw_snap(configured=25.0, cycle=False), "dhw") == 30.0
        and written(_dhw_snap(configured=25.4, cycle=False, attrs={"min": 30.5, "max": 65, "step": 0.5}), "dhw") == 30.5
        and written(_dhw_snap(configured=25.0, cycle=False, attrs={"min": 30.4, "max": 65, "step": 1}), "dhw") == 31.0
        and written(_dhw_snap(configured=30.6, cycle=False, attrs={"min": 30.4, "max": 65, "step": 1}), "dhw") == 31.0
        and written(_dhw_snap(configured=72.0, cycle=False, attrs={"min": 70, "max": 80, "step": 1}), "dhw") == 70.0
        and written(_dhw_snap(configured=58.0, cycle=False, attrs={"max": 65, "step": 5}), "dhw") == 55.0,
    )
    check(
        "the hot-water repair's Fix never exceeds the tank's hard maximum it is judged against, over every "
        "step size and pair, and an off-step floor's repair stands down at the step below it",
        lambda: _repair_grid_over_hard_max() == []
        and _fix_value(_dhw_snap(disinfection=60.3, reading=60.0), arbiter=False) is None
        and _fix_value(_dhw_snap(disinfection=60.3, reading=59.0), arbiter=False) == 60.0
        and _fix_value(_dhw_snap(disinfection=60.3, reading=60.0 - setpoint_check.MIXING_VALVE_WRITE_EPSILON),
                       arbiter=False) is None
        and _fix_value(_dhw_snap(disinfection=72.0, reading=69.0, attrs=_step(1)), arbiter=False) == 70.0,
    )
    check(
        "a disinfection temperature above 70 degC is written at the tank's 70 degC hard maximum",
        lambda: written(_dhw_snap(disinfecting=True, disinfection=72.0,
                                  attrs={"min": 30, "max": 80, "step": 1}), "dhw") == 70.0,
    )
    check(
        "no cycle write exceeds the tank's hard maximum, over every step size and the disinfection "
        "temperature below, at and above the everyday set-point, on and off the step",
        lambda: _cycle_grid_over_hard_max() == [],
    )
    check(
        "a disinfection temperature above the entity's range stays bounded at its maximum",
        lambda: written(_dhw_snap(disinfecting=True, attrs={"min": 30, "max": 58, "step": 1}), "dhw") == 58.0,
    )
    check(
        "the space-only gate stays a gate on a booked step, but a held cycle turns it into Heating + DHW",
        lambda: written(_dhw_snap(action={"dhw_reason": "legionella"}), "space") == 30.0
        and written(_dhw_snap(), "space") == 30.0
        and written(_dhw_snap(disinfecting=True), "space") == 60.0,
    )
    check(
        "null control: a disabled cycle writes the everyday set-point on every row and booking",
        lambda: all(written(_dhw_snap(cycle=False, **b), d) == (30.0 if d == "space" and not b.get("disinfecting") else 55.0)
                    for d in _DUTIES for b in _BOOKINGS),
    )
    check(
        "a combi store at or under the potable limit runs no cycle: a booked or held step writes the "
        "everyday set-point, unless the cycle is forced (#3398's predicate, read through the cycle's owner)",
        lambda: not _combi_snap(False).params.legionella_cycle_active
        and _combi_snap(True).params.legionella_cycle_active
        and all(written(_combi_snap(False, **b), "dhw") == 55.0 and written(_combi_snap(True, **b), "dhw") == 60.0
                for b in _BOOKINGS[1:]),
    )
    check(
        "null control: an everyday set-point at or above the disinfection temperature is written as is",
        lambda: all(written(_dhw_snap(configured=c, **b), d) == (30.0 if d == "space" and not b.get("disinfecting") else c)
                    for c in (60.0, 62.0) for d in _DUTIES for b in _BOOKINGS),
    )
    check(
        "null control: no hot-water set-point entity is no hot-water write on any row",
        lambda: all(written(_dhw_snap(entity=None, **b), d) is None for d in _DUTIES for b in _BOOKINGS),
    )
    check(
        "the arbiter's own everyday write raises no disinfection-floor repair: it writes the cycle itself",
        lambda: _fix_value(_dhw_snap()) is None,
    )
    check(
        "a person's value beside the arbiter's write still raises the repair, its Fix on the floor",
        lambda: _fix_value(_dhw_snap(reading=50.0)) == 60.0,
    )
    check(
        "null control: with no arbiter write the pump's own set-point must still permit the cycle",
        lambda: _fix_value(_dhw_snap(entity=None)) is None
        and _fix_value(_dhw_snap(), arbiter=False) == 60.0
        and _fix_value(_dhw_snap(reading=60.0), arbiter=False) is None,
    )
    check(
        "null control: a disabled cycle and an everyday set-point at the disinfection temperature raise nothing",
        lambda: _fix_value(_dhw_snap(cycle=False)) is None
        and _fix_value(_dhw_snap(configured=60.0, reading=60.0)) is None,
    )


def _hyst_snap(hysteresis=None, *, action=None, space=None, disinfecting=False, reading=55.0):
    """``_dhw_snap`` (real parameters, a 0.1 step number) over a state with the pump's hysteresis."""
    snap = _dhw_snap(action=action, disinfecting=disinfecting, reading=reading,
                     attrs={"min": 30, "max": 75, "step": 0.1})
    return replace(snap, state=SimpleNamespace(
        room_temperature=21.0, outdoor_temperature=5.0, dhw_temperature=52.0,
        dhw_start_hysteresis_k=hysteresis, space_start_hysteresis_k=space,
    ))


def _start_state(hysteresis, attrs=None):
    """A ``ThermalState`` with the pump's hot-water hysteresis and, with ``attrs``, the grid of a
    set-point number carrying them, read as the coordinator's input read reads it."""
    from heatpump_optimizer import inputs as inputs_mod
    from heatpump_optimizer.thermal_model import ThermalState

    state = ThermalState()
    hass = FakeHass({"sensor.h": FakeState("" if hysteresis is None else str(hysteresis), unit="K"),
                     "number.dhw": FakeState("55", attributes=attrs or {})})
    inputs_mod.read_start_hysteresis(state, hass, {
        "dhw_hysteresis_entity": "sensor.h", "dhw_setpoint_entity": "number.dhw" if attrs else None})
    return state


def hysteresis_checks() -> None:
    """The pump's own start hysteresis: read, planned, written and logged."""
    import ast
    import pathlib

    import numpy as np

    from heatpump_optimizer import dhw_start as start
    from heatpump_optimizer import inputs as inputs_mod
    from heatpump_optimizer import thermal_model as tm

    # 1. The reading is a temperature difference.
    hass = FakeHass({
        "sensor.k2": FakeState("2", unit="K"), "sensor.f9": FakeState("9", unit="\u00b0F"),
        "sensor.c3": FakeState("3", unit="\u00b0C"), "sensor.nu": FakeState("4"),
        "sensor.k20": FakeState("20", unit="K"), "sensor.k0": FakeState("0", unit="K"),
        "sensor.big": FakeState("25"), "sensor.neg": FakeState("-1"),
        "sensor.na": FakeState("unavailable"), "sensor.pct": FakeState("2", unit="%"),
    })
    read = lambda e: inputs_mod.read_temperature_delta_k(hass, e)  # noqa: E731
    check("a hysteresis in K reads as it stands", lambda: read("sensor.k2") == 2.0)
    check("a hysteresis in degF is scaled by 5/9, not offset", lambda: abs(read("sensor.f9") - 5.0) < 1e-9)
    check("a hysteresis in degC reads as it stands", lambda: read("sensor.c3") == 3.0)
    check("a hysteresis with no unit is taken as K", lambda: read("sensor.nu") == 4.0)
    check("the bounds of the hysteresis range, 20 K and 0 K, are readings",
          lambda: read("sensor.k20") == 20.0 and read("sensor.k0") == 0.0
          and inputs_mod.TEMPERATURE_DELTA_MAX_K == 20.0)
    check("a hysteresis outside 0 to 20 K, unavailable, in a non-temperature unit, unset or unknown is no reading",
          lambda: read("sensor.big") is None and read("sensor.neg") is None
          and read("sensor.na") is None and read("sensor.pct") is None
          and read(None) is None and read("sensor.nowhere") is None)

    # 2. One lift.
    lift = tm.start_flow_min_lift_k
    half = {"flow_min_lift_k": 0.5}
    check("a heating hysteresis above the configured lift is the lift",
          lambda: lift(half, 2.0) == 2.0 and lift({}, 7.0) == 7.0)
    check("a heating hysteresis at or below the configured lift, or none, leaves the configured lift",
          lambda: lift(half, None) == 0.5 and lift(half, 0.3) == 0.5 and lift(half, 0.0) == 0.5
          and lift({}, None) == tm.FLOW_MIN_LIFT_K)
    check("null control: no hysteresis gives configured_flow_min_lift_k exactly",
          lambda: all(lift(c, None) == tm.configured_flow_min_lift_k(c)
                      for c in ({}, half, {"flow_min_lift_k": 0.0}, {"flow_min_lift_k": "x"}, None)))

    # 3. The start temperature.
    below = tm.dhw_start_below_c
    check("the start temperature is the target less the hysteresis",
          lambda: below(55, 4) == 51.0)
    check("no target, or a hysteresis that is missing, zero or negative, is no start temperature",
          lambda: below(55, None) is None and below(55, 0) is None and below(55, -1) is None
          and below(None, 4) is None)

    check("a hysteresis under one kelvin is still a start condition",
          lambda: tm.dhw_start_below_c(55.0, 0.5) == 54.5)

    # 4. The step targets, on real parameters.
    cyc = ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=60.0, dhw_legionella_enabled=True)
    nocyc = ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=60.0, dhw_legionella_enabled=False)
    check("precondition: the cycle is 60 over a 55 set-point, and absent where disabled",
          lambda: cyc.dhw_cycle_temp == 60.0 and nocyc.dhw_cycle_temp is None)
    check("the step target is the everyday set-point, or the cycle's on a cycle step",
          lambda: tm.dhw_step_target_c(cyc, False) == 55.0 and tm.dhw_step_target_c(cyc, True) == 60.0)
    check("null control: with no cycle active a cycle step holds the everyday set-point",
          lambda: tm.dhw_step_target_c(nocyc, True) == 55.0)
    check("each step's start temperature is its own target less the hysteresis, the cycle step the cycle's",
          lambda: list(start.dhw_start_temps(cyc, _start_state(4.0), 6, 3)) == [51, 51, 51, 56, 51, 51]
          and list(start.dhw_start_temps(cyc, _start_state(4.0), 6, None)) == [51.0] * 6)
    check("a cycle on the first step is judged against its own target; one past the horizon moves no step",
          lambda: list(start.dhw_start_temps(cyc, _start_state(4.0), 3, 0)) == [56, 51, 51]
          and list(start.dhw_start_temps(cyc, _start_state(4.0), 3, 3)) == [51, 51, 51]
          and list(start.dhw_start_temps(cyc, _start_state(4.0), 3, 2)) == [51, 51, 56])
    check("with no or zero hysteresis no step has a start temperature",
          lambda: start.dhw_start_temps(cyc, _start_state(None), 6, 3) is None
          and start.dhw_start_temps(cyc, _start_state(0.0), 6, 3) is None
          and start.dhw_start_temps(cyc, _start_state(0.0, _step(5)), 6, 3) is None)

    # 5. One owner of the target: what the arbiter writes.
    check("the arbiter writes dhw_step_target_c: the everyday set-point with no cycle booked",
          lambda: arb._dhw_write(_hyst_snap(4.0)) == tm.dhw_step_target_c(cyc, False))
    check("the arbiter writes dhw_step_target_c: the cycle's temperature on a booked legionella step",
          lambda: arb._dhw_write(_hyst_snap(4.0, action={"dhw_reason": "legionella"}))
          == tm.dhw_step_target_c(cyc, True) == 60.0)

    # 5b. One owner, read by the write: the two values, the two bounds and the entity's step.
    hot = ThermalParameters(dhw_setpoint=72.0, dhw_legionella_temp=60.0, dhw_legionella_enabled=False)
    hot_cycle = ThermalParameters(dhw_setpoint=55.0, dhw_legionella_temp=72.0, dhw_legionella_enabled=True)
    check("the everyday step target never exceeds the charge limit (dhw_max_temp, 70 over a 72 set-point)",
          lambda: hot.dhw_max_temp == 70.0 and tm.dhw_step_target_c(hot, False) == 70.0)
    check("the cycle's step target never exceeds the tank's hard maximum (70 over a 72 disinfection temperature)",
          lambda: hot_cycle.dhw_hard_max_temp == 70.0 and hot_cycle.dhw_cycle_temp == 72.0
          and tm.dhw_step_target_c(hot_cycle, True) == 70.0)

    def owner_gaps():
        # Every write the arbiter makes against the owner handed the same entity's grid.
        gaps = []
        for step in (0.1, 0.5, 1, 5):
            for configured in (55.0, 57.0, 58.0, 60.4, 72.0):
                for disinfection in (50.0, 60.0, 60.3, 72.0):
                    for cycle in (True, False):
                        for booking in _BOOKINGS:
                            snap = _dhw_snap(configured=configured, disinfection=disinfection, cycle=cycle,
                                             attrs=_step(step), **booking)
                            grid = inputs_mod.setpoint_grid(snap.hass, "number.dhw")
                            on_cycle = bool(booking.get("disinfecting")) or bool(booking.get("action"))
                            if arb._dhw_write(snap) != tm.dhw_step_target_c(snap.params, on_cycle, grid):
                                gaps.append((step, configured, disinfection, cycle, booking))
        return gaps

    check("the arbiter's hot-water write is dhw_step_target_c on the entity's grid, over every step size, "
          "set-point, disinfection temperature and booking", lambda: owner_gaps() == [])
    write_names = {n.attr for n in ast.walk(next(
        f for f in ast.parse(pathlib.Path("custom_components/heatpump_optimizer/pump_arbiter.py").read_text(
            encoding="utf-8")).body if getattr(f, "name", "") == "_dhw_write")) if isinstance(n, ast.Attribute)}
    check("_dhw_write states no value and no bound of its own: it names none of the four parameters",
          lambda: not write_names & {"dhw_setpoint", "dhw_max_temp", "dhw_hard_max_temp", "dhw_cycle_temp"})
    check("a set-point entity with no state has no grid, and the target is then the one before any step",
          lambda: inputs_mod.setpoint_grid(FakeHass({}), "number.dhw") is None
          and inputs_mod.setpoint_grid(FakeHass({}), None) is None
          and tm.dhw_step_target_c(ThermalParameters(dhw_setpoint=58.0), False, None) == 58.0)

    grid_of = inputs_mod.SetpointGrid
    check("a grid holds a write at its caller's floor, which is no part of the entity's range, and at the "
          "entity's minimum where that is higher",
          lambda: grid_of("°C", 1.0, None, None).bounded(20.0, 25.0) == 25.0
          and grid_of("°C", 1.0, 30.0, 65.0).bounded(20.0, 25.0) == 30.0
          and grid_of("°C", 1.0, 30.0, 65.0).bounded(20.0, 35.0) == 35.0
          and grid_of("°C", 1.0, None, None).bounded(20.0) == 20.0)

    # 5c. The planner judges against what is written: a stepped entity.
    stepped = ThermalParameters(dhw_setpoint=58.0, dhw_legionella_temp=62.0, dhw_legionella_enabled=True)
    five = _dhw_snap(configured=58.0, disinfection=62.0, attrs=_step(5))
    five_cycle = _dhw_snap(configured=58.0, disinfection=62.0, attrs=_step(5), disinfecting=True)
    check("precondition: an everyday 58 on a 5 degC step is written 55, its cycle of 62 written 60",
          lambda: arb._dhw_write(five) == 55.0 and arb._dhw_write(five_cycle) == 60.0)
    check("on a stepped entity each step's start temperature is the written target less the hysteresis",
          lambda: list(start.dhw_start_temps(stepped, _start_state(4.0, _step(5)), 4, 2))
          == [arb._dhw_write(five) - 4.0] * 2 + [arb._dhw_write(five_cycle) - 4.0, arb._dhw_write(five) - 4.0]
          == [51.0, 51.0, 56.0, 51.0])
    check("null control: with no set-point entity the same parameters start below 58 and 62 less the hysteresis",
          lambda: list(start.dhw_start_temps(stepped, _start_state(4.0), 4, 2)) == [54.0, 54.0, 58.0, 54.0])
    check("the ledger's start temperature on the stepped entity is the planner's",
          lambda: arb._dhw_start_below_c(replace(five, state=_start_state(4.0, _step(5)))) == 51.0
          and arb._dhw_start_below_c(replace(five_cycle, state=_start_state(4.0, _step(5)))) == 56.0)

    # 6. Which steps the pump starts.
    startable = start.startable_steps
    check("a step is startable where it opens on a tank below its start temperature or follows a charge under way",
          lambda: list(startable(np.array([0, 0, 1, 0, 0.]), np.array([54, 52, 50, 53, 50.9, 50.]),
                                 np.full(5, 51.0))) == [False, False, True, True, True])
    check("a tank exactly at the start temperature, not charging, does not start",
          lambda: list(startable(np.zeros(2), np.array([51.0, 51.0, 51.0]), np.full(2, 51.0)))
          == [False, False])

    warm = np.array([54.0, 55.0, 54.0, 53.0, 52.0])
    check("the step after a charge kept at the first step continues it; the kept step itself is not added to",
          lambda: list(startable(np.array([1.0, 0.0, 0.0, 0.0]), warm, np.full(4, 51.0)))
          == [False, True, False, False])
    check("a charge begun after the first step on a warm tank is one the pump does not start: neither its "
          "steps nor the step after it are startable",
          lambda: list(startable(np.array([0.0, 1.0, 1.0, 0.0]), warm, np.full(4, 51.0))) == [False] * 4)
    check("a charge the pump starts carries on: every step of it after the first, and the step after it",
          lambda: list(startable(np.array([0.0, 1.0, 1.0, 0.0]), np.array([54.0, 50.0, 53.0, 55.0, 54.0]),
                                 np.full(4, 51.0))) == [False, True, True, True])
    check("a charge the pump did not start is under way from the step that opens below the start temperature",
          lambda: list(startable(np.array([0.0, 1.0, 1.0, 1.0, 0.0]), np.array([54.0, 53.0, 50.0, 53.0, 54.0]),
                                 np.full(5, 51.0))) == [False, False, True, True, True])
    check("with no start condition every step is startable",
          lambda: list(startable(np.zeros(3), np.array([60.0, 60.0, 60.0]), None)) == [True] * 3)

    # 7. Dropping the charges the pump would not start.
    def temps_of(plan):
        # 1 K lost per step, 3 K gained per charging step, from 54 degC.
        out = [54.0]
        for p in plan:
            out.append(out[-1] - 1.0 + (3.0 if p > 0 else 0.0))
        return np.array(out)

    plan = np.array([1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 0.0, 1.0])
    kept = plan.copy()
    drop = start.drop_unstartable
    check("a charge begun above its start temperature is dropped whole; the first step and a cooled tank's run are kept",
          lambda: list(drop(plan, np.full(8, 51.0), temps_of)) == [1, 0, 0, 0, 0, 0, 0, 1])
    check("a tank exactly at the start temperature does not start",
          lambda: list(drop(np.array([0.0, 0.0, 1.0]), np.full(3, 52.0),
                            lambda p: np.array([54.0, 53.0, 52.0, 55.0]))) == [0, 0, 0])
    check("a run is judged against its own step's start temperature (a disinfection step's is higher)",
          lambda: list(drop(plan, np.where(np.arange(8) == 2, 56.0, 51.0), temps_of))
          == [1, 0, 1, 1, 0, 0, 0, 0])
    check("dropping unstartable charges does not mutate its input", lambda: np.array_equal(plan, kept))
    check("a run that begins at the second step on a warm tank is dropped",
          lambda: list(drop(np.array([0.0, 1.0, 0.0]), np.full(3, 51.0), temps_of)) == [0, 0, 0])
    check("a run at the first step is kept on a warm tank, with nothing planned at the horizon's end",
          lambda: list(drop(np.array([1.0, 0.0, 0.0]), np.full(3, 51.0), temps_of)) == [1, 0, 0])
    check("a first-step charge on a warm tank with no charge under way is dropped, and nothing carries it on",
          lambda: list(drop(np.array([1.0, 1.0, 0.0]), np.full(3, 51.0), temps_of, False)) == [0, 0, 0]
          and list(startable(np.array([1.0, 0.0, 0.0]), warm, np.full(3, 51.0), False)) == [False] * 3
          and list(start.place_startable(np.array([1.0, 0.0]), np.full(2, 51.0), temps_of,
                                           lambda plan, start_below: plan, False)) == [0, 0])
    check("with no charge under way a first-step charge on a cold tank starts and carries on",
          lambda: list(startable(np.array([1.0, 0.0, 0.0]), np.array([50.0, 53.0, 52.0]), np.full(3, 51.0), False))
          == [True, True, False])

    from heatpump_optimizer import pump_mode, pump_signals
    from heatpump_optimizer.thermal_model import ThermalState

    def under_way(running, mode, dhw_kw=0.0):
        signals = pump_signals.PumpSignals(mode=pump_mode.capability(mode or "?"), mode_observed=mode is not None)
        return pump_signals.with_dhw_under_way(ThermalState(), signals, running,
                                               {"dhw_power": dhw_kw}).dhw_charge_under_way

    check("a charge is under way only with the compressor running in a mode serving the step's hot water",
          lambda: [under_way(False, "DHW", 2.0), under_way(True, "Heating"), under_way(True, "DHW"),
                   under_way(True, "Heating + DHW", 2.0), under_way(True, "Heating + DHW"),
                   under_way(True, None)] == [False, False, True, True, False, True])

    from heatpump_optimizer import duty_switch

    def solve_flag(settled, pending, mode="DHW", action=None):
        """The scheduled solve's charge flag, running reading and recorded flag (``duty_switch.solve_fields``)."""
        rec = duty_switch._Record(None, None)
        rec.signal.tracker.settled = settled
        rec.signal.tracker.pending = None if pending is ... else (pending, datetime(2026, 11, 22, 6, 5, tzinfo=UTC))
        signals = pump_signals.PumpSignals(mode=pump_mode.capability(mode), mode_observed=True)
        fields = duty_switch.solve_fields(rec, ThermalState(), signals, action or {"power": 0.0, "dhw_power": 2.0})
        return fields["state"].dhw_charge_under_way, fields["compressor_running"], rec.solved_charge

    # A hot-water leg (2026-11-22 in pull request 3848's body): the executing step plans hot
    # water, so the planned draw reads running whatever the compressor does.
    check("a stop pending in a hot-water leg is no charge under way, though the start count keeps the planned draw",
          lambda: solve_flag(True, False) == (False, True, False))
    check("a settled stop in a hot-water leg is no charge under way (the control)",
          lambda: solve_flag(False, ...) == (False, False, False))
    check("a start pending in a hot-water leg is a charge under way",
          lambda: solve_flag(False, True) == (True, True, True))
    check("with no running signal a hot-water leg keeps the planned draw's charge under way",
          lambda: solve_flag(None, ...) == (True, True, True) and solve_flag(True, None) == (True, True, True))
    check("with no running signal a heating step has no charge under way",
          lambda: solve_flag(None, ..., "Heating", {"power": 3.0, "dhw_power": 0.0}) == (False, True, False))
    warm_rec = duty_switch._Record(None, None)
    warm_rec.solved_charge, warm_rec.solved_running = False, True
    what_if = duty_switch.solved_fields(warm_rec, ThermalState(dhw_temperature=48.8))
    check("a what-if reads the live solve's charge flag and running reading, on a copy of its state",
          lambda: (what_if["state"].dhw_charge_under_way, what_if["compressor_running"], what_if["state"].dhw_temperature)
          == (False, True, 48.8)
          and duty_switch.solved_fields(duty_switch._Record(None, None), ThermalState())["state"].dhw_charge_under_way is True)

    # 8. The repair loop.
    def raises(_plan):
        raise AssertionError("temps_of must not be read")

    marker = np.array([0.0, 1.0])
    check("with no start temperature the repair's own answer stands and no trajectory is read",
          lambda: start.place_startable(plan, None, raises, lambda plan: marker) is marker)
    calls, original = [], plan

    def stubborn(plan, start_below):
        calls.append(1)
        return original.copy()

    check("a repair that keeps re-placing the unstartable plan still leaves a plan with none, in bounded rounds",
          lambda: list(start.place_startable(plan, np.full(8, 51.0), temps_of, stubborn))
          == list(drop(plan, np.full(8, 51.0), temps_of))
          and 1 <= len(calls) <= start.STARTABLE_ROUNDS)
    rounds = []

    def counting(plan, start_below):
        rounds.append(1)
        return plan

    start.place_startable(plan, np.full(8, 51.0), temps_of, counting)
    check("a repair that changes nothing ends the loop: one round to drop, one to see the plan stand",
          lambda: len(rounds) == 2)
    turns = []

    def restless(plan, start_below):
        # Never the plan it was handed: step 4 flips on every call.
        turns.append(1)
        out = original.copy()
        out[4] = float(len(turns) % 2)
        return out

    settled = start.place_startable(plan, np.full(8, 51.0), temps_of, restless)
    check("a repair that never settles is asked the documented eight rounds, and what leaves still holds no unstartable charge",
          lambda: start.STARTABLE_ROUNDS == 8 and len(turns) == 8
          and np.array_equal(settled, drop(settled, np.full(8, 51.0), temps_of)))
    check("an identity repair leaves the dropped plan",
          lambda: list(start.place_startable(plan, np.full(8, 51.0), temps_of, lambda plan, start_below: plan))
          == list(drop(plan, np.full(8, 51.0), temps_of)))

    def replaces_first(plan, start_below):
        # A repair that puts back the first-step charge on a 54 degC tank every round.
        out = plan.copy()
        out[0] = 1.0
        return out

    first = np.array([1.0, 0.0, 0.0])
    check("with no charge under way a repair that keeps re-placing a first-step charge on a warm tank "
          "still leaves a plan without it; null control, with one under way the charge stands",
          lambda: list(start.place_startable(first, np.full(3, 51.0), temps_of, replaces_first, False)) == [0, 0, 0]
          and list(start.place_startable(first, np.full(3, 51.0), temps_of, replaces_first, True)) == [1, 0, 0])

    # 8b. The clamp-then-zero step the placement stages share.
    from heatpump_optimizer.dhw_planner import DhwPlanner
    floor_kw = 1.0
    handed = np.array([floor_kw, floor_kw - 1e-9, floor_kw - 2e-9, 0.4, 0.0])
    clamp_ctx = SimpleNamespace(outdoor_temps=None, dt=0.25, humidity=None,
                                min_run_power=floor_kw)
    clamp_self = SimpleNamespace(_clamp_dhw_to_capacity=lambda *args: handed.copy())
    check("a step the capacity clamp leaves below a runnable block is zeroed; one on the block, to the 1e-9 the rule allows, is kept",
          lambda: list(DhwPlanner._ctx_clamp(clamp_self, clamp_ctx, 50.0, None, None, np.ones(5)))
          == [floor_kw, floor_kw - 1e-9, 0.0, 0.0, 0.0])

    # 9. End to end, on the real optimizer.
    solved = {}

    def solve(hysteresis):
        if hysteresis not in solved:
            solved[hysteresis] = _solve_winter_mild(hysteresis)
        return solved[hysteresis]

    def late_runs(hysteresis):
        sched, temps = solve(hysteresis)
        on = sched > 0.0
        return sum(1 for i in range(1, on.size) if on[i] and not on[i - 1] and temps[i] >= 51.0)

    check("precondition: with no hysteresis the plan begins a charge on a tank at or above 51 degC",
          lambda: late_runs(None) > 0)
    check("with a 4 K hysteresis no planned charge after step 0 begins at or above 51 degC",
          lambda: late_runs(4.0) == 0)
    check("null control: a zero hysteresis plans exactly as none",
          lambda: np.array_equal(solve(0.0)[0], solve(None)[0]))

    def under_floor(hysteresis):
        # Degree-steps of the simulated tank under the 45 degC minimum.
        return float(np.clip(45.0 - solve(hysteresis)[1], 0.0, None).sum())

    check("what the start condition bars is re-bought where the pump starts: the tank is no further "
          "under its minimum with a 4 K hysteresis than with none",
          lambda: under_floor(4.0) <= under_floor(None) + 0.5)

    def stepped_late(attrs):
        # Everyday 58 on the entity's grid (5 degC: written 55, start below 51 with 4 K).
        sched, temps = _solve_winter_mild(4.0, setpoint_c=58.0, attrs=attrs)
        on = sched > 0.0
        return sum(1 for i in range(1, on.size) if on[i] and not on[i - 1] and temps[i] >= 51.0)

    check("precondition: judged against the unstepped 58, the plan begins a charge at or above the 51 degC "
          "a 5 degC entity's pump starts below", lambda: stepped_late(None) > 0)
    check("handed the 5 degC entity's grid, no planned charge after step 0 begins at or above 51 degC",
          lambda: stepped_late(_step(5)) == 0)

    windowed = {}

    def window_plan(hysteresis, under_way):
        # A 00:15 demand window at a 53 degC minimum on a 52 degC tank: the cheapest cover is a
        # charge in step 0, which the pump makes only if one is under way (start below 51 with 4 K).
        if (hysteresis, under_way) not in windowed:
            windowed[hysteresis, under_way] = _solve_winter_mild(
                hysteresis, under_way=under_way, window="00:15-02:00", min_c=53.0, tank_c=52.0)[0]
        return windowed[hysteresis, under_way]

    check("with no charge under way the planner drops a step-0 hot water run on a tank at or above "
          "its start temperature and re-buys from step 1; null control, with one under way it charges step 0",
          lambda: window_plan(4.0, False)[0] == 0.0 and window_plan(4.0, False)[1] > 0.0
          and window_plan(4.0, True)[0] > 0.0)
    check("null control: with no hysteresis read the step-0 run stands whether or not a charge is under way",
          lambda: window_plan(None, False)[0] > 0.0
          and np.array_equal(window_plan(None, False), window_plan(None, True)))

    pinned_plan, pinned_temps = _solve_winter_mild(None, dhw_pins=np.ones(96))
    check("a day with hot water pinned on at every step is still held to the tank's charge limit of 55 degC",
          lambda: float(pinned_temps.max()) <= 55.0 + 0.05 and int((pinned_plan > 0.0).sum()) < 96)

    # 10. The ledger.
    def held_row(snap):
        held = arb.ArbiterState()
        arb._observe(held, snap, "dhw", NOW)
        return held.step

    check("the ledger's start temperature is the written set-point less the hysteresis",
          lambda: held_row(_hyst_snap(4.0))["start_below"] == 51.0)
    check("the ledger's start temperature on a booked cycle step is the cycle's less the hysteresis",
          lambda: held_row(_hyst_snap(4.0, action={"dhw_reason": "legionella"}))["start_below"] == 56.0)
    check("null control: with no hysteresis read the ledger has no start temperature",
          lambda: held_row(_hyst_snap(None))["start_below"] is None)
    row = {"start": NOW, "planned": "dhw", "tank": 52.0, "measured": True, "ran": False,
           "dhw_mode": False, "dhw_read": True, "dhw_echo": False, "start_below": 51.0}

    def verdict(tank=52.0, **over):
        return duty_ledger.step_verdict({**row, "tank": tank, **over}, tank)["verdict"]

    check("an idle hot water step on a tank above the start temperature is not-startable",
          lambda: verdict() == "not-startable")
    check("a step a pass held under a latched fault is device-fault, before every other verdict "
          "(R11-OWNER-FAULT-HOLD)",
          lambda: [verdict(planned=p, faulted=True) for p in ("dhw", "space", "both", None)]
          == ["device-fault"] * 4 and verdict(faulted=False) == "not-startable")
    check("an idle hot water step on a tank exactly at the start temperature is not-startable",
          lambda: verdict(51.0) == "not-startable")
    check("an idle hot water step on a tank below the start temperature is idle-instead",
          lambda: verdict(50.0) == "idle-instead")
    check("an idle hot water step with no start temperature, or a row without the key, is idle-instead",
          lambda: verdict(start_below=None) == "idle-instead"
          and duty_ledger.step_verdict({k: v for k, v in row.items() if k != "start_below"}, 52.0)["verdict"]
          == "idle-instead")
    check("a planned both step idle above the start temperature is idle-instead",
          lambda: verdict(planned="both") == "idle-instead")
    check("a hot water step that ran the space pump on a warm tank is space-instead",
          lambda: verdict(ran=True) == "space-instead")
    check("with no power meter and no tank rise a planned step is unmeasured, a both step too",
          lambda: verdict(measured=False) == "unmeasured" and verdict(measured=False, planned="both") == "unmeasured")
    check("null control: with no power meter a tank rise reads as hot water delivered",
          lambda: duty_ledger.step_verdict({**row, "measured": False}, 53.0)["verdict"] == "delivered")

    # R11-OUTSIDE-DUTY-LEDGER-KEPT (Bankaifan, #3805): the 28.11. 21:30 step, planned hot water, ran a
    # 9 min hot-water run on a tank flat at 45.3 degC. Driven pass by pass through duty_ledger.observe.
    t0 = datetime(2026, 11, 28, 21, 30, tzinfo=UTC)

    def ledger(passes, writes=()):
        """Fold ``passes`` of (minute, tank, dhw mode, kW) into one step, close it; the closed rows."""
        held = arb.ArbiterState()
        held.writes.extend(writes)
        for minute, tank, dhw, kw in passes:
            inp = SimpleNamespace(state=SimpleNamespace(dhw_temperature=tank), plan=None)
            duty_ledger.observe(held, inp, "dhw" if minute < 15 else None, t0 + timedelta(minutes=minute),
                                ran=kw >= 0.3, dhw_mode=dhw, dhw_echo=dhw, start_below=None, faulted=False)
        return list(held.log)

    def bankaifan(close_c=45.3, open_c=45.3, at=15):
        return ledger([(0, open_c, False, 0.0), (1, open_c, True, 1.4), (5, 45.3, True, 1.4),
                       (10, 45.3, False, 0.0), (14, 45.3, False, 0.0), (at, close_c, False, 0.0)])[-1]

    check("Bankaifan's 21:30 step: a measured hot-water run with the tank flat at 45.3 degC is no-rise",
          lambda: bankaifan()["verdict"] == "no-rise" and bankaifan()["actual"] == "dhw"
          and (bankaifan()["tank_open"], bankaifan()["tank_close"]) == (45.3, 45.3))
    check("null control: the same run closing on a tank risen by TANK_RISE_C is delivered",
          lambda: bankaifan(45.3 + duty_ledger.TANK_RISE_C)["verdict"] == "delivered")
    check("no tank reading at the step's open or at its close: the mode decides, delivered as before",
          lambda: bankaifan(open_c=None)["verdict"] == "delivered" and bankaifan(None)["verdict"] == "delivered")
    check("the minutes the mode read hot water are time-weighted between passes (1 to 10), of 15 seen",
          lambda: (bankaifan()["dhw_min"], bankaifan()["seen_min"]) == (9, 15))
    check("passes at 0, 1, 7 and 14 min with hot water read from 1 to 7 count 6 hot-water minutes",
          lambda: ledger([(0, 50.0, False, 0.0), (1, 50.0, True, 1.0), (7, 50.0, False, 0.0),
                          (14, 50.0, False, 0.0), (15, 50.0, False, 0.0)])[-1]["dhw_min"] == 6)
    gap = [(0, 45.3, False, 0.0), (1, 45.3, True, 1.4), (10, 45.6, False, 0.0)]
    check("a step whose passes stop at 10 min and whose next pass is two steps later is incomplete, "
          "closed on its own last reading",
          lambda: ledger(gap + [(35, 52.0, False, 0.0)])[-1]["verdict"] == "incomplete"
          and ledger(gap + [(35, 52.0, False, 0.0)])[-1]["tank_close"] == 45.6)
    check("null control: passes to 14 min cover the step's end; a late close still takes the row's own reading",
          lambda: bankaifan(52.0, at=35)["verdict"] == "no-rise" and bankaifan(52.0, at=35)["tank_close"] == 45.3)
    check("null control: a pass one minute past the boundary closes timely, on its own reading",
          lambda: bankaifan(45.3, at=16)["verdict"] == "no-rise" and bankaifan(52.0, at=16)["tank_close"] == 52.0)
    check("a step first seen past CLOSE_GRACE after its start reads incomplete; one seen at its edge does not",
          lambda: ledger([(3, 45.3, True, 1.4), (14, 45.3, True, 1.4), (15, 45.3, False, 0.0)])[-1]["verdict"]
          == "incomplete"
          and ledger([(2, 45.3, True, 1.4), (14, 45.3, True, 1.4), (15, 45.3, False, 0.0)])[-1]["verdict"]
          == "no-rise")
    check("a step whose last pass is exactly CLOSE_GRACE before its end is covered; 3 min before is incomplete",
          lambda: ledger([(0, 45.3, True, 1.4), (13, 45.3, True, 1.4), (35, 45.3, False, 0.0)])[-1]["verdict"]
          == "no-rise"
          and ledger([(0, 45.3, True, 1.4), (12, 45.3, True, 1.4), (35, 45.3, False, 0.0)])[-1]["verdict"]
          == "incomplete")

    # The plan's own tank decides whether a flat one says anything. A charge as large as the draw holds it level, and the
    # heat of another may reach the sensor a step late: in both the pump did make hot water.
    def planned_ledger(tanks, curve, until=45, held=None, charge=(1.5, 1.5, 0.0), steps=None):
        """Three steps from 21:30, hot water planned in the first two, a pass a minute reading ``tanks(minute)``."""
        held = held or arb.ArbiterState()
        plan = SimpleNamespace(timestamps=[t0 + timedelta(minutes=15 * k) for k in range(steps or len(curve) - 1)], dhw_temp_trajectory=curve, dhw_power_schedule=list(charge))
        shown = []
        for minute in range(until + 1):
            inp = SimpleNamespace(state=SimpleNamespace(dhw_temperature=tanks(minute)), plan=plan)
            row = duty_ledger.observe(held, inp, "dhw" if minute < 30 else None, t0 + timedelta(minutes=minute), ran=minute < 30,
                                      dhw_mode=minute < 30, dhw_echo=False, start_below=None, faulted=False)
            shown += [] if row is None else [(minute, row["verdict"])]
        return held, shown

    def rows(held):
        return [(r["start"][11:16], r["verdict"]) for r in held.log]

    rising = [45.0, 47.0, 49.0, 49.0]
    check("a step the plan keeps flat is delivered when the pump ran it, at its own close: the tank was not to rise",
          lambda: planned_ledger(lambda m: 45.0, [45.0, 45.3, 45.3, 45.0])[1][:2] == [(15, "delivered"), (30, "delivered")]
          and "writes" not in planned_ledger(lambda m: 45.0, [45.0, 45.3, 45.3, 45.0])[0].log[0])
    check("hot water asked beside the plan, by a boost or a charge carried on, in a step the plan leaves idle: its flat "
          "curve is no excuse, and a pump that heats nothing is named at once",
          lambda: planned_ledger(lambda m: 45.0, [45.0, 44.9, 44.8, 44.7], charge=(0.0, 0.0, 0.0))[1][:2] == [(15, "no-rise"), (30, "no-rise")])
    check("null control: the same curve under the plan's own charge is delivered",
          lambda: planned_ledger(lambda m: 45.0, [45.0, 44.9, 44.8, 44.7])[1][0] == (15, "delivered"))
    check("null control: a plan that carries no tank curve closes a flat step no-rise at once, as before",
          lambda: planned_ledger(lambda m: 45.0, [45.0])[1][0] == (15, "no-rise"))
    check("null control: nor does a curve that ends at the step's open say what its tank was to do",
          lambda: planned_ledger(lambda m: 45.0, [45.0], steps=3)[1][0] == (15, "no-rise"))
    check("heat that reaches the sensor in the next step: the row waits for it and is delivered",
          lambda: planned_ledger(lambda m: 45.0 if m < 18 else 47.0, rising)[1][0] == (18, "delivered"))
    check("heat that never arrives: each step is named no-rise once its next step has ended, oldest first",
          lambda: planned_ledger(lambda m: 45.0, rising, 46)[1][:2] == [(30, "no-rise"), (45, "no-rise")])
    check("a rise of exactly TANK_RISE_C planned is one the tank owes",
          lambda: planned_ledger(lambda m: 45.0, [45.0, 45.0 + duty_ledger.TANK_RISE_C, 47.0, 47.0])[1][0] == (30, "no-rise"))
    check("rows that settle together join the log one a pass, in order, so a reader of its last row sees each",
          lambda: planned_ledger(lambda m: 45.0, [45.0, 47.0, 47.0, 47.0], 46)[1][:3]
          == [(30, "no-rise"), (31, "delivered"), (45, "baseline")])
    check("no tank reading at the end of the wait: nothing was seen, so what the pump ran decides",
          lambda: planned_ledger(lambda m: 45.0 if m < 20 else None, rising)[1][0] == (33, "delivered"))

    def restarted():
        """The stored rows of a ledger saved while its first row waits."""
        held, _ = planned_ledger(lambda m: 45.0, rising, 20)
        kept = []

        class Store:
            async def async_save(self, data):
                kept.append(data)

        asyncio.run(arb.arbiter_record.persist_record(held, Store(), SimpleNamespace))
        return len(held.log), [r["verdict"] for r in kept[0]["log"]]

    check("a record saved while a row waits holds the row: a restart then loses none",
          lambda: restarted() == (0, ["no-rise"]))

    def unmetered(passes):
        held = arb.ArbiterState()
        for minute, tank in passes:
            duty_ledger.observe(held, SimpleNamespace(state=SimpleNamespace(dhw_temperature=tank), plan=None),
                                "dhw" if minute < 15 else None, t0 + timedelta(minutes=minute),
                                ran=None, dhw_mode=False, dhw_echo=False, start_below=None, faulted=False)
        return held.log[-1]

    check("with no meter reading a flat-tank step is unmeasured; null control, a tank rise reads hot water delivered",
          lambda: unmetered([(0, 45.0), (7, 45.0), (15, 45.0)])["verdict"] == "unmeasured"
          and unmetered([(0, 45.0), (7, 45.0), (15, 46.0)])["verdict"] == "delivered")
    idle = [(0, 45.0, False, 0.0), (5, 45.0, False, 0.0), (14, 45.0, False, 0.0), (15, 45.0, False, 0.0)]
    cut = [(t0 + timedelta(minutes=4), "supply", False, "early_cutoff"), (t0 - timedelta(minutes=1), "supply", True, "plan"),
           (t0 + timedelta(minutes=15), "mode", "heat", "step")]
    check("a row departing from its plan carries the writes that landed inside its step, with their reasons",
          lambda: ledger(idle, cut)[-1]["verdict"] == "idle-instead"
          and ledger(idle, cut)[-1]["writes"] == [[4, "supply", False, "early_cutoff"]])
    check("a write landing on the step's first second rides its row; null control: one a second earlier is the last step's",
          lambda: ledger(idle, [(t0, "supply", False, "early_cutoff"),
                                (t0 - timedelta(seconds=1), "supply", True, "plan")])[-1]["writes"]
          == [[0, "supply", False, "early_cutoff"]])
    check("null control: a delivered row carries no writes",
          lambda: "writes" not in bankaifan(46.0) and bankaifan(46.0)["verdict"] == "delivered")

    def unwritten(**kwargs):
        snap = _hyst_snap(4.0, **kwargs)
        return replace(snap, config={k: v for k, v in snap.config.items() if k != "dhw_setpoint_entity"})

    check("with no set-point entity to write, the ledger's start is the plan step's target less the hysteresis",
          lambda: arb._dhw_write(unwritten()) is None
          and arb._dhw_start_below_c(unwritten()) == 51.0
          and arb._dhw_start_below_c(unwritten(action={"dhw_reason": "legionella"})) == 56.0
          and arb._dhw_start_below_c(unwritten(disinfecting=True)) == 56.0)

    # 11. The heating write at the modulation floor.
    def floor_write(config, state):
        full = {"flow_heat_c": 48.0, "space_setpoint_entity": "number.flow",
                "heat_pump_return_temp_entity": "sensor.ret", **config}
        states = {"number.flow": FakeState("40", attributes={"min": 20, "max": 70, "step": 0.1}),
                  "sensor.ret": FakeState("27.0", unit="\u00b0C")}
        at = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
        return arb._flow_target(SimpleNamespace(
            mode="auto", config=full, hass=FakeHass(states), state=state, thermal=SimpleNamespace(params=None),
            params=SimpleNamespace(min_electrical_power=1.5, max_electrical_power=5.5, **SEPARATE_TANK),
            plan=SimpleNamespace(timestamps=[at], power_schedule=[1.5]), action=None,
        ), "space", at)

    def heat_state(**kw):
        return SimpleNamespace(outdoor_temperature=0.0, buffer_tank_temperature=40.0,
                               floor_return_temperature=None, **kw)

    lifted = {"flow_min_lift_k": 0.5}
    bare = floor_write(lifted, heat_state())
    check("precondition: the floor write is the return plus the configured lift",
          lambda: abs(bare - 27.5) < 1e-9)
    check("a heating hysteresis above the lift moves the floor write to return + hysteresis",
          lambda: abs(floor_write(lifted, heat_state(space_start_hysteresis_k=2.0)) - bare - 1.5) < 1e-9
          and abs(floor_write(lifted, heat_state(space_start_hysteresis_k=2.0)) - 29.0) < 1e-9)
    check("null control: a hysteresis below the lift, or none, writes what a state without the attribute writes",
          lambda: floor_write(lifted, heat_state(space_start_hysteresis_k=0.3)) == bare
          and floor_write(lifted, heat_state(space_start_hysteresis_k=None)) == bare)

    # 12. The lift has one owner.
    root = pathlib.Path("custom_components/heatpump_optimizer")
    stray, bad_calls, sites = [], [], 0
    for path in sorted(root.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        # A module's own one-line reader of the lift (pump_arbiter._floor_lift_k, read by the floor write and
        # the full-draw set-point alike, class P3) is the owner's call one level down: its body is only
        # ``return start_flow_min_lift_k(...)``.
        owners = {"start_flow_min_lift_k"} | {
            f.name for f in tree.body if isinstance(f, ast.FunctionDef)
            and [type(x) for x in f.body if not isinstance(x, ast.Expr)] == [ast.Return]
            and isinstance(f.body[-1].value, ast.Call)
            and getattr(f.body[-1].value.func, "id", None) == "start_flow_min_lift_k"}
        for node in ast.walk(tree):
            names = {getattr(node, "id", None), getattr(node, "attr", None)}
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names |= {a.name.split(".")[-1] for a in node.names}
            if "configured_flow_min_lift_k" in names and path.name != "thermal_model.py":
                stray.append(path.name)
            if path.name == "thermal_model.py" or not isinstance(node, ast.Call):
                continue
            fn = node.func
            if (getattr(fn, "id", None) or getattr(fn, "attr", None)) != "modulation_floor_flow_c":
                continue
            sites += 1
            third = node.args[2] if len(node.args) > 2 else next(
                (k.value for k in node.keywords if k.arg == "lift_k"), None)
            callee = None if not isinstance(third, ast.Call) else (
                getattr(third.func, "id", None) or getattr(third.func, "attr", None))
            if callee not in owners:
                bad_calls.append((path.name, node.lineno))
    check("precondition: the census finds a call of modulation_floor_flow_c outside thermal_model",
          lambda: sites >= 1)
    check("configured_flow_min_lift_k is referenced by no module but its owner",
          lambda: not stray)
    check("every floor call outside thermal_model takes its lift from start_flow_min_lift_k",
          lambda: not bad_calls)

    # 13. The hot water minimum above the start temperature.
    def raised(floor, entity="sensor.h", cycle=False, through=None, enabled=True, setpoint=55.0, attrs=None,
               hysteresis="4"):
        hass = FakeHass({"sensor.h": FakeState(hysteresis, unit="K"),
                         "number.dhw": FakeState("55", attributes=attrs or {})})
        params = ThermalParameters(dhw_setpoint=setpoint, dhw_legionella_temp=60.0, dhw_enabled=enabled,
                                   dhw_legionella_enabled=cycle, dhw_min_temp=floor)
        config = {"dhw_hysteresis_entity": entity} if entity else {}
        if attrs:
            config["dhw_setpoint_entity"] = "number.dhw"
        if through is None:
            setpoint_check._dhw_start(hass, config, params)
        else:
            through(SimpleNamespace(hass=hass, entry=SimpleNamespace(entry_id="own"), effective_config=config, thermal_params=params))
        return [i for i in getattr(hass, "issues", []) if i[1] == setpoint_check.ISSUE_DHW_START]

    check("a minimum above the start temperature raises dhw_minimum_above_start with its figures",
          lambda: setpoint_check.ISSUE_DHW_START == "dhw_minimum_above_start"
          and len(raised(52.0)) == 1
          and raised(52.0)[0][2]["translation_placeholders"]
          == {"floor": "52.0", "start": "51.0", "target": "55.0", "hysteresis": "4.0"})
    check("the start temperature is the everyday target's even with a disinfection cycle active",
          lambda: len(raised(52.0, cycle=True)) == 1
          and raised(52.0, cycle=True)[0][2]["translation_placeholders"]["target"] == "55.0")
    check("the set-point check's own entry raises it: evaluate() reaches the start notice",
          lambda: len(raised(52.0, through=setpoint_check.evaluate)) == 1)
    check("a minimum below the start temperature raises nothing", lambda: raised(45.0) == [])
    check("a minimum exactly at the start temperature raises nothing", lambda: raised(51.0) == [])
    check("with no hysteresis entity configured a minimum of 52 raises nothing",
          lambda: raised(52.0, entity=None) == [])

    check("with hot water disabled no minimum raises it, whatever the hysteresis reads",
          lambda: raised(52.0, enabled=False) == [] and raised(45.0, enabled=False, hysteresis="20") == []
          and len(raised(45.0, hysteresis="20")) == 1)
    check("the notice judges the written target: an everyday 58 on a 5 degC step starts below 51, not 54",
          lambda: len(raised(52.0, setpoint=58.0, attrs=_step(5))) == 1
          and raised(52.0, setpoint=58.0, attrs=_step(5))[0][2]["translation_placeholders"]
          == {"floor": "52.0", "start": "51.0", "target": "55.0", "hysteresis": "4.0"}
          and raised(52.0, setpoint=58.0) == [])

    # 14. The coordinator reads both into the state.
    def read_state(config):
        from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
        h = FakeHass({"sensor.dh": FakeState("4", unit="K"), "sensor.sh": FakeState("2", unit="K"),
                      "number.dhw": FakeState("55", attributes=_step(5)),
                      "sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0")})
        coord = HeatPumpOptimizerCoordinator(h, FakeEntry(data={
            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", **config}))
        asyncio.run(coord._update_current_state())
        return coord._current_state

    both = read_state({"dhw_hysteresis_entity": "sensor.dh", "space_hysteresis_entity": "sensor.sh"})
    none = read_state({})
    check("the coordinator's input read puts both hysteresis sensors into the state",
          lambda: both.dhw_start_hysteresis_k == 4.0 and both.space_start_hysteresis_k == 2.0)
    check("null control: with neither entity configured both state fields are None",
          lambda: none.dhw_start_hysteresis_k is None and none.space_start_hysteresis_k is None)
    gridded = read_state({"dhw_setpoint_entity": "number.dhw"})
    check("the coordinator's input read puts the hot-water set-point entity's grid into the state",
          lambda: gridded.dhw_setpoint_grid == inputs_mod.setpoint_grid(
              FakeHass({"number.dhw": FakeState("55", attributes=_step(5))}), "number.dhw")
          and gridded.dhw_setpoint_grid.step == 5.0 and none.dhw_setpoint_grid is None)


def _solve_winter_mild(hysteresis, dhw_pins=None, setpoint_c=None, attrs=None, under_way=True,
                       window=None, min_c=None, tank_c=53.0):
    """The 24 h solve of ``dev/audit/harnesses/r10_dhw_start_hysteresis.py`` (winter_typical, winter_mild, 53 degC).

    ``under_way`` is the state's ``dhw_charge_under_way``; ``window`` (a ``parse_windows`` spec) and
    ``min_c`` set a hot-water demand window and its usable minimum; ``tank_c`` is the tank at the start.
    """
    import numpy as np
    from profiles import house, prices, solve_inputs, weather
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalState

    begin = datetime(2026, 1, 15, 0, 0)
    cfg = house()
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = True
    if setpoint_c is not None:
        params.dhw_setpoint = setpoint_c
    if window is not None:
        from heatpump_optimizer.dhw_schedule import parse_windows
        params.dhw_schedule_enabled, params.dhw_windows = True, parse_windows(window)
    if min_c is not None:
        params.dhw_min_temp = min_c
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
    outdoor, wind, rain, sun = weather("winter_mild", begin)
    state = ThermalState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
        dhw_temperature=tank_c, dhw_hours_since_legionella=20.0, upper_floor_temperature=21.0,
        lower_floor_temperature=21.0, buffer_tank_temperature=40.0)
    state.dhw_start_hysteresis_k = hysteresis
    state.dhw_charge_under_way = under_way
    if attrs:
        state.dhw_setpoint_grid = _start_state(hysteresis, attrs).dhw_setpoint_grid
    result = opt.optimize(inputs=solve_inputs(
        initial_state=state, prices=np.asarray(prices("winter_typical", begin), dtype=float),
        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=sun,
        start_time=begin, dhw_pins=dhw_pins))
    return (np.asarray(result.dhw_power_schedule, dtype=float),
            np.asarray(result.dhw_temp_trajectory, dtype=float))


def _dhw_evidence() -> None:
    """R11-OUTSIDE-DHW-EVIDENCE (nickles-lee, #4243): what a pass counts as hot water when the mode select
    shows its own write. Rows of the approved design's D12 matrix (49fe4a3176 section 5), each driven
    through ``pump_arbiter._observe`` over one step and closed: the readers, the precedence and the verdict."""
    from heatpump_optimizer import inputs as inputs_mod
    from heatpump_optimizer import pump_mode
    from homeassistant import const as ha_const

    def climate(state="heat", action=None):
        return FakeState(state, attributes={} if action is None else {"hvac_action": action})

    def read(*args):
        return inputs_mod.read_dhw_running(*args)

    check("the DHW climate's hvac_action decides: heating True, idle and off False, any other action unread",
          lambda: [read(FakeHass({"climate.dhw": climate(action=a)}), "climate.dhw")
                   for a in ("heating", "idle", "off", "defrosting", "preheating")]
          == [True, False, False, None, None])
    check("with no hvac_action the climate's mode decides only off: off False, heat or auto unread",
          lambda: [read(FakeHass({"climate.dhw": climate(s)}), "climate.dhw") for s in ("off", "heat", "auto")]
          == [False, None, None])
    check("an unavailable or unknown climate, a missing one or none configured is unread, whatever its action",
          lambda: [read(FakeHass({"climate.dhw": climate(s, "heating")}), "climate.dhw")
                   for s in ("unavailable", "unknown")] == [None, None]
          and read(FakeHass({}), "climate.dhw") is None and read(FakeHass({}), None) is None)
    check("null control: only a climate answers; a number or water_heater set-point carrying the same "
          "attributes is unread",
          lambda: [read(FakeHass({e: climate("off", "heating")}), e) for e in ("number.dhw", "water_heater.dhw")]
          == [None, None])
    def back(*args):
        return inputs_mod.reads_back(*args)

    check("a select with assumed_state true does not read back; absent, false or no state reads back",
          lambda: back(FakeHass({"select.m": FakeState("Heating", attributes={"assumed_state": True})}), "select.m")
          is False
          and back(FakeHass({"select.m": FakeState("Heating", attributes={"assumed_state": False})}), "select.m")
          and back(FakeHass({"select.m": FakeState("Heating")}), "select.m")
          and back(FakeHass({}), "select.m") and back(FakeHass({}), None))
    check("the attribute read is Home Assistant's ATTR_ASSUMED_STATE (pinned upstream by ha_contract's const probe)",
          lambda: inputs_mod.ASSUMED_STATE_ATTR == ha_const.ATTR_ASSUMED_STATE == "assumed_state")
    def pick(*args):
        return duty_ledger.dhw_evidence(*args)

    check("precedence: the climate's reading overrules the select; without it a select that reads back decides, "
          "one that does not is no evidence",
          lambda: [pick(None, c, m, b) for c in (True, False) for m in (True, False) for b in (True, False)]
          == [True] * 4 + [False] * 4
          and [pick(None, None, m, b) for m in (True, False) for b in (True, False)] == [True, None, False, None])
    check("precedence: the actual-duty role's reading overrules the climate and the select: dhw True; space, "
          "defrost and idle False, whatever the others read",
          lambda: [pick(d, c, m, b) for d in ("dhw", "space", "defrost", "idle") for c in (True, False, None)
                   for m in (True, False) for b in (True, False)] == [True] * 12 + [False] * 36)

    t0 = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)
    params = ThermalParameters()

    def step(planned="dhw", *, select="DHW (Hot Water)", assumed=False, dhw="number", tank=(40.0, None),
             kw=2.0, duty=None, duty_age_min=0):
        """One step, passes at 0, 1, 5, 10 and 14 min, closed by a pass at 15: its closed row.

        ``dhw`` is the DHW set-point entity: ``number``, ``none``, or a climate ``(state, action)``.
        ``duty`` is the actual-duty sensor's state (``heat_pump_duty_entity``), ``None`` unconfigured, last
        reported ``duty_age_min`` minutes before the wall clock the reader's age gate reads."""
        states = {}
        config = {"pump_duty_mode": "observe"}
        if duty is not None:
            seen = datetime.now(UTC) - timedelta(minutes=duty_age_min)
            states["sensor.duty"] = FakeState(duty, last_updated=seen, last_reported=seen)
            config["heat_pump_duty_entity"] = "sensor.duty"
        if select is not None:
            attrs = {"options": list(pump_mode.MODES), **({"assumed_state": True} if assumed else {})}
            states["select.mode"] = FakeState(select, attributes=attrs)
            config["heat_pump_mode_entity"] = "select.mode"
        if dhw == "number":
            states["number.dhw"] = FakeState("50", attributes={"min": 30, "max": 70, "step": 1})
            config["dhw_setpoint_entity"] = "number.dhw"
        elif dhw != "none":
            states["climate.dhw"] = climate(*dhw)
            config["dhw_setpoint_entity"] = "climate.dhw"
        held = arb.ArbiterState()
        for minute in (0, 1, 5, 10, 14, 15):
            snap = replace(_snap(config=config), hass=FakeHass(states), measured_power_kw=kw,
                           thermal=SimpleNamespace(params=params),
                           state=SimpleNamespace(dhw_temperature=tank[1] if minute == 15 else tank[0]))
            arb._observe(held, snap, planned if minute < 15 else None, t0 + timedelta(minutes=minute))
        return held.log[-1]

    def got(row):
        return row["actual"], row["verdict"]

    flat, rose, one = (40.0, 40.1), (40.0, 42.0), (40.0, None)
    # Null control (rows 1, 2, 7, 10-readback): no climate evidence and a select that reads back.
    check("row 1 null control: readback select, tank both ends, hot-water step: flat no-rise, rose delivered "
          "(also with no DHW set-point entity)",
          lambda: [got(step(tank=t, dhw=d)) for d in ("number", "none") for t in (flat, rose)]
          == [("dhw", "no-rise"), ("dhw", "delivered")] * 2)
    check("row 2 null control: readback select, tank one end: the mode decides, DHW delivered, Heating "
          "space-instead, with the mode's minutes",
          lambda: got(step()) == ("dhw", "delivered") and step()["dhw_min"] == 15
          and got(step(select="Heating")) == ("space", "space-instead"))
    check("row 7 null control: no mode select, tank one end: a run reads space unless the tank rose",
          lambda: got(step(select=None)) == ("space", "space-instead")
          and got(step(select=None, tank=rose)) == ("dhw", "delivered"))
    check("row 10 readback: Heating + DHW on a both step, tank one end, delivered as before",
          lambda: got(step("both", select="Heating + DHW")) == ("space", "delivered"))
    # Rows 3, 4, 10-assumed: an assumed_state select with no climate evidence, hot-water steps.
    check("row 3: assumed_state select, tank both ends: flat closes no-rise with actual unread, rose delivered",
          lambda: got(step(assumed=True, tank=flat)) == (None, "no-rise")
          and got(step(assumed=True, tank=rose)) == ("dhw", "delivered"))
    check("row 4: assumed_state select showing DHW, tank one end: the write no longer decides, unmeasured, "
          "a both step too, and no hot-water minutes are counted from the echo",
          lambda: [got(step(p, assumed=True)) for p in ("dhw", "both")] == [(None, "unmeasured")] * 2
          and step(assumed=True)["dhw_min"] == 0)
    check("row 10 assumed: Heating + DHW on a both step, tank one end: unmeasured",
          lambda: got(step("both", select="Heating + DHW", assumed=True)) == (None, "unmeasured"))
    check("row 4 a missing tank reading at the open closes unmeasured too; unmetered stays unmeasured",
          lambda: got(step(assumed=True, tank=(None, 40.0))) == (None, "unmeasured")
          and got(step(assumed=True, kw=None)) == (None, "unmeasured"))
    # Rows 4s, 4i, 4b: a second null control, no climate evidence on an assumed_state select changes no
    # space, idle or baseline step.
    check("row 4s: assumed_state select, space step ran: delivered on a Heating echo (one end, flat, both "
          "ends), dhw-instead on a DHW echo or a rise, as at base",
          lambda: [got(step("space", select="Heating", assumed=True, tank=t)) for t in (one, flat)]
          == [("space", "delivered")] * 2
          and [got(step("space", assumed=True, tank=t)) for t in (one, flat, rose)] == [("dhw", "dhw-instead")] * 3
          and got(step("space", select="Heating", assumed=True, tank=rose)) == ("dhw", "dhw-instead"))
    check("row 4i: assumed_state select, idle step ran: space-instead on a Heating echo, dhw-instead on a DHW "
          "echo (this arm kills the echo's fold) or a rise, as at base",
          lambda: [got(step("idle", select="Heating", assumed=True, tank=t)) for t in (one, flat)]
          == [("space", "space-instead")] * 2
          and [got(step("idle", assumed=True, tank=t)) for t in (one, flat)] == [("dhw", "dhw-instead")] * 2
          and got(step("idle", select="Heating", assumed=True, tank=rose)) == ("dhw", "dhw-instead"))
    check("rows 4s/4i: on an assumed_state select the echo's minutes are not hot-water minutes (dhw_min 0); "
          "a readback select keeps them",
          lambda: step("space", assumed=True)["dhw_min"] == 0 and step("idle", assumed=True)["dhw_min"] == 0
          and step("space")["dhw_min"] == 15)
    check("row 4b: assumed_state select: an unplanned step is baseline, an idle pump idle-based, unmetered unmeasured",
          lambda: got(step(None, assumed=True)) == ("dhw", "baseline")
          and got(step("space", assumed=True, kw=0.0)) == ("idle", "idle-instead")
          and got(step("dhw", assumed=True, kw=0.0, tank=(30.0, None))) == ("idle", "idle-instead")
          and got(step("space", assumed=True, kw=None)) == (None, "unmeasured"))
    # Rows 5, 6, 8, 11: the DHW climate's evidence.
    check("row 5: a DHW climate off with no action overrules a select showing DHW: space-instead, either select",
          lambda: [got(step(assumed=a, dhw=("off", None))) for a in (False, True)] == [("space", "space-instead")] * 2)
    check("row 6: the climate's action decides: heating delivered on a Heating select, idle space-instead on "
          "a DHW one",
          lambda: got(step(select="Heating", assumed=True, dhw=("heat", "heating"))) == ("dhw", "delivered")
          and step(select="Heating", assumed=True, dhw=("heat", "heating"))["dhw_min"] == 15
          and got(step(dhw=("heat", "idle"))) == ("space", "space-instead"))
    check("row 6 a flat tank at both ends still closes a climate-read hot-water run no-rise",
          lambda: got(step(dhw=("heat", "heating"), tank=flat)) == ("dhw", "no-rise"))
    check("row 8: a climate unavailable, or heat with no action, falls to the select rule (row 2 or 4)",
          lambda: [got(step(dhw=d)) for d in (("unavailable", "heating"), ("heat", None))]
          == [("dhw", "delivered")] * 2
          and [got(step(assumed=True, dhw=d)) for d in (("unavailable", "heating"), ("heat", None))]
          == [(None, "unmeasured")] * 2)
    check("row 11: a climate heating on a space step the select shows as Heating is dhw-instead",
          lambda: got(step("space", select="Heating", dhw=("heat", "heating"))) == ("dhw", "dhw-instead"))
    check("null control for row 11: with a number as the DHW set-point the same space step on a Heating select is delivered",
          lambda: got(step("space", select="Heating")) == ("space", "delivered"))
    # Rows 12-15: the actual-duty sensor (heat_pump_duty_entity, #4223), each crossed with the readback select,
    # the assumed_state select and the climate-off evidence. Cells: `pair CONF_HEAT_PUMP_DUTY_ENTITY=present &
    # CONF_HEAT_PUMP_MODE_ENTITY=present|absent` and `pair CONF_DHW_SETPOINT_ENTITY=present|absent &
    # CONF_HEAT_PUMP_DUTY_ENTITY=present`; the sensor absent is rows 1-11 (the null control).
    evidences = ({}, {"assumed": True}, {"dhw": ("off", None)})
    check("row 12 duty hot_water: delivered with the hot-water minutes under a readback, an assumed_state and a "
          "climate-off select, also with a climate idle, no mode select or no DHW set-point",
          lambda: [got(step(duty="hot_water", **e)) for e in evidences] == [("dhw", "delivered")] * 3
          and [step(duty="hot_water", **e)["dhw_min"] for e in evidences] == [15] * 3
          and got(step(duty="hot_water", dhw=("heat", "idle"))) == ("dhw", "delivered")
          and got(step(duty="hot_water", select=None)) == ("dhw", "delivered")
          and got(step(duty="hot_water", dhw="none", assumed=True)) == ("dhw", "delivered"))
    check("row 13 duty heating: a readback select showing DHW no longer closes delivered (#4243): space-instead "
          "with no hot-water minutes, under each select, over a climate heating and with no DHW set-point",
          lambda: [got(step(duty="heating", **e)) for e in evidences] == [("space", "space-instead")] * 3
          and [step(duty="heating", **e)["dhw_min"] for e in evidences] == [0] * 3
          and got(step(duty="heating", dhw=("heat", "heating"))) == ("space", "space-instead")
          and got(step(duty="heating", dhw="none")) == ("space", "space-instead"))
    check("row 13 a flat tank at both ends under duty heating is space-instead, a tank rise still delivered",
          lambda: got(step(duty="heating", tank=flat)) == ("space", "space-instead")
          and got(step(duty="heating", assumed=True, tank=rose)) == ("dhw", "delivered"))
    check("row 14 duty idle (no_request) or defrost on a run: not hot water, space-instead, under each select",
          lambda: [got(step(duty=d, **e)) for d in ("no_request", "defrost") for e in evidences]
          == [("space", "space-instead")] * 6)
    check("row 15 duty stale, unavailable or a word the vocabulary does not hold: unread, so each select closes "
          "as with no sensor (rows 2, 4, 5)",
          lambda: [got(step(duty=d, duty_age_min=a, **e)) for d, a in (("hot_water", 120), ("heating", 120),
                                                                         ("unavailable", 0), ("pumping", 0))
                   for e in evidences]
          == [("dhw", "delivered"), (None, "unmeasured"), ("space", "space-instead")] * 4)
    check("row 15 null control: the sensor fresh at 29 min is read, stale past its 30 min age is not",
          lambda: got(step(duty="heating", duty_age_min=29)) == ("space", "space-instead")
          and got(step(duty="heating", duty_age_min=31)) == ("dhw", "delivered"))
    check("rows 12-13 on space and idle steps: duty heating delivers a space step on an assumed DHW echo, duty "
          "hot_water makes it dhw-instead on a Heating select; an idle step that ran on duty heating is space-instead",
          lambda: got(step("space", assumed=True, duty="heating")) == ("space", "delivered")
          and got(step("space", select="Heating", duty="hot_water")) == ("dhw", "dhw-instead")
          and got(step("idle", assumed=True, duty="heating")) == ("space", "space-instead"))


def _ledger_kept() -> None:
    """R11-OUTSIDE-DUTY-LEDGER-KEPT: the ledger kept, its write reasons and its sensor, end to end."""
    import asyncio as _asyncio
    import json

    from harness import FakeEntry, FakeHass, FakeState
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
    from plants import _LC_DATA, _PA_TUYA, _SA_T0, _PaCoord
    from plants import _pa_run as _dl_run, _pa_settled as _dl_settled, _pa_turn_off as _dl_turn_off
    # --- R11-OUTSIDE-DUTY-LEDGER-KEPT (Bankaifan, #3805; #3849 case 5) ----------------
    # The duty ledger's closed rows ride the arbiter's record across a restart, through
    # persist_record -> a fresh ArbiterState -> load_record only; a row the load's bound
    # clamped, off the step grid or with an unknown verdict is not restored.
    from heatpump_optimizer import arbiter_record as _dl_rec
    from heatpump_optimizer import duty_ledger as _dl
    from heatpump_optimizer import early_cutoff as _dl_ec
    from heatpump_optimizer import fault_hold as _dl_flt
    from heatpump_optimizer import frost_hold as _dl_fh
    from heatpump_optimizer import pump_arbiter as _dl_pa
    from heatpump_optimizer import sensor as _dl_sensor
    from heatpump_optimizer import supply_hold as _dl_sh
    from heatpump_optimizer.plan_step import plan_step_start as _dl_grid
    from homeassistant.helpers import storage as _dl_storage
    from homeassistant.helpers.dispatcher import async_dispatcher_send as _dl_send
    from homeassistant.util import dt as _dl_dt


    class _DlOwner:
        """A hashable save owner (``store.save_held`` keys its latch on it)."""


    def _dl_row(start, verdict="no-rise"):
        return {"start": start.isoformat(), "planned": "dhw", "actual": "dhw", "verdict": verdict,
                "tank_open": 45.3, "tank_close": 45.3, "dhw_min": 9, "seen_min": 15}


    def _dl_reload(doc=None, held=None):
        """Save ``held``'s record (or the raw ``doc``) and load it into a fresh ArbiterState."""
        _dl_storage._DISK.clear()
        _dl_storage._VERSIONS.clear()
        store = _dl_rec.store_of(FakeHass({}), "dl")
        if held is not None:
            _asyncio.run(_dl_rec.persist_record(held, store, _DlOwner()))
        else:
            _asyncio.run(store.async_save(doc))
        fresh = _dl_rec.ArbiterState()
        _asyncio.run(_dl_rec.load_record(fresh, lambda: _dl_rec.store_of(FakeHass({}), "dl"), FakeHass({})))
        return fresh


    _dl_now = _dl_grid(_dl_dt.now())
    _dl_past = _dl_now - timedelta(minutes=30)
    _dl_held = _dl_rec.ArbiterState()
    _dl_held.written["mode"] = ("heat", _dl_past)
    _dl_held.log.extend([_dl_row(_dl_past - timedelta(minutes=15), "delivered"), _dl_row(_dl_past)])
    _dl_kept = _dl_reload(held=_dl_held)
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: the ledger's closed rows survive persist_record -> load_record, "
        "beside the written record",
        list(_dl_kept.log) == list(_dl_held.log) and len(_dl_kept.log) == 2 and _dl_kept.written == _dl_held.written,
        f"{list(_dl_kept.log)=}",
    )
    # The clock frozen on a step boundary, so the clamped row lands on the grid: only the
    # bound's own record (``bounded``) can tell it from a row stamped at now.
    _dl_dt.freeze(_dl_now)
    try:
        _dl_ahead = _dl_reload({"written": {}, "log": [_dl_row(_dl_now + timedelta(minutes=15))]})
    finally:
        _dl_dt.freeze(None)
    _dl_behind = _dl_reload({"written": {}, "log": [_dl_row(_dl_now - timedelta(minutes=15))]})
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: a row stamped one step ahead of the clock (a clock moved back) is clamped "
        "by the store's load and then not restored; null control: the same row one step in the past is",
        list(_dl_ahead.log) == [] and len(_dl_behind.log) == 1,
        f"{list(_dl_ahead.log)=} {list(_dl_behind.log)=}",
    )
    _dl_bad = _dl_reload({"written": {}, "log": [
        _dl_row(_dl_past + timedelta(minutes=7)), _dl_row(_dl_past, "pending"), "row", _dl_row(_dl_past)]})
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: a row off the step grid, one with an unknown verdict and one that is "
        "no mapping are not restored; the good row beside them is",
        list(_dl_bad.log) == [_dl_row(_dl_past)],
        f"{list(_dl_bad.log)=}",
    )
    # A step a pass held under a latched fault (fault_hold) closes device-fault: the row survives the
    # restart and is a state the duty step sensor can show. Null control: the same step with no fault
    # pass closes idle-instead and survives too.
    def _dl_fault_step(faulted):
        held = _dl_rec.ArbiterState()
        inp = SimpleNamespace(state=SimpleNamespace(dhw_temperature=45.3), plan=None)
        for minute in (0, 5, 10, 14, 15):
            _dl.observe(held, inp, "dhw" if minute < 15 else None, _dl_past + timedelta(minutes=minute),
                        ran=False, dhw_mode=False, dhw_echo=False, start_below=None, faulted=faulted and minute == 5)
        return held


    _dl_faults = {f: [r["verdict"] for r in _dl_reload(held=_dl_fault_step(f)).log] for f in (True, False)}
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: a step closed device-fault survives persist_record -> load_record and is "
        "one of the duty step sensor's options; null control: the step with no fault pass is idle-instead, "
        "kept too",
        _dl_faults == {True: ["device-fault"], False: ["idle-instead"]}
        and "device-fault" in _dl_sensor.DutyStepSensor._attr_options,
        f"{_dl_faults=} {_dl_sensor.DutyStepSensor._attr_options=}",
    )
    # The record's store declares the minor version the kept ledger introduced. Home Assistant
    # reads a minor-only mismatch as stored (QuarantiningStore._async_migrate_func). So the
    # release before this one (minor 1, the default) still loads it. The log is the format's
    # first additive change since version 1: one minor step, read off the store store_of builds.
    _dl_built = {}
    _dl_qs = _dl_rec.QuarantiningStore
    _dl_rec.QuarantiningStore = lambda hass, version, key, **kw: _dl_built.update(version=version, **kw)
    try:
        _dl_rec.store_of(FakeHass({}), "dl")
    finally:
        _dl_rec.QuarantiningStore = _dl_qs
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: the pump duty record's store is built at version 1, minor 2 -- one "
        "minor step past the format before the ledger was kept, which carried none",
        (_dl_built.get("version"), _dl_built.get("minor_version")) == (1, 2),
        f"{_dl_built=}",
    )
    # R12-SEAM-entity-metadata (#4363, dr-3): pre-upgrade persisted "unknown" rows load as "unmeasured"
    # without quarantine, preserving start/bounded validation.
    _dl_legacy_row = _dl_row(_dl_past, "unknown")
    _dl_legacy_raw = {"written": {}, "log": [
        _dl_legacy_row, _dl_row(_dl_past + timedelta(minutes=7), "unknown"), _dl_row(_dl_past, "pending")]}
    _dl_dt.freeze(_dl_now)
    try:
        _dl_legacy_ahead = _dl_reload({"written": {}, "log": [_dl_row(_dl_now + timedelta(minutes=15), "unknown")]})
    finally:
        _dl_dt.freeze(None)
    _dl_legacy = _dl_reload(_dl_legacy_raw)
    _dl_legacy_entry = FakeEntry(data={**_LC_DATA, "pump_duty_mode": "observe"})
    _dl_legacy_coord = Coord(FakeHass({}), _dl_legacy_entry)
    _dl_legacy_coord.last_update_success = True
    _dl_rec.STATES[_dl_legacy_coord] = _dl_legacy
    _dl_legacy_sensor = _dl_sensor.DutyStepSensor(_dl_legacy_coord, _dl_legacy_entry)
    R.check(
        "R12-SEAM-entity-metadata: legacy persisted 'unknown' verdict loads as 'unmeasured' without quarantine, "
        "and start/bounded/invalid-verdict validation stays enforced",
        len(_dl_legacy.log) == 1
        and _dl_legacy.log[0]["verdict"] == "unmeasured"
        and _dl_legacy_row["verdict"] == "unknown"
        and list(_dl_legacy_ahead.log) == []
        and _dl_legacy_sensor.state == "unmeasured"
        and _dl_legacy_sensor.extra_state_attributes["counts"] == {"unmeasured": 1},
        f"{list(_dl_legacy.log)=} {list(_dl_legacy_ahead.log)=}",
    )
    # A close is timely on a pass from the step's end through CLOSE_GRACE past it, both edges
    # included: the row's tank at close is that pass's reading. Null control: one second past
    # the grace, or one before the end, the row's tank at close is its last pass's reading.
    _dl_open = _dl_rec.ArbiterState()
    for minute in (0, 5, 10, 14):
        _dl.observe(_dl_open, SimpleNamespace(state=SimpleNamespace(dhw_temperature=45.3), plan=None), "dhw",
                    _dl_past + timedelta(minutes=minute), ran=None, dhw_mode=False, dhw_echo=False, start_below=None, faulted=False)
    _dl_end = _dl_past + timedelta(minutes=15)
    _dl_edges = {off: _dl.close(dict(_dl_open.step), _dl_end + off, 48.0)["tank_close"]
                 for off in (timedelta(0), _dl.CLOSE_GRACE, _dl.CLOSE_GRACE + timedelta(seconds=1),
                             timedelta(seconds=-1))}
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: a close on the step's end and one exactly CLOSE_GRACE past it read the "
        "closing pass's tank; null control: one second past the grace, or before the end, keep the last pass's",
        list(_dl_edges.values()) == [48.0, 48.0, 45.3, 45.3],
        f"{_dl_edges=}",
    )
    # supply_source names the command the cycle's ``on`` is: with the plan's step speaking, a
    # live boost on either channel is ``boost``, none ``plan``; null control: a silent step is ``action``.
    _dl_ss = _dl_sh.step_supply

    def _dl_source(speaks, active):
        _dl_sh.step_supply = lambda inp, boosts, now: True if speaks else None
        try:
            return _dl_sh.supply_source(None, SimpleNamespace(active=lambda c, now: c in active), _dl_past)
        finally:
            _dl_sh.step_supply = _dl_ss

    _dl_sources = [_dl_source(True, {_dl_sh.CHANNEL_DHW}), _dl_source(True, {_dl_sh.CHANNEL_SPACE}),
                   _dl_source(True, set()), _dl_source(False, {_dl_sh.CHANNEL_DHW})]
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: a supply whose step speaks is boost under a live boost on either "
        "channel and plan under none; null control: a step that does not speak is action",
        _dl_sources == ["boost", "boost", "plan", "action"],
        f"{_dl_sources=}",
    )
    _dl_old = _dl_reload({"written": {"mode": ["heat", _dl_past.isoformat()]}, "dropped": {}})
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: a record saved before the ledger was kept (no log) loads its written "
        "record unchanged and an empty ledger",
        list(_dl_old.log) == [] and _dl_old.written == {"mode": ("heat", _dl_past)},
        f"{list(_dl_old.log)=} {_dl_old.written=}",
    )
    _dl_storage._DISK.clear()
    _dl_storage._VERSIONS.clear()


    # The supply's gate chain names the gate that changed the write: driven through the
    # coordinator's own _write_supply with one gate at a time forced, the others passing.
    async def _dl_gate_reason(cut=False, frost=False, hold=False, fault=False):
        hass = FakeHass({"switch.hp": FakeState("on", last_updated=_SA_T0 - timedelta(hours=1))})
        coord = Coord(hass, FakeEntry(data={**_LC_DATA, "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "observe"}))
        coord.entry.runtime_data = coord
        coord._mode = "auto"
        saved = _dl_ec.allow_on, _dl_fh.gate, _dl_sh.hold_supply, _dl_sh.supply_write, _dl_flt.consult
        _dl_ec.allow_on = lambda held, on, now=None: False if cut else on
        _dl_fh.gate = lambda held, inputs, value: True if frost and value is False else value
        _dl_sh.hold_supply = lambda held, inputs, boosts, value, *a, **k: None if hold else value
        _dl_sh.supply_write = lambda entry, held, inp, on, signals: on
        _dl_flt.consult = lambda entry, inp, now=None: fault
        try:
            await coord._write_supply(not frost)
        finally:
            _dl_ec.allow_on, _dl_fh.gate, _dl_sh.hold_supply, _dl_sh.supply_write, _dl_flt.consult = saved
        return [(slot, value, reason) for _at, slot, value, reason in _dl_pa.state_for(coord).writes]


    _dl_reasons = {k: _asyncio.run(_dl_gate_reason(**{k: True})) for k in ("cut", "frost", "hold")}
    _dl_reasons["none"] = _asyncio.run(_dl_gate_reason())
    _dl_reasons["fault"] = _asyncio.run(_dl_gate_reason(cut=True, fault=True))
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: a supply write the early cut-off turned off is noted early_cutoff, one a "
        "frost hold turned on frost_hold, one a supply hold kept back is not noted at all, nor an OFF a latched "
        "fault hold leaves (fault_hold); null control: an untouched write carries its source (action, with no "
        "plan to speak)",
        _dl_reasons == {"cut": [("supply", False, "early_cutoff")], "frost": [("supply", True, "frost_hold")],
                        "hold": [], "none": [("supply", True, "action")], "fault": []},
        f"{_dl_reasons=}",
    )


    # Through the arbiter's own pass: a closed row is saved once, Observe included (it writes nothing
    # else), and the mode writes of the step's row and of the off restore are noted with their reason.


    def _dl_saved(coord):
        raw = _dl_storage._DISK.get(f"heatpump_optimizer_{coord.entry.entry_id}_pump_duty")
        return None if raw is None else [r["start"][11:16] for r in json.loads(raw).get("log", ())]


    _dl_obs = _PaCoord(_PA_TUYA, duty="observe")
    _dl_run(_dl_obs, 0)
    _dl_run(_dl_obs, 5)
    _dl_obs_open = _dl_saved(_dl_obs)
    _dl_run(_dl_obs, 16)
    _dl_obs_closed = _dl_saved(_dl_obs)
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: under Observe the pass that closes a step saves the record with that row; "
        "null control: the passes inside the step save nothing",
        _dl_obs_open is None and _dl_obs_closed == ["06:00"],
        f"{_dl_obs_open=} {_dl_obs_closed=}",
    )
    _dl_ctl = _PaCoord(_PA_TUYA)
    _dl_settled(_dl_ctl)
    _dl_turn_off(_dl_ctl)
    _dl_ctl_modes = [(value, reason) for _at, slot, value, reason in _dl_pa.state_for(_dl_ctl).writes if slot == "mode"]
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: the step's mode write is noted step and the off restore's release",
        _dl_ctl_modes == [("DHW", "step"), ("HEATDHW", "release")],
        f"{_dl_ctl_modes=}",
    )


    # The sensor: created only while the duty option is not off, its state the last closed
    # row's verdict, unavailable before one closes, written on the arbiter's close signal.
    def _dl_sensors(duty):
        hass = FakeHass({})
        coord = Coord(hass, FakeEntry(data={**_LC_DATA, "pump_duty_mode": duty}))
        added = []
        _asyncio.run(_dl_sensor.async_setup_entry(hass, SimpleNamespace(runtime_data=coord, entry_id="dl"), added.extend))
        return coord, [e for e in added if isinstance(e, _dl_sensor.DutyStepSensor)]


    _dl_coord, _dl_ent = _dl_sensors("observe")
    _dl_off = _dl_sensors("off")[1]
    _dl_e = _dl_ent[0] if _dl_ent else None
    _dl_before = (_dl_e.available, _dl_e.native_value) if _dl_e else None
    if _dl_e is not None:
        _dl_e.hass = _dl_coord.hass
        _asyncio.run(_dl_e.async_added_to_hass())
        _dl_pa.state_for(_dl_coord).log.append(_dl_row(_dl_past))
        _dl_send(_dl_coord.hass, _dl_pa.DUTY_STEP_SIGNAL.format(_dl_coord.entry.entry_id))
    R.check(
        "R11-OUTSIDE-DUTY-LEDGER-KEPT: the duty step sensor exists under observe and not under off; unavailable "
        "until a row closes, then the row's verdict, written once on the close signal",
        len(_dl_ent) == 1 and _dl_off == [] and _dl_before == (False, None)
        and _dl_e.available and _dl_e.native_value == "no-rise"
        and _dl_e.extra_state_attributes["counts"] == {"no-rise": 1}
        and len(_dl_e.__dict__.get("ha_state_writes", [])) == 1,
        f"{_dl_ent=} {_dl_off=} {_dl_before=}",
    )


if __name__ == "__main__":
    raise SystemExit(main())
