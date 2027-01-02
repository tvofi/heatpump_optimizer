"""Shared rig of the D16-s2 harnesses: the production coordinator followed minute by minute on a hand-built plan.

Not a harness itself (no RESULT). The oracle side is the plan's arrays, indexed here; nothing is imported from
pump_arbiter for it. The driven side is production: ``_cut_action``, ``_apply_action`` and ``_async_step_tail`` at
each cycle, ``pump_arbiter.apply`` and ``pump_arbiter.supply_tick`` each minute (their ``_TICK``).
Services behave as Home Assistant's do: a call aimed at an unavailable entity returns and does nothing.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, itertools, logging, sys, time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

sys.path[:0] = [os.environ.get("D16_TESTS", "tests"), os.environ.get("D16_PKG", "custom_components")]
import solve_state  # noqa: E402,F401  (the suite's own plan setter)
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import boost, pump_arbiter as arb  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402

logging.disable(logging.CRITICAL)
T0 = datetime(2026, 1, 14, 12, 0, tzinfo=timezone.utc)
MIN = timedelta(minutes=1)
F, P = 1.0, 4.0
IDS = itertools.count()
KW = {"idle": (0, 0), "min-cold-tank": (F, 0), "partial": ((F + P) / 2, 0), "full": (P, 0), "dhw-only": (0, 2 * F),
      "both": ((F + P) / 2, 2 * F)}
OPTS = {"fork": ["Heating", "DHW", "Heating + DHW", "Cool", "Cool + DHW", "Auto"], "gchv": ["Off", "Cool + DHW", "Heat + DHW"]}
SUP, MODE, DHW, SPACE, VALVE, FREQ, CIRC = ("switch.hp", "select.mode", "number.dhw", "number.space", "number.valve",
                                          "number.freq", "switch.circ")


def plan(states, t0=T0, setpoints=None):
    kw = [KW[s] for s in states]
    n = len(kw)
    sp = setpoints or [20.0 + 0.5 * (i % 5) for i in range(n)]
    out = OptimizationResult(
        timestamps=[t0 + 15 * MIN * i for i in range(n)], power_schedule=[float(a) for a, _ in kw],
        dhw_power_schedule=[float(b) for _, b in kw], optimal_setpoints=sp, prices=[1.0] * n,
        room_temp_trajectory=[21.0] * (n + 1), slab_temp_trajectory=[23.0] * (n + 1), predicted_cost=1.0, baseline_cost=1.0,
        predicted_savings=0.0, savings_percentage=0.0, status="optimal", heat_pump_on_schedule=[a + b > 0 for a, b in kw],
        displace_schedule=[float(i % 5 - 2) for i in range(n)], valve_target_schedule=[20.0 + i % 6 for i in range(n)])
    out.duty_floor_kw = F
    return out


class Rig:
    def __init__(self, states, *, unit="flow", transport="fork", tank=45.0, hyst=5.0, inlet=30.0, now=T0, cycle_every=30,
                 phase=0, on="on", extra=None, duty="control", drop=(), entry=None, hass=None, setpoints=None):
        dt_util.freeze(now)  # construction stamps (the frequency rate limit) are on the rig's clock
        self.sent, self.log, self.now, self.cycle_every, self.phase = [], [], now, cycle_every, phase
        old = now - timedelta(hours=2)
        lim = {"min": 20, "max": 63, "step": 0.5} if unit != "indoor" else {"min": 5, "max": 30, "step": 0.5}
        st = {
            SUP: FakeState(on, last_updated=old),
            MODE: FakeState("Heating" if transport == "fork" else "Heat + DHW", last_updated=old, attributes={"options": OPTS[transport]}),
            DHW: FakeState("50", last_updated=old, unit="°C", attributes={"min": 25, "max": 65, "step": 1}),
            SPACE: FakeState("35" if unit != "indoor" else "20", last_updated=old, unit="°C", attributes=lim),
            VALVE: FakeState("21", last_updated=old, unit="°C", attributes={"min": 15, "max": 30, "step": 0.5}),
            FREQ: FakeState("40", last_updated=old, unit="Hz", attributes={"min": 20, "max": 100, "step": 1}),
            CIRC: FakeState("on", last_updated=old),
            "sensor.tank": FakeState(str(tank), unit="°C"), "sensor.hyst": FakeState(str(hyst), unit="K"),
            "sensor.ret": FakeState(str(inlet), unit="°C"), "sensor.sup": FakeState(str(inlet + 3), unit="°C"),
            "sensor.power": FakeState("0.05", unit="kW"), "sensor.indoor": FakeState("20.5", unit="°C"),
            "sensor.outdoor": FakeState("2.0", unit="°C"),
        }
        self.hass = hass or FakeHass(st)
        cfg = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home", "frost_hold": False,
               "pump_duty_mode": duty, "heat_pump_switch_entity": SUP, "heat_pump_mode_entity": MODE, "dhw_setpoint_entity": DHW,
               "space_setpoint_entity": SPACE, "space_setpoint_unit": unit, "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 200.0,
               "dhw_setpoint": 50.0, "dhw_hysteresis_entity": "sensor.hyst", "heat_pump_return_temp_entity": "sensor.ret",
               "heat_pump_supply_temp_entity": "sensor.sup", "heat_pump_power_entity": "sensor.power",
               "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
               "heat_pump_min_power": F, "heat_pump_max_power": P, "optimization_interval": cycle_every, **(extra or {})}
        for k in drop:
            cfg.pop(k)
        self.entry = entry or FakeEntry(data=cfg, entry_id=f"d16s2_{next(IDS)}")
        self.coord = Coord(self.hass, self.entry)
        self.entry.runtime_data = self.coord
        self.coord._mode = "auto"
        self.set_plan(plan(states, now, setpoints))
        self._services()
        self.outage = lambda entity, t: False
        self.refuse = lambda entity: False

    def set_plan(self, p):
        self.coord._optimization_result, self.coord._last_optimization = p, self.now

    def _services(self):
        async def handle(call):
            e, d = call.data.get("entity_id"), call.data
            s = self.hass.states.get(e)
            val = {"turn_on": "on", "turn_off": "off"}.get(call.service, d.get("option", d.get("value", d.get("temperature"))))
            down = s is None or s.state == "unavailable"
            if self.refuse(e):  # the service raises: a cloud time-out
                raise RuntimeError("cloud time-out")
            self.sent.append((self.now, e, val, "lost" if down else "ok"))
            if not down:
                self.put(e, val)
        for dom, svcs in {"switch": ("turn_on", "turn_off"), "homeassistant": ("turn_on", "turn_off"), "select": ("select_option",),
                          "number": ("set_value",), "climate": ("set_temperature", "turn_on", "turn_off")}.items():
            for s in svcs:
                self.hass.services.async_register(dom, s, handle)

    def put(self, e, val):
        s = self.hass.states.get(e)
        changed = str(s.state) != str(val)
        new = FakeState(str(val), last_updated=self.now, attributes=s.attributes)
        new.last_changed = self.now if changed else s.last_changed
        self.hass.states.set(e, new)
        self.woke = getattr(self, "woke", False) or changed

    async def cycle(self):
        c = self.coord
        await c._update_current_state()
        c._last_optimization = self.now
        c._cut_action()
        c._overlay_boost()
        await c._apply_action()
        held = arb.state_for(c)
        async with held.tail_lock:
            await held.run_tail(c._async_step_tail)

    async def minute(self, m):
        self.now = self.t0 + m * MIN + timedelta(seconds=self.offset)
        dt_util.freeze(self.now)
        for e in (SUP, MODE, DHW, SPACE, VALVE, FREQ, CIRC):
            s, out = self.hass.states.get(e), self.outage(e, m)
            if out and s.state != "unavailable":
                self.shadow[e] = s.state
                self.put(e, "unavailable")
            elif not out and s.state == "unavailable" and e in self.shadow:
                self.put(e, self.shadow.pop(e))
        if m % self.cycle_every == self.phase % self.cycle_every or m == 0:
            await self.cycle()
        held = arb.state_for(self.coord)
        for _ in range(4):  # the state listener starts a pass on each change
            self.woke = False
            await arb.apply(self.coord)
            if not self.woke:
                break
        if held.wiring is not None:
            await arb.supply_tick(held, held.wiring)
        if self.woke:
            await arb.apply(self.coord)

    def run(self, minutes, *, after=None, offset=0):
        self.t0, self.offset, self.shadow = self.now, offset, {}

        async def go():
            for m in range(minutes):
                if after:
                    after(self, m, "before")
                await self.minute(m)
                self.log.append((m, {e: self.hass.states.get(e).state for e in (SUP, MODE, DHW, SPACE, VALVE, FREQ, CIRC)}))
                if after:
                    after(self, m, "after")
        try:
            asyncio.run(go())
        finally:
            dt_util.freeze(None)
        return self


def once(rig, entities, start):
    """Refuse the first call to each of ``entities`` from minute ``start`` on."""
    seen = set()

    def refuse(e):
        hit = e in entities and rig.now >= T0 + start * MIN and e not in seen
        seen.update({e} if hit else ())
        return hit
    rig.refuse = refuse


def tail_results(c0, t0):
    cpu, thr = time.process_time() - c0, time.thread_time() - t0
    print(f"RESULT thread_factor={cpu / max(thr, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    sw = [l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin ')]
    print(f"RESULT swapins={sw[0] if sw else 0} count")


ALL = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": VALVE, "mixing_valve_target": 22.0,
       "mixing_valve_write_target_kind": "indoor", "compressor_freq_entity": FREQ, "freq_control_mode": "control",
       "space_circulation_pump_entity": CIRC}


def seed_freq(rig, hz_per_kw=20.0):
    """A learned kW-to-Hz map of 20 Hz per kW: the map's learning is not measured here, only its write."""
    rig.coord._learned.freq_map.recommend = lambda kw, lo, hi: min(max(hz_per_kw * kw, lo), hi) if kw > 0 else None
    return rig


