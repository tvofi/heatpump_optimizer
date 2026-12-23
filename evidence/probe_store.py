# reviewer's probe: a pre-upgrade duty log holding "unknown" loaded through the production store
import sys, os, asyncio, logging, json
sys.path[:0]=["tests/hastub","tests","custom_components"]
logging.basicConfig(level=logging.WARNING, format="LOG %(levelname)s %(name)s %(message).300s", stream=sys.stdout)
from datetime import timedelta
from harness import FakeHass
from homeassistant.helpers import storage, issue_registry as ir
from homeassistant.util import dt as dt_util
from heatpump_optimizer import arbiter_record as rec, store as S, duty_ledger as D
from heatpump_optimizer.plan_step import plan_step_start
now=plan_step_start(dt_util.now())-timedelta(minutes=60)
def row(k,v): return {"start":(now+timedelta(minutes=15*k)).isoformat(),"planned":"dhw","actual":None,"verdict":v,"tank_open":None,"tank_close":None,"writes":[]}
def load(vs):
    storage._DISK.clear(); storage._VERSIONS.clear()
    h=FakeHass({}); st=rec.store_of(h,"dl"); asyncio.run(st.async_save({"written":{},"log":[row(i,v) for i,v in enumerate(vs)]}))
    f=rec.ArbiterState(); st2=rec.store_of(h,"dl"); asyncio.run(rec.load_record(f,lambda: st2,h))
    print(vs,"->",[r["verdict"] for r in f.log],"disk keys",sorted(storage._DISK))
    print("  store attrs",{k:repr(v)[:300] for k,v in vars(st2).items() if any(w in k for w in ("quar","bound","refus","reject","repair","report"))})
load(["delivered","unknown","delivered"]); load(["delivered","bogus","delivered"]); load(["delivered","delivered"])
