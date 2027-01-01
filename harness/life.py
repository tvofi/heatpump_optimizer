"""Reviewer's own: a home through migration, load, cycle step, options save, rollback and reset undo. Run from a tree root."""
import asyncio, json, logging, sys
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]; logging.disable(50)
from harness import FakeEntry, FakeHass, FakeState
import profiles
import heatpump_optimizer as integ
from heatpump_optimizer import coordinator as co, const
from homeassistant.helpers import storage
MINOR = const.CONFIG_ENTRY_MINOR_VERSION
REC = lambda c, l=None, **k: {"configured_weight": c, "learned_weight": l or c, "evidence": 0.0, "overrides": 0, "history": [], **k}
N = 0
def home(weight, feed="EUR/kWh", inst="EUR", minor=4, learn=False, state="0.2"):
    global N; N += 1
    h = FakeHass(); h.config.currency = inst
    if feed: h.states.set("sensor.feed", FakeState(state, unit=feed))
    e = FakeEntry(data={**profiles.house(), "weather_entity": "weather.home", "price_source": "entity", "price_entity": "sensor.feed"},
                  options={"comfort_weight": weight, "comfort_learning_enabled": learn})
    e.entry_id = f"life{N}"; e.version, e.minor_version = 7, minor
    return h, e
async def start(h, e, stored=None):
    await integ.async_migrate_entry(h, e)
    c = co.HeatPumpOptimizerCoordinator(h, e)
    if stored is not None: storage._DISK[c._accuracy_store._store_key] = json.dumps(stored)
    await c._async_load_accuracy(); return c
async def cycle(c):
    c._prices = [{"total": .2}]
    await c._async_save_accuracy(); await co._async_restate_comfort(c)
def force(c):
    f = c._solve_hubs(96, banded=True)[0]; return round(f.comfort_weight, 2), round(f.money_level, 4)
def w(e): return {**e.data, **e.options}.get("comfort_weight"), {**e.data, **e.options}.get("comfort_weight_old_scale")
async def main():
    # 1 typed again after the update, then the one-click or automatic rollback to a pre-update snapshot
    h, e = home(.5); c = await start(h, e, {"comfort": REC(.5)}); snap = {"comfort": REC(.5)}
    await cycle(c); print("1 restated", w(e)); c = await start(h, e)
    e.options = {**e.options, "comfort_weight": .5}; c = await start(h, e); await cycle(c); print("1 typed 0.5 again", w(e), force(c))
    c._apply_learner_payloads(snap); await cycle(c); print("1 after rollback to the old snapshot", w(e), force(c))
    # 2 a krona home's mark
    h, e = home(.5, "SEK/kWh", "SEK"); c = await start(h, e, {"comfort": REC(.5)})
    pubs = []; P = co.CoordinatorContext.publish_config
    co.CoordinatorContext.publish_config = staticmethod(lambda *a, **k: (pubs.append(1), P(*a, **k))[1])
    for _ in range(3): await cycle(c)
    print("2 krona after 3 cycles", w(e), force(c), "publishes", len(pubs)); co.CoordinatorContext.publish_config = P
    # the owner then types a weight, and the home later gets a euro feed
    e.options = {**e.options, "comfort_weight": 1.0}; c = await start(h, e); 
    h.states.set("sensor.feed", FakeState("0.2", unit="EUR/kWh")); h.config.currency = "EUR"; c = await start(h, e); await cycle(c)
    print("2 krona home typed 1.0, moved to a euro feed", w(e), force(c))
    h, e = home(.5, "SEK/kWh", "SEK"); c = await start(h, e, {"comfort": REC(.5)}); await cycle(c)
    h.states.set("sensor.feed", FakeState("0.2", unit="EUR/kWh")); h.config.currency = "EUR"; c = await start(h, e); await cycle(c)
    print("2b krona home kept 0.5, moved to a euro feed", w(e), force(c))
    # 3 fresh euro home
    h, e = home(.5, minor=MINOR); c = await start(h, e); await cycle(c); print("3 new euro home typed 0.5", w(e), force(c))
    # 4 euro feed, krona instance, feed unavailable when the state is read, up when prices are
    h, e = home(.5, "EUR/kWh", "SEK", state="unavailable"); h.states.set("sensor.feed", FakeState("unavailable", unit=None))
    c = await start(h, e, {"comfort": REC(.5)}); print("4 currency at start", c.currency, force(c))
    h.states.set("sensor.feed", FakeState("0.2", unit="EUR/kWh")); await cycle(c); print("4 after the cycle", w(e), c.currency, c._comfort_learner.per_currency)
    await c._update_current_state(); await cycle(c); print("4 after the next cycle", w(e), c.currency, force(c))
    # 5 options saved before any price is held
    h, e = home(.5); c = await start(h, e, {"comfort": REC(.5)}); e.options = {**e.options, "comfort_weight": 2.0}
    c = await start(h, e); await cycle(c); print("5 typed 2.0 before the first prices", w(e), force(c))
    # 6 learning on at minor 4
    for cf, l in ((5., 1.), (5., 12.), (.5, 1.), (20., 30.)):
        h, e = home(cf, learn=True); c = await start(h, e, {"comfort": REC(cf, l)}); f0 = force(c); await cycle(c); print("6 learning", cf, l, f0, "->", force(c), w(e))
    # 7 back to 12.0.0 semantic: entry minor stays; learned store loses the mark
    h, e = home(.5); c = await start(h, e, {"comfort": REC(.5)}); await cycle(c); e.options["comfort_weight"] = .3
    c = await start(h, e, {"comfort": REC(.3)}); await cycle(c); print("7 back on the old release typed 0.3, then updated again", w(e), force(c))
asyncio.run(main())
