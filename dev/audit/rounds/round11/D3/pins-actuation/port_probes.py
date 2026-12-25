#!/usr/bin/env python3
"""R11-D3-PINS-actuation: the D3 wave probes whose anchors moved, ported to the merge base.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D3/pins-actuation/port_probes.py

Seven of the group's 23 probes (D3 wave, a826f55f8c,
dev/audit/rounds/round11/D3/s1/wave/<box>/probes/) no longer run at main: their
methods were rewritten by R11-SEAM-actuation-writes (pump writes through
circulation.command, which needs the switch to exist; the frequency rails; the
valve tail). This driver re-runs each probe's inputs on a live coordinator --
the rigs of tests/guard_pins.py's R11-D3-PINS-actuation block -- and prints one
RESULT line per arm: the unpatched outcome, the outcome with the finding's patch
applied, and whether it moved. The patch is the finding's own line from
guard_pins.json beside this file (re-located at main by its text) or, for the
keys that file does not carry, the literal below; the mutant method is
recompiled from its source in the module's namespace. A `(null)` arm is one the
patch must not move.
"""
from __future__ import annotations

import asyncio
import inspect
import json
import logging
import sys
import textwrap
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import guard_pins as G  # noqa: E402

co = G.coordinator_mod
CLS = co.HeatPumpOptimizerCoordinator
HERE = Path(__file__).resolve().parent
SPEC = {s["name"]: s for s in json.loads((HERE / "guard_pins.json").read_text())}
# The non-findings at this base carry no spec entry: their lines, by text.
SPEC.setdefault("420bcb8597761025", {
    "old": "        target = on_entity_grid(self.hass, entity_id, float(np.clip(target, hz_min, hz_max)))\n",
    "new": "        target = on_entity_grid(self.hass, entity_id, float((target)))\n"})
SPEC.setdefault("466c95cb8978ea1d", {
    "old": "        if not entity_id:\n            _LOGGER.debug(\n                \"smart_write selected but no valve write entity configured\"\n",
    "new": "        if False:\n            _LOGGER.debug(\n                \"smart_write selected but no valve write entity configured\"\n"})
FN = {"20f57d1eea0a5a1d": "_async_drive_pumps", "cd1d099ef87f3ab9": "_async_drive_pumps",
      "473508040d23cc21": "_async_drive_pumps", "ad8a02e5c07428ab": "_async_drive_pumps",
      "e880fd3537006726": "_check_pump_mode_expired", "420bcb8597761025": "_command_frequency",
      "466c95cb8978ea1d": "_command_valve_target"}


def _dedent4(text):
    return "\n".join(line[4:] if line.startswith("    ") else line for line in text.split("\n"))


def mutant(key):
    name = FN[key]
    src = textwrap.dedent(inspect.getsource(getattr(CLS, name)))
    old, new = _dedent4(SPEC[key]["old"]), _dedent4(SPEC[key]["new"])
    assert src.count(old) == 1, (key, src.count(old))
    ns = dict(co.__dict__)
    exec(compile(src.replace(old, new, 1), co.__file__, "exec"), ns)
    return name, ns[name]


def show(key, label, thunk, null=False):
    name, mut = mutant(key)
    base = thunk()
    with mock.patch.object(CLS, name, mut):
        moved = thunk()
    print(f"RESULT {key} {label}{' (null)' if null else ''} baseline={base} mutant={moved} "
          f"moved={int(base != moved)}")


def vvc_tick(dhw_enabled):
    states = {"sensor.indoor": G.FakeState("21.0"), "sensor.outdoor": G.FakeState("5.0"),
              "switch.vvc": G.FakeState("off")}
    coord = G._crp_coord(states, vvc_pump_entity="switch.vvc", dhw_windows="06:00-08:30",
                         dhw_enabled=dhw_enabled, dhw_schedule_enabled=True)
    coord._mode = "auto"
    with mock.patch.object(co.dt_util, "now", lambda: G._ACT_NOON):
        asyncio.run(coord._async_drive_pumps())
    return G._act_calls(coord)


def registry_writes(source, ticks):
    coord = G._crp_coord()
    n = []
    spy = lambda *a, **k: n.append(1)  # noqa: E731
    # the spy reaches a mutant's own namespace copy too: it is read off the method's globals
    with mock.patch.object(co.ir, "async_delete_issue", spy), \
            mock.patch.dict(CLS._check_pump_mode_expired.__globals__, {"_create_issue": spy}):
        coord._pump_signals = G.SimpleNamespace(mode_source=source)
        logging.disable(logging.CRITICAL)
        try:
            for _ in range(ticks):
                coord._check_pump_mode_expired()
        finally:
            logging.disable(logging.NOTSET)
    return len(n)


