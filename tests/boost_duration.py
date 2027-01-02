#!/usr/bin/env python3
"""A boost of the length the user chose, from the card through ``set_boost``.

R11-OWNER-BOOST-DURATION (design note at df6ea6e208, owner remedy A): the
length, the extension, the bounds, the persistence, the switch's window
attributes, the service's entry scope and its refusals, and the learners'
tail continued past the two-hour window up to ``BOOST_MAX``. The default
length is each section's null control: a switch press, and a call naming no
length, set what a press set before this group, and store the same bytes.

    PYTHONPATH=tests/hastub python3 tests/boost_duration.py
"""
from __future__ import annotations

import asyncio
import json
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import voluptuous as vol  # noqa: E402

import homeassistant.util.dt as dt_mod  # noqa: E402
from homeassistant.config_entries import ConfigEntryState  # noqa: E402
from homeassistant.exceptions import ServiceValidationError  # noqa: E402
from homeassistant.helpers import storage as storage_stub  # noqa: E402

from harness import FakeEntry, FakeHass, Results, hold_wish, wish_ends  # noqa: E402
from heatpump_optimizer import boost as boost_mod  # noqa: E402
from heatpump_optimizer import const as const_mod  # noqa: E402
from heatpump_optimizer import services as services_mod  # noqa: E402
from heatpump_optimizer import store_schema as store_mod  # noqa: E402
from heatpump_optimizer import switch as switch_mod  # noqa: E402
from heatpump_optimizer import away as away_mod, rooms as rooms_mod, store as store_mod2, wishes as wishes_mod  # noqa: E402

UTC = timezone.utc
R = Results("boost duration")
NOW = datetime(2026, 1, 12, 12, 0, tzinfo=UTC)
H = timedelta(hours=1)
M = timedelta(minutes=1)
SPACE, DHW = boost_mod.CHANNEL_SPACE, boost_mod.CHANNEL_DHW


def check(name: str, fn) -> None:
    try:
        ok = fn()
        detail = "" if ok else "predicate false"
    except Exception as exc:  # noqa: BLE001 - a mutant that raises is a kill
        ok, detail = False, f"{type(exc).__name__}: {exc}"
    R.check(name, bool(ok), detail)


class _Coord:
    """The coordinator surface ``boost`` and the switches read."""

    def __init__(self, entry_id: str = "boost-duration", dhw: bool = True) -> None:
        self.hass = FakeHass()
        self.data = {"dhw_enabled": dhw}
        self.entry = FakeEntry(entry_id=entry_id)
        self._current_action: dict = {}
        self.held_applies = 0
        self.published = 0
        self.refreshes = 0

    def arbiter_inputs(self):
        return None

    def adopt_action(self, action):
        self._current_action = action

    async def async_request_refresh(self):
        self.refreshes += 1

    async def async_apply_held(self):
        self.held_applies += 1

    def async_update_listeners(self):
        self.published += 1


def _rounded_hours(td: timedelta | None) -> float | None:
    return None if td is None else round(td.total_seconds() / 3600, 2)


def _run(coro):
    return asyncio.run(coro)


def _length_and_extension() -> None:
    held = boost_mod.BoostState()
    held.set(SPACE, True, NOW, duration=4 * H)
    check("a 240-minute press runs four hours from the press",
          lambda: wish_ends(held)[SPACE] == NOW + 4 * H and held.wish(SPACE).start == NOW)
    default = boost_mod.BoostState()
    default.set(SPACE, True, NOW)
    check("null control: a press naming no length runs the switch's two hours",
          lambda: wish_ends(default)[SPACE] == NOW + 2 * H and default.wish(SPACE).length == 2 * H)

    held.extend(SPACE, NOW + H, H)
    check("an extension adds to the end and keeps the start",
          lambda: wish_ends(held)[SPACE] == NOW + 5 * H and held.wish(SPACE).start == NOW
          and held.wish(SPACE).length == 5 * H)
    held.extend(SPACE, NOW + 2 * H, 6 * H)
    check("an extension is capped at BOOST_MAX from the start",
          lambda: wish_ends(held)[SPACE] == NOW + 8 * H and held.wish(SPACE).start == NOW
          and held.wish(SPACE).length == boost_mod.BOOST_MAX == 8 * H)
    edge = boost_mod.BoostState()
    edge.set(SPACE, True, NOW, duration=boost_mod.BOOST_MAX - timedelta(milliseconds=500))
    edge.extend(SPACE, NOW + H, timedelta(seconds=1))
    check("an extension half a second past BOOST_MAX lands on the cap, not past it",
          lambda: wish_ends(edge)[SPACE] == NOW + boost_mod.BOOST_MAX
          and edge.wish(SPACE).length == boost_mod.BOOST_MAX)
    off = boost_mod.BoostState()
    off.extend(DHW, NOW, H)
    check("an extension of an off channel starts a boost of its own length",
          lambda: wish_ends(off)[DHW] == NOW + H and off.wish(DHW).start == NOW)
    lapsed = boost_mod.BoostState()
    lapsed.set(DHW, True, NOW, duration=H)
    lapsed.extend(DHW, NOW + 2 * H, H)
    check("an extension after the end starts afresh, not from the old start",
          lambda: wish_ends(lapsed)[DHW] == NOW + 3 * H and lapsed.wish(DHW).start == NOW + 2 * H)
    again = boost_mod.BoostState()
    again.set(DHW, True, NOW, duration=6 * H)
    again.set(DHW, True, NOW + H, duration=H)
    check("a press on a running boost restarts it: the later press wins",
          lambda: wish_ends(again)[DHW] == NOW + 2 * H and again.wish(DHW).start == NOW + H)

    stop = boost_mod.BoostState()
    stop.set(DHW, True, NOW, duration=4 * H)
    stop.set(DHW, False, NOW + H, extend=H)
    check("a cancel carrying an extension cancels", lambda: DHW not in wish_ends(stop))
    gone = boost_mod.BoostState()
    gone.set(DHW, True, NOW, duration=4 * H)
    hold_wish(gone, DHW, NOW + H, block=True)
    kept = boost_mod.BoostState()
    kept.set(SPACE, True, NOW, duration=4 * H)
    gone.drop(DHW)
    check("drop forgets the channel's boost and its block",
          lambda: DHW not in wish_ends(gone) and DHW not in wish_ends(gone, block=True))
    check("null control: an undropped four-hour boost keeps its end and its length",
          lambda: wish_ends(kept)[SPACE] == NOW + 4 * H and kept.wish(SPACE).length == 4 * H)
    check("the bounds: 15 and 480 minutes are a boost, 14 and 481 are not",
          lambda: [boost_mod.length_refused(m * M) for m in (15, 480, 14, 481)]
          == [False, False, True, True])


def _clock_step() -> None:
    held = boost_mod.BoostState()
    held.set(SPACE, True, NOW, duration=4 * H)
    held.expire(NOW - 3 * H)
    check("a clock step back holds a four-hour boost to four hours from the stepped clock",
          lambda: wish_ends(held)[SPACE] == NOW + H)
    kept = boost_mod.BoostState()
    kept.set(SPACE, True, NOW, duration=4 * H)
    kept.expire(NOW + H)
    check("null control: an unstepped clock leaves the four-hour end where it was",
          lambda: wish_ends(kept)[SPACE] == NOW + 4 * H)


def _interval_boosted() -> None:
    coord = _Coord()
    held = boost_mod.held_for(coord)
    held.set(SPACE, True, NOW, duration=4 * H)
    held.set(SPACE, True, NOW + H, duration=4 * H)
    dt_mod.freeze(NOW + H + 30 * M)
    try:
        re_pressed = boost_mod.interval_boosted({}, coord)
        held.space_since = None
        hold_wish(held, SPACE, NOW + 3 * H, hours=4)
        dt_mod.freeze(NOW + 30 * M)
        restored = boost_mod.interval_boosted({}, coord)
        held.set(SPACE, False, NOW + 30 * M)
        held.space_since = None
        held.set(SPACE, True, NOW + 30 * M, duration=4 * H)
        at_press = boost_mod.interval_boosted({}, coord)
    finally:
        dt_mod.freeze(None)
    check("an overlay re-pressed mid-run tags the interval from its first press",
          lambda: re_pressed is True)
    check("an overlay with no seen start reads its start as until - length",
          lambda: restored is True)
    check("null control: an overlay that begins at settlement does not tag it",
          lambda: at_press is False)


