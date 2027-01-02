"""The reviewer's own one-line changes, one or more per changed rule, none of them in the earlier list; run by that list's driver (mutate.py)."""
import sys, mutate as m
from mutate import D, C, B, L, I, G, P
R_, S = P + "room_history.py", P + "store_schema.py"
m.MUTANTS = {
    "room: the list before the sensor": (D, '"room": listed_c if room is None else room', '"room": room if listed_c is None else listed_c'),
    "room: never the list": (D, '"room": listed_c if room is None else room', '"room": room'),
    "sun: the held value": (C, "self._solar_radiation if self._open_meteo or self._reading_ok(CONF_SOLAR_RADIATION_ENTITY) else None)", "self._solar_radiation)"),
    "sun: only the sensor": (C, "self._solar_radiation if self._open_meteo or self._reading_ok(", "self._solar_radiation if self._reading_ok("),
    "tank and buffer changed over": (D, '"tank": reader.read(CONF_DHW_TEMP_ENTITY)', '"tank": reader.read(CONF_BUFFER_TANK_TEMP_ENTITY)'),
    "rows ahead of the newest dropped from the file": (D, "v * QUARTERS + place > self.last - QUARTERS", "0 <= self.last - v * QUARTERS - place < QUARTERS"),
    "recent changes the memory": (D, "        return replace(self, cells=cells)", "        self.cells = cells\n        return self"),
    "close: the quarter after": (D, "self.ring.last = int((now.timestamp() - 1.0) // STEP_S)", "self.ring.last = int((now.timestamp() + 900.0) // STEP_S)"),
    "close: nothing settled first": (D, "        self.credit(now, run)\n        self.take()\n", "        self.credit(now, run)\n"),
    "held: never forgotten": (D, "known = self.value is not None and now - self.at <= HELD_MAX_S", "known = self.value is not None"),
    "held: at stands still": (D, "        self.at = now\n        return spans", "        return spans"),
    "price of the last stretch": (D, '"price": priced[0][1]', '"price": priced[-1][1] + 0.01'),
    "asked energy called measured": (D, '"metered": float(measured)', '"metered": float(not measured)'),
    "a lost load is a loaded one": (D, 'no save is made until it reads: %s", err)\n        return\n', 'no save is made until it reads: %s", err)\n        rec.loaded = True\n        return\n'),
    "the save time moves on a failure": (D, "lambda: rec.store.async_save(lambda: stored(rec.ring))):\n        rec.saved_at", "lambda: rec.store.async_save(lambda: stored(rec.ring))) is not None:\n        rec.saved_at"),
    "codes not bound when read": (D, "len(ring.codes) - 1 if name in WHY else hi", "hi"),
    "tally codes not bound": (D, "any(c is not None and c >= len(codes) for c in action)", "False"),
    "totals: hot water counted as space": (L, '"space_energy_kwh": self.energy_kwh - self.dhw_kwh', '"space_energy_kwh": self.energy_kwh'),
    "parts: fee and scenario changed over": (L, "[p.fee for p in pieces], [p.scenario_price for p in pieces]", "[p.scenario_price for p in pieces], [p.fee for p in pieces]"),
    "room history: bounds without the scale": (R_, "(_RANGES[name][0] * SCALE, _RANGES[name][1] * SCALE)", "_RANGES[name]"),
    "removed: the store of another entry": (D, "await _new_record(hass, entry.entry_id).store.async_remove()", 'await _new_record(hass, "x").store.async_remove()'),
    "a second read of the cycle each time": (D, "    if not rec.loaded:\n        await _load(rec)", "    if True:\n        await _load(rec)"),
}
m.PRELUDE += '''
from harness import FakeEntry, FakeHass, ha_setup_entry as _fl_setup_entry, ha_unload_entry as _fl_unload_entry
_FL_LC_DATA = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home"}
def _fl_seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    now = _ss_dt.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(entity_id, FakeState(str(base), attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.1 * (h % 4), 3)} for h in range(hours)]}))
'''
# only the record's own part runs: a change that other parts of the suite guard says so in its name
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    import os
    tree, work, *names = sys.argv[1:]
    os.makedirs(work, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for name, bad, why in pool.map(m.one, [(os.path.abspath(tree), os.path.abspath(work), n, 0) for n in names or ["no change", *m.MUTANTS]]):
            print(f"{name}: " + (why if bad is None else "no check sees it" if not bad else f"seen by {len(bad)}: {bad[0]}"), flush=True)