def tour(states):
    """A closed sequence holding every ordered pair of ``states`` (self-pairs too) once: an Eulerian circuit."""
    out, edges, stack, path = [], {s: list(states) for s in states}, [states[0]], []
    while stack:
        v = stack[-1]
        if edges[v]:
            stack.append(edges[v].pop())
        else:
            path.append(stack.pop())
    return path[::-1]


def wanted(state, k, minute_in_step, setpoints, valve, unit, transport):
    """The oracle: what each entity must hold for a step booked ``state``, from the plan's arrays. None: the row is silent."""
    s, d = KW[state]
    house, tank = s > 0, d > 0
    dhw_leg = state == "both" and minute_in_step < 15 * d / (s + d)
    w = {SUP: "on" if house or tank else "off", VALVE: valve, FREQ: 20 * (s + d) if house or tank else None}
    if transport == "fork":
        w[MODE] = None if state == "idle" else "DHW" if (tank and not house) or dhw_leg else "Heating"
    if house and not dhw_leg:
        w[CIRC] = "on"
        w[SPACE] = setpoints[k] if unit == "indoor" else "above-gate"
    elif state == "idle":
        w[SPACE] = "gate" if unit != "indoor" else None
    elif unit != "indoor":
        w[SPACE] = "gate"
    elif transport == "gchv":
        w[SPACE] = 5.0
    if transport == "gchv" and house and not tank:
        w[DHW] = "no-charge"
    elif tank and not (state == "both" and not dhw_leg):
        w[DHW] = 50.0
    return w


def holds(want, got, tank=40.0, hyst=5.0):
    if want is None:
        return True
    if got == "unavailable":
        return False
    if want in ("on", "off") or (isinstance(want, str) and want in ("DHW", "Heating")):
        return got == want
    if want == "above-gate":
        return float(got) > 25.0
    if want == "gate":
        return float(got) <= 25.0
    if want == "no-charge":
        return float(got) - hyst <= tank
    return abs(float(got) - float(want)) < 0.26