def freq_written(hz_max):
    from heatpump_optimizer import freq_control
    states = {"number.freq": G.FakeState("45.0", attributes={"min": 20.0, "step": 0.01})}
    coord = G._crp_coord(states, compressor_freq_entity="number.freq", freq_control_mode="control",
                         compressor_freq_max_hz=hz_max)
    coord._mode = "auto"
    coord._plan_is_stale = lambda: False
    coord._freq_map = freq_control.FrequencyMap(
        buckets={d: [0.05, freq_control.FREQ_MIN_SAMPLES] for d in range(freq_control.FREQ_DECILES)})
    coord._commanded_power = lambda: 9.0
    coord._freq_last_write = None

    async def arm(*_a, **_k):
        return True

    with mock.patch.object(co.off_restore, "async_arm", arm):
        asyncio.run(coord._command_frequency())
    return [d["value"] for dom, _svc, d in coord.hass.services.calls if dom == "number"]


def valve(entity):
    """(warnings, service calls) for one smart_write tick with ``entity`` as the write entity."""
    states = {"sensor.indoor": G.FakeState("21.0"), "sensor.outdoor": G.FakeState("5.0")}
    extra = {"mixing_valve_mode": "smart_write"}
    if entity is not None:
        extra["mixing_valve_write_entity"] = entity
        if entity:
            states[entity] = G.FakeState("40", unit="°C")
    coord = G._crp_coord(states, **extra)
    coord._mode = "auto"
    coord._plan_is_stale = lambda: False
    warned = []

    class Count(logging.Handler):
        def emit(self, record):
            if record.levelno >= logging.WARNING:
                warned.append(record.getMessage())

    log = logging.getLogger("custom_components.heatpump_optimizer")
    handler, level = Count(), log.level
    log.addHandler(handler)
    log.setLevel(logging.DEBUG)

    async def arm(*_a, **_k):
        return True

    try:
        with mock.patch.object(co.off_restore, "async_arm", arm):
            asyncio.run(coord._command_valve_target())
    finally:
        log.removeHandler(handler)
        log.setLevel(level)
    return len(warned), len(coord.hass.services.calls)


def main():
    tick, on47, off = G._act_space_tick, G._ACT_ON_4_7, G._ACT_OFF
    show("20f57d1eea0a5a1d", "dhw_disabled_noon", lambda: vvc_tick(False))
    show("20f57d1eea0a5a1d", "dhw_enabled_noon", lambda: vvc_tick(True), null=True)
    for key in ("cd1d099ef87f3ab9", "473508040d23cc21"):
        show(key, "on_4_7_at_1.25h", lambda: tick(on47, 1.25))
        show(key, "on_4_7_at_1.5h", lambda: tick(on47, 1.5))
        show(key, "on_4_7_at_0.1h", lambda: tick(on47, 0.1), null=True)
        show(key, "off_all_at_1.25h", lambda: tick(off, 1.25), null=True)
    show("ad8a02e5c07428ab", "upper_cold_room_warm", lambda: tick(off, 1.25, two_zone=True, upper=15.0))
    show("ad8a02e5c07428ab", "lower_cold_room_warm", lambda: tick(off, 1.25, two_zone=True, lower=15.0))
    show("ad8a02e5c07428ab", "zones_warm", lambda: tick(off, 1.25, two_zone=True), null=True)
    show("ad8a02e5c07428ab", "room_cold", lambda: tick(off, 1.25, two_zone=True, room=15.0), null=True)
    expired = co.pump_signals.MODE_SOURCE_EXPIRED
    show("e880fd3537006726", "steady_writes_3_ticks", lambda: registry_writes("sensor", 3))
    show("e880fd3537006726", "expired_3_ticks", lambda: registry_writes(expired, 3))
    show("e880fd3537006726", "expired_1_tick", lambda: registry_writes(expired, 1), null=True)
    show("420bcb8597761025", "hz_max_50.06_no_entity_max", lambda: freq_written(50.06))
    show("420bcb8597761025", "hz_max_50.0_no_entity_max", lambda: freq_written(50.0), null=True)
    show("466c95cb8978ea1d", "write_entity_None", lambda: valve(None))
    show("466c95cb8978ea1d", "write_entity_empty", lambda: valve(""))
    show("466c95cb8978ea1d", "write_entity_number.valve", lambda: valve("number.valve"), null=True)


if __name__ == "__main__":
    main()