def _persistence() -> None:
    held = boost_mod.BoostState()
    held.set(DHW, True, NOW)
    two = boost_mod._store_payload(held)
    check("null control: a two-hour boost stores no length, the bytes it always stored",
          lambda: two == {DHW: {"until": (NOW + 2 * H).isoformat()}})
    held.set(SPACE, True, NOW, duration=4 * H)
    four = boost_mod._store_payload(held)
    check("a four-hour boost stores hours: 4",
          lambda: four[SPACE]["hours"] == 4.0 and "hours" not in four[DHW])
    check("the store declares the length from 15 min to BOOST_MAX, a boost's lead to eight hours, "
          "the tail's to the longest tail",
          lambda: store_mod.admitted("boost", {SPACE: {"hours": 0.25}})
          and store_mod.admitted("boost", {DHW: {"hours": 8.0}})
          and not store_mod.admitted("boost", {SPACE: {"hours": 8.5}})
          and not store_mod.admitted("boost", {SPACE: {"hours": 0.2}})
          and boost_mod._MAX_LEAD == 8 * H
          and getattr(store_mod.domain_tries()["boost"]["space_settle"]["until"][""], "ahead_h", None)
          == const_mod.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS)

    def restored(payload: dict) -> boost_mod.BoostState:
        coord = _Coord(entry_id="restore")
        storage_stub._reset_store_disk()
        storage_stub._DISK[f"{const_mod.DOMAIN}_restore_boost"] = __import__("json").dumps(payload)
        dt_mod.freeze(NOW)
        try:
            _run(boost_mod.restore(coord))
        finally:
            dt_mod.freeze(None)
        return boost_mod.held_for(coord)

    four_back = restored({SPACE: {"until": (NOW + 3 * H).isoformat(), "hours": 4.0}})
    check("a stored four-hour boost restores its length and its start",
          lambda: four_back.wish(SPACE).length == 4 * H and four_back.wish(SPACE).start == NOW - H)
    stepped = restored({DHW: {"until": (NOW + 6 * H).isoformat()},
                        SPACE: {"until": (NOW + 6 * H).isoformat(), "hours": 8.0}})
    check("a restored boost past its own length is held to it before any cycle; one within it is kept",
          lambda: wish_ends(stepped)[DHW] == NOW + 2 * H and wish_ends(stepped)[SPACE] == NOW + 6 * H)
    bare = restored({SPACE: {"until": (NOW + H).isoformat()}})
    check("a stored boost with no length restores two hours",
          lambda: bare.wish(SPACE).length == 2 * H)
    odd = restored({SPACE: {"until": (NOW + H).isoformat(), "hours": 9.0}})
    check("a stored length outside its declaration restores two hours",
          lambda: odd.wish(SPACE).length == 2 * H)
    block = restored({"block_dhw": {"until": (NOW + 6 * H).isoformat()}})
    check("a restored block is held to two hours before any cycle, under the eight-hour lead",
          lambda: wish_ends(block, block=True)[DHW] == NOW + 2 * H and block.block_active(DHW, NOW + H))
    near = restored({"block_dhw": {"until": (NOW + H).isoformat()}})
    check("null control: a restored block inside its two hours keeps its end",
          lambda: wish_ends(near, block=True)[DHW] == NOW + H)
    storage_stub._reset_store_disk()


def _attributes() -> None:
    coord = _Coord()
    entry = coord.entry
    sw = switch_mod.BoostSpaceSwitch(coord, entry)
    off = sw.extra_state_attributes
    boost_mod.held_for(coord).set(SPACE, True, dt_mod.now() - H, duration=4 * H)
    on = sw.extra_state_attributes
    start = boost_mod.held_for(coord).wish(SPACE).start
    check("the boost switch publishes no window while off",
          lambda: off is None)
    check("the boost switch publishes started_at, finishes_at and duration while on",
          lambda: on == {"started_at": dt_mod.as_utc(start).isoformat(),
                         "finishes_at": dt_mod.as_utc(start + 4 * H).isoformat(),
                         "duration": "4:00:00"})
    block = switch_mod.BlockSpaceSwitch(coord, entry)
    check("a block switch publishes no boost window", lambda: block.extra_state_attributes is None)


def _set_boost_service() -> None:
    hass = FakeHass()
    services_mod.async_register_services(hass)
    coords = {}
    for entry_id, dhw in (("tank", True), ("tankless", False)):
        coord = _Coord(entry_id=entry_id, dhw=dhw)
        coord.hass = hass
        coord.entry.runtime_data = coord
        coord.entry.state = ConfigEntryState.LOADED
        hass.config_entries.entries.append(coord.entry)
        coords[entry_id] = coord

    def call(**data):
        return _run(hass.services.async_call(const_mod.DOMAIN, "set_boost", data))

    def refused(**data) -> str | None:
        try:
            call(**data)
        except ServiceValidationError as exc:
            return getattr(exc, "translation_key", None)
        except vol.Invalid:
            return "schema"
        return None

    call(channel=SPACE, entry_id="tank", duration=240)
    tank, tankless = (boost_mod.held_for(coords[k]) for k in ("tank", "tankless"))
    check("an entry_id boosts that entry alone, for its duration",
          lambda: tank.wish(SPACE).length == 4 * H and SPACE in wish_ends(tank)
          and SPACE not in wish_ends(tankless))
    check("the call publishes and actuates through the entry's background task",
          lambda: coords["tank"].published == 1
          and coords["tank"].entry.background_tasks == ["heatpump_optimizer_action_refresh"])
    call(channel=SPACE, entry_id="tank", extend=60)
    check("extend: 60 adds an hour and keeps the start",
          lambda: tank.wish(SPACE).length == 5 * H and tank.wish(SPACE).start is not None
          and wish_ends(tank)[SPACE] - tank.wish(SPACE).start == 5 * H)
    call(channel=SPACE, entry_id="tankless")
    check("null control: a call naming neither length starts the switch's two hours",
          lambda: tankless.wish(SPACE).length == 2 * H and SPACE in wish_ends(tankless))
    call(channel=SPACE, entry_id="tank", active=False)
    check("active: false cancels", lambda: SPACE not in wish_ends(tank))
    check("10 and 500 minutes are refused, translated, before any write",
          lambda: refused(channel=DHW, entry_id="tank", duration=10) == "boost_invalid_duration"
          and refused(channel=DHW, entry_id="tank", extend=500) == "boost_invalid_duration"
          and DHW not in wish_ends(tank))
    check("a length no timedelta holds (nan, inf, -inf, 1e300) is refused, translated, before any write",
          lambda: all(refused(channel=DHW, entry_id="tank", **{key: text}) == "boost_invalid_duration"
                      for key in ("duration", "extend") for text in ("nan", "inf", "-inf", "1e300"))
          and DHW not in wish_ends(tank))
    try:
        call(channel=DHW, entry_id="tank", extend=500)
        placeholders = None
    except ServiceValidationError as exc:
        placeholders = getattr(exc, "translation_placeholders", None)
    check("the refusal names the field, the value and the bounds in minutes",
          lambda: placeholders == {"field": "extend", "value": "500", "min": "15", "max": "480"})
    check("a call giving both a duration and an extension is refused",
          lambda: refused(channel=DHW, entry_id="tank", duration=60, extend=60) == "schema")
    check("a hot-water boost on an entry with no tank is refused for that entry",
          lambda: refused(channel=DHW, entry_id="tankless") == "boost_no_hot_water"
          and refused(channel=DHW) == "boost_no_hot_water"
          and DHW not in wish_ends(tankless) and DHW not in wish_ends(tank))
    call(channel=DHW, entry_id="tank", duration=15)
    check("null control: the tank's own entry boosts hot water",
          lambda: tank.wish(DHW).length == 15 * M and DHW in wish_ends(tank))


def _one_helper() -> None:
    seen: list[tuple] = []
    real = boost_mod.press

    async def spy(coord, write, **kw):
        seen.append(write.cr_code.co_name)
        await real(coord, write, **kw)

    coord = _Coord()
    coord.entry.runtime_data = coord
    coord.entry.state = ConfigEntryState.LOADED
    hass = coord.hass
    hass.config_entries.entries.append(coord.entry)
    services_mod.async_register_services(hass)
    boost_mod.press = spy
    try:
        _run(switch_mod.BoostDhwSwitch(coord, coord.entry).async_turn_on())
        _run(hass.services.async_call(const_mod.DOMAIN, "set_boost", {"channel": DHW, "duration": 60}))
    finally:
        boost_mod.press = real
    check("the switch and the service both press through boost.press, each writing set_channel",
          lambda: seen == ["set_channel", "set_channel"])
    check("neither press waits on a refresh: each hands its actuation to a background task",
          lambda: coord.refreshes == 0
          and coord.entry.background_tasks == ["heatpump_optimizer_action_refresh"] * 2)
    check("a switch press runs the two-hour default",
          lambda: boost_mod.held_for(coord).wish(DHW).length == H)
    direct = _Coord(entry_id="direct")
    _run(boost_mod.set_channel(direct, SPACE, True))
    asked = direct.refreshes
    _run(boost_mod.set_channel(direct, SPACE, True, refresh=False))
    check("set_channel called on its own asks for a refresh; a press's refresh=False does not",
          lambda: asked == 1 and direct.refreshes == 1)


