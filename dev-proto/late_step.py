"""Probe: are the previous step's values sent after a quarter-hour boundary?

Usage (from <root>): PYTHONPATH=tests/hastub python3 late_step.py <root>
"""
import asyncio
import logging
import os
import sys
from datetime import datetime, timedelta

ROOT = os.path.abspath(sys.argv[1])
for sub in ("tests/hastub", "custom_components", "tests"):
    sys.path.insert(0, os.path.join(ROOT, sub))
logging.disable(logging.CRITICAL)

from homeassistant.util import dt as ha_dt  # noqa: E402
from harness import UTC, FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import pump_arbiter  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

B = datetime(2026, 1, 10, 6, 15, tzinfo=UTC)  # boundary between step k and k+1
S = timedelta(seconds=1)
NAMES = ("switch", "displace", "freq", "valve", "pump")

# step k = index 0, k+1 = index 1; later steps repeat k+1.
# (power kW, displace, valve target) per step
PLANS = {
    "rise": ((0.0, -3, 30.0), (2.5, 4, 40.0)),  # off -> on
    "fall": ((1.0, 4, 40.0), (0.0, 0, 30.0)),   # on -> off
    "mod":  ((1.0, -3, 30.0), (2.5, 4, 40.0)),  # on -> on, more power
}


def make_plan(name):
    steps = [PLANS[name][0]] + [PLANS[name][1]] * 7
    n = len(steps)
    return OptimizationResult(
        power_schedule=[p for p, _, _ in steps], dhw_power_schedule=[0.0] * n,
        heat_pump_on_schedule=[p > 0 for p, _, _ in steps],
        displace_schedule=[float(d) for _, d, _ in steps],
        valve_target_schedule=[v for _, _, v in steps],
        room_temp_trajectory=[21.0] * n, slab_temp_trajectory=[21.0] * n,
        timestamps=[B + timedelta(minutes=15 * (i - 1)) for i in range(n)],
        prices=[1.0] * n, optimal_setpoints=[21.0] * n, predicted_cost=0.0,
        baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0, status="ok")


class Rig:
    """A real coordinator on the suites' fakes, with a settable clock and a write log."""

    seq = 0

    def __init__(self, plan_name):
        Rig.seq += 1
        first_on = PLANS[plan_name][0][0] > 0
        seen = B - timedelta(hours=3)  # past every minimum run and pause

        def st(v, **kw):
            return FakeState(v, last_updated=seen, **kw)

        self.hass = FakeHass({
            "switch.hp": st("on"),  # running: a one-step run is never held back as a new start
            "switch.spump": st("off" if first_on else "on"),
            "number.freq": st("20", attributes={"min": 20, "max": 90, "step": 1}),
            "number.valve": st("22", unit="°C", attributes={"min": 15, "max": 50, "step": 1}),
            "sensor.indoor": st("23.0", unit="°C"),
            "sensor.outdoor": st("5.0", unit="°C"),
        })
        self.c = HeatPumpOptimizerCoordinator(self.hass, FakeEntry(data={
            "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
            "frost_hold": False, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
            "heat_pump_switch_entity": "switch.hp", "ecl110_displace_set_topic": "ecl/set",
            "compressor_freq_entity": "number.freq", "freq_control_mode": "control",
            "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve",
            "mixing_valve_target": 35.0, "space_circulation_pump_entity": "switch.spump",
        }, entry_id=f"late_{Rig.seq}"))
        self.log = []  # (clock, output, value)
        self.advance_on = None
        real = self.hass.services.async_call

        async def call(domain, service, data=None, **kw):
            data = data or {}
            ent, out, val = data.get("entity_id"), None, None
            if ent in ("switch.hp", "switch.spump") and service in ("turn_on", "turn_off"):
                out, val = ("switch" if ent == "switch.hp" else "pump"), service[5:]
            elif (domain, service) == ("number", "set_value"):
                out, val = {"number.freq": "freq", "number.valve": "valve"}[ent], float(data["value"])
            elif (domain, service) == ("mqtt", "publish"):
                out, val = "displace", float(data["payload"])
            if out:
                self.log.append((ha_dt.now(), out, val))
                if ent:
                    old = self.hass.states.get(ent)
                    new = val if isinstance(val, str) else f"{val:g}"
                    self.hass.states.set(ent, FakeState(new, last_updated=ha_dt.now(), attributes=old.attributes))
                if out == self.advance_on:
                    self.advance_on = None
                    ha_dt.freeze(B + 5 * S)  # the write is awaited across the boundary
            return await real(domain, service, data, **kw)

        self.hass.services.async_call = call

    async def prepare(self, plan_name, at):
        c = self.c
        ha_dt.freeze(at)
        await c._update_current_state()
        c._mode = "auto"
        c._optimization_result = make_plan(plan_name)
        c._last_optimization = ha_dt.now()
        for _ in range(30):
            c._freq_map.observe(35.0, 1.0, 20.0, 90.0)
            c._freq_map.observe(75.0, 2.5, 20.0, 90.0)
        c._freq_last_write = None


