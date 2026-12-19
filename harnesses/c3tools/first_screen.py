"""Fields the config flow's first step shows (production async_step_user) vs those 01-first-screen.png renders."""
import asyncio, re, sys
sys.path.insert(0, "tests")
from harness import FakeHass
from heatpump_optimizer import config_flow as CF
flow = CF.HeatPumpOptimizerConfigFlow() if hasattr(CF, "HeatPumpOptimizerConfigFlow") else next(v for k, v in vars(CF).items() if k.endswith("ConfigFlow") and isinstance(v, type))()
flow.hass = FakeHass()
res = asyncio.run(flow.async_step_user(None))
shown = [str(k) for k in res["data_schema"].schema]
drawn = re.findall(r'^\s*\["(\w+)",', open("docs/img/setup/render_first_screen.mjs").read(), re.M)
missing = [k for k in shown if k not in drawn]
print("shown:", shown); print("drawn:", drawn); print("not drawn:", missing)
print("MISMATCH=%d" % (len(missing) + len([k for k in drawn if k not in shown])))