def _extend_matrix(call, coords, tank, tankless, sw_space, sw_dhw) -> None:
    """D12 rows of ``_block_targets``' extend arm past the freed-side loop.

    An extension adds to the live blocks alone. A channel not live (freed,
    lapsed, boosted) stays as it was. A tankless entry with its space block
    freed starts nothing. The live tankless row is the null control."""
    call(channel="all", block=True, entry_id="tank", duration=240)
    _run(sw_space.async_turn_off())
    _run(sw_dhw.async_turn_off())
    call(channel="all", block=True, entry_id="tank", extend=60)
    check("D12 E4 tank, both channels freed: extend starts no block",
          lambda: wish_ends(tank, block=True) == {} and not tank.full_block())
    call(channel="all", block=True, entry_id="tank", duration=240)
    lapsed = dt_mod.now() - M
    hold_wish(tank, DHW, lapsed, block=True)
    end = wish_ends(tank, block=True)[SPACE]
    call(channel="all", block=True, entry_id="tank", extend=60)
    check("D12 E7 tank, hot water's block lapsed unexpired: extend adds to space alone, the lapsed one is over",
          lambda: wish_ends(tank, block=True) == {SPACE: end + H})
    call(channel="all", block=True, entry_id="tank", duration=240)
    call(channel=SPACE, entry_id="tank", duration=60)
    boost_end, end = wish_ends(tank)[SPACE], wish_ends(tank, block=True)[DHW]
    call(channel="all", block=True, entry_id="tank", extend=60)
    check("D12 E8 tank, space boosted beside a hot-water block: extend adds to hot water alone, the boost kept",
          lambda: wish_ends(tank).get(SPACE) == boost_end and SPACE not in wish_ends(tank, block=True)
          and wish_ends(tank, block=True)[DHW] == end + H)
    call(channel="all", block=True, entry_id="tank", duration=240)
    tank.held_off[SPACE] = (boost_mod.RELEASE_ROOM, dt_mod.now())
    ends = dict(wish_ends(tank, block=True))
    call(channel="all", block=True, entry_id="tank", extend=60)
    check("D12 E10 tank, space block held off by a floor: extend adds an hour to both, the held-off one kept",
          lambda: wish_ends(tank, block=True) == {one: end + H for one, end in ends.items()} and len(ends) == 2)
    tank.held_off.clear()
    call(channel="all", block=True, entry_id="tank", active=False)
    call(channel=SPACE, entry_id="tank", active=False)
    sw_tl = switch_mod.BlockSpaceSwitch(coords["tankless"], coords["tankless"].entry)
    end = wish_ends(tankless, block=True)[SPACE]
    call(channel="all", block=True, entry_id="tankless", extend=60)
    check("D12 E5 tankless, space block live (null control): extend adds the hour",
          lambda: wish_ends(tankless, block=True)[SPACE] == end + H and DHW not in wish_ends(tankless, block=True))
    _run(sw_tl.async_turn_off())
    call(channel="all", block=True, entry_id="tankless", extend=60)
    check("D12 E6 tankless, space block freed: extend starts no block",
          lambda: wish_ends(tankless, block=True) == {})


def _tail() -> None:
    tails = {m: _rounded_hours(boost_mod.settle_tail(None if m is None else m * M))
             for m in (None, 120, 180, 240, 480, 600)}
    check("remedy A's tail: 12 h at 2 h (unchanged), 14.43 h at 3 h, 16.16 h at 4 h, "
          "20.32 h at 8 h, past it and for an unknown sum",
          lambda: tails == {None: 20.32, 120: 12.0, 180: 14.43, 240: 16.16, 480: 20.32, 600: 20.32})
    check("the store's longest tail is the tail of BOOST_MAX",
          lambda: round(const_mod.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS, 2) == 20.32
          and boost_mod.settle_tail(boost_mod.BOOST_MAX)
          == timedelta(hours=const_mod.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS))
    held = boost_mod.BoostState()
    held.set(SPACE, True, NOW, duration=4 * H)
    two = boost_mod.BoostState()
    two.set(SPACE, True, NOW)
    check("a live four-hour boost projects its freeze on its four hours",
          lambda: _rounded_hours(held.freeze_end() - NOW) == 4 + 16.16)
    check("null control: a live two-hour boost projects the two-hour tail",
          lambda: two.freeze_end() == NOW + 2 * H + boost_mod.SPACE_SETTLE_TAIL)
    held.expire(NOW + 4 * H)
    check("the four-hour boost's expiry owes the tail its projection named",
          lambda: held.space_settle_until == NOW + 4 * H + boost_mod.settle_tail(4 * H))


def _block_panel_service() -> None:
    """R11-OWNER-HEAT-BLOCK evidence items 1 and 2: the card's block panel
    through ``set_boost`` (``channel: all``, ``block: true``)."""
    hass = FakeHass()
    services_mod.async_register_services(hass)
    coords = {}
    for entry_id, dhw in (("tank", True), ("tankless", False)):
        coord = _Coord(entry_id=entry_id, dhw=dhw)
        coord.hass = hass
        coord.entry.runtime_data = coord
        coord.entry.state = ConfigEntryState.LOADED
        hass.config_entries.entries.append(coord.entry)
        coords[entry_id] = coord

    def call(**data):
        return _run(hass.services.async_call(const_mod.DOMAIN, "set_boost", data))

    def refused(**data) -> str | None:
        try:
            call(**data)
        except ServiceValidationError as exc:
            return getattr(exc, "translation_key", None)
        except vol.Invalid:
            return "schema"
        return None

    tank, tankless = (boost_mod.held_for(coords[k]) for k in ("tank", "tankless"))
    before = dt_mod.now()
    call(channel="all", block=True, entry_id="tank", duration=360)
    check("a six-hour panel block blocks space and hot water for six hours each",
          lambda: tank.wish(SPACE, block=True).length == tank.wish(DHW, block=True).length == 6 * H
          and wish_ends(tank, block=True)[SPACE] == wish_ends(tank, block=True)[DHW]
          and 6 * H - M < wish_ends(tank, block=True)[SPACE] - before <= 6 * H + M)
    sw_space = switch_mod.BlockSpaceSwitch(coords["tank"], coords["tank"].entry)
    sw_dhw = switch_mod.BlockDhwSwitch(coords["tank"], coords["tank"].entry)
    check("both block switches read on and publish the six-hour window",
          lambda: sw_space.is_on and sw_dhw.is_on
          and sw_space.extra_state_attributes["duration"] == "6:00:00"
          and sw_dhw.extra_state_attributes["duration"] == "6:00:00")
    end = wish_ends(tank, block=True)[SPACE]
    call(channel="all", block=True, entry_id="tank", extend=60)
    check("extend: 60 adds an hour to every live channel's block, the start kept",
          lambda: wish_ends(tank, block=True)[SPACE] == wish_ends(tank, block=True)[DHW] == end + H
          and tank.wish(SPACE, block=True).length == 7 * H)
    # The design's "extend adds to every live channel's block" read from the
    # freed side: a channel the user switched off mid-block stays free. The
    # both-live case above is this check's null control.
    for freed, kept, switch in ((DHW, SPACE, sw_dhw), (SPACE, DHW, sw_space)):
        call(channel="all", block=True, entry_id="tank", duration=240)
        _run(switch.async_turn_off())
        end = wish_ends(tank, block=True)[kept]
        call(channel="all", block=True, entry_id="tank", extend=60)
        check(f"extend after {freed}'s switch-off adds an hour to {kept} alone, {freed} stays free",
              lambda: freed not in wish_ends(tank, block=True) and wish_ends(tank, block=True)[kept] == end + H
              and not tank.full_block())
    call(channel="all", block=True, entry_id="tankless", duration=240)
    check("a tankless entry's panel block is its space block alone, a full block",
          lambda: tankless.wish(SPACE, block=True).length == 4 * H and DHW not in wish_ends(tankless, block=True))
    _extend_matrix(call, coords, tank, tankless, sw_space, sw_dhw)
    call(channel="all", block=True, entry_id="tank", active=False)
    check("active: false clears both channels",
          lambda: wish_ends(tank, block=True) == {})
    check("a single channel's block with a length is refused, translated",
          lambda: refused(channel=DHW, block=True, entry_id="tank", duration=360) == "block_length_needs_all"
          and refused(channel=SPACE, block=True, entry_id="tank", extend=60) == "block_length_needs_all")
    check("D12 X3 tankless: a hot-water block is refused like a hot-water boost, nothing blocked",
          lambda: refused(channel=DHW, block=True, entry_id="tankless") == "boost_no_hot_water"
          and DHW not in wish_ends(tankless, block=True))
    check("channel all without block is refused, translated",
          lambda: refused(channel="all", entry_id="tank", duration=240) == "boost_all_needs_block")
    check("a panel length outside the bounds is refused, translated",
          lambda: refused(channel="all", block=True, entry_id="tank", duration=600) == "boost_invalid_duration")
    call(channel=SPACE, block=True, entry_id="tank")
    check("null control: a single channel's lengthless block is the switch's two hours, unstored length",
          lambda: wish_ends(tank, block=True).get(SPACE) is not None and tank.wish(SPACE, block=True).length == 2 * H
          and DHW not in wish_ends(tank, block=True))
    call(channel=SPACE, entry_id="tank", duration=60)
    check("a boost pressed during a block wins its channel (later press wins)",
          lambda: SPACE in wish_ends(tank) and SPACE not in wish_ends(tank, block=True))


def _block_persistence() -> None:
    """A chosen block length is stored and restored; a two-hour block stores today's bytes."""
    held = boost_mod.BoostState()
    held.set(SPACE, True, NOW, block=True)
    check("null control: a two-hour block stores the bytes it stored before the panel",
          lambda: boost_mod._store_payload(held) == {"block_space": {"until": (NOW + 2 * H).isoformat()}})
    held.set(DHW, True, NOW, block=True, duration=6 * H)
    held.cool_off = True
    payload = boost_mod._store_payload(held)
    check("a six-hour block stores its hours, and the cooling mark is stored",
          lambda: payload["block_dhw"] == {"until": (NOW + 6 * H).isoformat(), "hours": 6.0}
          and payload["block_cool_off"] is True
          and store_mod.admitted("boost", payload))
    stamp = dt_mod.now
    dt_mod.now = lambda: NOW
    try:
        coord = _Coord(entry_id="block-restore")
        storage_stub._reset_store_disk()
        _run(boost_mod._store(coord).async_save(payload))
        _run(boost_mod.restore(coord))
        back = boost_mod.held_for(coord)
    finally:
        dt_mod.now = stamp
        storage_stub._reset_store_disk()
    check("restore keeps the six-hour block's length and the cooling mark",
          lambda: wish_ends(back, block=True)[DHW] == NOW + 6 * H and back.wish(DHW, block=True).length == 6 * H
          and back.cool_off is True)
    stepped = boost_mod.BoostState()
    stepped.set(SPACE, True, NOW, block=True, duration=6 * H)
    stepped.expire(NOW - 3 * H)
    check("a clock stepped back holds a six-hour block to six hours from now",
          lambda: wish_ends(stepped, block=True)[SPACE] == NOW + 3 * H)


