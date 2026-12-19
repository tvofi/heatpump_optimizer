"""D16 M6 (Restore): each written entity returned to its baseline once, per restore event.

Metric (matrix): per (event, entity), over the service calls that reached
``hass.services.async_call`` from the event through what follows it, the number
of writes carrying the entity's baseline value (``restores``), whether the entity
reads its baseline at the end (``ok``), and the optimizer writes of any other
value after the first restore (``after``). Keyed on the value each call
delivered, applied to the state machine as the device would (tests/plants.py
``_r11ar_settle``); a call to an ``unavailable`` entity is dropped, as Home
Assistant 2026.12 drops it (homeassistant/helpers/service.py:747,
``entity_candidates = [e for e in entity_candidates if e.available]``).

Arms (one RESULT per finding):
  --arm heatcurve_letgo     F1: heat-curve keys (number.offset, the two ECL110 topics)
                            not at neutral 0 after three cycles past the plan's last
                            step (plan stale). Expected 3 (+-0); --perturb (heat_curve and
                            heat_curve_mqtt registered stale=True, in memory) 0.
  --arm unavailable_letgo   F2: entities unavailable during the first let-go cycle, back
                            the next, that end off their baseline and are no longer armed.
                            Expected 3 (+-0); --perturb (a restore to a non-delivering
                            entity fails and stays armed, in memory) 0.
  --arm unavailable_unload  F2: the same at an unload (grace expiry included), then a
                            reload, a control cycle and Off: the compressor frequency's
                            final reading. Expected 45 (baseline 70); --perturb 70.
  --arm disinfection_off    F3: turn_off calls to the owned disinfection switch over a cycle, a
                            step tick and a cycle once the boost is not commanded. Expected 2
                            (once owed); --perturb (a landed write updates the release's reading) 1.
  --null                    the arm with nothing unavailable / the unload event / an unowned
                            switch: 0, 0, 70, 0.

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m6/restore_matrix.py --matrix
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/k3/m6/restore_matrix.py --arm heatcurve_letgo [--perturb|--null]
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: the audit sandbox (Linux, CPython 3).
Instrumented symbols: off_restore.async_cycle/async_restore/_land, off_restore._STALE,
pump_arbiter._write/_release_row, heat_curve.publish, coordinator._apply_action/_async_step_tail,
__init__.async_unload_entry/async_setup_entry/async_remove_entry.
Writes nothing to disk (Home Assistant's storage is the stub's in-memory store).
"""
from __future__ import annotations

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import asyncio  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from contextlib import ExitStack  # noqa: E402
from datetime import timedelta  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
import plants as P  # noqa: E402
from harness import FakeEntry, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import circulation, off_restore, pump_arbiter  # noqa: E402
from heatpump_optimizer.inputs import delivers_to  # noqa: E402
from heatpump_optimizer.log_latch import log_held  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

#: entity -> (baseline it is owed, the write site of the enumerator that writes it)
BASELINE = {
    "select.pump_mode": ("Heating + DHW", "pump_arbiter.py:1647"),
    "number.dhw_set": ("50", "pump_arbiter.py:1647 -> inputs.py:844"),
    "number.water_set": ("45", "pump_arbiter.py:1647 -> inputs.py:844"),
    "switch.hp": ("on", "pump_arbiter.py:1998"),
    "number.freq": ("70", "coordinator.py:10588 (restore inputs.py:844)"),
    "number.valve": ("22", "inputs.py:844"),
    "number.offset": ("0", "inputs.py:844 (heat_curve)"),
    "switch.vvc": ("on", "circulation.py:44"),
    "switch.spc": ("on", "circulation.py:44"),
    "switch.dis": ("off", "coordinator.py:3497"),
    "mqtt:ecl110/displace/set": ("0", "heat_curve.py:256"),
    "mqtt:ecl110/command": ("0", "heat_curve.py:274"),
}
HEAT_CURVE = ("number.offset", "mqtt:ecl110/displace/set", "mqtt:ecl110/command")


def _cfg(duty: str = "control") -> dict:
    return {**P._r11ar_config(duty=duty), "price_source": "entity", "price_entity": "sensor.prices",
            "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw", "space_circulation_pump_entity": "switch.spc"}


def _prices(hass) -> None:
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    rows = [{"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": rows}))


