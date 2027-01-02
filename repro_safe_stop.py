"""Standalone adversarial reproduction harness for R13-SAFE-STOP.

Run with:
  PYTHONPATH=custom_components:tests:tests/hastub python3 repro_safe_stop.py <label>
"""
from __future__ import annotations

import asyncio
import logging
import sys
import types
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace


def _install_stubs():
    """Load the minimal HA stubs from tests/hastub."""
    import hastub  # noqa: F401
    from homeassistant.util import dt as dt_util
    from homeassistant.core import Context
    return dt_util, Context


class _FakeState:
    def __init__(self, state, attributes=None, last_updated=None, last_changed=None, context=None):
        self.state = str(state)
        self.attributes = dict(attributes or {})
        now = datetime(2027, 1, 2, 12, 0, tzinfo=timezone.utc)
        self.last_updated = last_updated or now
        self.last_changed = last_changed or self.last_updated
        self.context = context


class _FakeStates:
    def __init__(self):
        self._data = {}

    def get(self, eid):
        return self._data.get(eid)

    def set(self, eid, st):
        self._data[eid] = st


class _FakeServices:
    def __init__(self, hook=None):
        self.calls = []
        self.hook = hook

    async def async_call(self, domain, service, data, blocking=False, context=None):
        self.calls.append((domain, service, dict(data)))
        if self.hook is not None:
            return await self.hook(domain, service, data, context)
        return None


class _FakeStore:
    def __init__(self, *_args, **_kwargs):
        self.data = None

    async def async_load(self):
        return self.data

    async def async_save(self, data):
        import copy
        self.data = copy.deepcopy(data)

    async def async_remove(self):
        self.data = None


class _FakeHass:
    def __init__(self, hook=None):
        self.states = _FakeStates()
        self.services = _FakeServices(hook)
        self.state_listeners = []
        self.shutdown_jobs = []
        self.data = {}
        self.config = SimpleNamespace(components=set())

    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)

    def async_add_shutdown_job(self, job):
        self.shutdown_jobs.append(job)
        return lambda: None

    def async_track(self, entity_ids, action):
        pair = (set(entity_ids), action)
        self.state_listeners.append(pair)
        def _unsub():
            if pair in self.state_listeners:
                self.state_listeners.remove(pair)
        return _unsub

    async def emit_state(self, eid, val, *, context=None, at=None):
        old = self.states.get(eid)
        st = _FakeState(val, last_updated=at, last_changed=at, context=context)
        self.states.set(eid, st)
        ev = SimpleNamespace(data={"entity_id": eid, "old_state": old, "new_state": st})
        for ids, action in list(self.state_listeners):
            if eid in ids:
                res = action(ev)
                if asyncio.iscoroutine(res):
                    await res
        for _ in range(5):
            await asyncio.sleep(0)


class _FakeEntry:
    def __init__(self, entry_id, data, options=None):
        self.entry_id = entry_id
        self.data = dict(data)
        self.options = dict(options or {})
        self.runtime_data = None
        self._unsubs = []

    def async_on_unload(self, fn):
        self._unsubs.append(fn)

    def async_create_task(self, hass, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)


class _FakeClock:
    def __init__(self, t):
        self.t = t

    def now(self):
        return self.t

    def utcnow(self):
        return self.t.astimezone(timezone.utc)

    def freeze(self, t):
        self.t = t


class _FakeCoord:
    def __init__(self, hass, entry):
        self.hass = hass
        self.entry = entry

    def arbiter_inputs(self):
        return SimpleNamespace(hass=self.hass, entry=self.entry, config=dict(self.entry.data))