def _disinfection_store_max() -> None:
    """R3 F3: combi store max vs pump max outlet disinfection notices and limits."""
    from types import SimpleNamespace
    from heatpump_optimizer import legionella as leg_mod, legionella_notices as ln_mod, running_cycle as rc_mod
    from heatpump_optimizer.thermal_model import ThermalParameters

    base_cfg = {"combi_store": "layered", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0,
                "dhw_enabled": True, "dhw_legionella_enabled": True, "dhw_legionella_temp": 60.0}
    p55 = ThermalParameters.from_config({**base_cfg, "buffer_max_temperature": 55.0, "heat_pump_max_outlet_temp": 52.0})
    sw_on = SimpleNamespace(controlling=True, memo=True)
    sw_off = SimpleNamespace(controlling=True, memo=False)
    sw_obs = SimpleNamespace(controlling=False, memo=True)
    check("R3 F3: _cycle_limits_c ignores outlet only when switch controls and is ON",
          lambda: leg_mod._cycle_limits_c(p55, sw_on) == (None, 55.0)
          and leg_mod._cycle_limits_c(p55, sw_off) == (52.0, 55.0)
          and leg_mod._cycle_limits_c(p55, sw_obs) == (52.0, 55.0))

    def j(out, st, cause="unshown"):
        return rc_mod.judge(peak=53.0, target=60.0, why=None, cause=cause, unhonoured=False, probe=True,
                            pending=False, attempt_peak=None, margin_k=2.0, limits_c=(out, st))

    check("R3 F3: judge picks store_max or max_outlet by lower limit, respects strict threshold and programme_off",
          lambda: j(None, 55.0).notice == "store_max" and j(50.0, 55.0).notice == "max_outlet"
          and j(55.0, 50.0).notice == "store_max" and j(None, 58.0).notice == "unshown"
          and j(58.0, None).notice == "unshown" and j(None, 55.0, "programme_off").notice == "programme_off")

    h1, h2 = FakeHass(), FakeHass()
    ln_mod.mark_unreachable(h1, "e1", True, 53.0, 60.0, "store_max", None, store_max_c=55.0)
    ln_mod.mark_unreachable(h2, "e2", True, 53.0, 60.0, "store_max", None, store_max_c=None)
    i1 = [i[2] for i in getattr(h1, "issues", []) if i[1] == "dhw_legionella_unreachable"][-1]
    i2 = [i[2] for i in getattr(h2, "issues", []) if i[1] == "dhw_legionella_unreachable"][-1]
    check("R3 F3: mark_unreachable sets store_max placeholder only when cause is store_max and value is present",
          lambda: i1["translation_key"] == "dhw_legionella_unreachable_store_max"
          and i1["translation_placeholders"].get("store_max") == "55"
          and "store_max" not in i2["translation_placeholders"])


# One row for each place a wish can lie and each column a row has. They are not the kinds later groups build:
# what is pinned is that a row is enough, whatever it says.
_ROWS = {
    "on_plan": wishes_mod.Kind("plan", endless=True, waits=(wishes_mod.OFF, wishes_mod.AWAY, wishes_mod.BLOCK, wishes_mod.BOOST), figures=("value",)),
    "on_house": wishes_mod.Kind(wishes_mod.ON_HOUSE, mode="off", waits=()),
    "early": wishes_mod.Kind("plan", wakes=H, waits=(wishes_mod.OFF,)),
}


def _w_wish(kind, target, until=None, value=None, start=None):
    return wishes_mod.Wish(kind, target, start, until, value)


def _wish_record() -> None:
    """R13-TIMED-WISH: the one record, a row per kind, its ends, its store and what is laid on the action."""
    wishes_mod.KINDS.update(_ROWS)
    try:
        _wish_rows()
        _wish_debts()
        _wish_edges()
    finally:
        for kind in _ROWS:
            wishes_mod.KINDS.pop(kind, None)


