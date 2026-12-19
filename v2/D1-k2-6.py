"""V2 (lens 2) for D1-k2-6: drive duty_switch.record_for + duty_switch.note_pass directly
(no setup, no arbiter) on the stub Store with a duty_switch document stored at major
version STORE_VERSION+1 (newer release), at version 0 (older, unmigrated), and healthy.
Metric: per N note_pass calls: underlying Store.async_load calls, WARNING records from
store, ir.async_create_issue calls for the store_version_* issue, and rec.loaded at end.
Also count saves (whether the newer doc is ever overwritten)."""
import asyncio, json, logging, sys, types
from homeassistant.helpers import storage as st
from homeassistant.helpers import issue_registry as ir
from heatpump_optimizer import duty_switch

N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
recs = []
class H(logging.Handler):
    def emit(self, r): recs.append(r)
logging.getLogger("custom_components").addHandler(H()); logging.getLogger("heatpump_optimizer").addHandler(H())
logging.getLogger().setLevel(logging.DEBUG)
issues = []
_orig_ci = ir.async_create_issue
def ci(hass, domain, issue_id, **kw):
    issues.append(issue_id)
ir.async_create_issue = ci
loads = {"n": 0}; saves = {"n": 0}
_ol, _os = st.Store.async_load, st.Store.async_save
async def L(self):
    loads["n"] += 1; return await _ol(self)
async def S(self, d):
    saves["n"] += 1; return await _os(self, d)
st.Store.async_load = L; st.Store.async_save = S

def run(arm):
    loads["n"] = saves["n"] = 0; recs.clear(); issues.clear()
    st._DISK.clear(); st._VERSIONS.clear()
    hass = types.SimpleNamespace(data={}, loop=None)
    class Co: pass
    coord = Co(); coord.hass = hass; coord.entry = types.SimpleNamespace(entry_id="e1")
    key = f"heatpump_optimizer_e1_duty_switch"
    st._DISK[key] = json.dumps(duty_switch.DutySwitchLearner().stored_record())
    st._VERSIONS[key] = {"newer": duty_switch.STORE_VERSION + 1, "older": 0, "healthy": duty_switch.STORE_VERSION}[arm]
    rec = duty_switch.record_for(coord)
    async def go():
        for _ in range(N):
            try:
                await duty_switch.note_pass(rec, None, None)
            except Exception as e:  # loaded healthy path needs a ctx; stop there
                last = f"ctx-needed:{type(e).__name__}"; continue
        return locals().get("last", "ok")
    out = asyncio.run(go())
    warn = sum(1 for r in recs if r.levelno >= logging.WARNING)
    print(f"V2 {arm}: N={N} loads={loads['n']} warnings={warn} issues={len(issues)} saves={saves['n']} loaded={int(rec.loaded)} ({out})")
for a in ("newer", "older", "healthy"):
    run(a)
