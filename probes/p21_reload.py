"""A reload (an options save) and a cold restart inside a replayed window of the synthetic
hot-water home: how many coordinators still hear each recorded change after it, and what the
coordinator left behind still does (books, writes its stores, commands the pump).

    python3 p21_reload.py none|reloads|cold_restarts
"""
import collections, json, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import replay
from heatpump_optimizer import coordinator as cm
from homeassistant.helpers import storage
kind = sys.argv[1]
doc = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
doc["window"] = {"start": "2026-01-15T11:00:00+00:00", "end": "2026-01-15T14:00:00+00:00"}
at = "2026-01-15T12:30:00+00:00"
doc["controls"] = {} if kind == "none" else {kind: [at]}
made, hasses, saves = [], [], []
real_loop = replay.Loop.__init__
def loop_init(self): real_loop(self); hasses.append(self)
replay.Loop.__init__ = loop_init
real_init = cm.HeatPumpOptimizerCoordinator.__init__
def init(self, *a, **k): made.append(self); real_init(self, *a, **k)
cm.HeatPumpOptimizerCoordinator.__init__ = init
beat = []
real_tick = cm.HeatPumpOptimizerCoordinator._async_update_data
async def tick(self):
    data = await real_tick(self); beat.append((made.index(self), len(made))); return data
cm.HeatPumpOptimizerCoordinator._async_update_data = tick
heard = collections.Counter()
real_call = replay.Loop._call if hasattr(replay.Loop, "_call") else None
if real_call:
    def called(self, actions, argument):
        owners = []
        for action in actions:
            inner = getattr(action, "__self__", None) or next((c.cell_contents for c in (getattr(action, "__closure__", None) or ()) if isinstance(c.cell_contents, cm.HeatPumpOptimizerCoordinator)), None)
            owners.append(made.index(inner) if inner in made else getattr(action, "__qualname__", type(action).__name__))
        if hasattr(argument, "data"):
            heard[(argument.data["entity_id"], len(made), tuple(owners))] += 1
        return real_call(self, actions, argument)
    replay.Loop._call = called
if hasattr(storage.Store, "async_save"):
    real_save = storage.Store.async_save
    async def save(self, data): saves.append((len(made), self._key if hasattr(self, "_key") else self.key)); return await real_save(self, data)
    storage.Store.async_save = save
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "f.json"; path.write_text(json.dumps(doc))
    out = replay.run_fixture(path, 30, None)
hass = hasses[0]
print("RESULT", kind, "coordinators", len(made), "cycles", out["cycles"], "offenders", {k: v for k, v in out["counts"].items() if v})
print("RESULT cycles run by (coordinator, of how many)", dict(collections.Counter(beat)))
print("RESULT released", [getattr(c, "_entry_released", None) for c in made], "state listeners", len(getattr(hass, "state_listeners", ())), "armed timers left", len(hass.timers))
for (entity, n, owners), count in sorted(heard.items(), key=str):
    print("RESULT heard", entity, "with", n, "coordinators made, by", owners, "x", count)
print("RESULT saves", dict(collections.Counter(saves)))
