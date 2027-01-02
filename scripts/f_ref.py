"""Scene F: sign-in refused for good after a crash with the pump held off. Setups tried, and what the record still holds armed."""
from plant import *
from b_home import HOUSES
async def one(house, **extra):
    k = {a: dict(v) if isinstance(v, dict) else v for a, v in HOUSES[house].items()}; h = await House(**k, room=22.6).boot(); await h.go(60); was = h.told()
    h.auth = False; tries, real = [], h.load; SIM.mono = 0; held = []
    async def load():
        tries.append(round(SIM.mono / 60)); await real()
        held.append(sorted((off_restore._RECORDS.get(h.entry) or types.SimpleNamespace(armed={})).armed))
    h.load = load; n = len(h.log); await h.crash(5); await h.go(150)
    return dict(tries=len(tries), first=tries[:5], armed_first=held[0], armed_after=held[1:4], last=held[-1], writes=[(e, v) for _t, e, v in h.log[n:]][:12], n_writes=len(h.log) - n)
for x in sys.argv[1:]: print("RESULT F", os.path.basename(os.getcwd()), x, run(one(x)), flush=True)