def _value(service: str, data: dict) -> str | None:
    if service == "publish":
        payload = str(data["payload"])
        return str(json.loads(payload)["command"]["displace"]) if payload.startswith("{") else payload
    if service == "select_option":
        return str(data["option"])
    if service in ("set_value", "set_temperature"):
        v = float(data.get("value", data.get("temperature")))
        return str(int(v) if v.is_integer() else v)
    if service in ("turn_on", "turn_off"):
        return "on" if service == "turn_on" else "off"
    return None


def _settle(hass, log: list) -> None:
    """Apply the recorded calls as the device would; a call to an unavailable entity is dropped (HA)."""
    calls = list(hass.services.calls)
    hass.services.calls.clear()
    for _domain, service, data in calls:
        key = P._r11ar_key(data)
        if key not in BASELINE:
            continue
        st = hass.states.get(key)
        if st is not None and not delivers_to(st):
            continue  # Home Assistant filters an unavailable entity out of an entity service call
        log.append((key, _value(service, data or {})))
        if st is not None:
            st.state = _value(service, data or {})


async def _plant(eid: str, duty_after: str | None = None):
    hass = P._r11ar_hass()
    hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
    hass.states.set("switch.spc", FakeState("on"))
    entry = FakeEntry(data=_cfg(), entry_id=eid)
    c = P._r11ar_coord(hass, entry)
    await P._r11ar_drive(c, duties="dd--dd--", idle=True, disinfect=True)
    await circulation.command(hass, entry, c.effective_config, circulation.SPACE, False, "m6 harness")
    _settle(hass, [])
    _prices(hass)
    return hass, entry, c


def _unavail(hass, ents):
    saved = {e: hass.states.get(e).state for e in ents}
    for e in ents:
        hass.states.get(e).state = "unavailable"
    return saved


async def _letgo_cycles(hass, c, log, back=None, minutes=(125, 140, 155)):
    """Cycles past the plan's last step (08:00): the plan (solved at T0) is stale, its step none."""
    for m in minutes:
        if back is not None and m == minutes[1]:
            for e, v in back.items():
                hass.states.get(e).state = v
        dt_util.freeze(P._R11AR_T0 + timedelta(minutes=m))
        c._cut_action()
        c._last_optimization = P._R11AR_T0
        # The cycle's order: the inputs (the disinfection observe among them), the action, the step tail.
        await c._legionella.async_observe(None, P._r11ar_Reader(c.hass, dict(c.entry.data)))
        await c._apply_action()
        await c._async_step_tail()
        _settle(hass, log)


async def _expire(hass):
    for delay, action in list(getattr(hass, "timers", [])):
        if delay == off_restore.UNLOAD_GRACE_S:
            await action(P._R11AR_T0)


async def event(name: str, unavailable=()) -> tuple[list, dict, list]:
    """(writes from the event on, final readings, armed keys) for one restore event."""
    hass, entry, c = await _plant(f"m6_{name}_{time.monotonic_ns()}")
    log: list = []
    back = _unavail(hass, unavailable) if unavailable else None
    if name in ("duty_off", "duty_observe"):
        await ha_unload_entry(integ, hass, entry)
        _settle(hass, log)
        entry.data["pump_duty_mode"] = name.split("_")[1]  # the options save; async_update_options reloads
        await ha_setup_entry(integ, hass, entry)
        _settle(hass, log)
        c2 = entry.runtime_data
        c2._mode = P._R11AR_AUTO
        c2._optimization_result = P._r11ar_plan("dd--dd--")
        for minute, act in ((46, {"heat_pump_on": False, "displace_value": 3.0, "valve_target": 18.0}),
                            (61, {"heat_pump_on": True, "displace_value": 3.0, "valve_target": 18.0})):
            c2._current_action = act
            await P._r11ar_cycle(c2, minute)
            _settle(hass, log)
    elif name == "unload":
        await ha_unload_entry(integ, hass, entry)
        _settle(hass, log)
        await _expire(hass)
        _settle(hass, log)
    elif name == "remove":
        await ha_unload_entry(integ, hass, entry)
        _settle(hass, log)
        await integ.async_remove_entry(hass, entry)
        _settle(hass, log)
    elif name == "baseline":
        await _letgo_cycles(hass, c, log, back)
    if back and name != "baseline":
        for e, v in back.items():
            hass.states.get(e).state = v
    final = {k: hass.states.get(k).state for k in BASELINE}
    return log, final, off_restore.diagnostics(entry)["armed"]


