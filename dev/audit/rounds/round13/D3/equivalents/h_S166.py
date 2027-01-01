"""A record an installed release (version 1) stored, read at the next start by the arbiter's own pass."""
import asyncio, os, sys, logging
sys.path[:0] = [os.path.join(os.getcwd(), "custom_components")]
logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(message)s", stream=sys.stdout)
from datetime import datetime, timedelta, timezone
from homeassistant.helpers.storage import _DISK, _VERSIONS, _reset_store_disk
from plants import _PA_T0, _PA_TUYA, _PaCoord
from heatpump_optimizer import duty_switch as ds, pump_arbiter as pa
coord = _PaCoord(_PA_TUYA, duties="s" * 16)
learner = ds.DutySwitchLearner()
name = ds.DIRECTIONS[0]
for d in range(12):  # twelve daily switches that stopped the compressor
    learner.directions[name].book(_PA_T0 - timedelta(days=12 - d), True, 300.0)
_reset_store_disk()
rec = ds.record_for(coord)
import json
key = rec.store._key
_DISK[key], _VERSIONS[key] = json.dumps(learner.stored_record()), 1   # the document every existing install holds
asyncio.run(pa.apply(coord, _PA_T0))
d = rec.learner.directions[name]
print("after the restart's first pass:", name, "stops learned", d.stopped, "latched", d.usable, "priced probability %.3f" % d.priced)
