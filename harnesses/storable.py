"""Ground truth: which layouts handle_apply_topology really stores, per install of tests/plant_cells.py.
Run in a tree root: PYTHONPATH=tests python3 storable.py > cats.json
Needs no catalog flag: the service schema and the handler are driven, and a layout counts only if options are written."""
import asyncio, json, sys
from types import SimpleNamespace as Ns
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import plant_cells as pc
from heatpump_optimizer import services as svc, topology as t
from homeassistant.exceptions import ServiceValidationError
import voluptuous as vol
out, flagdiff, n = {}, 0, 0
for label, config in pc.cells():
    n += 1
    cat = t.describe_setup(dict(config))["catalog"]
    stored = []
    for e in cat:
        w = []
        hass = Ns(config=Ns(language="en"), config_entries=Ns(async_update_entry=lambda en, options: w.append(options)))
        svc._loaded_entries = lambda h, target=None: [Ns(entry_id="x", data=dict(config), options={})]
        try:
            data = svc.SERVICE_SCHEMA_APPLY_TOPOLOGY({"layout": e["key"]})
            asyncio.run(svc.handle_apply_topology(hass, Ns(data=data)))
        except (ServiceValidationError, vol.Invalid):
            pass
        ok = bool(w) and w[0].get("topology_layout") == e["key"]
        stored.append(ok)
        flagdiff += ok != e["valid"]
    out.setdefault(json.dumps([cat, stored]), label)
print(json.dumps([{"label": l, "catalog": json.loads(k)[0], "stored": json.loads(k)[1]} for k, l in out.items()]))
print(f"cells={n} distinct={len(out)} catalog_valid_disagrees_with_handler={flagdiff}", file=sys.stderr)