EVENTS = ("duty_off", "duty_observe", "unload", "remove", "baseline")


def matrix() -> None:
    for ev in EVENTS:
        log, final, armed = run(event(ev))
        print(f"# {ev}: armed after {armed}")
        for ent, (base, site) in BASELINE.items():
            writes = [v for k, v in log if k == ent]
            first = writes.index(base) if base in writes else None
            restores = writes.count(base)
            after = 0 if first is None else sum(1 for v in writes[first + 1:] if v != base)
            print(f"RESULT {ev}.{ent}.restores={restores} count  ok={int(final[ent] == base)} "
                  f"after={after} final={final[ent]} baseline={base} site={site} writes={writes}")


def run(coro):
    try:
        return asyncio.run(coro)
    finally:
        dt_util.freeze(None)


def _perturb_delivery(stack: ExitStack, hass_box: list) -> None:
    """In memory: a restore sent to an entity Home Assistant would not deliver to fails and stays armed.

    The one-line production change it stands for: ``_land`` (and ``_write`` on a release) treats
    ``not delivers_to(hass.states.get(entity_id))`` as a failed write.
    """
    real_land, real_write = off_restore._land, pump_arbiter._write

    async def land(entry, held, key, restorer, entity_id, value, reason, write, refusable):
        hass = hass_box[0]
        if "." in entity_id and not delivers_to(hass.states.get(entity_id)):
            write.close()
            log_held(entry, f"off_restore_{key}", True, "Restore of %s skipped: unavailable", entity_id)
            return False
        return await real_land(entry, held, key, restorer, entity_id, value, reason, write, refusable)

    async def write(coord, inp, slot, value, now, command=None, *, release=False, reason="step"):
        entity = pump_arbiter._slot_entity(inp.config, slot)
        if release and entity and value is not None and not delivers_to(inp.hass.states.get(entity)):
            return False
        return await real_write(coord, inp, slot, value, now, command, release=release, reason=reason)

    stack.enter_context(mock.patch.object(off_restore, "_land", land))
    stack.enter_context(mock.patch.object(pump_arbiter, "_write", write))


async def arm_unavailable_unload(unav, perturb_box):
    hass, entry, c = await _plant(f"m6_uu_{time.monotonic_ns()}")
    if perturb_box is not None:
        perturb_box.append(hass)
    log: list = []
    back = _unavail(hass, unav)
    await ha_unload_entry(integ, hass, entry)
    _settle(hass, log)
    await _expire(hass)
    _settle(hass, log)
    for e, v in back.items():
        hass.states.get(e).state = v
    armed_after_unload = off_restore.diagnostics(entry)["armed"]
    await ha_setup_entry(integ, hass, entry)
    _settle(hass, log)
    c2 = entry.runtime_data
    c2._freq_map.recommend = lambda *_a, **_k: 45.0
    c2._freq_last_write = None
    await P._r11ar_drive(c2, duties="dd--dd--", idle=True)
    _settle(hass, log)
    await c2.async_set_mode("off", refresh=False)
    _settle(hass, log)
    return hass.states.get("number.freq").state, armed_after_unload


def _perturb_readback(stack: ExitStack) -> None:
    """In memory: a write the switch read back as landed updates the reading the release judges by.

    Stands for the one-line change in ``DisinfectionSwitch._write``: on a landed write,
    ``self._readings[entity_id] = (want, None)``.
    """
    from heatpump_optimizer.disinfection import DisinfectionSwitch
    real = DisinfectionSwitch._write

    async def write(self, entity_id, service):
        ok = await real(self, entity_id, service)
        if ok:
            self._readings[entity_id] = (service == "turn_on", None)
        return ok
    stack.enter_context(mock.patch.object(DisinfectionSwitch, "_write", write))


