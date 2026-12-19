"""V2 independent check of D12-k2-1 (Options > Quick setup clearing a wood probe).

Metric (one line): over 4 cells (probe in {top,bottom}) x (stored in {data,options}),
the count whose probe entity id is still in force ({**entry.data, **entry.options})
after the Options > Quick setup page is saved with a post shaped like HA's frontend
sends it: every field at its shown suggested value/default, the cleared picker's key
OMITTED, and the heated area edited (so the save is not the untouched no-op).

Perturbations (in memory):
  --perturb post_none : the frontend posts the cleared key as None instead of omitting it
                        (isolates the second cause: derive writes only truthy probes)
  --perturb fix       : post_none + derive emits None for a probe answered falsy
  --perturb handler_fix: frontend-shaped post (key omitted) + handler treats an omitted
                        stored probe as None + derive emits None (the proposed fix)
Null control: same cells, but the probe is NOT cleared (only area edited) -> metric
counts probes kept; expected 4 kept (count of "lost" = 0).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/v2_qs_clear.py [--perturb P]
"""
import argparse, asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../../tests"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../../custom_components"))
from harness import FakeHass, FakeEntry  # noqa: E402
from heatpump_optimizer import config_flow, quick_setup  # noqa: E402
from heatpump_optimizer.const import (  # noqa: E402
    CONF_WOOD_TANK_TOP_ENTITY as TOP, CONF_WOOD_TANK_BOTTOM_ENTITY as BOT,
    CONF_HEATED_AREA, CONF_WOOD_FURNACE_ENABLED, CONF_AFTER_SAVE,
)
import voluptuous as vol  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--perturb", default="")
args = ap.parse_args()

if args.perturb in ("fix", "handler_fix"):
    _orig_derive = quick_setup.derive
    def derive(answers):
        out = _orig_derive(answers)
        for k in (TOP, BOT):
            if k in answers and not answers[k]:
                out[k] = None
        return out
    quick_setup.derive = derive

if args.perturb == "handler_fix":
    _orig_step = config_flow.HeatPumpOptimizerOptionsFlow.async_step_quick_setup
    async def async_step_quick_setup(self, user_input=None):
        if user_input is not None:
            user_input = dict(user_input)
            for k in (TOP, BOT):
                if self._current.get(k) and k not in user_input:
                    user_input[k] = None
        return await _orig_step(self, user_input)
    config_flow.HeatPumpOptimizerOptionsFlow.async_step_quick_setup = async_step_quick_setup

PROBES = {TOP: "sensor.wood_top", BOT: "sensor.wood_bottom"}

def shown_post(schema):
    post = {}
    for marker in schema.schema:
        key = str(marker)
        sug = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sug is not None:
            post[key] = sug
        elif marker.default is not vol.UNDEFINED:
            post[key] = marker.default()
    return post

async def cell(probe, where, clear):
    base = {CONF_WOOD_FURNACE_ENABLED: True, CONF_HEATED_AREA: 140.0}
    data, options = dict(base), {}
    (data if where == "data" else options).update(PROBES)
    entry = FakeEntry(data=data, options=options)
    hass = FakeHass()
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    form = await flow.async_step_quick_setup(None)
    post = shown_post(form["data_schema"])
    assert post.get(probe) == PROBES[probe], ("form did not suggest probe", post)
    if clear:
        if args.perturb in ("post_none", "fix"):
            post[probe] = None
        else:
            post.pop(probe)
    area_key = next(k for k in post if "area" in k.lower())
    post[area_key] = float(post[area_key]) + 20.0
    post[CONF_AFTER_SAVE] = "close"
    res = await flow.async_step_quick_setup(post)
    if res.get("type") == "create_entry":
        entry.options = dict(res["data"])
    in_force = config_flow._in_force(entry)
    return bool(in_force.get(probe)), res.get("type"), in_force.get(probe)

async def main():
    stale = kept = 0
    for clear in (True, False):
        n = 0
        for probe in (TOP, BOT):
            for where in ("data", "options"):
                still, typ, val = await cell(probe, where, clear)
                print(f"  clear={clear} probe={probe} stored_in={where} result={typ} in_force={val!r}")
                n += still
        if clear:
            print(f"RESULT v2_cleared_still_in_force={n}/4")
        else:
            print(f"RESULT v2_null_uncleared_lost={4-n}/4")
    print("RESULT load1=" + open("/proc/loadavg").read().split()[0])

asyncio.run(main())
