# The least draw any feedback on the target can reach in a run without stopping the compressor, on m4_runs.py's pump.
# At every 6 s the target is the lowest the controller does not stop on: its water less its stop margin, never under the
# lowest heating write (the gate plus one entity step), at its lowest draw the water itself. It knows the margin, the
# model and the water with no delay, which no loop does; before the start it writes the lowest heating write that starts.
# Metric: per run mean kW, starts with the pause before, starts inside. With no --against it prints the bound alone.
# Command (repository root), arguments as m4_runs.py's:
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_floor.py --set 4x1 --against main1.json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_runs as runs  # noqa: E402

arms, m4 = runs.arms, runs.m4
STEP, Ideal = m4.ENTITY_STEP, runs.Ideal


class Floor(Ideal):
    def _sub(self, dt):
        if self.PLAN[min(int(self.t + 1e-6), len(self.PLAN) - 1)]:
            lowest, cv = max(20.0, arms.BASE["entity_min"]) + STEP[0], self.cv()
            under = -1e-6 if self.s <= m4.F_KW + 1e-9 else self.STOP_MARGIN - 1e-6
            self.sp = max(lowest, cv - under) if self.run else max(lowest, cv + self.h + 1e-6)
        return super(Ideal, self)._sub(dt)


plain = runs.series
if "ENTITY_MIN" in os.environ:
    arms.BASE["entity_min"] = int(os.environ["ENTITY_MIN"])
runs.Ideal = Floor
runs.series = lambda pump, unit, cell, off=False, ideal=False, booked=None: plain(pump, unit, cell, off, True, booked)
if __name__ == "__main__":
    sys.exit(runs.main())
