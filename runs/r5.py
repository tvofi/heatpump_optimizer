"""S9 and the next start: is what the stop lent taken for a person's choice; does the value before stay the owner's?"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import r2; from r2 import *
OR._CLOSING_REASONS = (*OR._CLOSING_REASONS, OR.TIMED)
async def again(kind, m, down, s9, quirk=False):
    cfg = house(kind, **{OPT: 120})
    w = await World(cfg, timer=120, proof=120, quirk=quirk, entry_id=f"again_{next(IDS)}").up()
    await w.run(m)
    await orderly(w, w.c._config, "S9 closing" if s9 else "no S9")
    at = (w.hass.states.get("select.pump_mode").state, w.water)
    await w.run(down, alive=False)
    w.entry = FakeEntry(data=cfg, entry_id=w.entry.entry_id); w.hass.state_listeners = []; w.proof = None
    n = len(w.calls); kept = w.cycle; await w.up(); w.cycle = 1; await w.minute(); w.cycle = kept
    await w.run(90)
    arm = (await OR._armed_record(w.hass, w.entry)).armed
    from homeassistant.helpers import issue_registry as ir
    late = [c for c in w.calls[n:] if c[1] in ("select.pump_mode", "number.water_set")]
    return {"left at": at, "before now": {k[13:]: arm[k].before for k in ("pump_arbiter_mode", "pump_arbiter_space") if k in arm},
            "misses": dict(PA.state_for(w.c).misses), "retry": dict(PA.state_for(w.c).retry), "writes in 90 min": [(c[0]-m-down, *c[3].values()) for c in late]}
for m in (100, 300, 640):
    for down in (3, 40):
        for s in (0, 1):
            print(m, down, "S9" if s else "no S9", R.go(again("mode and water", m, down, s, quirk=True)), flush=True)