async def _run_head_checks(label):
    from homeassistant.core import Context
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import off_restore, power_switch, setup_check, config_flow, const, arbiter_record
    from heatpump_optimizer import pump_arbiter  # noqa: F401  # registers SUPPLY restorer
    from heatpump_optimizer.store import QuarantiningStore  # noqa: F401

    # Patch store & listener helpers cleanly for isolated in-memory runs
    orig_store = off_restore._store
    orig_track = off_restore.async_track_state_change_event
    orig_reg = off_restore._registry_id
    orig_dt_now = dt_util.now
    orig_dt_utcnow = dt_util.utcnow
    t0 = datetime(2027, 1, 2, 12, 0, tzinfo=timezone.utc)
    clock = _FakeClock(t0)
    dt_util.now = clock.now
    dt_util.utcnow = clock.utcnow
    stores = {}

    def _get_store(hass, entry_id):
        key = (id(hass), entry_id)
        if key not in stores:
            stores[key] = _FakeStore()
        return stores[key]

    off_restore._store = _get_store
    off_restore.async_track_state_change_event = lambda hass, eids, cb: hass.async_track(eids, cb)
    off_restore._registry_id = lambda hass, eid: f"reg_{eid}"

    try:
        def _mk(entry_id, cfg, hook=None):
            hass = _FakeHass(hook)
            entry = _FakeEntry(entry_id, cfg)
            coord = _FakeCoord(hass, entry)
            arb_st = arbiter_record.ArbiterState()
            pump_arbiter._STATES[coord] = arb_st
            entry.runtime_data = coord
            return hass, entry, coord, arb_st

        sw = "switch.hp"
        cfg_base = {"heat_pump_switch_entity": sw, "heat_pump_switch_return_minutes": 120}

        # --- F1a: Own switch_supply(True) at t=120 falsely proves came=True on a switch with NO timer!
        async def _hook_sync_flip_factory(hass_box):
            async def _hook(domain, service, data, context):
                if data.get("entity_id") == sw and service in ("turn_on", "turn_off"):
                    await hass_box[0].emit_state(
                        sw, "on" if service == "turn_on" else "off",
                        context=Context(user_id=None), at=clock.now(),
                    )
            return _hook

        hbox = []
        hass, entry, coord, arb_st = _mk("f1a", cfg_base, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t0 + timedelta(minutes=120))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, True, "plan")
        timer_f1a = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F1a] own turn_on at 120m -> came={timer_f1a.get('came')} came_min={timer_f1a.get('came_min')} came_back={power_switch.came_back(entry, cfg_base, clock.now())}")

        # --- F1b: Two normal 40m pauses ended by own switch_supply(True) -> false other_twice=True repair!
        hbox = []
        hass, entry, coord, arb_st = _mk("f1b", cfg_base, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        for p in range(2):
            base_t = t0 + timedelta(minutes=100 * p)
            clock.freeze(base_t)
            await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
            clock.freeze(base_t + timedelta(minutes=40))
            await power_switch.switch_supply(hass, entry, cfg_base, sw, True, "plan")
        timer_f1b = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F1b] two own 40m turn_ons -> other_min={timer_f1b.get('other_min')} other_twice={timer_f1b.get('other_twice')}")

        # --- F1c: Proven working relay with repeats at 30,60,90; own turn_on at 120m (twice) -> false other_twice=True!
        hbox = []
        hass, entry, coord, arb_st = _mk("f1c", cfg_base, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        off_restore.consumer_state(entry, power_switch.SUPPLY)["timer"] = {
            "entity": sw, "minutes": 120, "came": True, "came_at": t0.isoformat(), "at": t0.isoformat(), "came_min": 120,
        }
        for p in range(2):
            base_t = t0 + timedelta(minutes=200 * p)
            clock.freeze(base_t)
            await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
            for rep in (30, 60, 90):
                clock.freeze(base_t + timedelta(minutes=rep))
                await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
            clock.freeze(base_t + timedelta(minutes=120))
            await power_switch.switch_supply(hass, entry, cfg_base, sw, True, "plan")
        timer_f1c = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F1c] proven relay, two 120m pauses w/ repeats + own turn_on -> other_min={timer_f1c.get('other_min')} other_twice={timer_f1c.get('other_twice')}")

        # --- F2a & F2b: bare_retry landing when switch already flipped off passes repeat=True on initial off!
        ctl = {"raise_off": True}
        async def _hook_f2(domain, service, data, context):
            if data.get("entity_id") == sw and service == "turn_off":
                if ctl["raise_off"]:
                    raise RuntimeError("timeout after relay flipped")
                hass.states.set(sw, _FakeState("off", last_updated=clock.now(), context=Context(user_id=None)))
        hass, entry, coord, arb_st = _mk("f2a", cfg_base, _hook_f2)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        # Relay flipped off late despite exception
        ctl["raise_off"] = False
        await hass.emit_state(sw, "off", context=Context(user_id=None), at=t0 + timedelta(seconds=5))
        clock.freeze(t0 + timedelta(minutes=1))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        rep_after_init = power_switch._state(entry).repeats
        # Relay returns on its own at N=120 (first off ever, 0 repeats sent!)
        clock.freeze(t0 + timedelta(minutes=121))
        await hass.emit_state(sw, "on", context=Context(user_id=None), at=clock.now())
        t_f2a = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F2a] bare_retry late-off -> repeats={rep_after_init}, return at N -> repeat_failed={t_f2a.get('repeat_failed')} came={t_f2a.get('came')}")

        # F2b: same, relay does NOT return at N+5 -> held_past=True instead of not_back=True!
        ctl["raise_off"] = True
        hass, entry, coord, arb_st = _mk("f2b", cfg_base, _hook_f2)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        ctl["raise_off"] = False
        await hass.emit_state(sw, "off", context=Context(user_id=None), at=t0 + timedelta(seconds=5))
        clock.freeze(t0 + timedelta(minutes=1))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t0 + timedelta(minutes=127))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        t_f2b = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F2b] bare_retry late-off, no return at N+6 -> held_past={t_f2b.get('held_past')} not_back={t_f2b.get('not_back')}")

        # --- F3: Unproven relay with NO timer gets held_past=True at N+7 after post-window repeat!
        hbox = []
        hass, entry, coord, arb_st = _mk("f3", cfg_base, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t0 + timedelta(minutes=126))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t0 + timedelta(minutes=127))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        t_f3 = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F3] unproven no-timer relay at 126m+127m -> not_back={t_f3.get('not_back')} held_past={t_f3.get('held_past')}")

        # --- F4a & F4b & F4c: 60-day expiry deadlocks _mark_elapsed forever; other_min never expires
        hbox = []
        hass, entry, coord, arb_st = _mk("f4", cfg_base, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        off_restore.consumer_state(entry, power_switch.SUPPLY)["timer"] = {
            "entity": sw, "minutes": 120, "came": True, "came_at": t0.isoformat(), "at": t0.isoformat(),
            "came_min": 120, "held_past": True, "held_at": t0.isoformat(),
        }
        t61 = t0 + timedelta(days=61)
        clock.freeze(t61)
        before_f4a = power_switch.proof_status(entry, cfg_base, t61)["held_past"]
        # Re-prove came_at on day 61, repeat past N+5
        off_restore.consumer_state(entry, power_switch.SUPPLY)["timer"]["came_at"] = t61.isoformat()
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        for m in (30, 60, 90, 126):
            clock.freeze(t61 + timedelta(minutes=m))
            await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        after_f4a = power_switch.proof_status(entry, cfg_base, clock.now())["held_past"]
        print(f"[F4a] day 61 held_past: before={before_f4a} after_full_repeat={after_f4a} stored_held_at={off_restore.consumer_state(entry, power_switch.SUPPLY)['timer']['held_at']}")

        # F4b: not_back expired on day 61, never refreshes
        hbox = []
        hass, entry, coord, arb_st = _mk("f4b", cfg_base, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        off_restore.consumer_state(entry, power_switch.SUPPLY)["timer"] = {
            "entity": sw, "minutes": 120, "not_back": True, "fail_at": t0.isoformat(), "at": t0.isoformat(),
        }
        clock.freeze(t61)
        before_f4b = power_switch.proof_status(entry, cfg_base, t61)["not_back"]
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t61 + timedelta(minutes=126))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        after_f4b = power_switch.proof_status(entry, cfg_base, clock.now())["not_back"]
        print(f"[F4b] day 61 not_back: before={before_f4b} after_N+6={after_f4b} stored_fail_at={off_restore.consumer_state(entry, power_switch.SUPPLY)['timer']['fail_at']}")

        # F4c: other_min from day 0 + second push on day 300 -> other_twice=True!
        hbox = []
        hass, entry, coord, arb_st = _mk("f4c", cfg_base, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t0 + timedelta(minutes=40))
        await hass.emit_state(sw, "on", context=Context(user_id=None), at=clock.now())
        t300 = t0 + timedelta(days=300)
        clock.freeze(t300)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t300 + timedelta(minutes=40))
        await hass.emit_state(sw, "on", context=Context(user_id=None), at=clock.now())
        t_f4c = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F4c] pushes 300 days apart -> other_twice={t_f4c.get('other_twice')} other_min={t_f4c.get('other_min')}")

        # --- F5: Restart drops st.repeats / st.pause_start -> repeat_failed missed
        cfg_60 = {"heat_pump_switch_entity": sw, "heat_pump_switch_return_minutes": 60}
        hbox = []
        hass, entry, coord, arb_st = _mk("f5", cfg_60, await _hook_sync_flip_factory(hbox))
        hbox.append(hass)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_60)
        off_restore.consumer_state(entry, power_switch.SUPPLY)["timer"] = {
            "entity": sw, "minutes": 60, "came": True, "came_at": t0.isoformat(), "at": t0.isoformat(), "came_min": 60,
        }
        await power_switch.switch_supply(hass, entry, cfg_60, sw, False, "plan")
        for m in (15, 30, 45):
            clock.freeze(t0 + timedelta(minutes=m))
            await power_switch.switch_supply(hass, entry, cfg_60, sw, False, "plan")
        # Simulate restart: clear in-memory _STATE and reload _RECORDS from persisted store
        saved_store = stores[(id(hass), "f5")]
        power_switch._STATE.pop(entry, None)
        off_restore._RECORDS.pop(entry, None)
        hass2, entry2, coord2, _ = _mk("f5", cfg_60)
        stores[(id(hass2), "f5")] = saved_store
        hass2.states.set(sw, _FakeState("off", last_updated=t0 + timedelta(minutes=45), context=Context(user_id=None)))
        await off_restore.async_setup(hass2, entry2, cfg_60)
        clock.freeze(t0 + timedelta(minutes=60))
        await hass2.emit_state(sw, "on", context=Context(user_id=None), at=clock.now())
        t_f5 = off_restore.consumer_state(entry2, power_switch.SUPPLY).get("timer", {})
        print(f"[F5] restart at 50m, relay ignores repeats & returns at 60m -> repeat_failed={t_f5.get('repeat_failed')} other_min={t_f5.get('other_min')}")

        # --- F6: config_flow shows return_minutes for input_boolean/climate while limit() returns None
        row = [r for r in config_flow._OPTION_FIELDS if r.key == const.CONF_HEAT_PUMP_SWITCH_RETURN_MINUTES][0]
        for eid in ("switch.hp", "input_boolean.hp", "climate.hp"):
            shown = row.when({const.CONF_HEAT_PUMP_SWITCH_ENTITY: eid})
            lim = power_switch.limit({const.CONF_HEAT_PUMP_SWITCH_ENTITY: eid, const.CONF_HEAT_PUMP_SWITCH_RETURN_MINUTES: 120})
            print(f"[F6] entity={eid}: cf_shown={shown} limit={lim}")

        # --- F7: _still_off behavior across domains
        for eid, stval in (("switch.hp", "on"), ("switch.hp", "off"), ("switch.hp", "unavailable"),
                           ("input_boolean.hp", "on"), ("climate.hp", "heat"), ("climate.hp", "off"), ("number.x", "5")):
            h = _FakeHass()
            h.states.set(eid, _FakeState(stval))
            print(f"[F7] _still_off({eid}, {stval!r})={off_restore._still_off(h, eid)}")

        # --- F8: setup_check verdict.key for pump_arbiter_supply mutates when another device's lend_ok changes
        d_sw = setup_check.StopDevice("pump_arbiter_supply", sw, "switch", minutes=120, not_back=True)
        d_sp1 = setup_check.StopDevice("pump_arbiter_space", "number.s", "lent", minutes=120, lend_ok=True, heats_rooms=True)
        d_sp2 = setup_check.StopDevice("pump_arbiter_space", "number.s", "lent", minutes=120, lend_ok=False, heats_rooms=True)
        v1 = [v for v in setup_check.review(setup_check.Evidence(c={}, entity={"pump_arbiter_supply": sw, "pump_arbiter_space": "number.s"}, stop_devices=(d_sw, d_sp1))) if v.roles == ("pump_arbiter_supply",)][0]
        v2 = [v for v in setup_check.review(setup_check.Evidence(c={}, entity={"pump_arbiter_supply": sw, "pump_arbiter_space": "number.s"}, stop_devices=(d_sw, d_sp2))) if v.roles == ("pump_arbiter_supply",)][0]
        print(f"[F8] supply key lend_ok=True -> {v1.key}, lend_ok=False -> {v2.key}, changed={v1.key != v2.key}")

        # --- F9a: repeat_failed=True still yields came_back=True (keeps repeating!)
        hass, entry, coord, arb_st = _mk("f9a", cfg_base)
        await off_restore.async_setup(hass, entry, cfg_base)
        off_restore.consumer_state(entry, power_switch.SUPPLY)["timer"] = {
            "entity": sw, "minutes": 120, "came": True, "came_at": t0.isoformat(), "at": t0.isoformat(),
            "came_min": 120, "repeat_failed": True, "fail_at": t0.isoformat(),
        }
        print(f"[F9a] repeat_failed=True with fresh came_at -> came_back={power_switch.came_back(entry, cfg_base, t0 + timedelta(days=1))}")

        # --- F9b: async_restore(..., TIMED, at_stop=True) restores unrelated held.left entry (e.g. heat_curve)
        called = []
        async def _hook_f9b(domain, service, data, context):
            called.append((domain, service, dict(data)))
        hass, entry, coord, arb_st = _mk("f9b", {**cfg_base, "heat_curve_entity": "number.hc"}, _hook_f9b)
        await off_restore.async_setup(hass, entry, {**cfg_base, "heat_curve_entity": "number.hc"})
        held_or = await off_restore._armed_record(hass, entry)
        held_or.left.append(("heat_curve", off_restore.Hold("number.old_hc", 0.0, True)))
        hass.states.set("number.old_hc", _FakeState("2.0", attributes={"min": -5, "max": 5, "step": 0.5}))
        held_or.closing = True
        sent_f9b = await off_restore.async_restore(hass, entry, {**cfg_base, "heat_curve_entity": "number.hc"}, off_restore.TIMED, at_stop=True)
        print(f"[F9b] async_restore(TIMED, at_stop=True) w/ heat_curve in left -> left_after={len(held_or.left)} called={called} sent={sent_f9b}")

        # --- F1d: switch_supply(True) raises before clearing hold.last_off, then relay reports on -> came_on fires!
        async def _hook_raise_on(domain, service, data, context):
            if data.get("entity_id") == sw and service == "turn_on":
                raise RuntimeError("reply dropped")
            if data.get("entity_id") == sw and service == "turn_off":
                await hass.emit_state(sw, "off", context=Context(user_id=None), at=clock.now())
        hass, entry, coord, arb_st = _mk("f1d", cfg_base, _hook_raise_on)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        clock.freeze(t0 + timedelta(minutes=120))
        await power_switch.switch_supply(hass, entry, cfg_base, sw, True, "plan")
        # Relay executed turn_on despite raised reply
        await hass.emit_state(sw, "on", context=Context(user_id=None), at=clock.now())
        t_f1d = off_restore.consumer_state(entry, power_switch.SUPPLY).get("timer", {})
        print(f"[F1d] raised turn_on at 120m then state->on -> came={t_f1d.get('came')} came_min={t_f1d.get('came_min')}")

        # --- F5b: st.needs_lend lost across restart after bare_retry off -> next renewal does NOT lend!
        cfg_ctl = {
            **cfg_base, "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
            "space_setpoint_entity": "number.water_set",
        }
        ctl_5b = {"raise_off": True}
        async def _hook_5b(domain, service, data, context):
            if data.get("entity_id") == sw and service == "turn_off":
                if ctl_5b["raise_off"]:
                    raise RuntimeError("relay busy")
                hass.states.set(sw, _FakeState("off", last_updated=clock.now(), context=Context(user_id=None)))
        hass, entry, coord, arb_st = _mk("f5b", cfg_ctl, _hook_5b)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        hass.states.set("select.pump_mode", _FakeState("Heating + DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        hass.states.set("number.water_set", _FakeState("45", attributes={"unit_of_measurement": "°C", "min": 20, "max": 60, "step": 1}))
        await off_restore.async_setup(hass, entry, cfg_ctl)
        off_restore.consumer_state(entry, power_switch.SUPPLY)["timer"] = {
            "entity": sw, "minutes": 120, "came": True, "came_at": t0.isoformat(), "at": t0.isoformat(), "came_min": 120,
        }
        await off_restore.async_arm(hass, entry, cfg_ctl, "pump_arbiter_mode")
        await off_restore.landed(entry, "pump_arbiter_mode", "DHW")
        hass.states.set("select.pump_mode", _FakeState("DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        await power_switch.switch_supply(hass, entry, cfg_ctl, sw, False, "plan")  # fails -> bare_retry=True
        ctl_5b["raise_off"] = False
        clock.freeze(t0 + timedelta(minutes=5))
        await power_switch.switch_supply(hass, entry, cfg_ctl, sw, False, "plan")  # lands bare -> needs_lend=True
        needs_before = power_switch._state(entry).needs_lend
        saved_5b = stores[(id(hass), "f5b")]
        power_switch._STATE.pop(entry, None)
        off_restore._RECORDS.pop(entry, None)
        hass2, entry2, coord2, _ = _mk("f5b", cfg_ctl, _hook_5b)
        stores[(id(hass2), "f5b")] = saved_5b
        hass2.states.set(sw, _FakeState("off", last_updated=t0 + timedelta(minutes=5), context=Context(user_id=None)))
        hass2.states.set("select.pump_mode", _FakeState("DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        await off_restore.async_setup(hass2, entry2, cfg_ctl)
        hass2.services.calls.clear()
        clock.freeze(t0 + timedelta(minutes=36))
        await power_switch.switch_supply(hass2, entry2, cfg_ctl, sw, False, "plan")
        lent_after_restart = any(d[2].get("entity_id") == "select.pump_mode" for d in hass2.services.calls)
        print(f"[F5b] needs_lend before restart={needs_before}, renewal lent mode after restart={lent_after_restart}, stored_lend={off_restore.consumer_state(entry2, power_switch.SUPPLY).get('lend')}")

        # --- F9c: switch_supply(True) when unavailable leaves st.bare_retry=True for next pause
        ctl_9c = {"raise_off": True}
        async def _hook_9c(domain, service, data, context):
            if data.get("entity_id") == sw and service == "turn_off" and ctl_9c["raise_off"]:
                raise RuntimeError("relay busy")
        hass, entry, coord, arb_st = _mk("f9c", cfg_ctl, _hook_9c)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        hass.states.set("select.pump_mode", _FakeState("Heating + DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        hass.states.set("number.water_set", _FakeState("45", attributes={"unit_of_measurement": "°C", "min": 20, "max": 60, "step": 1}))
        await off_restore.async_setup(hass, entry, cfg_ctl)
        await off_restore.async_arm(hass, entry, cfg_ctl, "pump_arbiter_mode")
        await off_restore.landed(entry, "pump_arbiter_mode", "DHW")
        hass.states.set("select.pump_mode", _FakeState("DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        await power_switch.switch_supply(hass, entry, cfg_ctl, sw, False, "plan")  # sets bare_retry=True
        hass.states.set(sw, _FakeState("unavailable"))
        await power_switch.switch_supply(hass, entry, cfg_ctl, sw, True, "plan")  # returns OWED before _order
        bare_after_on = power_switch._state(entry).bare_retry
        ctl_9c["raise_off"] = False
        hass.states.set(sw, _FakeState("on", last_updated=t0 + timedelta(minutes=10)))
        hass.services.calls.clear()
        await power_switch.switch_supply(hass, entry, cfg_ctl, sw, False, "plan")
        lent_next_pause = any(d[2].get("entity_id") == "select.pump_mode" for d in hass.services.calls)
        print(f"[F9c] bare_retry after unavailable on={bare_after_on}, lent on next pause={lent_next_pause}")

        # --- F9d: circulation_space masks switch QUESTION repair (not_back=True)
        d_sw_nb = setup_check.StopDevice("pump_arbiter_supply", sw, "switch", minutes=120, not_back=True)
        d_circ = setup_check.StopDevice("circulation_space", "switch.circ", "circulation")
        v_masked = [v for v in setup_check.review(setup_check.Evidence(c={}, entity={"pump_arbiter_supply": sw, "circulation_space": "switch.circ"}, stop_devices=(d_sw_nb, d_circ))) if v.roles == ("pump_arbiter_supply",)][0]
        print(f"[F9d] not_back=True with circulation_space -> state={v_masked.state} why={v_masked.why}")

        # --- F10a: _lend_then_order saves lend=True even when _order fails/refuses off
        async def _hook_10a(domain, service, data, context):
            if data.get("entity_id") == sw and service == "turn_off":
                raise RuntimeError("relay rejected off")
        hass, entry, coord, arb_st = _mk("f10a", cfg_ctl, _hook_10a)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        hass.states.set("select.pump_mode", _FakeState("Heating + DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        hass.states.set("number.water_set", _FakeState("45", attributes={"unit_of_measurement": "°C", "min": 20, "max": 60, "step": 1}))
        await off_restore.async_setup(hass, entry, cfg_ctl)
        await off_restore.async_arm(hass, entry, cfg_ctl, "pump_arbiter_mode")
        await off_restore.landed(entry, "pump_arbiter_mode", "DHW")
        hass.states.set("select.pump_mode", _FakeState("DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        sent_10a = await power_switch.switch_supply(hass, entry, cfg_ctl, sw, False, "plan")
        print(f"[F10a] refused off -> sent={sent_10a} stored_lend={off_restore.consumer_state(entry, power_switch.SUPPLY).get('lend')}")

        # --- F10b: async_setup keeps hold armed when relay came on during downtime; later non-person off triggers false not_back
        hass, entry, coord, arb_st = _mk("f10b", cfg_base)
        clock.freeze(t0)
        hass.states.set(sw, _FakeState("on", last_updated=t0 - timedelta(hours=1), context=Context()))
        await off_restore.async_setup(hass, entry, cfg_base)
        await power_switch.switch_supply(hass, entry, cfg_base, sw, False, "plan")
        saved_10b = stores[(id(hass), "f10b")]
        power_switch._STATE.pop(entry, None)
        off_restore._RECORDS.pop(entry, None)
        hass2, entry2, coord2, _ = _mk("f10b", cfg_base)
        stores[(id(hass2), "f10b")] = saved_10b
        # Relay came back on while HA was down
        clock.freeze(t0 + timedelta(hours=3))
        hass2.states.set(sw, _FakeState("on", last_updated=t0 + timedelta(hours=2), context=Context(user_id=None)))
        await off_restore.async_setup(hass2, entry2, cfg_base)
        armed_after_setup = off_restore.armed(entry2, power_switch.SUPPLY)
        # External automation turns switch off 3h after old off
        await hass2.emit_state(sw, "off", context=Context(user_id=None), at=clock.now())
        changed_10b = power_switch._mark_elapsed(entry2, cfg_base, clock.now(), timedelta(minutes=120))
        t_10b = off_restore.consumer_state(entry2, power_switch.SUPPLY).get("timer", {})
        print(f"[F10b] relay on at restart -> armed={armed_after_setup}, non-person off -> mark_elapsed={changed_10b} not_back={t_10b.get('not_back')}")

        # --- F10c: input_boolean.hp with return_minutes=120 -> setup_history emits stop_no_timer
        from heatpump_optimizer import setup_history
        hass, entry, coord, arb_st = _mk("f10c", {"heat_pump_switch_entity": "input_boolean.hp", "heat_pump_switch_return_minutes": 120})
        await off_restore.async_setup(hass, entry, entry.data)
        from heatpump_optimizer.entry_config import EntryConfig
        devs = setup_history._stop_devices(hass, entry, EntryConfig.from_mapping(entry.data))
        vs = [v for v in setup_check.review(setup_check.Evidence(c={}, entity={d.key: d.entity_id for d in devs}, stop_devices=devs)) if v.rule == "home_assistant_stops"]
        print(f"[F10c] input_boolean w/ return_minutes=120 -> verdict={vs[0].state} why={vs[0].why}")

        # --- F10d: off_restore.async_let_go(STOP) on pump_arbiter_mode/space in DHW run WITH input_boolean.hp + return_minutes=120
        hass, entry, coord, arb_st = _mk("f10d", {**cfg_ctl, "heat_pump_switch_entity": "input_boolean.hp"})
        hass.states.set("input_boolean.hp", _FakeState("on"))
        hass.states.set("select.pump_mode", _FakeState("Heating + DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        hass.states.set("number.water_set", _FakeState("45", attributes={"unit_of_measurement": "°C", "min": 20, "max": 60, "step": 1}))
        await off_restore.async_setup(hass, entry, entry.data)
        await off_restore.async_arm(hass, entry, entry.data, "pump_arbiter_mode")
        await off_restore.landed(entry, "pump_arbiter_mode", "DHW")
        hass.states.set("select.pump_mode", _FakeState("DHW", attributes={"options": ["Heating", "Heating + DHW", "DHW"]}))
        hass.services.calls.clear()
        await off_restore.async_let_go(hass, entry, entry.data, off_restore.STOP)
        print(f"[F10d] STOP w/ input_boolean + return_minutes=120 -> calls={hass.services.calls}")

    finally:
        off_restore._store = orig_store
        off_restore.async_track_state_change_event = orig_track
        off_restore._registry_id = orig_reg
        dt_util.now = orig_dt_now
        dt_util.utcnow = orig_dt_utcnow


def _run_base_checks(label):
    from heatpump_optimizer import config_flow, const, off_restore, setup_check
    try:
        import heatpump_optimizer.power_switch  # noqa: F401
        has_ps = True
    except ImportError:
        has_ps = False
    has_ret = hasattr(const, "CONF_HEAT_PUMP_SWITCH_RETURN_MINUTES")
    has_rule = hasattr(setup_check, "home_assistant_stops")
    has_still = hasattr(off_restore, "_still_off")
    has_timed = hasattr(off_restore, "TIMED")
    has_last_off = "last_off" in off_restore.Hold.__dataclass_fields__
    print(f"[BASE] power_switch={has_ps} CONF_HEAT_PUMP_SWITCH_RETURN_MINUTES={has_ret} home_assistant_stops={has_rule} _still_off={has_still} TIMED={has_timed} Hold.last_off={has_last_off}")


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    print(f"=== repro_safe_stop ({label}) ===")
    _install_stubs()
    if label == "base":
        _run_base_checks(label)
    else:
        asyncio.run(_run_head_checks(label))


if __name__ == "__main__":
    main()
