"""A status sensor (heating / idle / defrosting) in a flag slot, over the group's own rig: what each tree refuses.

cwd: a tree. Prints, per slot: intervals, samples the house learner folded, and the refusals the cycle gave by reason.
The pump cycles: heats 2 h, rests 2 h; the word of the status sensor follows it.
"""
import os
import sys
from collections import Counter
from datetime import timedelta

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import fixer_harness as fh  # noqa: E402

from heatpump_optimizer import learning_freeze as lf  # noqa: E402

CASES = {
    "binary sensors (control)": {},
    "online slot = status sensor": {"heat_pump_online_entity": "sensor.status"},
    "fault slot = status sensor": {"heat_pump_fault_entity": "sensor.status"},
    "defrost slot = status sensor": {"heat_pump_defrost_entity": "sensor.status"},
}
ON, OFF, N = int(sys.argv[1]) if len(sys.argv) > 1 else 4, int(sys.argv[2]) if len(sys.argv) > 2 else 4, 192
SLOT = {"heat_pump_online_entity": "offline", "heat_pump_fault_entity": "fault", "heat_pump_defrost_entity": "defrost"}
BASE_SIGNALS = dict(fh.SIGNALS)

for name, cfg in CASES.items():
    fh.SIGNALS.clear()
    fh.SIGNALS.update(BASE_SIGNALS)
    for slot in cfg:  # the entity the slot names now carries the pump's activity word, not a flag
        fh.SIGNALS[SLOT[slot]] = ("sensor.status", "heating", "idle")
    rig = fh.Rig(**cfg)
    sig = next((SLOT[s] for s in cfg), None)
    seen, old = Counter(), rig.co._learning_frozen

    def spy(*keys, sample=lf.Sample.ROOM_AIR, **kw):
        why = old(*keys, sample=sample, **kw)
        if sample in (lf.Sample.ROOM_AIR, getattr(lf.Sample, "STORE", None)):
            seen[(sample.name, why)] += 1
        return why

    rig.co._learning_frozen = spy
    rig.co._learned._ports = __import__("dataclasses").replace(rig.co._learned._ports, frozen=spy)
    for i in range(N):
        rig.cycle()
        start = rig.t
        heats = i % (ON + OFF) < ON
        if sig and (rig.flags[sig] == "heating") != heats:
            rig.flag(sig, heats, start + timedelta(seconds=40))
        rig.interval(None)
    rig.cycle()
    print(f"{name}: {fh.shown(rig.co._learned)} of {N} intervals; asked {dict(sorted((str(k), v) for k, v in seen.items()))}")
