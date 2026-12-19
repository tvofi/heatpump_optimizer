"""V2 for D1-k2-4. Real QuarantiningStore.async_load / store.load_mapping on the
boost store's key through the stub disk; a logging handler on the root logger
collects every record from 'custom_components.heatpump_optimizer'/'heatpump_optimizer'.
Metric: per boundary rewrite case, (returned value differs from what was stored)
and the number of integration log records at any level / at WARNING+."""
import asyncio, json, logging, sys
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
from homeassistant.helpers import storage as S
from harness import FakeHass
from heatpump_optimizer import store as st, const
from heatpump_optimizer.boost import BOOST_STORE_VERSION
recs = []
class H(logging.Handler):
    def emit(self, r):
        if "heatpump_optimizer" in r.name: recs.append(r)
logging.getLogger().addHandler(H()); logging.getLogger().setLevel(logging.DEBUG)
KEY = f"{const.DOMAIN}_e_boost"
def mk(): return st.QuarantiningStore(FakeHass(), BOOST_STORE_VERSION, KEY, lead=None)
cases = {
 "healthy": {"dhw": {"until": "2026-01-12T14:00:00+00:00", "hours": 3.0}},
 "poisoned_leaf": {"dhw": {"until": "2026-01-12T14:00:00+00:00", "hours": 1e300}},
 "flag_for_number": {"dhw": {"until": "2026-01-12T14:00:00+00:00", "hours": True}},
 "nonmapping_root": [1, 2, 3],
 "poisoned_nullable_leaf": {"space": {"until": "2026-01-12T14:00:00+00:00"}, "space_settle": {"until": "2026-01-12T15:00:00+00:00", "boosted_h": float("inf")}},
 "poisoned_nan_text_nullable": {"space": {"until": "2026-01-12T14:00:00+00:00"}, "space_settle": {"until": "2026-01-12T15:00:00+00:00", "boosted_h": "NaN"}},
}
rows = []; silent = 0; unwarned = 0; n = 0
for name, doc in cases.items():
    S._reset_store_disk(); S._DISK[KEY] = json.dumps(doc); recs.clear()
    got = asyncio.run(st.load_mapping(mk(), "boost state"))
    rewritten = got != doc
    print("   ", name, [(r.levelname, r.getMessage()[:110]) for r in recs])
    anyl = len(recs); warn = sum(r.levelno >= logging.WARNING for r in recs)
    rows.append((name, f"rewritten={rewritten}", f"logs={anyl}", f"warn+={warn}", f"off_domain={st.off_domain(KEY, doc)[:2]}"))
    if name != "healthy":
        n += 1; silent += (rewritten and anyl == 0); unwarned += (rewritten and warn == 0)
# envelope read raising (real HA _async_load_data: data['version'] on a file lacking it)
orig = S.Store.async_load
async def boom(self): raise KeyError("version")
S.Store.async_load = boom
recs.clear(); got = asyncio.run(st.load_mapping(mk(), "boost state"))
S.Store.async_load = orig
env = (f"returned={got}", f"logs={len(recs)}", f"levels={[r.levelname for r in recs]}", f"warn+={sum(r.levelno >= 30 for r in recs)}")
for r in rows: print(r)
print("envelope_keyerror", env)
print(f"RESULT v2_rewrites_with_zero_log_records={silent} of {n}")
print(f"RESULT v2_rewrites_with_no_warning={unwarned} of {n}")
print(f"RESULT v2_envelope_raise_warning_records={sum(r.levelno >= 30 for r in recs)}")
