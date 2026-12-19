# Probe: who starts a full _async_update_data while async_setup_entry's light first refresh is in flight.
import os, sys, runpy, traceback
os.environ["RL_SKIP_RACE"] = "1"; os.environ["RL_SKIP_STOP"] = "1"
sys.argv = [sys.argv[0], "--quiet"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "realloop.py")).read()
src = src.replace('if __name__ == "__main__":', 'if False:')
g = {"__name__": "rl", "__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "realloop.py")}
exec(compile(src, "realloop.py", "exec"), g)
HC = g["_HCs"]
orig = HC.async_request_refresh
seen = []
async def rr(self):
    if getattr(self, "_rl_in_light", False) or self.data is None:
        st = [f"{f.filename.split('custom_components/')[-1]}:{f.lineno} {f.name}" for f in traceback.extract_stack()[:-1] if "heatpump_optimizer" in f.filename]
        seen.append(st[-4:])
    return await orig(self)
HC.async_request_refresh = rr
import asyncio
loop = asyncio.new_event_loop(); asyncio.set_event_loop(loop)
async def main():
    hass = g["RealLoopHass"](); g["seed_states"](hass)
    entry = g["RealEntry"](data=g["DATA"], options=g["OPTIONS"])
    await g["setup_instance"](hass, entry, 1)
loop.run_until_complete(main())
print("RESULT refresh_requests_before_first_data=", len(seen))
for s in seen: print("  ", " <- ".join(reversed(s)))
os._exit(0)
