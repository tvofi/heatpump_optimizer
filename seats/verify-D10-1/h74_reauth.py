#!/usr/bin/env python3
"""D10-s1-74, independent. METRIC: over two reauth submissions (a rotated token of the SAME account; a token of ANOTHER
account, the server naming a different viewer) which are accepted, as shipped and under the finder's own mismatch rule.
RUN: $HOME/venv-ci/bin/python3 $HOME/verify-D10-1/h74_reauth.py     (tree root)
     $HOME/work/typ-clean/bin/python3 $HOME/verify-D10-1/h74_reauth.py --real-ha   (fallback reach in real HA 2026.12.4)
EXPECTED shipped: both accepted; finder's rule: both refused, so a hash cannot tell the accounts apart."""
import sys, os
if "--real-ha" in sys.argv:
    import inspect
    from homeassistant import config_entries as ce
    print(inspect.getsource(ce.ConfigFlow._get_reauth_entry), inspect.getsource(ce.ConfigFlow._get_reconfigure_entry))
    for p in ("_reauth_entry_id","_reconfigure_entry_id"): print(inspect.getsource(getattr(ce.ConfigFlow,p).fget))
    s=inspect.getsource(ce.ConfigEntry); print("RESULT real_ha_reauth_context_has_entry_id=%d flag"%('"entry_id": self.entry_id' in s))
    print("RESULT real_ha_has_get_reauth_entry=%d flag"%hasattr(ce.ConfigFlow,"_get_reauth_entry"))
    from unittest.mock import MagicMock
    f=ce.ConfigFlow(); f.hass=MagicMock(); f.context={"source":"reauth"}
    try: f._get_reauth_entry(); print("RESULT missing_entry_id=returned")
    except Exception as e: print(f"RESULT missing_entry_id_raises={type(e).__name__}")
    raise SystemExit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import R, tail
import asyncio
from unittest import mock
from homeassistant.data_entry_flow import AbortFlow
from harness import FakeEntry, FakeHass
from custom_components.heatpump_optimizer import config_flow as cf
WHO={"A1":"Anna","A2":"Anna","B1":"Bo"}; seen=[]
class Resp:
    status=200
    def __init__(s,t): s.t=t
    async def __aenter__(s): return s
    async def __aexit__(s,*a): return False
    async def json(s,*a,**k): return {"data":{"viewer":{"name":WHO[s.t]}}}
class Ses:
    def post(s,*a,headers=None,**k): seen.append((a,k)); return Resp(headers["Authorization"].split()[-1])
def go(tok,rule):
    async def run():
        h=FakeHass(); base={"price_source":"tibber","tibber_token":"A1","weather_entity":"weather.home"}
        e=FakeEntry(entry_id="e",data={"name":"HP",**base},options={},unique_id=cf.entry_identity(base)); h.config_entries.entries.append(e)
        f=cf.HeatPumpOptimizerConfigFlow(); f.hass=h; f.context={"source":"reauth","entry_id":"e"}; o=cf.identity_update
        def strict(*a,**k):
            r=o(*a,**k)
            if "unique_id" in r: raise AbortFlow("wrong_account")
            return r
        with mock.patch.object(cf,"async_get_clientsession",return_value=Ses()), mock.patch.object(cf,"identity_update",strict if rule else o):
            await f.async_step_reauth({})
            try: r=await f.async_step_reauth_confirm({"tibber_token":tok}); return r.get("reason") or r.get("errors")
            except AbortFlow as x: return x.reason
    return asyncio.run(run())
for rule in (0,1):
    for tok,l in (("A2","same_account_new_token"),("B1","other_account_token")): R(f"{'finder_rule' if rule else 'shipped'}_{l}",go(tok,rule),"reason")
print("query sent:",seen[0]); R("query_asks_user_id",int("userId" in str(seen[0]))); tail()