def _wish_rows() -> None:
    # -- what each row says of its end ------------------------------------------------------------------
    def _w_ends(now_min, cycle):
        held = boost_mod.BoostState()
        for kind, target in (("boost", "space"), ("away", "house"), ("on_plan", "zone:a"), ("on_house", "house"), ("early", "dhw")):
            held.book.put(_w_wish(kind, target, NOW + H, 21.0 if kind == "on_plan" else None, NOW if kind == "boost" else None))
        gone = [w.kind for w in held.expire(NOW + now_min * M, cycle=cycle)]
        return sorted(gone), held.owes_plan, held.unsaved

    def _w_table():
        return {(m, cycle): _w_ends(m, cycle) for m in (59, 60) for cycle in (False, True)}

    _w_when = _w_table()
    R.check(
        "what lies on the action ends at its minute, what lies on a plan or on the house with the cycle after it; a state of the house owes a plan",
        _w_when == {(59, False): ([], False, False), (59, True): ([], False, False), (60, False): (["boost"], False, True),
                     (60, True): (["away", "boost", "early", "on_house", "on_plan"], True, True)}, f"{_w_when}",
    )

    def _w_debts():
        """Who owes a plan at its end, and that a plan made clears it: the plan's own wish owes none."""
        out = {}
        for kind, target in (("boost", "space"), ("block", "space"), ("on_plan", "zone:a"), ("on_house", "house"), ("away", "house")):
            held = boost_mod.BoostState()
            held.book.put(_w_wish(kind, target, NOW + H, start=NOW))
            held.finish(kind, target, NOW + 30 * M)
            out[kind] = held.owes_plan, held.space_settle_until is not None, held.finish(kind, target, NOW) is None
        return out

    _w_debt = _w_debts()
    R.check("one ended early is paid by the same door, once: the learners' rest for a space wish, a plan for a state of the house",
            _w_debt == {"boost": (False, True, True), "block": (False, True, True), "on_plan": (False, False, True),
                         "on_house": (True, False, True), "away": (True, False, True)}, f"{_w_debt}")

    def _w_waiting():
        """The first word of its row that holds, for each kind, and where it stands on the other duty."""
        book, now = wishes_mod.Wishes(), NOW
        both = ("space", "dhw")
        boost, room, early = _w_wish("boost", "space", now + H, start=now), _w_wish("on_plan", "zone:a", None, 21.0), _w_wish("early", "dhw", now + H)
        out = [book.waits_for(w, now, {}) for w in (boost, room, early)]
        out.append(book.waits_for(boost, now, {"off": both, "pause": both, "pump_mode": both}))
        out.append(book.waits_for(boost, now, {"pause": both, "pump_mode": both}))
        out += [book.waits_for(boost, now, {"pump_mode": (d,)}) for d in both]
        out.append(book.waits_for(early, now, {"pause": both, "away": both}))
        book.put(boost)
        out.append(book.waits_for(room, now, {}))
        book.put(_w_wish("block", "space", now + H, start=now))
        out.append(book.waits_for(room, now, {}))
        out.append(book.waits_for(room, now, {"away": both}))
        out.append(book.waits_for(room, now + H, {}))
        out.append(book.waits_for(early, now, {"pump_mode": both}))
        return out

    _w_waits = _w_waiting()
    R.check(
        "a wish waits for the first word of its row that holds, on its own duty: Off before a pause before the pump's mode, a room's before a boost for a block",
        _w_waits == [None, None, None, "off", "pause", "pump_mode", None, None, "boost", "block", "away", None, None], f"{_w_waits}",
    )

    def _w_puts():
        book = wishes_mod.Wishes()
        out = [sorted((w.target, w.value) for w in book.put(_w_wish("on_plan", t, None, v)))
               for t, v in (("zone:a", 20.0), ("zone:b", 19.0), ("zone:a", 21.0), ("house", 23.0), ("zone:b", 18.0))]
        return out, sorted((w.target, w.value) for w in book.held.values())

    _w_put = _w_puts()
    R.check("the newest ask of a kind stands and names the one it replaced; the house's takes every room's, and a room asked after it stands beside it",
            _w_put == ([[], [], [("zone:a", 20.0)], [("zone:a", 21.0), ("zone:b", 19.0)], []], [("house", 23.0), ("zone:b", 18.0)]), f"{_w_put}")

    def _w_wakes():
        """The one timer's next call, (minutes from now, whether a cycle): one end, two equal ends both ways, a wish that wakes early."""
        def at(*ws):
            book = wishes_mod.Wishes()
            for w in ws:
                book.put(w)
            wake = book.next_wake(NOW)
            return wake and ((wake.at - NOW) / M, wake.cycle)
        boost, away = _w_wish("boost", "dhw", NOW + H, start=NOW), _w_wish("away", "house", NOW + H)
        return [at(), at(_w_wish("away", "house")), at(boost), at(away), at(boost, away), at(away, boost),
                at(_w_wish("early", "dhw", NOW + 3 * H)), at(_w_wish("early", "dhw", NOW + H)), at(_w_wish("early", "dhw", NOW + 30 * M))]

    _w_wake = _w_wakes()
    R.check("the timer is set for the first end; at two equal ends for the cycle, which does the overlay's work too; for a wish that wakes early, an hour before",
            _w_wake == [None, None, (60.0, False), (60.0, True), (60.0, True), (60.0, True), (120.0, True), (60.0, True), (30.0, True)], f"{_w_wake}")

    def _w_kept():
        """What is written, and what a start reads of it: each kind, with and without an end and its figure."""
        held = boost_mod.BoostState()
        for w in (_w_wish("boost", "space", NOW + 4 * H, start=NOW), _w_wish("block", "dhw", NOW + 2 * H, start=NOW),
                  _w_wish("away", "house", NOW + 96 * H), _w_wish("on_plan", "zone:a", None, 21.5), _w_wish("early", "dhw", NOW + 9 * H)):
            held.book.put(w)
        doc = json.loads(json.dumps(boost_mod._store_payload(held)))
        again = boost_mod.BoostState()
        boost_mod._adopt_stored(again, {**doc, "wishes": {**doc["wishes"], "of_a_later_release": {"house": {"until": 1.0}}}}, NOW)
        # What v12.0.0 does to a stored date it has no declaration for: shortened to its store's lead of eight hours.
        cut = store_mod2._bound_instants(doc, NOW + 8 * H, "x")
        return doc, again.book.held == held.book.held, cut == doc

    _w_doc = _w_kept()
    R.check(
        "boost and block keep v12.0.0's keys and dates, every later kind stands under its own name with its end as a number, which v12.0.0 leaves as it is; "
        "a start reads all of it back, and nothing of a kind it does not know",
        isinstance(_w_doc[0], dict) and _w_doc[0] == {
            "space": {"until": (NOW + 4 * H).isoformat(), "hours": 4.0}, "block_dhw": {"until": (NOW + 2 * H).isoformat()},
            "wishes": {"away": {"house": {"until": (NOW + 96 * H).timestamp()}}, "on_plan": {"zone:a": {"until": None, "value": 21.5}},
                       "early": {"dhw": {"until": (NOW + 9 * H).timestamp()}}}} and _w_doc[1:] == (True, True), f"{_w_doc}")

    def _w_unreadable():
        """Which of these records is a wish: of Away, which may have no end, of a wish that may not, and of a boost."""
        end, iso = (NOW + H).timestamp(), (NOW + H).isoformat()
        records = {"end": {"until": end}, "none": {"until": None}, "missing": {}, "text": {"until": "soon"}, "empty": {"until": ""}, "date": {"until": iso},
                   "flag": {"until": True}, "far": {"until": 1e300}, "nan": {"until": float("nan")}, "no record": None, "list": [end]}
        read = lambda kind, rec, parse: wishes_mod.read_record(kind, "house", rec, parse) is not None  # noqa: E731
        out = {name: (read("away", rec, boost_mod._parse_epoch), read("early", rec, boost_mod._parse_epoch), read("boost", rec, boost_mod._parse_until))
               for name, rec in records.items()}
        figures = [read("on_plan", {"until": None, **f}, boost_mod._parse_epoch) for f in ({"value": 21}, {}, {"value": None}, {"value": "21"}, {"value": True})]
        return out, figures

    _w_bad = _w_unreadable()
    R.check(
        "an end nobody can read, or none where the kind needs one, is no wish and never an endless one; nor is a wish without its figure",
        _w_bad == ({"end": (True, True, False), "none": (True, False, False), "missing": (False,) * 3, "text": (False,) * 3, "empty": (False,) * 3,
                     "date": (False, False, True), "flag": (False,) * 3, "far": (False,) * 3, "nan": (False,) * 3, "no record": (False,) * 3, "list": (False,) * 3},
                    [True, False, False, False, False]), f"{_w_bad}")

    # -- the action ------------------------------------------------------------------------------------
    def _w_overlay(boosts=(), no_duty=(False, False), off=False, **action):
        held = boost_mod.BoostState()
        for channel in boosts:
            held.set(channel, True, NOW)
        act = {"power": 1.0, "dhw_power": 0.5, "dhw_heating_active": True, "power_normalized": 0.25, "heat_pump_on": True, "mode": "eco", **action}
        was = dict(act)
        boost_mod.overlay(act, held, boost_mod.BoostOverlay(6.0, 24.0, 8.0, off=off, no_duty=no_duty), NOW)
        return {k: round(v, 3) if isinstance(v, float) else v for k, v in act.items() if was.get(k, "-") != v}

    _w_act = {
        "both": _w_overlay(("space", "dhw")), "water": _w_overlay(("dhw",)), "water, rooms at 5": _w_overlay(("dhw",), power=5.0, power_normalized=0.833),
        "off": _w_overlay(("space", "dhw"), off=True), "nothing": _w_overlay(), "nothing, over the pump": _w_overlay(power=5.9),
        "no water": _w_overlay(no_duty=(False, True)), "no rooms": _w_overlay(no_duty=(True, False)),
        "no duty, none planned": _w_overlay(no_duty=(True, True), power=0.0, dhw_power=0.0)}
    R.check(
        "two boosts share one pump's 6 kW, and the share said is the share given; a boost of hot water cuts the rooms to what is left and no lower; "
        "nothing is laid on Off, nor without a boost",
        {k: _w_act["both"][k] for k in ("power", "dhw_power", "power_normalized")} == {"power": 1.2, "dhw_power": 4.8, "power_normalized": 0.2}
        and "power" not in _w_act["water"] and "power_normalized" not in _w_act["water"]
        and (_w_act["water, rooms at 5"]["power"], _w_act["water, rooms at 5"]["power_normalized"]) == (1.2, 0.2)
        and _w_act["off"] == _w_act["nothing"] == _w_act["nothing, over the pump"] == {}, f"{_w_act}")
    R.check(
        "a duty the pump's own mode cannot serve is not booked in any mode, and says why; one that was not planned says nothing",
        _w_act["no water"] == {"dhw_power": 0.0, "dhw_heating_active": False, "dhw_reason": "pump_mode"}
        and _w_act["no rooms"] == {"power": 0.0, "power_normalized": 0.0, "mode": "hot_water", "space_reason": "pump_mode"}
        and _w_act["no duty, none planned"] == {}, f"{_w_act}")

    # -- a block's floors ------------------------------------------------------------------------------
    def _w_zones(groups=None, room=20.0, lower=None, listed=()):
        """(air, its own floor) of each zone read: groups as (share, rooms)."""
        params = SimpleNamespace(nzone_active=groups is not None, two_floors=groups is None, zone_groups=[SimpleNamespace(emitter_share=s, rooms=e) for s, e in groups or ()])
        snap = SimpleNamespace(params=params, state=SimpleNamespace(lower_floor_temperature=18.0), reading_ok=lambda _key: lower is not None, room_c=lambda: room)
        return boost_mod.zones_read(snap, [rooms_mod.RoomReading(e, v) for e, v in listed], [19.0, 17.0, 16.0])

    _w_two = [(0.6, ("a", "b")), (0.4, ("c",)), (0.0, ("d",))]
    _w_air = {
        "one floor": _w_zones(), "two floors": _w_zones(lower=18.0), "no thermometer": _w_zones(room=None),
        "groups": _w_zones(_w_two, listed=(("a", 20.0), ("b", 22.0), ("c", 15.0), ("d", 5.0))),
        "first group unread": _w_zones(_w_two, listed=(("c", 15.0),)), "second unread": _w_zones(_w_two, listed=(("a", 20.0),)),
        "first without a radiator": _w_zones([(0.0, ("a",)), (1.0, ("c",))], listed=(("a", 5.0), ("c", 15.0)))}
    R.check(
        "each zone a thermometer reads is paired with its own floor: a group by its rooms' mean, the first by the house's thermometer where its "
        "rooms say nothing or it has no radiator, a later one with neither left out",
        _w_air == {"one floor": [(20.0, 19.0)], "two floors": [(20.0, 19.0), (18.0, 19.0)], "no thermometer": [], "groups": [(21.0, 19.0), (15.0, 17.0)],
                    "first group unread": [(20.0, 19.0), (15.0, 17.0)], "second unread": [(20.0, 19.0)],
                    "first without a radiator": [(20.0, 19.0), (15.0, 17.0)]}, f"{_w_air}")
    _w_tank = [boost_mod._dhw_floor(SimpleNamespace(data={}), SimpleNamespace(
        disinfecting=False, cycle_refused=False, plan=None, hass=None, config={}, state=SimpleNamespace(dhw_temperature=30.0),
        params=SimpleNamespace(dhw_min_temp=45.0, dhw_demand_windows=[(6.0, 22.0)], dhw_store=SimpleNamespace(store_temp_for_tap=float)), **read), NOW)
        for read in ({"reading_ok": lambda key: key == "dhw_temp_entity"}, {"reading_ok": lambda key: key != "dhw_temp_entity"})]
    R.check("#5110: a cold tank lifts a hot-water block only where a thermometer reads it", _w_tank == [boost_mod.RELEASE_TANK, None], f"{_w_tank}")

    # -- days of 23 and 25 hours ------------------------------------------------------------------------
    def _w_day(year, month, day):
        """True hours from a press an hour before the clock changes to its end, its length as stored and read again, and what is left an hour on."""
        zone, held = ZoneInfo("Europe/Stockholm"), boost_mod.BoostState()
        now = datetime(year, month, day, 1, 30, tzinfo=zone)
        keep, dt_mod.DEFAULT_TIME_ZONE = dt_mod.DEFAULT_TIME_ZONE, zone
        try:
            held.set("space", True, now, duration=4 * H)
            held.book.put(_w_wish("away", "house", now.replace(hour=5)))
            again = boost_mod.BoostState()
            boost_mod._adopt_stored(again, json.loads(json.dumps(boost_mod._store_payload(held))), now)
            hours = lambda w, at: (w.until.astimezone(UTC) - at.astimezone(UTC)) / H  # noqa: E731
            boost, away = again.wish("space"), wishes_mod.Wishes.get(again.book, "away", "house")
            last = (now.astimezone(UTC) + 4 * H).astimezone(zone)
            return hours(held.wish("space"), now), hours(boost, now), boost.length / H, hours(away, now), away.until == now.replace(hour=5), \
                again.active("space", (last.astimezone(UTC) - M).astimezone(zone)), again.active("space", last)
        finally:
            dt_mod.DEFAULT_TIME_ZONE = keep

    _w_days = [_w_day(*d) for d in ((2026, 3, 29), (2026, 10, 25), (2026, 1, 14))]
    R.check("on a day of 23 hours and of 25 a length pressed is so many true hours, and a return time is that time of day, over the store too",
            _w_days == [(4.0, 4.0, 4.0, 3.0, True, True, False), (4.0, 4.0, 4.0, 5.0, True, True, False), (4.0, 4.0, 4.0, 4.0, True, True, False)], f"{_w_days}")


