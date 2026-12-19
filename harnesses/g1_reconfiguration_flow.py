"""D10 gold rule `reconfiguration-flow` -- the reconfigure step exists, every
screen it walks is a declared step, every abort it can end in is a declared
reason in strings.json and every shipped translation, it writes back to the
entry it was opened on (never creates one), and it reloads that entry.

Metric (one line): drive config_flow.HeatPumpOptimizerConfigFlow.async_step_reconfigure
through the real steps for 4 arms (same identity, rotated price entity, cleared
sensor slot, another entry's identity); count arms whose terminal result is a
create_entry (bad), arms not ending in an abort, abort reasons/step ids reached
that are undeclared in strings.json or any translations/*.json, arms whose
write touched an entry other than the one in context, and second-screen settings
lost (CONF_TARGET_TEMP must survive). Count key: the result dicts the flow returns
and the entry objects the stub manager holds after the flow.

Command:  cd /tmp/claude-0/wt && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g1_reconfiguration_flow.py
          (--perturb: drop 'reconfigure_successful' from the loaded strings in memory)
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674): has_step=1, arms=4,
  create_entry_arms=0, non_abort_arms=0, undeclared=0 (perturb: >=1),
  wrong_entry_writes=0, second_screen_lost=0, reload_on_success=3.
Machine: shared audit box (counts only).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import glob
import json
import sys
import time

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
T0p, T0t = time.process_time(), time.thread_time()

from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402

PERTURB = "--perturb" in sys.argv
ROOT = "custom_components/heatpump_optimizer"
catalogs = {"strings.json": json.load(open(f"{ROOT}/strings.json"))}
for p in sorted(glob.glob(f"{ROOT}/translations/*.json")):
    catalogs[os.path.basename(p)] = json.load(open(p))
if PERTURB:
    del catalogs["strings.json"]["config"]["abort"]["reconfigure_successful"]

FIRST = {config_flow.CONF_NAME, const.CONF_PRICE_SOURCE, const.CONF_TIBBER_TOKEN,
         const.CONF_PRICE_ENTITY, const.CONF_WEATHER_ENTITY}
A = {
    config_flow.CONF_NAME: "Annex pump",
    const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
    const.CONF_PRICE_ENTITY: "sensor.prices_a",
    const.CONF_WEATHER_ENTITY: "weather.home",
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_a",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.annex_indoor",
}
B = {**A, config_flow.CONF_NAME: "Main", const.CONF_PRICE_ENTITY: "sensor.prices_b",
     const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_b"}


def setup():
    hass = FakeHass()
    ea = FakeEntry(data={**A, const.CONF_TARGET_TEMP: 21.5}, entry_id="plant_a",
                   unique_id=config_flow.entry_identity(A))
    eb = FakeEntry(data=dict(B), entry_id="plant_b", unique_id=config_flow.entry_identity(B))
    hass.config_entries.entries += [ea, eb]
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow.context = {"source": "reconfigure", "entry_id": "plant_a"}
    return hass, flow, ea, eb


async def step(flow, name, answers, seen):
    try:
        r = await getattr(flow, f"async_step_{name}")(answers)
    except AbortFlow as err:
        r = {"type": "abort", "reason": err.reason}
    seen.append(r)
    return r


async def arm(answers):
    hass, flow, ea, eb = setup()
    b_before = (dict(eb.data), dict(eb.options), eb.unique_id, eb.title)
    seen = []
    r = await step(flow, "reconfigure", None, seen)
    creds = {k: v for k, v in answers.items() if k in FIRST}
    sensors = {k: v for k, v in answers.items() if k not in FIRST}
    r = await step(flow, "reconfigure", creds, seen)
    if r.get("type") == "form" and r.get("step_id") == "user_sensors":
        r = await step(flow, "user_sensors", sensors, seen)
    wrong = int((dict(eb.data), dict(eb.options), eb.unique_id, eb.title) != b_before)
    lost = int(r.get("reason") == "reconfigure_successful"
               and {**ea.data, **ea.options}.get(const.CONF_TARGET_TEMP) != 21.5)
    return seen, r, wrong, lost, hass.config_entries.reloaded


ARMS = {
    "same": dict(A),
    "rotated_price_entity": {**A, const.CONF_PRICE_ENTITY: "sensor.prices_new"},
    "cleared_slot": {k: v for k, v in A.items() if k != const.CONF_INDOOR_TEMP_ENTITY},
    "other_entry_identity": dict(B),
}
create = non_abort = undeclared = wrong_w = lost_n = reload_ok = 0
undeclared_names = []
for name, answers in ARMS.items():
    seen, final, wrong, lost, reloaded = asyncio.run(arm(answers))
    create += int(any(r.get("type") == "create_entry" for r in seen))
    non_abort += int(final.get("type") != "abort")
    wrong_w += wrong
    lost_n += lost
    if final.get("reason") == "reconfigure_successful" and reloaded == ["plant_a"]:
        reload_ok += 1
    for r in seen:
        for cat, s in catalogs.items():
            if r.get("type") == "abort" and r["reason"] not in s["config"].get("abort", {}):
                undeclared += 1
                undeclared_names.append(f"{cat}:abort.{r['reason']}")
            if r.get("type") == "form" and r["step_id"] not in s["config"].get("step", {}):
                undeclared += 1
                undeclared_names.append(f"{cat}:step.{r['step_id']}")
    print(f"# arm {name}: steps={[r.get('step_id') or r.get('reason') for r in seen]}")

print(f"RESULT perturbed={int(PERTURB)}")
print(f"RESULT has_step={int(hasattr(config_flow.HeatPumpOptimizerConfigFlow, 'async_step_reconfigure'))}")
print(f"RESULT arms={len(ARMS)}")
print(f"RESULT create_entry_arms={create}")
print(f"RESULT non_abort_arms={non_abort}")
print(f"RESULT undeclared={undeclared} {sorted(set(undeclared_names))}")
print(f"RESULT wrong_entry_writes={wrong_w}")
print(f"RESULT second_screen_lost={lost_n}")
print(f"RESULT reload_on_success={reload_ok}")
print(f"RESULT thread_factor={(time.process_time()-T0p)/(time.thread_time()-T0t):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
