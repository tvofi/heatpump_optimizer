"""Count entities each platform's real async_setup_entry adds for a default entry.
Run: PYTHONPATH=tests/hastub:tests python3 <this>"""
import asyncio,sys,collections
sys.path.insert(0,'.'); sys.path.insert(0,'tests')
from harness import FakeHass, FakeEntry, FakeCoordinator
from custom_components.heatpump_optimizer import const
import importlib
FakeCoordinator._mold_floor_series = lambda self, outdoor, target_cap=None: None
cnt=collections.Counter(); ids=[]
for p in const.PLATFORMS:
    mod=importlib.import_module('custom_components.heatpump_optimizer.'+str(p))
    hass=FakeHass(); entry=FakeEntry(); added=[]
    def add(es, *a, **k):
        for e in es: e.hass=hass
        added.extend(es)
    entry.runtime_data=FakeCoordinator({})
    asyncio.run(mod.async_setup_entry(hass,entry,add))
    cnt[str(p)]=len(added)
    ids+= [(str(p),getattr(e,'_attr_translation_key',None),getattr(e,'_attr_unique_id',None)) for e in added]
print(dict(cnt)); print('RESULT entities=%d'%sum(cnt.values()))
if '-v' in sys.argv:
    for i in ids: print(*i)