class _WCoord:
    """What the record's cycle half reads of a coordinator: timers kept, tasks run at once, calls counted."""

    def __init__(self):
        self.hass, self.entry, self.calls = FakeHass(), FakeEntry(entry_id="w"), []
        self.tasks = SimpleNamespace(spawn=lambda coro: coro.close() if hasattr(coro, "close") else None)
        self.away_state = away_mod.AwayState()

    def async_request_refresh(self):
        self.calls.append("cycle")

    def async_apply_held(self):
        self.calls.append("overlay")


def _wish_debts() -> None:
    """What the plan in hand was made for and is over, the timer, the mode told, and the Away switch's press."""
    made, both = {"plan_stale": False, "x": 1}, []
    for owes, void in ((False, False), (True, False), (False, True)):
        held = boost_mod.BoostState(owes_plan=owes, void=void)
        both.append((held.handed_on(made), (held.no_plan_came(), held.void)[1]))
    R.check("a plan still owed when its cycle is past is let go, and a reload is told of either; null: none owed hands the payload on as it is",
            both == [(made, False), ({"plan_stale": True, "x": 1}, True), ({"plan_stale": True, "x": 1}, False)] and both[0][0] is made, f"{both}")
    took = {}
    for stale in (False, True, None):
        for same in (False, True):
            held = boost_mod.BoostState()
            took[stale, same] = held.takes_over({"plan_stale": stale}, same), held.owes_plan, held.void
    R.check("after a reload a plan let go before it stays let go, one made under another Away is owed anew and not shown",
            took == {(False, False): (False, True, False), (False, True): (True, False, False), (True, False): (False, True, False),
                     (True, True): (True, True, True), (None, False): (False, True, False), (None, True): (True, False, False)}, f"{took}")
    held, out = boost_mod.BoostState(owes_plan=True), []
    for handover, err in ((None, ValueError("no price")), (made, boost_mod.ConfigEntryAuthFailed("sign in")), (made, ValueError("no price"))):
        try:
            out.append((held.in_outage(handover, err, {"away_active": False}), held.void))
        except Exception as raised:  # noqa: BLE001
            out.append(raised is err)
    R.check("with no price at setup the plan from before the reload is shown, let go; with none to show, or a refused sign-in, the error is the cause",
            out == [True, True, ({**made, "away_active": False}, True)], f"{out}")

    moved = {}
    for was, now in (("auto", "economy"), ("economy", "auto"), ("auto", "comfort"), ("comfort", "auto"), ("boost", "comfort"), ("auto", "auto"), ("comfort", "comfort")):
        coord, told = _WCoord(), []
        ledger = SimpleNamespace(void_pending=lambda told=told: told.append("void"))
        held = boost_mod.held_for(coord)
        held.mode_told = was
        _run(boost_mod.mode_moved(coord, now, {}, ledger, ledger))
        moved[was, now] = held.owes_plan, len(told), held.mode_told == now
    R.check("a change of the mode in force owes a plan unless both modes share one or both heat by a fixed rule, and voids the promises only where the plan stops being what runs",
            moved == {("auto", "economy"): (False, 0, True), ("economy", "auto"): (False, 0, True), ("auto", "comfort"): (True, 2, True),
                      ("comfort", "auto"): (True, 0, True), ("boost", "comfort"): (False, 2, True), ("auto", "auto"): (False, 0, True),
                      ("comfort", "comfort"): (False, 0, True)}, f"{moved}")
    coord, home = _WCoord(), []
    for away in (False, True, True, False, False):
        coord.away_state = away_mod.AwayState(active=away)
        _run(boost_mod.mode_moved(coord, "auto", {}))
        home.append(boost_mod.held_for(coord).owes_plan)
        boost_mod.held_for(coord).owes_plan = False
    coord = _WCoord()
    boost_mod.mode_restored(coord, "boost")
    R.check("somebody home again owes a plan, once, and leaving owes none; a restored Boost is told to the learners as it lands and owes none",
            home == [False, False, False, True, False] and boost_mod.held_for(coord).mode_since is not None
            and (boost_mod.held_for(coord).mode_told, boost_mod.held_for(coord).owes_plan) == ("boost", False), f"{home}")

    def timer(*asked, at=NOW):
        coord = _WCoord()
        for w in asked:
            wishes_mod.book_of(coord).put(w)
        boost_mod.arm_end(coord, at)
        boost_mod.arm_end(coord, at)  # a second look replaces the first's call
        timers = list(getattr(coord.hass, "timers", []))
        for _delay, due in timers:
            due(at)
        return [round(float(getattr(d, "total_seconds", lambda d=d: d)())) for d, _due in timers], coord.calls
    boost, away = _w_wish("boost", "space", NOW + H, start=NOW), _w_wish("away", "house", NOW + 2 * H)
    fired = [timer(), timer(_w_wish("away", "house")), timer(boost), timer(away), timer(boost, away), timer(away, _w_wish("boost", "dhw", NOW + 3 * H, start=NOW + H)),
             timer(away, at=NOW + 3 * H)]
    R.check("one call is pending at a time: the overlay's at a boost's end, a cycle at an Away's, the first of the two with both, none with no end",
            fired == [([], []), ([], []), ([3600], ["overlay"]), ([7200], ["cycle"]), ([3600], ["overlay"]), ([7200], ["cycle"]), ([0], ["cycle"])], f"{fired}")
    coord = _WCoord()
    wishes_mod.book_of(coord).put(boost)
    boost_mod.arm_end(coord, NOW)
    wishes_mod.book_of(coord).held.clear()
    boost_mod.arm_end(coord, NOW)
    bare = wishes_mod.EndTimer()
    bare.arm(NOW + H, NOW, FakeHass(), SimpleNamespace(), lambda: None)
    R.check("the last wish taken back leaves no call pending, and an entry that cannot unload gets none",
            list(getattr(coord.hass, "timers", [])) == [] and bare._drop is None)

    coord, saves = _WCoord(), []
    coord.tasks.spawn = lambda coro: (saves.append(coro.cr_code.co_name), coro.close())
    wishes_mod.book_of(coord).put(away)
    begun = [([w.kind for w in boost_mod.begin_cycle(coord, at)], len(saves), boost_mod.held_for(coord).owes_plan, boost_mod.held_for(coord).unsaved)
             for at in (NOW + H, NOW + 2 * H, NOW + 3 * H)]
    R.check("the cycle that starts at an Away's end takes it out, names it, owes a plan and saves once; the one before and the one after do nothing",
            begun == [([], 0, False, False), (["away"], 1, True, False), ([], 1, True, False)], f"{begun}")

    def pressed(*calls):
        coord, state, out = _WCoord(), away_mod.AwayState(), []
        for active, when in calls:
            state = away_mod.press(coord, state, active, when, NOW, boost_mod.held_for(coord).finish)
            wish = away_mod.wish_of(coord)
            out.append((wish is not None, wish and wish.until, state.next_return_iso is not None, boost_mod.held_for(coord).owes_plan))
        return out
    later, past, omit = (NOW + 5 * H).isoformat(), (NOW - H).isoformat(), away_mod.OMIT
    presses = [pressed((True, later), (True, omit), (True, None)), pressed((None, later), (True, omit), (False, omit)), pressed((True, later), (None, past)),
               pressed((False, later)), pressed((True, past)), pressed((True, later), (None, None))]
    R.check("Away: a second press without a time keeps the first's end and one that clears it keeps none; a time set ahead waits for the press; off clears it; a time gone by is over",
            presses == [[(True, NOW + 5 * H, False, False), (True, NOW + 5 * H, False, False), (True, None, False, False)],
                        [(False, None, True, False), (True, NOW + 5 * H, False, False), (False, None, False, True)],
                        [(True, NOW + 5 * H, False, False), (False, None, False, True)], [(False, None, False, False)], [(False, None, False, False)],
                        [(True, NOW + 5 * H, False, False), (True, None, False, False)]], f"{presses}")
    state, wish = away_mod.AwayState(), _w_wish("away", "house", NOW + 5 * H)
    other_zone = (NOW + 5 * H).astimezone(ZoneInfo("Asia/Tokyo")).isoformat()
    shown = [away_mod.published_under(state, w, {"away_override_active": on, "away_override_return_time": when})
             for w, on, when in ((wish, True, later), (wish, True, other_zone), (wish, True, None), (wish, False, later), (None, False, None), (None, True, None))]
    R.check("a payload is known for this Away by its switch and its instant, in whatever zone it was written",
            shown == [True, True, False, False, True, False], f"{shown}")
    force = [away_mod.mode_in_force(m, away_mod.AwayState(active=a)) for a in (True, False) for m in ("auto", "economy", "comfort", "boost", "off")]
    R.check("an empty house in Comfort or Boost is planned as Auto plans it; Economy, Auto and Off are what they are",
            force == ["auto", "economy", "auto", "auto", "off", "auto", "economy", "comfort", "boost", "off"], f"{force}")
    duties = wishes_mod.standing
    holds = [duties(*a) for a in (("auto", "auto", False, (False, False)), ("off", "off", False, (False, False)), ("auto", "off", True, (True, False)), ("auto", "auto", False, (False, True)))]
    two = ("space", "dhw")
    R.check("what holds a wish back: Off chosen, a mode in force that is off, an empty house, and each duty the pump's own mode does not make",
            holds == [{"off": (), "pause": (), "away": (), "pump_mode": ()}, {"off": two, "pause": two, "away": (), "pump_mode": ()},
                      {"off": (), "pause": two, "away": two, "pump_mode": ("space",)}, {"off": (), "pause": (), "away": (), "pump_mode": ("dhw",)}], f"{holds}")
    held = boost_mod.BoostState()
    held.book.put(_w_wish("on_plan", "zone:a", NOW + 5 * H, 21.0))
    held.set("space", True, NOW, duration=2 * H)
    stepped = held.expire(NOW - 3 * H), held.wish("space"), held.book.get("on_plan", "zone:a").until, held.book.shortened
    asked = held.book.mode_asked(), held.book.put(_w_wish("on_house", "house", NOW + H)), held.book.mode_asked()
    R.check("a clock stepped back holds a length to its length and leaves a time of day alone; only a row with a mode sets one",
            stepped == ([], _w_wish("boost", "space", NOW - H, start=NOW - 3 * H), NOW + 5 * H, True) and asked == (None, [], "off"), f"{stepped} {asked}")

    long, close = _w_wish("away", "house", NOW + 72 * H), _w_wish("early", "dhw", NOW + H + timedelta(seconds=1))
    edges = []
    for w in (long, close):
        book = wishes_mod.Wishes()
        book.put(w)
        edges.append(((book.next_wake(NOW).at - NOW).total_seconds(), book.shortened))
    fresh = boost_mod.BoostState()
    fresh.set("space", True, NOW)
    fresh.expire(NOW)
    R.check("an Away of three days calls at its end and no day before; one that wakes early calls a second from now where that is when; a length just pressed is not shortened",
            edges == [(72 * 3600.0, False), (1.0, False)] and not fresh.book.shortened
            and [boost.ended(NOW + H - timedelta(seconds=s)) for s in (1, 0)] == [False, True], f"{edges}")
    unload, entry = [], SimpleNamespace(async_on_unload=lambda drop: unload.append(drop))
    hass, one = FakeHass(), wishes_mod.EndTimer()
    for minutes in (60, 30):
        one.arm(NOW + minutes * M, NOW, hass, entry, lambda: None)
    pending = len(hass.timers), len(unload)
    unload[0]()
    after = len(hass.timers), one._drop
    one.arm(NOW + H, NOW, hass, entry, lambda: None)
    hass.timers[0][1](NOW + H)
    R.check("the entry's unload drops the pending call and is asked once; a call made is no longer pending",
            (pending, after, one._drop, len(unload)) == ((1, 1), (0, None), None, 1), f"{pending} {after} {one._drop} {len(unload)}")

    def moved_in(raw, config=None):
        """A stored Away file through the restore: whether it is written again, the switch, its end, the time set ahead, the helpers' mark."""
        coord, real = _WCoord(), away_mod.load_mapping

        async def load(_store, _what):
            return raw

        def adopt(payload):
            coord.away_state = away_mod.apply_override_payload(coord, coord.away_state, payload)
            return coord.away_state
        away_mod.load_mapping = load
        coord.hass.config_entries.async_update_entry = lambda *_a, **_k: None
        try:
            owed = _run(away_mod.restore_override(coord, adopt, config or {}, lambda _e: (None, {})))
        finally:
            away_mod.load_mapping = real
        wish = away_mod.wish_of(coord)
        return owed, wish is not None, wish and wish.until, coord.away_state.next_return_iso, coord.away_state.migrated_helpers
    old = {"migrated_helpers": True}
    files = {
        "v12.0.0, on": moved_in({**old, "active": True, "return_time": later}), "v12.0.0, off, a time set": moved_in({**old, "active": False, "return_time": later}),
        "this release": moved_in({**old, "active": False, "return_time": later, "wish": True}), "a word for a switch": moved_in({**old, "active": "off", "return_time": None}),
        "none": moved_in(None), "before the helpers moved, on": moved_in({"active": True, "return_time": later, "migrated_helpers": False}),
        "its mark unreadable": moved_in({"active": False, "return_time": later, "migrated_helpers": 0, "wish": True})}
    R.check("the old Away file is read once: a switch on becomes the wish, a time set ahead stays one, and only a file this release wrote is not written again",
            files == {"v12.0.0, on": (True, True, NOW + 5 * H, None, True), "v12.0.0, off, a time set": (True, False, None, later, True),
                      "this release": (False, False, None, later, True), "a word for a switch": (True, False, None, None, True),
                      "none": (True, False, None, None, True), "before the helpers moved, on": (True, False, None, None, True),
                      "its mark unreadable": (True, False, None, later, True)}
            , f"{files}")
    state = away_mod.AwayState(next_return_iso=later, migrated_helpers=True)
    view = [(v["away_override_active"], v["away_override_return_time"]) for v in (state.as_dict(), state.as_dict(wish), state.as_dict(_w_wish("away", "house")))]
    R.check("the file written says off, its mark and the time set ahead; the payload shows the switch's own time while it is on",
            away_mod._override_payload(state) == {"active": False, "return_time": later, "wish": True, "migrated_helpers": True}
            and view == [(False, later), (True, later), (True, None)], f"{view}")


