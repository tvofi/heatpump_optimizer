"""Drive the real coordinator minute by minute over a hand-built plan, with devices that misbehave on order."""
import os, sys, tempfile, logging, asyncio
for n in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(n, "1")
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
WHICH = os.environ.get("WHICH", "head")
# HEAD: a tree of the change (its stub and harness serve both), TREE: the tree under test, WHICH: its name, base for the merge base
HEAD, TREE = Path(os.environ["HEAD"]), Path(os.environ["TREE"])
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = [str(HEAD/"tests/hastub"), str(HEAD/"tests"), str(TREE/"custom_components")]
import solve_state  # noqa
from harness import FakeEntry, FakeHass, FakeState, learners_of
from homeassistant.util import dt as dt_util
import heatpump_optimizer
assert str(TREE)+"/" in heatpump_optimizer.__file__, heatpump_optimizer.__file__
from heatpump_optimizer import heat_curve, pump_arbiter as arb
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.optimizer import OptimizationResult
from homeassistant.exceptions import HomeAssistantError
MIN = timedelta(minutes=1)
CLOCK = [0.0]
heat_curve.time = type("Clock", (), {"monotonic": staticmethod(lambda: CLOCK[0])})
if WHICH != "base":
    from heatpump_optimizer import write_door
    write_door.time = SimpleNamespace(time=lambda: 1_700_000_000.0 + CLOCK[0])


class Log(logging.Handler):
    def __init__(self):
        super().__init__(); self.lines = []; self.now = [0]
    def emit(self, r):
        if r.levelno >= logging.WARNING:
            self.lines.append((self.now[0], r.levelname, r.getMessage()))


def num(value, low, high, step, unit, t):
    return FakeState(value, unit=unit, last_updated=t, attributes={"min": low, "max": high, "step": step})


class Bus(dict):
    """The state machine's table: a state that leaves it is an event too."""
    fire = staticmethod(lambda *a: None)

    def pop(self, k, *d):
        old = self.get(k)
        v = super().pop(k, *d)
        if old is not None:
            self.fire(k, old, None)
        return v


