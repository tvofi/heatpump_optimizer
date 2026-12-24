"""Shared rig for the D16 M3 (timing and order) harnesses in this directory.

Not a harness itself: the m3_*.py scripts import it. It builds the REAL
coordinator (HeatPumpOptimizerCoordinator over tests/harness FakeHass/FakeEntry)
in pump_duty_mode=control with a power switch, a mode select, a hot-water
set-point and an indoor space set-point, all of which follow the writes that
reach hass.services.async_call (the device echoes the value, stamping
last_changed with the frozen clock). It captures every interval timer the
package arms (pump_arbiter's arbitration tick and step/supply tick) and fires
them on a simulated clock at registration time + 60 s * n, as Home Assistant's
async_track_time_interval does.

The ORACLE half lives in each harness: it builds the plan arrays itself and
reads index k by plain indexing; nothing here selects a plan step.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import sys
import tempfile
import time
from datetime import UTC, datetime, timedelta

sys.path[:0] = ["tests", "custom_components"]

_TMP = tempfile.mkdtemp(prefix="d16k2_")
os.environ.setdefault("HPO_PLANDATA", os.path.join(_TMP, "plandata"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationResult  # noqa: E402

T0 = datetime(2026, 1, 10, 6, 0, tzinfo=UTC)
STEP = timedelta(minutes=15)
F_KW = 0.6          # duty_floor_kw, f
P_KW = 3.0          # pump maximum, P >= 3f
PARTIAL_KW = (F_KW + P_KW) / 2
DHW_KW = 2.5 * F_KW  # 2f or more
DHW_CONF_C = 50.0
TANK_C = 40.0       # tank reading: well below the configured set-point less any start hysteresis

TUYA = ("Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW")
MODBUS = ("Off", "Cool + DHW", "Heat + DHW")

SPACE_KW = {"idle": 0.0, "partial": PARTIAL_KW, "full": P_KW, "dhw": 0.0, "both": PARTIAL_KW}
WATER_KW = {"idle": 0.0, "partial": 0.0, "full": 0.0, "dhw": DHW_KW, "both": DHW_KW}

_IDS = iter(range(10 ** 6))


def setpoints_for(n: int, base: float = 19.0) -> list[float]:
    """Distinct per-step indoor set-points, so a write's step is legible."""
    return [base + 0.5 * i for i in range(n)]


def plan(states: list[str], t0: datetime = T0, setpoints: list[float] | None = None) -> OptimizationResult:
    n = len(states)
    sp = setpoints or setpoints_for(n)
    return OptimizationResult(
        power_schedule=[SPACE_KW[s] for s in states],
        room_temp_trajectory=list(sp), slab_temp_trajectory=list(sp),
        timestamps=[t0 + STEP * i for i in range(n)], prices=[1.0] * n,
        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
        optimal_setpoints=list(sp), status="ok",
        dhw_power_schedule=[WATER_KW[s] for s in states],
        duty_floor_kw=F_KW,
    )


