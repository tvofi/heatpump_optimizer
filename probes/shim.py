"""The finder's rig (m3_learner_freeze) with each change delivered to whoever registered for it, on either tree.

Needs m3_learner_freeze.py of the D7/s2 finder (round 13) in finders/s2 beside this file, or on the path.
"""
import os
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "finders", "s2"))
import m3_learner_freeze as M  # noqa: E402


def flag(self, name, on, t):
    sig = M.SIGNALS[name]
    M.dt_mod.freeze(t)
    old = self.co.hass.states.get(sig[0])
    self.flags[name] = ("unavailable" if on else None) if name in ("indoor_unread",) else sig[1] if on else sig[2]
    self.put(t)
    event = types.SimpleNamespace(data={"entity_id": sig[0], "old_state": old, "new_state": self.co.hass.states.get(sig[0])})
    legacy = getattr(self.co, "_on_defrost_event", None)
    if legacy is not None:
        if name in ("defrost",):
            legacy(event)
        return
    for entities, action in getattr(self.co.hass, "state_listeners", ()):
        if sig[0] in entities:
            action(event)


M.Rig.flag = flag
