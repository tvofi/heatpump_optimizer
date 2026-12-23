"""bp_manualspam -- notify_on_manual_plan blueprint: notifications per manual override.

Metric: number of notify.persistent_notification calls the blueprint
(blueprints/automation/notify_on_manual_plan.yaml) makes for ONE apply_manual_plan
override over CYCLES scheduled solves at the default 30-min interval, with the
trigger (state, attribute manual_override) and condition evaluated as Home
Assistant does against the real SpaceHeatingPlanSensor attribute. Count key: the
blueprint's own trigger+condition outcome on the attribute production publishes.
Oracle (docs/automations.md "know when a manual plan is pinned": "This fires a
notification when one appears"; blueprint description "Raise a notification
while an apply_manual_plan override is active"): 1 per override.
Command:  PYTHONPATH=tests/hastub python3 <path>/bp_manualspam.py [--perturb]
Expected: baseline RESULT notifications_cold=8 (one per solve; safety releases
          shift released_space step indices every solve), notifications_mild=1
          (null control: no release); --perturb (condition also requires the
          attribute to have been null before) notifications_cold=1.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit box.
Instrumented: heatpump_optimizer.services:handle_apply_manual_plan,
  heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator.async_run_optimization /
  _manual_plan_state, heatpump_optimizer.sensor:SpaceHeatingPlanSensor.extra_state_attributes.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, subprocess, sys, tempfile, time
from datetime import UTC, datetime, timedelta

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
TMP = tempfile.mkdtemp(prefix="bp_manualspam_")


def _jinja():
    try:
        import jinja2  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target",
                        os.path.join(TMP, "lib"), "jinja2"], check=True)
        sys.path.insert(0, os.path.join(TMP, "lib"))
    import jinja2
    return jinja2


import yaml  # noqa: E402
from harness import FakeEntry, FakeHass, FakeServiceCall, FakeState  # noqa: E402
from homeassistant.config_entries import ConfigEntryState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const, sensor, services  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERTURB = "--perturb" in sys.argv
CYCLES = 8
START = datetime(2026, 1, 15, 6, tzinfo=UTC)


class _In(str):
    pass


class _L(yaml.SafeLoader):
    pass


_L.add_constructor("!input", lambda l, n: _In(l.construct_scalar(n)))
BP = yaml.load(open("blueprints/automation/notify_on_manual_plan.yaml").read(), Loader=_L)
if PERTURB:
    BP["condition"] = list(BP["condition"]) + [
        "{{ trigger.from_state is none or trigger.from_state.attributes.get('manual_override') is none }}"]
J = _jinja()
ENV = J.Environment()


class _S:
    def __init__(self, attrs):
        self.attributes = attrs


def render(tpl, ctx):
    return ENV.from_string(tpl).render(**ctx).strip()


async def build(indoor, outdoor):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState(str(indoor)))
    hass.states.set("sensor.outdoor", FakeState(str(outdoor)))
    entry = FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"})
    c = HeatPumpOptimizerCoordinator(hass, entry)
    c._prices = [{"total": (2.0 if 8 <= h % 24 <= 16 else 0.3),
                  "starts_at": (START + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                 for h in range(48)]
    c._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(),
                            "temperature": float(outdoor), "wind_speed": 3.0,
                            "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    c._solar_radiation_forecast = [0.0] * 48
    entry.runtime_data = c
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    added = []
    await sensor.async_setup_entry(hass, entry, added.extend)
    plan = next(e for e in added if e.entity_id == "sensor.heat_pump_optimizer_plan_space_heating")
    plan.hass = hass
    return hass, c, plan


async def drive(indoor, outdoor):
    from homeassistant.helpers import storage as _st
    _st._DISK.clear(); _st._VERSIONS.clear()  # each arm its own in-memory store
    hass, c, plan = await build(indoor, outdoor)
    plan_id = BP["blueprint"]["input"]["plan_sensor"]["default"]
    assert plan.entity_id == plan_id, (plan.entity_id, plan_id)
    dt_util.freeze(START)
    await c._update_current_state()
    await c.async_run_optimization()
    c.data = c._build_data_dict()
    prev = dict(plan.extra_state_attributes)
    data = services.SERVICE_SCHEMA_APPLY_MANUAL_PLAN({"space_slots": [{
        "start": (START + timedelta(hours=1)).isoformat(),
        "end": (START + timedelta(hours=2)).isoformat()}]})
    await services.handle_apply_manual_plan(
        hass, FakeServiceCall(const.DOMAIN, "apply_manual_plan", data))
    sent, released = [], []
    for k in range(CYCLES):
        dt_util.freeze(START + timedelta(minutes=30 * k))
        await c._update_current_state()
        await c.async_run_optimization()
        c.data = c._build_data_dict()
        cur = dict(plan.extra_state_attributes)
        mo = cur.get("manual_override")
        released.append(len((mo or {}).get("released_space") or []))
        # HA state trigger with attribute: fires when the attribute value changes.
        if prev.get("manual_override") != mo:
            ctx = {"trigger": {"from_state": _S(prev), "to_state": _S(cur)},
                   "plan_sensor": plan_id,
                   "state_attr": lambda eid, a, _cur=cur: _cur.get(a)}
            if all(render(cond, ctx) == "True" for cond in BP["condition"]):
                sent.append(render(BP["action"][0]["data"]["message"], ctx))
        prev = cur
    dt_util.freeze(None)
    return sent, released


t0 = time.process_time()
cold, cold_rel = asyncio.run(drive(19.4, -8))
mild, mild_rel = asyncio.run(drive(21.0, 8))
print("cold released_space count per solve:", cold_rel)
print("mild released_space count per solve:", mild_rel)
print("first message:", cold[:1])
print(f"RESULT notifications_cold={len(cold)}")
print(f"RESULT notifications_mild={len(mild)}")
print(f"RESULT solves={CYCLES}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