class Install:
    """One real coordinator with echoing devices and captured timers."""

    def __init__(self, options=TUYA, switch="off", switch_since: datetime | None = None,
                 mode_state="Heating", dhw_set=DHW_CONF_C, room_set=20.0, dhw=True,
                 extra: dict | None = None, events: bool = True):
        self.ticks: list[tuple[datetime, object, str]] = []
        self.log: list[tuple[datetime, str, str, dict]] = []
        since = switch_since or (T0 - timedelta(hours=2))
        hass = FakeHass({
            "sensor.indoor": FakeState("20.0", unit="°C"),
            "sensor.outdoor": FakeState("2.0", unit="°C"),
            "sensor.dhw": FakeState(str(TANK_C), unit="°C"),
            "sensor.prices": FakeState("1.0"),
            "switch.hp": FakeState(switch, last_updated=since),
            "select.pump_mode": FakeState(mode_state, attributes={"options": list(options)}),
            "number.dhw_set": FakeState(str(dhw_set), attributes={"min": 20, "max": 65, "step": 1,
                                                                    "unit_of_measurement": "°C"}),
            "number.room_set": FakeState(str(room_set), attributes={"min": 5, "max": 30, "step": 0.5,
                                                                      "unit_of_measurement": "°C"}),
        })
        self.hass = hass
        data = {
            "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
            "frost_hold": False,
            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
            "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.pump_mode",
            "dhw_setpoint_entity": "number.dhw_set", "space_setpoint_entity": "number.room_set",
            "pump_duty_mode": "control", "heat_pump_max_power": P_KW,
        }
        if dhw:
            data.update(dhw_enabled=True, dhw_temp_entity="sensor.dhw", dhw_tank_volume=180.0,
                        dhw_setpoint=DHW_CONF_C)
        data.update(extra or {})
        self.coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=data, entry_id=f"d16k2_{next(_IDS)}"))
        self.coord.entry.runtime_data = self.coord
        self.coord._mode = "auto"
        self.coord._plan_is_stale = lambda *a, **k: False
        self._install_devices()
        # Home Assistant runs a state listener's task at the next loop turn; the
        # stub drops it. Here it is queued and run right after the tick or cycle
        # that caused it completes (the ordering most favourable to production:
        # the switch write in flight has landed).
        self.pending: list = []
        self.events = events
        hass.async_create_task = lambda coro, name=None, eager_start=True: self.pending.append(coro)

    # -- devices: each write reaching hass.services.async_call is echoed --
    def _install_devices(self):
        hass = self.hass
        orig = hass.services.async_call

        async def _call(domain, service, data=None, blocking=False, context=None, **kw):
            now = dt_util.now()
            self.log.append((now, domain, service, dict(data or {})))
            eid = (data or {}).get("entity_id")
            st = hass.states.get(eid) if eid else None
            if st is not None:
                new = None
                if domain == "switch" and service in ("turn_on", "turn_off"):
                    new = "on" if service == "turn_on" else "off"
                elif domain == "select" and service == "select_option":
                    new = data["option"]
                elif domain == "number" and service == "set_value":
                    new = str(data["value"])
                if new is not None:
                    changed = new != st.state
                    old = st
                    hass.states.set(eid, FakeState(
                        new, last_updated=now if changed else st.last_changed, attributes=st.attributes))
                    if changed and self.events:
                        self._fire(eid, old, hass.states.get(eid))
            return await orig(domain, service, data, blocking=blocking, context=context, **kw)

        hass.services.async_call = _call

    def _fire(self, eid, old, new):
        class _Ev:
            pass
        ev = _Ev()
        ev.data = {"entity_id": eid, "old_state": old, "new_state": new}
        for ids, action in list(getattr(self.hass, "state_listeners", [])):
            if eid in ids:
                res = action(ev)
                if asyncio.iscoroutine(res):
                    self.pending.append(res)

    async def drain(self):
        while self.pending:
            coro = self.pending.pop(0)
            try:
                await coro
            except Exception as err:  # noqa: BLE001
                print(f"# listener task raised: {err!r}")

    # -- timers --
    def arm_capture(self):
        """Capture pump_arbiter's interval timers (the arbitration and the step tick)."""
        self._armed = pa.async_track_time_interval

        def _track(_hass, fn, interval):
            self.ticks.append((dt_util.now(), fn, getattr(fn, "__qualname__", "?")))
            return lambda: None

        pa.async_track_time_interval = _track

    def disarm(self):
        pa.async_track_time_interval = self._armed

    async def cycle(self, at: datetime, result: OptimizationResult | None = None):
        """One cycle's actuation: a (re-)solve's result adopted, cut and applied."""
        dt_util.freeze(at)
        if result is not None:
            self.coord._optimization_result = result
            self.coord._last_optimization = at
        self.coord._cut_action()
        await self.coord._apply_action()
        await self.drain()

    async def run_until(self, start: datetime, end: datetime):
        """Fire every captured timer at registration + 60 s*n for start < t <= end, in time order."""
        events = []
        for reg, fn, name in self.ticks:
            n = 1
            while reg + timedelta(seconds=60 * n) <= end:
                t = reg + timedelta(seconds=60 * n)
                if t > start:
                    events.append((t, len(events), fn, name))
                n += 1
        events.sort(key=lambda e: (e[0], e[1]))
        for t, _i, fn, _name in events:
            dt_util.freeze(t)
            await fn(t)
            await self.drain()

    def writes(self, since: datetime | None = None, until: datetime | None = None):
        return [(t, d, s, x) for t, d, s, x in self.log
                if (since is None or t >= since) and (until is None or t <= until)]


def step_of(t: datetime, t0: datetime = T0) -> int:
    """The ORACLE's own step arithmetic: floor((t - t0) / 15 min). Imports nothing from the package."""
    return int((t - t0) // STEP)


def fmt(w):
    t, d, s, x = w
    val = x.get("option", x.get("value", ""))
    return f"{t.strftime('%H:%M:%S')} {d}.{s} {x.get('entity_id')} {val}"


def footer(t_cpu0: float, t_thr0: float):
    cpu = time.process_time() - t_cpu0
    thr = time.thread_time() - t_thr0
    print(f"RESULT thread_factor={cpu / thr if thr > 0 else 1.0:.3f}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        print("RESULT load1=nan")
    swap = 0
    try:
        with open("/proc/vmstat") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    swap = int(line.split()[1])
    except OSError:
        pass
    print(f"RESULT swapins={swap}")


def run(coro):
    try:
        return asyncio.run(coro)
    finally:
        dt_util.freeze(None)


def timeline(ins: "Install", entity: str, initial):
    """(t, value) for every write that reached hass.services.async_call for ``entity``, after ``initial``."""
    out = [(datetime.min.replace(tzinfo=UTC), initial)]
    for t, d, s, x in ins.log:
        if x.get("entity_id") != entity:
            continue
        if d == "switch":
            out.append((t, "on" if s == "turn_on" else "off"))
        elif d == "select":
            out.append((t, x.get("option")))
        elif d == "number":
            out.append((t, float(x.get("value"))))
    return out


def reading_at(tl, t: datetime):
    """The value ``tl`` holds at ``t`` (writes at exactly ``t`` included)."""
    val = tl[0][1]
    for when, v in tl:
        if when <= t:
            val = v
    return val


def seconds_where(pred, tls: dict, start: datetime, end: datetime) -> float:
    """Seconds in [start, end) during which ``pred(readings)`` holds, readings from the timelines ``tls``."""
    marks = sorted({start, end} | {t for tl in tls.values() for t, _v in tl if start < t < end})
    total = 0.0
    for a, b in zip(marks, marks[1:]):
        if pred({k: reading_at(tl, a) for k, tl in tls.items()}):
            total += (b - a).total_seconds()
    return total


def p1_patch():
    """P1: the arbiter's step selection moved one step late (pump_arbiter.plan_step_index returns i-1)."""
    from unittest import mock
    real = pa.plan_step_index

    def late(result, now):
        i = real(result, now)
        return None if i is None or i == 0 else i - 1

    return mock.patch.object(pa, "plan_step_index", late)
