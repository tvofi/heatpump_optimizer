# Independent pump model for V2 lens (group C). Shared by D16-k2-1.py / D16-k2-2.py / D16-k2-3.py.
# Runnable from the worktree root with PYTHONPATH=tests/hastub (imported by the per-finding scripts).
#
# Model (mine, deliberately unlike the finder's pure integrator):
#  * space compressor: PI speed controller s = clamp(I + Kp*e, F, P), dI/dt = (Kp/Ti)*e with
#    conditional-integration anti-windup, e = set-point - CV, CV = return (inlet-controlled) or supply.
#  * start programme: first START_MIN minutes at fixed speed S_START (not a response to the target).
#  * start only when CV < sp - H_START and off >= MIN_OFF; stop when CV > sp + H_STOP (any speed,
#    after the start programme) -- a real stop hysteresis, never "any excess at min speed".
#  * hydraulics: water node Tw, C_W kW*min/K, emitters UA*(Tw - room) with a slowly warming room
#    node (C_R), supply/return = Tw +/- Q/(2*mcp), COP from a Carnot fraction on supply temperature.
#  * DHW: charge at fixed DHW_KW starts only on tank < tank_sp - H_DHW, stops at tank_sp; priority.
import itertools
import os
import sys
import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import draw_range, pump_arbiter  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

T0 = datetime(2026, 2, 2, 22, 0, tzinfo=timezone.utc)
STEP_MIN = 15
F_KW, P_KW = 1.2, 4.5   # floor and max electrical kW (P >= 3f); differs from the finder's 1/4
OPTS = ("Heating", "Hot water", "Heating + hot water")
SET, RET, MODE, DHW, TANK = "number.vc_flow", "sensor.vc_inlet", "select.vc_mode", "number.vc_tank", "sensor.vc_tank"
_IDS = itertools.count()


def plan_of(space, dhw):
    n = len(space)
    return NS(timestamps=[T0 + timedelta(minutes=STEP_MIN * i) for i in range(n)],
              power_schedule=list(space), dhw_power_schedule=list(dhw),
              optimal_setpoints=[20.5] * n, room_temp_trajectory=[20.5] * n, duty_floor_kw=F_KW)


def plan_runs(series):
    runs, prev = 0, False
    for v in series:
        on = v > 0
        runs += on and not prev
        prev = on
    return runs


class Surface:
    def __init__(self, plan, *, feedback, water, tank, dhw_hyst, entity_step):
        self.hass = FakeHass({
            SET: FakeState("35", attributes={"min": 20, "max": 60, "step": entity_step}),
            RET: FakeState(f"{water:.2f}", unit="°C"),
            MODE: FakeState("Heating", attributes={"options": list(OPTS)}),
            DHW: FakeState("50", attributes={"min": 40, "max": 60, "step": 0.5}),
            TANK: FakeState(f"{tank:.2f}", unit="°C"),
        })
        self.config = EntryConfig.from_mapping({
            "pump_duty_mode": "control", "space_setpoint_entity": SET, "space_setpoint_unit": "flow",
            "heat_pump_return_temp_entity": RET, "heat_pump_power_entity": "sensor.vc_power",
            "heat_pump_mode_entity": MODE, "dhw_setpoint_entity": DHW,
            "space_setpoint_power_feedback": feedback,
        })
        self.params = NS(dhw_setpoint=50.0, dhw_max_temp=58.0, dhw_cycle_temp=None,
                         min_electrical_power=F_KW, max_electrical_power=P_KW, dhw_enabled=True)
        self.plan = plan
        self.state = NS(outdoor_temperature=0.0, room_temperature=20.0, dhw_temperature=tank,
                        dhw_start_hysteresis_k=dhw_hyst, space_start_hysteresis_k=None)
        self.entry = FakeEntry(entry_id=f"vc{next(_IDS)}")
        self.draw, self.power = draw_range.DrawRange(), None
        self.action = {"mode": "eco", "power": 0.0}

    def _plan_is_stale(self):
        return False

    def arbiter_inputs(self):
        return pump_arbiter.ArbiterInputs(
            hass=self.hass, config=self.config, mode=MODE_AUTO, plan=self.plan, plan_stale=False,
            entry_released=False, state=self.state,
            thermal=NS(params=self.params, curve_flow_temp=lambda _o: 33.0),
            params=self.params, action=self.action, measured_power_kw=self.power,
            disinfecting=False, draw=self.draw)


