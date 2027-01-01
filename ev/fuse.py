"""The quiet probe with a main fuse: a charge entered at 17:14, then a house load the next plan must make room for."""
import sys
sys.path[:0] = ["../rv"]
from unittest import mock
import quiet as Q
from harness import FakeState
from plants import _r9f13_inline
from heatpump_optimizer import coordinator as cm


def load(kw):
    async def act(c, now):
        c.hass.states.set("sensor.house", FakeState(str(kw), unit="kW"))
        await c._update_current_state()
        with mock.patch.object(cm, "_await_optimize", _r9f13_inline):
            await c.async_run_optimization()
        p = c._optimization_result
        caps = c._pipeline.hub.result
        print("  plan after the load", kw, "kW:", [(round(float(a), 2), round(float(b), 2)) for a, b in zip(p.power_schedule[:3], p.dhw_power_schedule[:3])], getattr(caps, "power_caps", None))
    return act


fuse = {"fuse_guard_enabled": True, "main_fuse_amperes": 25, "main_fuse_phases": 1, "house_power_entity": "sensor.house", "dhw_windows": "15:00-17:15"}
for kw in (0.3, 5.7):
    Q.go(f"fuse 25 A, house {kw} kW", fuse, 14, act=(15, load(kw)))