async def arm_disinfection_off(owned: bool = True) -> int:
    """The production order: cycle (observe, action, tail), a step tick (tail), cycle -- inside a fresh plan.

    The switch the integration turned on (owned) is released once the boost is not commanded;
    the count is the turn_off calls that reached ``hass.services.async_call``. Null: a switch the
    integration does not own (a program the user started) is never written.
    """
    hass, entry, c = await _plant(f"m6_dis_{time.monotonic_ns()}")
    if not owned:
        c._legionella.disinfect.owned.clear()
    hass.services.calls.clear()
    offs = 0
    for m, tick in ((46, False), (61, True), (76, False)):  # inside the plan, a fresh one: the boost is not commanded
        dt_util.freeze(P._R11AR_T0 + timedelta(minutes=m))
        c._cut_action()
        c._last_optimization = P._R11AR_T0 + timedelta(minutes=m)
        if not tick:
            await c._legionella.async_observe(None, P._r11ar_Reader(hass, dict(entry.data)))
            await c._apply_action()
        await c._async_step_tail(boundary=tick)
        offs += sum(1 for _d, s, d in hass.services.calls if (d or {}).get("entity_id") == "switch.dis" and s == "turn_off")
        _settle(hass, [])
    return offs


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix", action="store_true")
    ap.add_argument("--arm", choices=("heatcurve_letgo", "unavailable_letgo", "unavailable_unload", "disinfection_off"))
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--null", action="store_true")
    a = ap.parse_args()
    t0, w0 = time.process_time(), time.thread_time()
    if a.matrix:
        matrix()
    if a.arm == "heatcurve_letgo":
        with ExitStack() as stack:
            if a.perturb:
                stack.enter_context(mock.patch.dict(off_restore._STALE, {"heat_curve": True, "heat_curve_mqtt": True}))
            log, final, armed = run(event("unload" if a.null else "baseline"))
        bad = [e for e in HEAT_CURVE if final[e] != BASELINE[e][0]]
        print(f"# final {[(e, final[e]) for e in HEAT_CURVE]} armed {armed}")
        print(f"RESULT heatcurve_unrestored{'_null_unload' if a.null else ''}={len(bad)} count  {bad}")
        after = sum(1 for k, v in log if k in HEAT_CURVE and v != BASELINE[k][0])
        print(f"RESULT heatcurve_writes_off_baseline_after_event={after} count")
    if a.arm == "unavailable_letgo":
        unav = () if a.null else ("switch.hp", "number.freq", "number.valve")
        probe = ("switch.hp", "number.freq", "number.valve")
        with ExitStack() as stack:
            box: list = []
            if a.perturb:
                _perturb_delivery(stack, box)
                real_plant = _plant

                async def plant(eid, duty_after=None):
                    out = await real_plant(eid, duty_after)
                    box.append(out[0])
                    return out
                stack.enter_context(mock.patch(f"{__name__}._plant", plant))
            log, final, armed = run(event("baseline", unav))
        keymap = {"switch.hp": "pump_arbiter_supply", "number.freq": "compressor_frequency",
                  "number.valve": "mixing_valve_target"}
        lost = [e for e in probe if final[e] != BASELINE[e][0] and keymap[e] not in armed]
        print(f"# final {[(e, final[e]) for e in probe]} armed {armed}")
        print(f"RESULT unavailable_letgo_lost{'_null' if a.null else ''}={len(lost)} count  {lost}")
    if a.arm == "unavailable_unload":
        unav = () if a.null else ("number.freq", "switch.hp", "select.pump_mode")
        with ExitStack() as stack:
            box = [] if a.perturb else None
            if a.perturb:
                _perturb_delivery(stack, box)
            freq, armed = run(arm_unavailable_unload(unav, box))
        print(f"# armed after the unload and the window's expiry: {armed}")
        print(f"RESULT unavailable_unload_freq_after_off{'_null' if a.null else ''}={freq} Hz  baseline=70")
        print(f"RESULT unavailable_unload_armed_after_unload={len(armed)} count")
    if a.arm == "disinfection_off":
        with ExitStack() as stack:
            if a.perturb:
                _perturb_readback(stack)
            offs = run(arm_disinfection_off(owned=not a.null))
        print(f"RESULT disinfection_off_writes{'_null' if a.null else ''}={offs} count  expected_once=1")
    cpu, thr = time.process_time() - t0, time.thread_time() - w0
    print(f"RESULT thread_factor={cpu / thr if thr else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            print("RESULT swapins=" + next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0"))
    except OSError:
        print("RESULT swapins=0")


if __name__ == "__main__":
    main()