class PIPump:
    C_W, C_R, UA, UA_R, MCP = 30.0, 600.0, 0.42, 0.35, 1.5   # kW*min/K, kW*min/K, kW/K, kW/K, kW/K
    T_OUT = 0.0
    START_MIN, S_START, MIN_OFF = 3.0, 2.0, 5.0
    DHW_KW, COP_DHW, C_T = 2.4, 2.6, 15.0

    def __init__(self, surf, *, cv, kp, ti, h_start, h_stop, water, tank, dhw_hyst, tank_sp=50.0):
        self.c, self.cv_kind, self.kp, self.ti = surf, cv, kp, ti
        self.h_start, self.h_stop, self.h_dhw = h_start, h_stop, dhw_hyst
        self.tw, self.troom, self.tank = water, 20.0, tank
        self.run = self.dhw = False
        self.s = self.integ = 0.0
        self.run_min, self.off_min = 0.0, 1e9
        self.sp, self.tsp, self.mode = 35.0, tank_sp, "Heating"
        self.starts = self.dhw_starts = 0
        self.log = []
        self.seen = 0
        self.held = pump_arbiter.state_for(surf)
        self.held.loaded = True

    def cop(self):
        ts = self.supply()
        return max(2.0, 0.45 * (ts + 273.15) / max(ts + 5.0 - self.T_OUT, 10.0))

    def q(self):
        return self.cop() * self.s if self.run else 0.0

    def supply(self):
        q = (0.45 * (self.tw + 273.15) / max(self.tw + 5 - self.T_OUT, 10.0)) * self.s if self.run else 0.0
        return self.tw + q / (2 * self.MCP)

    def ret(self):
        return 2 * self.tw - self.supply()

    def cv(self):
        return self.ret() if self.cv_kind == "return" else self.supply()

    def minute(self, m):
        c = self.c
        now = T0 + timedelta(minutes=m, seconds=25)
        sk = self.s if self.run else 0.0
        dk = self.DHW_KW if self.dhw else 0.0
        c.power = round(sk + dk + 0.015, 3)
        c.state.dhw_temperature = round(self.tank, 2)
        c.hass.states.get(RET).state = f"{self.ret():.2f}"
        c.hass.states.get(TANK).state = f"{self.tank:.2f}"
        asyncio.run(pump_arbiter._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
        for _d, _s, data in c.hass.services.calls[self.seen:]:
            data = data or {}
            ent, val = data.get("entity_id"), data.get("value", data.get("option"))
            if ent == SET:
                self.sp = float(val)
            elif ent == DHW:
                self.tsp = float(val)
            elif ent == MODE:
                self.mode = str(val)
            if ent in (SET, DHW, MODE):
                c.hass.states.get(ent).state = str(val)
        self.seen = len(c.hass.services.calls)
        self.log.append(dict(m=m, kw=sk, dkw=dk, sp=self.sp, cv=self.cv(), mode=self.mode, tsp=self.tsp,
                             run=self.run, dhw=self.dhw, tank=self.tank))
        for _ in range(20):
            self._sub(0.05)

    def _sub(self, dt):
        space_ok = self.mode in ("Heating", "Heating + hot water")
        dhw_ok = self.mode in ("Hot water", "Heating + hot water")
        if self.dhw and (not dhw_ok or self.tank >= self.tsp):
            self.dhw = False
        elif not self.dhw and dhw_ok and self.tank < self.tsp - self.h_dhw:
            self.dhw, self.dhw_starts = True, self.dhw_starts + 1
        allow = space_ok and not self.dhw
        e = self.sp - self.cv()
        if self.run:
            self.run_min += dt
            if not allow or (self.run_min > self.START_MIN and self.cv() > self.sp + self.h_stop):
                self.run, self.s, self.off_min = False, 0.0, 0.0
            elif self.run_min <= self.START_MIN:
                self.s = self.S_START
                self.integ = self.S_START
            else:
                u = self.integ + self.kp * e
                if F_KW < u < P_KW or (u >= P_KW and e < 0) or (u <= F_KW and e > 0):
                    self.integ += self.kp / self.ti * e * dt
                self.s = min(max(self.integ + self.kp * e, F_KW), P_KW)
        elif allow and e > self.h_start and self.off_min >= self.MIN_OFF:
            self.run, self.run_min, self.starts = True, 0.0, self.starts + 1
            self.s = self.integ = self.S_START
        if not self.run:
            self.off_min += dt
        qe = self.UA * (self.tw - self.troom)
        self.tw += (self.q() - qe) / self.C_W * dt
        self.troom += (qe - self.UA_R * (self.troom - self.T_OUT)) / self.C_R * dt
        if self.dhw:
            self.tank += self.COP_DHW * self.DHW_KW / self.C_T * dt


def simulate(space, dhw, *, cv="return", kp=0.5, ti=10.0, h_start=3.0, h_stop=1.0, water=27.0, tank=46.0,
             dhw_hyst=5.0, feedback=True, entity_step=0.5, pre=None):
    plan = plan_of(space, dhw)
    surf = Surface(plan, feedback=feedback, water=water, tank=tank, dhw_hyst=dhw_hyst, entity_step=entity_step)
    pump = PIPump(surf, cv=cv, kp=kp, ti=ti, h_start=h_start, h_stop=h_stop, water=water, tank=tank,
                  dhw_hyst=dhw_hyst)
    if pre:
        pre(pump)
    for m in range(len(space) * STEP_MIN):
        pump.minute(m)
    return plan, pump


def step_mean(pump, k, key="kw"):
    rows = [r for r in pump.log if k * STEP_MIN <= r["m"] < (k + 1) * STEP_MIN]
    return sum(r[key] for r in rows) / len(rows)