async def values(plan_name, at):
    """What one whole cycle wholly inside a step sends."""
    r = Rig(plan_name)
    await r.prepare(plan_name, at)
    r.c._cut_action()
    await r.c._actuate_plan()
    return {o: v for _, o, v in r.log}


async def arm(plan_name, kind, old, new):
    r = Rig(plan_name)
    cut_at = B - timedelta(minutes=5) if kind == "N" else B - 5 * S
    await r.prepare(plan_name, cut_at)
    r.c._cut_action()
    if kind == "A":
        ha_dt.freeze(B + 5 * S)
    r.advance_on = {"B": "switch", "C": "displace"}.get(kind)
    await r.c._actuate_plan()
    if r.advance_on:
        raise RuntimeError(f"arm {kind}/{plan_name}: trigger write {r.advance_on} never sent")
    late = [(o, v) for t, o, v in r.log if t >= B and v == old.get(o) and v != new.get(o)]
    writes = [(o, v) for _, o, v in r.log]
    blocked = "n/a (no new-step freq write)"
    if "freq" in new and old.get("freq") != new["freq"]:
        def right():
            return float(r.hass.states.get("number.freq").state) == new["freq"]
        if kind == "N":
            blocked = "n/a (null)"
        else:
            held = pump_arbiter.state_for(r.c)
            hit = [(t - B).total_seconds() for t, o, v in r.log if o == "freq" and v == new["freq"] and t >= B]
            blocked = f"{hit[0]:.0f}" if right() and hit else None
            for n in range(1, 11):
                if blocked:
                    break
                ha_dt.freeze(B + (5 + 60 * n) * S)
                await pump_arbiter.supply_tick(held, held.wiring)
                if right():
                    blocked = f"{5 + 60 * n}"
            blocked = blocked or "never within 600 s"
    after = [(int((t - B).total_seconds()), o, v) for t, o, v in r.log if t >= B]
    return late, writes, blocked, after


async def main():
    print(f"root={ROOT}")
    for plan_name in PLANS:
        old = await values(plan_name, B - timedelta(minutes=5))
        new = await values(plan_name, B + timedelta(minutes=5))
        diff = [n for n in NAMES if old.get(n) != new.get(n)]
        print(f"plan {plan_name}: step k {old}\n  step k+1 {new}\n  differ: {diff}")
        for kind, label in (("A", "tail"), ("B", "writes"), ("C", "mid-tail"), ("N", "null")):
            late, writes, blocked, after = await arm(plan_name, kind, old, new)
            if kind == "N":
                late_n = [(o, v) for o, v in writes if old.get(o) != v]
                print(f"  {kind} {label}: late_old={len(late)} off_step_k={late_n} writes={writes}")
            else:
                print(f"  {kind} {label}: late_old={len(late)} {late} freq_blocked_s={blocked}")
                print(f"      sent after boundary (s, output, value): {after}")
    ha_dt.freeze(None)


asyncio.run(main())
