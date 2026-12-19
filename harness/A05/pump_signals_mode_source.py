#!/usr/bin/env python3
"""A05 D5 harness: PumpSignals.mode_source's comment lists its values as MODE_SOURCE_LIVE,
MODE_SOURCE_LAST_GOOD or MODE_SOURCE_ABSENT; drive pump_signals.read and collect what it returns.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
Key: ``mode_source`` on the PumpSignals pump_signals.read RETURNS, for five mode readings through a
stub InputReader (fresh known word; fresh unknown word -> problem unknown_value; stale with a recent
last-good mode; stale with an expired last-good mode; no entity configured). undocumented = values
returned that the comment's :data: list does not name.
Null control: the field comment of ``freeze_reason``'s source list, FREEZE_* "in the order they are
tested": offline before fault before cooling -- a reading with online False and fault True and a
cooling mode returns pump_offline.
"""
import argparse, os, re, sys
from types import SimpleNamespace as NS
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root); sys.path.insert(0, os.path.join(root, "tests/hastub")); sys.path.insert(0, root)
from custom_components.heatpump_optimizer import pump_mode, pump_signals as ps
from custom_components.heatpump_optimizer.const import CONF_HEAT_PUMP_MODE_ENTITY, CONF_HEAT_PUMP_ONLINE_ENTITY, CONF_HEAT_PUMP_FAULT_ENTITY
class Reader:
    def __init__(self, mode=None, problem=None, configured=True, bools=None):
        self.config = {CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode"} if configured else {}
        self._mode, self._problem, self._configured, self._bools = mode, problem, configured, bools or {}
        state = NS(state=mode or "", attributes={}, last_changed=None)
        self.hass = NS(states=NS(get=lambda eid: state if configured else None))
    def read_state(self, key, valid=None):
        if key != CONF_HEAT_PUMP_MODE_ENTITY:
            return NS(ok=False, text=None, problem="not_configured", entity_id=None)
        if not self._configured:
            return NS(ok=False, text=None, problem="not_configured", entity_id=None)
        if self._problem:
            return NS(ok=False, text=self._mode, problem=self._problem, entity_id="select.hp_mode")
        ok = valid(self._mode) if valid else True
        return NS(ok=ok, text=self._mode, problem=None if ok else "unknown_value", entity_id="select.hp_mode")
    def read_bool(self, key):
        if key in self._bools:
            return NS(ok=True, flag=self._bools[key], entity_id="binary_sensor.x")
        return NS(ok=False, flag=None, entity_id=None)
heat = pump_mode.MODES[pump_mode.MODE_HEAT]
cases = [Reader("Heating + DHW"), Reader("gibberish"), Reader(None, "stale"), Reader(None, "stale"), Reader(configured=False)]
kw = [{}, {}, {"last_good": heat, "last_good_age_minutes": 1.0}, {"last_good": heat, "last_good_age_minutes": 1e9}, {}]
got = {ps.read(r, **k).mode_source for r, k in zip(cases, kw)}
src = open(os.path.join(root, "custom_components/heatpump_optimizer/pump_signals.py"), encoding="utf-8").read()
block = src.split("    mode_observed: bool = False\n")[1].split("    mode_source: str")[0]
named = {getattr(ps, n) for n in re.findall(r":data:`(MODE_SOURCE_\w+)`", block)}
null = ps.read(Reader("Cooling", bools={CONF_HEAT_PUMP_ONLINE_ENTITY: False, CONF_HEAT_PUMP_FAULT_ENTITY: True})).freeze_reason
print(f"RESULT sources_returned={len(got)}")
print(f"RESULT sources_named={len(named)}")
print(f"RESULT undocumented={len(got - named)}")
print(f"RESULT null_offline_first={int(null == ps.FREEZE_OFFLINE)}")
print("returned:", sorted(got), "named:", sorted(named))
