"""V2 independent harness for D16-k3-3 (heat-curve W3 latch release).

Metric (mine): over a 24 h day of 30-minute publishes of one constant plan displace (the
comfort-mode shape: displace = min(4, max), the same integer every publish), with a device that
silently drops writes (offset kind) or raises (persistent kind) for the first OUTAGE_H hours and
then applies every write, the number of hours AFTER the outage ends during which the entity's
reading differs from the displace target the coordinator handed the arm (the oracle is the
integer passed to heat_curve.publish, not the arm's own record), plus set_value calls after the
outage. A restart (new coordinator, same store) is appended for the persistent kind.

Clock: a virtual clock patched into heat_curve.time.monotonic and dt_util.utcnow, so the
production grace/dwell code sees real elapsed time (no editing of the arm's record).

Run from the worktree root: PYTHONPATH=tests/hastub python3 <this file> [--outage-h N]
Perturbation (mine): temporary production edit removing the W3 give-up (see report).
"""
import os
import sys
import asyncio
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import heat_curve  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

OUTAGE_H = float(sys.argv[sys.argv.index("--outage-h") + 1]) if "--outage-h" in sys.argv else 2.0
ENT = "number.curve"
T0 = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)


class Clock:
    def __init__(self):
        self.s = 0.0

    def mono(self):
        return 1000.0 + self.s

    def utc(self):
        return T0 + timedelta(seconds=self.s)


CLK = Clock()


class _T:  # shim for heat_curve.time
    monotonic = staticmethod(lambda: CLK.mono())


def device(hass, unit, attrs, mode):
    """set_value: during the outage drop (mode 'drop') or raise (mode 'raise'); after, apply."""
    async def _set(call):
        if CLK.s < OUTAGE_H * 3600:
            if mode == "raise":
                raise RuntimeError("device timeout")
            return
        hass.states.set(call.data["entity_id"], FakeState(str(call.data["value"]), unit=unit, attributes=dict(attrs)))
    hass.services.async_register("number", "set_value", _set)


def n_sets(hass, after_s=None):
    return sum(1 for _d, s, _x in hass.services.calls if s == "set_value")


def run_day(coord, hass, target_of, hours=24.0, step_s=1800.0, start_s=0.0):
    """Publish every step_s; return hours (after outage) the reading != target, and calls after outage."""
    mismatch_h, calls_after = 0.0, 0
    CLK.s = start_s
    end = start_s + hours * 3600
    while CLK.s < end:
        before = n_sets(hass)
        tgt = target_of(coord)
        asyncio.run(coord.async_publish_ecl110_command(float(coord._disp), True))
        made = n_sets(hass) - before
        if CLK.s >= OUTAGE_H * 3600:
            calls_after += made
            if abs(float(hass.states.get(ENT).state) - tgt) > 0.25:
                mismatch_h += step_s / 3600.0
        CLK.s += step_s
    return mismatch_h, calls_after


def coord_for(hass, entry_id, **extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_curve_displace_entity": ENT, **extra}
    c = Coord(hass, FakeEntry(data=cfg, entry_id=entry_id))
    c._disp = 2  # the constant plan displace (integer K)
    return c


def main():
    with mock.patch.object(heat_curve, "time", _T), mock.patch.object(dt_util, "utcnow", CLK.utc):
        # offset kind: entity zero-neutral, plan target 2 K
        attrs = {"step": 0.5, "min": -10.0, "max": 10.0}
        h1 = FakeHass({ENT: FakeState("0", unit="K", attributes=attrs)})
        device(h1, "K", attrs, "drop")
        c1 = coord_for(h1, "v2_off")
        mm1, ca1 = run_day(c1, h1, lambda c: 2.0)
        print(f"RESULT offset_mismatch_h_after_outage={mm1:.1f} h of {24 - OUTAGE_H:.1f}")
        print(f"RESULT offset_calls_after_outage={ca1}")
        print(f"RESULT offset_total_calls={n_sets(h1)} misses={heat_curve.state_for(c1.entry).misses}")
        # null: outage 0 h behaviour is the device accepting from the start (no latch expected)
        # persistent kind: baseline 22 degC, target 24 degC; the device raises during the outage
        attrs2 = {"step": 0.5, "min": 5.0, "max": 35.0}
        h2 = FakeHass({ENT: FakeState("22", unit="°C", attributes=attrs2)})
        device(h2, "°C", attrs2, "raise")
        c2 = coord_for(h2, "v2_per", heat_curve_target_kind="persistent")
        mm2, ca2 = run_day(c2, h2, lambda c: 24.0)
        print(f"RESULT persistent_mismatch_h_after_outage={mm2:.1f} h of {24 - OUTAGE_H:.1f}")
        print(f"RESULT persistent_calls_after_outage={ca2} total_calls={n_sets(h2)}")
        c3 = coord_for(h2, "v2_per", heat_curve_target_kind="persistent")  # restart on the same store
        mm3, ca3 = run_day(c3, h2, lambda c: 24.0, start_s=CLK.s + 3600)
        print(f"RESULT persistent_restart_mismatch_h={mm3:.1f} h of 24.0 calls={ca3}")
        print(f"RESULT final_readings offset={h1.states.get(ENT).state} persistent={h2.states.get(ENT).state}")
    print(f"RESULT outage_h={OUTAGE_H} load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