def _wish_edges() -> None:
    """What stands beside a wish in the record: the learners' rest, a block held off, the base action, what is saved."""
    def held_with(kind, channel="space", **state):
        held = boost_mod.BoostState(**state)
        held.book.put(_w_wish(kind, channel, NOW + H, start=NOW - H))
        return held
    spent = {"space_settle_until": NOW - M, "space_boosted": H}
    rests = []
    for held in (held_with("block", **spent), held_with("boost", **spent), held_with("block", "dhw", **spent)):
        held._clear_spent(NOW)
        rests.append(held.space_settle_until is None)
    ends = held_with("block").freeze_end(), held_with("boost", space_since=NOW - H).freeze_end(), held_with("block", "dhw").freeze_end()
    R.check("a rest run out is forgotten only with no wish for the rooms standing; a block of the rooms is forecast a rest as a boost is, one of the water none",
            rests == [False, False, True] and ends[0] == ends[1] is not None and ends[0] > NOW + H and ends[2] is None, f"{rests} {ends}")
    frozen = []
    for kind, channel in (("block", "space"), ("boost", "space"), ("block", "dhw")):
        coord = _WCoord()
        boost_mod.held_for(coord).book.put(_w_wish(kind, channel, NOW - M, start=NOW - H))
        frozen.append(boost_mod.space_learning_frozen(coord, NOW))
    R.check("the rooms' learners rest while a wish for the rooms is held, ended or not", frozen == [True, True, False], f"{frozen}")
    held = held_with("block")
    held.held_off.update({"space": ("x", NOW), "dhw": ("x", NOW)})
    boost_mod.hold_off(held, lambda channel, resume=False: "x", NOW)
    kept = dict(held.held_off)
    held.finish("block", "space", NOW)
    held.held_off["dhw"] = ("x", NOW)
    held.drop("dhw")
    R.check("a block held off is forgotten with the block, and with a duty the house has not got", list(kept) == ["space"] and held.held_off == {}, f"{kept} {held.held_off}")
    coord = _WCoord()
    coord.adopt_action = lambda action: setattr(coord, "action", action)
    boost_mod.held_for(coord).owes_plan = boost_mod.held_for(coord).void = True
    boost_mod.adopt_plan(coord, {"power": 1.0})
    R.check("a plan made clears what was owed", (boost_mod.held_for(coord).owes_plan, boost_mod.held_for(coord).void) == (False, False)
            and (boost_mod.BoostState().owes_plan, boost_mod.BoostState().void, boost_mod.BoostState().unsaved) == (False, False, False))
    blank = boost_mod.BoostOverlay(6.0, 24.0, 8.0)

    def laid(held, max_power=6.0, **action):
        act = dict(action)
        boost_mod.overlay(act, held, boost_mod.BoostOverlay(max_power, 24.0, 8.0, ecl_min=-5.0), NOW)
        return act
    water = held_with("boost", "dhw")
    small, bare, even = laid(water, 0.05, power=0.02), laid(water, 1.0), laid(water, 6.0, power=1.1, power_normalized=0.7)
    rooms = laid(held_with("boost"), 6.0)
    off = laid(held_with("block"), 6.0, power=2.0, displace_value=3.0)
    R.check("the overlay's edges: at least 0.1 kW of hot water, no rooms' power made up, a share that fits left alone, the rooms' whole with no water named, a block's lowest displace",
            small["dhw_power"] == 0.1 and small["power"] == 0.0 and "power" not in bare and even["power_normalized"] == 0.7 and (rooms["power"], rooms["power_normalized"]) == (6.0, 1.0)
            and (off["power"], off["displace_value"]) == (0.0, -5.0) and (blank.off, blank.no_duty, dict(blank.standing)) == (False, (False, False), {}), f"{small} {bare} {even} {rooms} {off}")
    saves, armed = [], []
    for asked in ((), ("boost", "space", NOW), ("boost", "space", NOW + H)):
        coord = _WCoord()
        coord.arbiter_inputs, coord.data, coord.adopt_action = (lambda: None), {"dhw_enabled": True}, lambda _a: None
        coord.tasks.spawn = lambda coro: (saves.append(len(asked)), coro.close())
        if asked:
            boost_mod.held_for(coord).book.put(_w_wish(asked[0], asked[1], asked[2], start=NOW - H))
        dt_mod.freeze(NOW)
        try:
            boost_mod.apply(coord, blank)
            boost_mod.apply(coord, blank)
        finally:
            dt_mod.freeze(None)
        armed.append(len(getattr(coord.hass, "timers", [])))
    R.check("the overlay's pass takes an ended boost out and saves that once; one running has its end on the timer", saves == [3] and armed == [0, 0, 1], f"{saves} {armed}")
    even = laid(water, 5.0, power=1.0, power_normalized=0.7)
    pressed, tank = boost_mod.BoostState(), boost_mod.BoostState()
    pressed.set("space", True, NOW, duration=4 * H)
    tank.set("dhw", True, NOW)
    gone = pressed.wish("space")
    doc = json.loads(json.dumps(boost_mod._store_payload(pressed)))
    R.check("the power left exactly is no cut; a boost of hot water starts nothing for the rooms; what is taken back is handed to who took it",
            even["power_normalized"] == 0.7 and (tank.space_since, pressed.space_since) == (None, NOW) and pressed.finish("boost", "space", NOW) is gone, f"{even}")
    back = []
    for stored in (doc, {**doc, "space": {**doc["space"], "until": (NOW - H).isoformat()}}, {"space": {"since": NOW.isoformat()}}):
        again = boost_mod.BoostState()
        boost_mod._adopt_stored(again, stored, NOW)
        back.append((again.space_since, again.wish("space") is not None))
    R.check("the first press of a running boost is stored and read back, and is read for no other", doc["space"]["since"] == NOW.isoformat()
            and back == [(NOW, True), (NOW, False), (None, False)], f"{doc} {back}")
    written = {}
    for hours in (1, 6):
        coord, key = _Coord(entry_id="short"), f"{const_mod.DOMAIN}_short_boost"
        storage_stub._reset_store_disk()
        storage_stub._DISK[key] = json.dumps({"dhw": {"until": (NOW + hours * H).isoformat()}})
        dt_mod.freeze(NOW)
        try:
            _run(boost_mod.restore(coord))
        finally:
            dt_mod.freeze(None)
        kept = json.loads(storage_stub._DISK[key])
        written[hours] = kept.get("data", kept)["dhw"]["until"]
    storage_stub._reset_store_disk()
    R.check("#4481: a stored boost held to its own two hours is stored as held, one inside them as it was",
            written == {1: (NOW + H).isoformat(), 6: (NOW + 2 * H).isoformat()}, f"{written}")

    from heatpump_optimizer import coordinator as coord_mod, solve_gate  # noqa: PLC0415
    applied = {}
    for name, (released, owes, void, base) in {"a plan in hand": (False, False, False, True), "none yet": (False, False, False, False), "owed": (False, True, False, True),
                                               "let go": (False, True, True, True), "unloading": (True, False, False, True)}.items():
        c, did = _WCoord(), []
        c._entry_released, c._refresh_task, c.data = released, None, {}

        async def asked(did=did):
            did.append("cycle")

        async def actuated(did=did):
            did.append("actuated")

        async def shown(_c, did=did):
            did.append("shown")
        c.async_request_refresh, c._actuate_plan, c.adopt_action = asked, actuated, lambda _a: None
        if base:
            boost_mod.adopt_plan(c, {"power": 1.0})
        solve_gate.gate_for(c)
        boost_mod.held_for(c).owes_plan, boost_mod.held_for(c).void = owes, void
        real, coord_mod._publish_uncycled = coord_mod._publish_uncycled, shown
        try:
            _run(coord_mod.HeatPumpOptimizerCoordinator.async_apply_held(c))
        finally:
            coord_mod._publish_uncycled = real
        applied[name] = did
    R.check("a press is laid on the plan in hand at once, and on one let go; where a plan is owed, or none is there, a cycle is asked for",
            applied == {"a plan in hand": ["actuated", "shown"], "none yet": ["cycle"], "owed": ["cycle"], "let go": ["actuated", "shown"], "unloading": ["cycle"]}, f"{applied}")

    COORD, by_mode, sent, space = coord_mod.HeatPumpOptimizerCoordinator, {}, coord_mod.circulation.command, coord_mod._space_pump_to_drive
    for mode in ("auto", "comfort", "off"):
        c, did = _WCoord(), []
        c.mode, c.plan_mode, c.last_update_success, c._plan_is_stale = "auto", mode, True, lambda: False  # Auto is chosen; a wish or an empty house runs ``mode``

        def noted(what, did=did):
            async def note(*_a, **_k):
                did.append(what)
            return note
        c.async_run_optimization, c.async_refresh = noted("solve"), noted("refresh")
        _run(solve_gate.async_optimize_now(c))
        c._manual_override, c._sysid = SimpleNamespace(state_at=lambda _at, mode: mode), SimpleNamespace(active=False)
        c._thermal_params = SimpleNamespace(dhw_enabled=False, dhw_windows_active=False)
        c._config = SimpleNamespace(vvc_pump_entity="switch.vvc", vvc_lead_minutes=0, holiday_calendar_entity=None, space_circulation_pump_entity=None)
        coord_mod.circulation.command, coord_mod._space_pump_to_drive = noted("loop"), lambda _c: None
        try:
            _run(COORD._async_drive_pumps(c))
        finally:
            coord_mod.circulation.command, coord_mod._space_pump_to_drive = sent, space
        for what, call in (("promises", lambda c=c: COORD._file_lead_predictions(c, None, NOW)), ("next", lambda c=c: COORD._predicted_next_room_temp(c))):
            try:
                did.append((what, call()))
            except AttributeError:  # past the mode's gate, at what this stand-in has not got
                did.append((what, "reads the plan"))
        by_mode[mode] = COORD._manual_plan_state(c), did
    read, none = "reads the plan", None
    R.check("with Auto chosen and another mode running, every reader asks what runs: the plan asked for now, the promises filed, the next room, the loop pump, the manual plan",
            by_mode == {"auto": ("auto", ["refresh", "loop", ("promises", read), ("next", read)]),
                        "comfort": ("comfort", ["solve", "refresh", "loop", ("promises", none), ("next", none)]),
                        "off": ("off", ["solve", "refresh", ("promises", none), ("next", none)])}, f"{by_mode}")


