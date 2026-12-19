"""V2 (lens 2) independent rig for group D: the real coordinator on tests/plants' r11ar plant.
Own plan arrays (every step-derived channel changes at step 1 AND again at step 3), own
time-windowed outage injector, own device echo (a call that raised changes nothing), and an
oracle that is plain indexing of the plan arrays. Nothing here imports the finder's m3_* files.
Run from the worktree root with PYTHONPATH=tests/hastub."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, json, tempfile
from dataclasses import replace
from datetime import timedelta
sys.path[:0] = ["tests", "custom_components"]
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2D_"))
import plants as P  # noqa: E402
from harness import FakeEntry  # noqa: E402
from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

T0 = P._R11AR_T0
DISPLACE = [-2.0, 3.0, 3.0, 1.0, 1.0, 1.0, 1.0, 1.0]
VALVE = [21.0, 18.0, 18.0, 24.0, 24.0, 24.0, 24.0, 24.0]
DUTIES = "sbbsssss"
KEYS = ("number.offset", "mqtt:ecl110/displace/set", "number.valve", "number.freq")


def hz(kw):
    return float(round(40.0 + 8.0 * kw))  # stubbed frequency map: an input, linear in kW


def make_plan(power=None):
    base = P._r11ar_plan(DUTIES)
    p = replace(base, displace_schedule=list(DISPLACE), heat_pump_on_schedule=[True] * len(DUTIES),
                valve_target_schedule=list(VALVE))
    if power is not None:
        p = replace(p, power_schedule=list(power))
    return p


def want(plan, k):
    """ORACLE: index k of the plan's own arrays."""
    d = int(round(plan.displace_schedule[k]))
    return {"number.offset": float(d), "mqtt:ecl110/displace/set": float(d),
            "number.valve": float(plan.valve_target_schedule[k]),
            "number.freq": hz(plan.power_schedule[k] + plan.dhw_power_schedule[k])}


def clock(m):
    t = T0 + timedelta(minutes=m)
    dt_util.freeze(t)
    return t


class Rig:
    def __init__(self):
        self.hass = P._r11ar_hass()
        self.c = P._r11ar_coord(self.hass, FakeEntry(data=P._r11ar_config(), entry_id=f"v2D_{next(P._R11AR_IDS)}"))
        self.c._mode = "auto"
        self.c._freq_map.recommend = lambda kw, *_a, **_k: hz(kw)
        self.outage = {}   # key -> (start_min, end_min): calls to key raise inside the window
        self.raised = []
        self.minute = 0.0
        real = self.hass.services.async_call

        async def call(domain, service, data=None, **kw):
            key = P._r11ar_key(data or {})
            w = self.outage.get(key)
            if w and w[0] <= self.minute < w[1]:
                self.raised.append((self.minute, key))
                raise RuntimeError("v2 injected device outage")
            return await real(domain, service, data, **kw)
        self.hass.services.async_call = call

    def at(self, m):
        self.minute = m
        return clock(m)

    def settle(self):
        return P._r11ar_settle(self.hass)

    def state(self, key):
        try:
            return float(self.hass.states.get(key).state)
        except ValueError:
            return self.hass.states.get(key).state

    async def cycle(self, plan, cut_m, act_m):
        """Production cycle write half: the solve's cut (coordinator line ~6370), later _actuate_plan."""
        self.at(cut_m)
        self.c._optimization_result, self.c._last_optimization = plan, clock(cut_m)
        self.c._cut_action(HeatPumpOptimizer(self.c._thermal_model, self.c._ctx._opt_config))
        self.at(act_m)
        await self.c._actuate_plan()
        return self.settle()

    async def tick(self, m):
        now = self.at(m)
        self.c._last_optimization = now  # plan age input only: keeps step_gate's stale-plan arm out
        held = pa.state_for(self.c)
        await pa.supply_tick(held, held.wiring, now)
        return self.settle()


def step_of(m):
    return int(m // 15)
