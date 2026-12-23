"""Metric: heat-curve outputs (offset entity, persistent entity, ECL110 topic) still displaced after the stale-plan hand-back, of 3.
The German repair text solve_failures and coordinator.py's log say the pump is then left to its own heating curve.
Hooks off_restore:async_cycle through the heat_curve consumers. Expected 3 of 3 displaced, exact. Null control: mode Off restores all (0 of 3).
Perturbation: --stale registers both heat_curve consumers with stale=True in memory -> 0 of 3.
Run: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/stale_plan_curve.py [--stale]"""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
from harness import FakeEntry, FakeHass
OR, HC, K = E.M("off_restore"), E.M("heat_curve"), E.K
if "--stale" in sys.argv:
    for c in (HC.CONSUMER, HC.MQTT_CONSUMER): OR._STALE[c] = True
ENT = "number.curve"
CASES = {
    "offset entity": (HC.CONSUMER, {K.CONF_HEAT_CURVE_DISPLACE_ENTITY: ENT}),
    "persistent entity": (HC.CONSUMER, {K.CONF_HEAT_CURVE_DISPLACE_ENTITY: ENT, K.CONF_HEAT_CURVE_TARGET_KIND: K.HEAT_CURVE_KIND_PERSISTENT}),
    "ECL110 topic": (HC.MQTT_CONSUMER, {K.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set"}),
}
async def run(key, cfg, **why):
    hass, entry = FakeHass({}), FakeEntry(data=cfg)
    config = E.M("entry_config").EntryConfig.from_mapping(cfg)
    assert await OR.async_arm(hass, entry, config, key, baseline_c=20.0), key      # what every plan write does first
    seen = []
    async def restore(*a, **k): seen.append(k.get("only"))
    writes = []
    fac = OR._CONSUMERS[key]
    def spy(c):
        r = fac(c)
        async def write(_h, _e, v): writes.append(v)
        import dataclasses
        return dataclasses.replace(r, write=write)
    OR._CONSUMERS[key] = spy
    try: await OR.async_cycle(hass, entry, config, why.get("off", False), why.get("stale", False))
    finally: OR._CONSUMERS[key] = fac
    return writes
left = off_left = 0
for name, (key, cfg) in CASES.items():
    s, o = asyncio.run(run(key, cfg, stale=True)), asyncio.run(run(key, cfg, off=True))
    left += not s; off_left += not o
    print(f"{name}: restore writes on a stale plan {s}, on Off {o}")
print(f"RESULT displaced_after_stale={left} of {len(CASES)} count"); print(f"RESULT displaced_after_off={off_left} count (null control)")
