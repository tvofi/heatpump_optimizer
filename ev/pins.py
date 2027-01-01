"""The quiet probe with a person's own hand-set plan: hot water on to 17:15, both off after; and no off order as the null."""
import sys
sys.path[:0] = ["../rv"]
import quiet as Q
from datetime import timedelta
from heatpump_optimizer import coordinator as cm, manual_plan as mp

five = Q.five
real = cm.HeatPumpOptimizerCoordinator._update_current_state


def pinned(slots):
    async def update(self, *a, **k):
        if slots is not None:
            self._manual_override = mp.ManualOverride(space_slots=[], dhw_slots=slots, expires_at=five + timedelta(hours=4))
        return await real(self, *a, **k)
    return update


for name, slots in (("hand-set: hot water 17:00-17:15, then off", [(five, five + timedelta(minutes=15))]),
                    ("hand-set null: hot water 17:00-17:30", [(five, five + timedelta(minutes=30))])):
    cm.HeatPumpOptimizerCoordinator._update_current_state = pinned(slots)
    for at in (5, 10, 14):
        Q.go(name, {"dhw_schedule_enabled": False}, at, tank=49.0)
