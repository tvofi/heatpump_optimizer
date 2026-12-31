"""D4-s2: steps, fields and required values from adding the integration to the first plan, on each wizard path.

METRIC: forms and menus shown, fields shown and required fields with neither default nor picker, until create_entry, untouched answers.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/setup_path.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: config_flow:HeatPumpOptimizerConfigFlow.async_step_*
PERTURBATION: --perturb drops the default of the name field -> required_free goes up by one on every path.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
from rig import cf
import voluptuous as vol
from harness import FakeHass
from homeassistant.helpers import selector
async def _no_error(hass, token): return None
cf.tibber_token_error = _no_error
if "--perturb" in sys.argv:
    old = cf._user_credentials_fields
    def bare():
        return {(vol.Required("name") if str(getattr(k, "schema", k)) == "name" else k): v for k, v in old().items()}
    cf._user_credentials_fields = bare
def walk(choices):
    fl = cf.HeatPumpOptimizerConfigFlow(); fl.hass = FakeHass(); r = rig.run(fl.async_step_user(None)); steps, nf, free = [], 0, []
    for _ in range(40):
        if r["type"] == "create_entry": return steps, nf, free, r
        steps.append(r["step_id"])
        if r["type"] == "menu":
            pick = next(c for c in choices if c in r["menu_options"] and c not in getattr(fl, "_done", set()))
            fl._done = getattr(fl, "_done", set()) | {pick}; r = rig.run(getattr(fl, f"async_step_{pick}")(None)); continue
        ans = {}
        for g, k, m, w in rig.leaves(rig.sch(r)):
            nf += 1; vals = cf._prefilled_values(m)
            if vals and vals[0] is not None: ans[k] = vals[0]
            elif type(m).__name__ == "Required":
                if isinstance(w, selector.EntitySelector): ans[k] = "weather.home"
                else: free.append(f"{r['step_id']}.{k}"); ans[k] = "typed"
        r = rig.run(getattr(fl, f"async_step_{r['step_id']}")(ans))
        if r.get("errors"): return steps, nf, free, r
    return steps, nf, free, r
PATHS = {"finish_now": ["finish_now"], "quick": ["quick_setup", "finish_now"], "describe": ["temperature", "building_describe"], "expert": ["temperature", "thermal"]}
for name, ch in PATHS.items():
    s, nf, free, r = walk(ch)
    print(f"PATH {name}: {' > '.join(s)} -> {r['type']} {r.get('errors') or ''}")
    print(f"RESULT {name}_screens={len(s)} count\nRESULT {name}_fields={nf} count\nRESULT {name}_required_free={len(free)} count {free}")
rig.tail()
