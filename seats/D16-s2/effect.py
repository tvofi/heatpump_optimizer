"""D16.M4: what the pump then does. A pump with an integrating speed loop and a start hysteresis behind the writes.

Metric: `space_gap`, |measured - booked| energy over the booked space steps past a run's first 30 minutes, as a share of
        the booked energy (the start programme and loop settling excluded); `starts` less the plan's runs;
        `dhw_unstarted`, booked hot-water steps in which the pump never charges.
Plant:  the compressor starts when the water it controls (the return, or on a flow target the supply, 4 K over it) is `hyst` K under the target, stops `hyst` K
        over it, runs 3 minutes at 1.9 kW, then its power integrates at 0.05 kW per K and minute between 1 and 4 kW;
        the return settles toward 22 + 4 K per kW with a 60-minute lag. A charge draws 2 kW and starts `hyst` K under
        the tank set-point. Synthetic: it grades the direction and size of the write's effect, not one install.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py [--open-loop] [flow|return]
Expected: extra_starts=0, space_gap as recorded in REPORT.md (exact); --open-loop (space_setpoint_power_feedback off) moves the gap up.
Hooks: heatpump_optimizer.pump_arbiter:_feedback, :_flow_target, :_dhw_gate_c (driven through :apply).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from rig import *  # noqa: E402,F403

c0, t0 = time.process_time(), time.thread_time()
X = {"space_setpoint_power_feedback": "--open-loop" not in sys.argv, "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}


class Pump:
    def __init__(self, rig, ret, tank, hyst=1.0, dhyst=5.0, offset=0.0, lift=0.0):
        self.lift = lift
        self.r, self.ret, self.tank, self.hyst, self.dhyst, self.offset = rig, ret, tank, hyst, dhyst, offset
        self.kw, self.duty, self.prog, self.starts, self.trace = 0.0, None, 0.0, 0, []

    def __call__(self, rig, m, when):
        g = lambda e: rig.hass.states.get(e).state  # noqa: E731
        if when == "before":
            for e, v, u in (("sensor.ret", self.ret + self.offset, "°C"), ("sensor.sup", self.ret + self.offset + 4, "°C"), ("sensor.power", self.kw or 0.05, "kW"),
                            ("sensor.tank", self.tank, "°C")):
                rig.hass.states.set(e, FakeState(f"{v:.2f}", unit=u, last_updated=rig.now))
            return
        on, mode, target, tset = g(SUP) == "on", g(MODE), float(g(SPACE)), float(g(DHW))
        house, water, used, charge = mode in ("Heating", "Heating + DHW"), mode in ("DHW", "Heating + DHW"), 0.0, 0.0
        for _ in range(6):
            dt = 1 / 6
            if not on or self.duty == "dhw" and (not water or self.tank >= tset) \
                    or self.duty == "space" and (not house or self.ret + self.lift >= target + self.hyst):
                self.duty, self.kw = None, 0.0
            if on and self.duty is None:
                if water and self.tank <= tset - self.dhyst:
                    self.duty, self.kw, self.starts = "dhw", 2.0, self.starts + 1
                elif house and self.ret + self.lift <= target - self.hyst:
                    self.duty, self.kw, self.prog, self.starts = "space", 1.9, 3.0, self.starts + 1
            if self.duty == "space":
                if self.prog > 0:
                    self.prog -= dt
                else:
                    self.kw = min(max(self.kw + 0.05 * (target - self.ret - self.lift) * dt, F), P)
            heat = self.kw if self.duty == "space" else 0.0
            self.ret += (22.0 + 4.0 * heat - self.ret) * dt / 60.0
            self.tank += (8.0 * dt / 60.0) if self.duty == "dhw" else -0.2 * dt / 60.0
            used += heat * dt
            charge += self.kw * dt if self.duty == "dhw" else 0.0
        self.trace.append((used, charge))


CASES = {
    "partial_8h": (["idle"] + ["partial"] * 32 + ["idle"], 26, 48),
    "floor_8h": (["idle"] + ["min-cold-tank"] * 32 + ["idle"], 26, 48),
    "full_4h": (["idle"] + ["full"] * 16 + ["idle"], 26, 48),
    "two_runs": (["idle"] + ["partial"] * 12 + ["idle"] * 8 + ["partial"] * 12 + ["idle"], 26, 48),
    "step_up_down": (["idle"] + ["min-cold-tank"] * 10 + ["partial"] * 10 + ["min-cold-tank"] * 10 + ["idle"], 26, 48),
    "charge_cold_tank": (["idle"] + ["dhw-only"] * 4 + ["idle"] * 3, 26, 40),
    "charge_tank_above_start": (["idle"] + ["dhw-only"] * 4 + ["idle"] * 3, 26, 47),
}
gaps, extra, unstarted, nohouse = [], 0, {}, 0.0
UNITS = [a for a in sys.argv[1:] if a in ("flow", "return")] or ["flow", "return"]
for unit in UNITS:
    for name, (seq, ret, tank) in CASES.items():
        for offset in (0.0, 0.8):
            r = Rig(seq, unit=unit, tank=tank, inlet=ret, phase=5, on="off", extra=X)
            r.coord._thermal_params.min_electrical_power, r.coord._thermal_params.max_electrical_power = F, P
            pump = Pump(r, float(ret), float(tank), offset=offset, lift=4.0 if unit == "flow" else 0.0)
            r.run(15 * len(seq) - 1, after=pump)
            booked = got = run_age = 0.0
            runs = 0
            for m, (used, charge) in enumerate(pump.trace):
                s, d = KW[seq[m // 15]]
                run_age = run_age + 1 if s else 0
                if m % 15 == 0 and s + d and not sum(KW[seq[m // 15 - 1]]):
                    runs += 1
                if run_age > 30:
                    booked, got = booked + s / 60, got + used / 60
                if not s:
                    nohouse += used / 60
            gap = abs(got - booked) / booked if booked else None
            steps = [i for i, s in enumerate(seq) if s == "dhw-only"]
            dead = sum(1 for i in steps if sum(c for _, c in pump.trace[15 * i:15 * i + 15]) <= 0)
            if name != "charge_tank_above_start":
                extra += pump.starts - runs
            unstarted[name] = unstarted.get(name, 0) + dead
            if gap is not None:
                gaps.append((gap, unit, name, offset))
            print(f"CELL unit={unit} case={name} sensor_offset={offset} booked={booked:.2f} got={got:.2f} kWh gap={'-' if gap is None else round(gap, 3)}"
                  f" starts={pump.starts} runs={runs} dhw_dead={dead}/{len(steps)}")
gaps.sort()
print(f"RESULT space_gap_worst={gaps[-1][0]:.3f} ratio\nRESULT space_gap_mean={sum(g[0] for g in gaps) / len(gaps):.3f} ratio")
print(f"RESULT space_gap_mean_drop_worst={sum(g[0] for g in gaps[:-1]) / (len(gaps) - 1):.3f} ratio\nRESULT gap_cells={len(gaps)} count")
print(f"RESULT extra_starts={extra} count\nRESULT house_kwh_on_steps_booked_none={nohouse:.3f} kWh")
print(f"RESULT dhw_unstarted_cold={unstarted['charge_cold_tank']} steps\nRESULT dhw_unstarted_above_start={unstarted['charge_tank_above_start']} steps")
tail_results(c0, t0)
