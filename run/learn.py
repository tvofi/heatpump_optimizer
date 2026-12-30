"""Learned edits before/after over houses: argv worktree. Prints rate,samples the model reads after an options edit / none / clamp cases."""
import sys, os, asyncio
wt = sys.argv[1]; os.chdir(wt)
sys.path[:0] = [wt + "/tests", wt + "/tests/hastub", wt + "/custom_components"]
from types import SimpleNamespace as N
from heatpump_optimizer import dhw_learning as d
def mk(rate, vol=300.0, room=20.0):
    p = N(dhw_cooling_rate=rate, dhw_tank_volume=vol, tank_room_temp=room); saves = []
    def pub(**k): p.__dict__.update(k)
    async def save(): saves.append(1)
    return d.StandbyCooling(lambda: p, pub, save), p, saves
def start(stored, rate, **k):
    s, p, saves = mk(rate, **k)
    f = getattr(s, "async_restore", None)
    if f: asyncio.run(f(dict(stored)))
    else: s.load(dict(stored))
    return round(p.dhw_cooling_rate, 4), s.samples, len(saves)
full = lambda c, r, n, v=300.0: {"cooling_rate": r, "cooling_samples": n, "cooling_configured": c, "cooling_tank_volume": v}
for name, st, rate in [
  ("null unchanged", full(.5, .3, 300), .5), ("edited", full(.5, .3, 300), .9), ("edited 0 samples", full(.5, .5, 0), .9),
  ("legacy 0 samples edited", {"cooling_rate": .3, "cooling_samples": 0}, .9),
  ("legacy learned + unchanged", {"cooling_rate": .3, "cooling_samples": 300}, .5),
  ("legacy learned + edited while down", {"cooling_rate": .3, "cooling_samples": 300}, .9),
  ("legacy no count", {"cooling_rate": .3}, .9),
  ("configured below domain", full(.01, .3, 300), .01), ("configured junk str", full("x", .3, 300), .5),
  ("configured NaN", full(float("nan"), .3, 300), .5), ("configured int-equal", full(1, .3, 300), 1.0),
  ("configured None stored", full(None, .3, 300), .9), ("empty store", {}, .9)]:
    print(f"{name:38s}", start(st, rate))
