"""Verifier's own driver (verify-D16-2), no RESULT. Independent of the finders' rigs.
An event clock in seconds: the arbiter's tick at second `a`, the supply tick at second `s` of every minute, the cycle at
second `c` of its minutes, and the arbiter's state listener after each event that changed an entity. The oracle is the
plan's own arrays. An unavailable entity drops the call without an error, as Home Assistant's entity services do.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, itertools, logging, sys, time
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests", "custom_components"]
import solve_state  # noqa: F401
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import pump_arbiter as arb, early_cutoff, supply_hold, pump_mode, disinfection  # noqa: F401
from heatpump_optimizer.inputs import InputReader
from heatpump_optimizer.optimizer import OptimizationResult
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
logging.disable(logging.CRITICAL)
T0 = datetime(2026, 2, 3, 6, 0, tzinfo=timezone.utc)
SW, MO, DH, SP, FQ, VA, DI = "switch.v_hp", "select.v_mode", "number.v_dhw", "number.v_space", "number.v_freq", "number.v_valve", "switch.v_dis"
N = itertools.count()

CLOCK = [T0]
InputReader._utcnow = staticmethod(lambda: CLOCK[0])  # sensors age on the frozen clock, not the host's


class World:
    def __init__(self, kw, *, unit="flow", tank=40.0, room=20.5, water=30.0, every=30, phase=0, a=0, s=0, sw="on", mode="Heating",
                 step=0.5, pmin=0.8, pmax=3.2, reasons=None, extra=None, rooms=None, space0=None, dhw_dis=False, hyst=5.0, shyst=None):
        self.kw, self.every, self.phase, self.a, self.s, self.now = kw, every, phase, a, s, T0
        self.dirty, self.calls, self.trace, self.down, self.fail, self.plant, self.depth, self.each = False, [], [], {}, None, None, 0, None
        dt_util.freeze(T0)
        CLOCK[0], self.t = T0, 0.0
        old = T0 - timedelta(hours=3)
        rng = {"min": 20, "max": 60, "step": step} if unit != "indoor" else {"min": 5, "max": 30, "step": 0.5}
        mk = lambda v, u=None, at=None: FakeState(str(v), last_updated=old, unit=u, attributes=at or {})
        st = {SW: mk(sw), MO: mk(mode, at={"options": ["Heating", "DHW", "Heating + DHW", "Cool"]}),
              DH: mk(50, "°C", {"min": 25, "max": 65, "step": 1}), SP: mk(space0 or (35 if unit != "indoor" else 20), "°C", rng),
              FQ: mk(40, "Hz", {"min": 20, "max": 100, "step": 1}), VA: mk(21, "°C", {"min": 15, "max": 30, "step": .5}), DI: mk("off")}
        self.sens = {"sensor.v_tank": (tank, "°C"), "sensor.v_hyst": (hyst, "K"), "sensor.v_ret": (water, "°C"), "sensor.v_sup": (water + 3, "°C"),
                     "sensor.v_pow": (0.05, "kW"), "sensor.v_room": (room, "°C"), "sensor.v_out": (2.0, "°C")}
        if shyst is not None:
            self.sens["sensor.v_shyst"] = (shyst, "K")
        for e, (v, u) in self.sens.items():
            st[e] = FakeState(str(v), unit=u, last_updated=T0)
        self.hass = FakeHass(st)
        cfg = {"price_source": "entity", "price_entity": "sensor.p", "weather_entity": "weather.h", "frost_hold": False, "pump_duty_mode": "control",
               "heat_pump_switch_entity": SW, "heat_pump_mode_entity": MO, "dhw_setpoint_entity": DH, "space_setpoint_entity": SP,
               "space_setpoint_unit": unit, "dhw_temp_entity": "sensor.v_tank", "dhw_tank_volume": 200.0, "dhw_setpoint": 50.0,
               "dhw_hysteresis_entity": "sensor.v_hyst", "heat_pump_return_temp_entity": "sensor.v_ret", "heat_pump_supply_temp_entity": "sensor.v_sup",
               "heat_pump_power_entity": "sensor.v_pow", "indoor_temp_entity": "sensor.v_room", "outdoor_temp_entity": "sensor.v_out",
               "heat_pump_min_power": pmin, "heat_pump_max_power": pmax, "optimization_interval": every,
               "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0, **(extra or {})}
        if dhw_dis:
            cfg.update(dhw_disinfection_switch_entity=DI, dhw_disinfection_mode="control")
        self.entry = FakeEntry(data=cfg, entry_id=f"v_{next(N)}")
        self.c = Coord(self.hass, self.entry)
        self.entry.runtime_data = self.c
        self.c._mode = "auto"
        if dhw_dis or reasons:
            self.c._thermal_params.dhw_legionella_enabled = True
        n = len(kw)
        self.plan = OptimizationResult(
            timestamps=[T0 + timedelta(minutes=15 * i) for i in range(n)], power_schedule=[float(x) for x, _ in kw],
            dhw_power_schedule=[float(y) for _, y in kw], optimal_setpoints=rooms or [21.0] * n, prices=[1.0] * n, room_temp_trajectory=[21.0] * (n + 1),
            slab_temp_trajectory=[23.0] * (n + 1), predicted_cost=1.0, baseline_cost=1.0, predicted_savings=0.0, savings_percentage=0.0, status="optimal",
            heat_pump_on_schedule=[x + y > 0 for x, y in kw], displace_schedule=[0.0] * n, valve_target_schedule=[20.0 + i % 6 for i in range(n)])
        self.plan.duty_floor_kw = pmin
        self.plan.dhw_reasons = list(reasons or [""] * n)
        self.c._optimization_result, self.c._last_optimization = self.plan, T0

        async def handle(call):
            e, d = call.data.get("entity_id"), call.data
            v = {"turn_on": "on", "turn_off": "off"}.get(call.service, d.get("option", d.get("value", d.get("temperature"))))
            away = self.hass.states.get(e).state == "unavailable"
            bad = bool(self.fail and self.fail(e, v))
            self.calls.append((self.t, e, v, "raised" if bad else "dropped" if away else "ok", self.depth))
            if bad:
                raise RuntimeError("time-out")
            if not away:
                self.put(e, v)
        for dom, sv in {"switch": ("turn_on", "turn_off"), "homeassistant": ("turn_on", "turn_off"), "select": ("select_option",), "number": ("set_value",)}.items():
            for x in sv:
                self.hass.services.async_register(dom, x, handle)

    def val(self, e):
        return self.hass.states.get(e).state

    def put(self, e, v):
        o = self.hass.states.get(e)
        ch = str(o.state) != str(v)
        n = FakeState(str(v), last_updated=self.now, attributes=o.attributes)
        n.last_changed = self.now if ch else o.last_changed
        self.hass.states.set(e, n)
        self.dirty |= ch and e in (SW, MO, DH, SP)

    def sense(self, **kv):
        for k, v in kv.items():
            e = f"sensor.v_{k}"
            self.sens[e] = (v, self.sens[e][1])

    async def _apply(self):
        self.depth += 1
        try:
            await arb.apply(self.c)
        finally:
            self.depth -= 1

    async def _ev(self, kind):
        c = self.c
        if kind == "sense":
            for e, (v, u) in self.sens.items():
                self.hass.states.set(e, FakeState(str(round(v, 3)), unit=u, last_updated=self.now))
        elif kind == "cycle":
            await c._update_current_state()
            c._last_optimization = self.now
            c._cut_action(); c._overlay_boost()
            self.depth = 0
            await c._apply_action()
            held = arb.state_for(c)
            async with held.tail_lock:
                await held.run_tail(c._async_step_tail)
        elif kind == "arb":
            await self._apply()
        elif kind == "sup":
            held = arb.state_for(c)
            if held.wiring is not None:
                await arb.supply_tick(held, held.wiring)
        for _ in range(4):
            if not self.dirty:
                break
            self.dirty = False
            await self._apply()

    def run(self, minutes):
        async def go():
            keep = {}
            for m in range(minutes):
                evs = [(0.0, 0, "sense")] + ([(0.0, 1, "cycle")] if m % self.every == self.phase % self.every or m == 0 else [])
                evs += [(self.a, 2, "arb"), (self.s, 3, "sup")]
                for sec, _, kind in sorted(evs):
                    self.t = m + sec / 60.0
                    self.now = T0 + timedelta(seconds=60 * m + sec)
                    dt_util.freeze(self.now)
                    CLOCK[0] = self.now
                    if kind == "sense":
                        for e, (x, y) in self.down.items():
                            if x <= m < y and self.val(e) != "unavailable":
                                keep[e] = self.val(e); self.put(e, "unavailable")
                            elif m >= y and e in keep:
                                self.put(e, keep.pop(e))
                        if self.plant:
                            self.plant(self, m)
                    await self._ev(kind)
                    self.trace.append((self.t, {e: self.val(e) for e in (SW, MO, DH, SP, FQ, VA, DI)}))
                if self.each:
                    self.each(self, m)
        try:
            asyncio.run(go())
        finally:
            dt_util.freeze(None)
        return self

    def wrong(self, lo, hi, ok):
        """Minutes in [lo, hi) during which ``ok(state, t)`` is false: the trace integrated piecewise."""
        out = 0.0
        for (t, s), (u, _) in zip(self.trace, self.trace[1:] + [(hi, None)]):
            x, y = max(t, lo), min(u, hi)
            if y > x and not ok(s, t):
                out += y - x
        return out


C0, H0 = time.process_time(), time.thread_time()


def tail():
    print(f"RESULT thread_factor={(time.process_time() - C0) / max(time.thread_time() - H0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