class House:
    """behave(minute, entity, domain, service, data) -> 'take' | 'raise' | 'raise+arrive' | 'lose'."""
    def __init__(self, config, plan, *, t0=datetime(2026,1,14,12,0,tzinfo=timezone.utc), behave=None, extra_states=None,
                 displace=None, valve=None, on=None, mode="auto", drop_states=()):
        self.t0, self.behave = t0, behave or (lambda *a: "take")
        self.interval = int(config.get("optimization_interval", 30))
        self.sent, self.now = [], [0]
        t = t0 - timedelta(hours=2)
        states = {
            "switch.hp": FakeState("off", last_updated=t), "switch.circ": FakeState("off", last_updated=t), "switch.vvc": FakeState("off", last_updated=t),
            "select.mode": FakeState("Heating", last_updated=t, attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
            "number.dhw": num("50", 25, 65, 1, "°C", t), "number.space": num("35", 20, 63, 0.5, "°C", t), "number.valve": num("21", 15, 45, 0.5, "°C", t),
            "number.freq": num("40", 20, 100, 1, "Hz", t), "number.curve": num("0", -9, 9, 1, "K", t),
            "sensor.tank": FakeState("42", unit="°C"), "sensor.indoor": FakeState("20.5", unit="°C"), "sensor.outdoor": FakeState("2.0", unit="°C"),
            "sensor.power": FakeState("0.05", unit="kW"), **(extra_states or {})}
        for k in drop_states:
            states.pop(k, None)
        dt_util.freeze(t0)
        self.hass = FakeHass(states)
        self.hass.services.async_call = self._call
        st = self.hass.states
        st._states = Bus(st._states)
        st._states.fire = self.fire
        put = st.set

        def tell(entity, state, *a, **k):
            old = st.get(entity)
            put(entity, state, *a, **k)
            self.fire(entity, old, st.get(entity))
        st.set = tell
        self.hass.async_create_task = lambda coro, name=None, eager_start=True: asyncio.ensure_future(coro)
        self.entry = FakeEntry(data={
            "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home", "frost_hold": False,
            "heat_pump_switch_entity": "switch.hp", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
            "heat_pump_power_entity": "sensor.power", "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0, "staleness_watchdog_enabled": False,
            "dhw_enabled": False, **config}, entry_id="probe")
        self.coord = HeatPumpOptimizerCoordinator(self.hass, self.entry)
        self.entry.runtime_data, self.coord._mode = self.coord, mode
        n = len(plan)
        self.result = OptimizationResult(
            timestamps=[t0 + 15*MIN*i for i in range(n)], power_schedule=[a for a, _ in plan], dhw_power_schedule=[b for _, b in plan],
            optimal_setpoints=[20.0]*n, prices=[1.0]*n, room_temp_trajectory=[21.0]*(n+1), slab_temp_trajectory=[23.0]*(n+1),
            predicted_cost=1.0, baseline_cost=1.0, predicted_savings=0.0, savings_percentage=0.0, status="optimal",
            heat_pump_on_schedule=on or [a + b > 0 for a, b in plan], displace_schedule=displace or [0.0]*n, valve_target_schedule=valve or [20.0]*n)
        self.result.duty_floor_kw = 1.0
        self.coord._optimization_result = self.result
        self.held = arb.state_for(self.coord)
        self.log = Log(); self.log.now = self.now
        root = logging.getLogger()
        for h in list(root.handlers):
            root.removeHandler(h)
        root.addHandler(self.log); root.setLevel(logging.WARNING)

    async def _call(self, domain, service, data=None, blocking=False, **_kw):
        entity = data.get("entity_id"); target = entity or data.get("topic")
        value = data.get("payload", data.get("option", data.get("value", data.get("temperature", service))))
        state = self.hass.states.get(entity) if entity else None
        if entity and (state is None or state.state == "unavailable"):
            self.sent.append((self.now[0], "DROPPED", f"{domain}.{service}", target, str(value)))
            return
        how = self.behave(self.now[0], target, domain, service, data)
        self.sent.append((self.now[0], how, f"{domain}.{service}", target, str(value)))
        if state is not None and how in ("take", "raise+arrive"):
            self.set(entity, {"turn_on": "on", "turn_off": "off"}.get(service, str(value)))
        if how.startswith("raise"):
            raise HomeAssistantError(f"{target} did not answer")

    def fire(self, entity, old, new):
        if old is not None and new is not None and (old.state, old.attributes) == (new.state, new.attributes):
            return
        for ids, heard in list(getattr(self.hass, "state_listeners", None) or []):
            if entity in ids:
                out = heard(SimpleNamespace(data={"entity_id": entity, "old_state": old, "new_state": new}))
                if asyncio.iscoroutine(out):
                    asyncio.ensure_future(out)

    def set(self, entity, text):
        state = self.hass.states.get(entity)
        fresh = FakeState(text, last_updated=dt_util.utcnow(), attributes=state.attributes)
        fresh.last_changed = dt_util.utcnow() if text != state.state else state.last_changed
        self.hass.states.set(entity, fresh)

    async def cycle(self):
        c = self.coord
        await c._update_current_state()
        c._last_optimization = dt_util.now()
        c._cut_action(); c._overlay_boost()
        await c._apply_action()
        async with self.held.tail_lock:
            await self.held.run_tail(c._async_step_tail)

    async def run(self, minutes, each=None):
        first = self.now[0]
        for m in range(first, first + minutes):
            self.now[0] = m; CLOCK[0] += 60.0
            dt_util.freeze(self.t0 + m*MIN)
            if each:
                r = each(m, self)
                if asyncio.iscoroutine(r):
                    await r
            if m % self.interval == 0:
                await self.cycle()
            await arb.apply(self.coord, dt_util.now())
            if self.held.wiring is not None:
                await arb.supply_tick(self.held, self.held.wiring, dt_util.now())
            for _ in range(4):
                await asyncio.sleep(0)
        self.now[0] = first + minutes

    def to(self, target):
        return [s for s in self.sent if s[3] == target]
