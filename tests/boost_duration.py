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
import sys
from datetime import datetime, timedelta, timezone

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


def main() -> int:
    for section in (_length_and_extension, _clock_step, _interval_boosted, _persistence,
                    _attributes, _set_boost_service, _one_helper, _tail,
                    _block_panel_service, _block_persistence, _disinfection_store_max):
        try:
            section()
        except Exception as exc:  # noqa: BLE001 - a section that raises is red, the rest still run
            R.check(f"{section.__name__} runs", False, f"{type(exc).__name__}: {exc}")
    return R.close("BOOST DURATION CHECKS")


if __name__ == "__main__":
    raise SystemExit(main())
