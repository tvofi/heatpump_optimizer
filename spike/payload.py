"""The payload the pictures of the card are drawn from: one solve of the finder's rig. PYTHONPATH as for events.py: python3 payload.py OUT.json"""
import asyncio, json, math, sys
out = sys.argv[1]
from events import start
clean = lambda v: {str(k): clean(w) for k, w in v.items()} if isinstance(v, dict) else [clean(w) for w in v] if isinstance(v, (list, tuple)) else None if isinstance(v, float) and not math.isfinite(v) else v
async def main():
    r = await start()
    found = {k: next(e for n, e in r.ents.items() if n.startswith("sensor") and n.endswith(w)) for k, w in (("space_plan", "space_heating_plan"), ("dhw_plan", "dhw_heating_plan"))}
    json.dump({k: clean(dict(e.extra_state_attributes)) for k, e in found.items()}, open(out, "w"), default=str)
asyncio.run(main())