def _room_wish() -> None:
    """R13-THERMOSTAT: the room's row, and the days of presses, through the store's schema and back."""
    def back(until, **figures):
        """What a start reads of a room's wish stored with ``until`` and ``figures``, and of one pair of presses."""
        doc = {"wishes": {"room": {"zone_a": {"until": until, **figures}}}, "feel_days": {"house": {"days": -2, "last": 739630}, "zone_a": {"days": 7, "last": 739630}}}
        held = boost_mod.BoostState()
        boost_mod._adopt_stored(held, json.loads(json.dumps(doc)), NOW)
        wish = held.book.get(wishes_mod.ROOM, "zone_a")
        return wish and (wish.value, wish.turned, wish.until and (wish.until - NOW) / H), held.feel_days

    held = boost_mod.BoostState()
    held.book.put(wishes_mod.Wish(wishes_mod.ROOM, "zone_a", None, NOW + 9 * H, 22.5, 1.5))
    held.feel_days["house"] = (2, 739630)
    doc = boost_mod._store_payload(held)
    at = (NOW + 9 * H).timestamp()
    check("a room's wish is stored with its figure, how far it was turned and its end; the presses as one pair of numbers, and none as nothing",
          lambda: doc["wishes"]["room"] == {"zone_a": {"until": at, "value": 22.5, "turned": 1.5}}
          and doc["feel_days"] == {"house": {"days": 2, "last": 739630}} and "feel_days" not in boost_mod._store_payload(boost_mod.BoostState()))
    got = [back(at, value=22.5, turned=1.5)[0], back(None, value=22.5, turned=1.5)[0], back("nan", value=22.5, turned=1.5)[0], back(at, value=22.5)[0], back(at, turned=1.5)[0]]
    R.check("it comes back with its end or with none; one whose end or a figure is lost does not",
            got == [(22.5, 1.5, 9.0), (22.5, 1.5, None), None, None, None], f"{got}")
    R.check("a pair of presses comes back; one that no press can write does not", back(at)[1] == {"house": (-2, 739630)}, f"{back(at)[1]}")
    row = wishes_mod.KINDS[wishes_mod.ROOM]
    book, wish = wishes_mod.Wishes(), wishes_mod.Wish(wishes_mod.ROOM, "house", None, NOW + H, 22.5, 1.5)
    waits = [book.waits_for(wish, NOW, {word: ("space",)}) for word in ("off", "pause", "away", "pump_mode")]
    book.put(wishes_mod.Wish("block", "dhw", NOW, NOW + H))
    R.check("it waits for off, a pause and away, not for the pump's own mode nor for a hot-water block; its end asks for a cycle and owes no plan of its own",
            waits == ["off", "pause", "away", None] and book.waits_for(wish, NOW, {}) is None and row.lies_on == wishes_mod.ON_PLAN and row.mode is None, f"{waits}")


def main() -> int:
    for section in (_length_and_extension, _clock_step, _interval_boosted, _persistence,
                    _attributes, _set_boost_service, _one_helper, _tail,
                    _block_panel_service, _block_persistence, _disinfection_store_max, _wish_record, _room_wish):
        try:
            section()
        except Exception as exc:  # noqa: BLE001 - a section that raises is red, the rest still run
            R.check(f"{section.__name__} runs", False, f"{type(exc).__name__}: {exc}")
    return R.close("BOOST DURATION CHECKS")


if __name__ == "__main__":
    raise SystemExit(main())
