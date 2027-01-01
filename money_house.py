"""What a house of each currency plans with, and what an update does to a stored comfort weight, through the coordinator.

Run from a patched tree: PYTHONPATH=tests/hastub python3 money_house.py
"""
import asyncio, logging, sys
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
import profiles
from heatpump_optimizer.comfort_learning import ComfortLearner
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator


def house(instance, feed, weight, old, learned=None, enabled=False, prices=True):
    hass = FakeHass(); hass.config.currency = instance
    data = {**profiles.house(), "weather_entity": "weather.home", "comfort_weight": weight, "comfort_learning_enabled": enabled}
    if feed:
        data.update(price_source="entity", price_entity="sensor.feed"); hass.states.set("sensor.feed", FakeState("1", unit=feed))
    else:
        data["tibber_token"] = "x"
    entry = FakeEntry(data=data); wrote = []
    hass.config_entries.async_update_entry = lambda e, **k: wrote.append(k["options"]["comfort_weight"])
    c = HeatPumpOptimizerCoordinator(hass, entry)
    rec = {"configured_weight": weight, "learned_weight": learned or weight, "evidence": 0.0, "overrides": 0, **({} if old else {"per_currency": True})}
    c._comfort_learner = ComfortLearner.from_dict(rec, weight)
    c._prices = [{"total": 1.0}] if prices else []

    async def go():
        async def ready(): return None
        async def saved(): return None
        c._accuracy_store.async_wait_for_read = ready; c._accuracy_store.async_save_if_changed = lambda d: saved()
        await c._async_save_accuracy(); await c._async_save_accuracy()
    asyncio.run(go())
    cfg = c._solve_hubs(96, banded=True)[0]
    return cfg, wrote, c._comfort_learner


if __name__ == "__main__":
    print("instance feed weight record learned | level weight in force, entry written")
    for a in [("SEK", "SEK/kWh", 5.0, True), ("SEK", None, 0.5, True), ("SEK", "öre/kWh", 2.0, True), ("EUR", "EUR/kWh", 5.0, True), ("EUR", "EUR/kWh", 3.0, True),
              ("EUR", "EUR/kWh", 0.5, True), ("EUR", "EUR/kWh", 0.2, True), ("EUR", "EUR/kWh", 0.1, True), ("EUR", "EUR/kWh", 10.0, True), ("EUR", "EUR/kWh", 0.5, False), ("EUR", "ct/kWh", 0.3, True),
              ("SEK", "EUR/kWh", 0.3, True), ("EUR", "SEK/kWh", 0.3, True), ("EUR", None, 5.0, True), ("NOK", "NOK/kWh", 2.0, True), ("JPY", "JPY/kWh", 5.0, True), ("JPY", "JPY/kWh", 20.0, True),
              ("ARS", "ARS/kWh", 5.0, True), ("XYZ", "XYZ/kWh", 2.0, True), ("EUR", "EUR/kWh", 5.0, True, 1.0, True), ("EUR", "EUR/kWh", 5.0, True, 9.0, True), ("SEK", "SEK/kWh", 5.0, True, 1.0, True),
              ("EUR", "EUR/kWh", 0.5, True, None, False, False)]:
        cfg, wrote, l = house(*a)
        print(*a, "|", round(cfg.money_level, 4), cfg.comfort_weight, wrote, "marked" if l.per_currency else "waits", "stored", l.configured_weight, l.learned_weight)
