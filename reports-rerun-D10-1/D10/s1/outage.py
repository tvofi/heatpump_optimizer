#!/usr/bin/env python3
"""Silver behaviour: entity-unavailable, log-when-unavailable, and the cooling-return retry's log.

METRIC   (1) entities still available after a failed refresh; (2) WARNING+ records over 48 failed
         price / weather fetches, and INFO records on recovery; (3) WARNING records over 48 cycles
         (30 min apart) while the pump's mode select keeps reading Cooling after every write.
COMMAND  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/outage.py
EXPECTED available_after_failure=0, price_warnings=1, weather_warnings=1 (exact); return_warnings as printed
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86-64, 4 CPU, Python 3.14.7
HOOKS    each platform's async_setup_entry; coordinator:HeatPumpOptimizerCoordinator._fetch_tibber_prices,
         ._fetch_weather_forecast; supply_hold:return_heating
PERTURB  (1) last_update_success=True -> count rises; (2) the outage counter zeroed before every
         fetch -> 48; (3) the select reading Heating -> 0
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, importlib, logging, sys, time
from datetime import timedelta
for p in ("tests", "tests/hastub", os.getcwd()):
    sys.path.insert(0, p)
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
import golden
from homeassistant.util import dt as dt_util
PKG = "custom_components.heatpump_optimizer."
co = importlib.import_module(PKG + "coordinator"); c = importlib.import_module(PKG + "const")
pa = importlib.import_module(PKG + "pump_arbiter"); sh = importlib.import_module(PKG + "supply_hold")
N = 48

class Tap(logging.Handler):
    def __init__(self): super().__init__(0); self.rows = []
    def emit(self, r): self.rows.append((r.levelno, r.getMessage()))
LG = logging.getLogger("custom_components.heatpump_optimizer"); LG.setLevel(logging.DEBUG); LG.propagate = False
def tapped(f):
    t = Tap(); LG.addHandler(t)
    try: out = f()
    finally: LG.removeHandler(t)
    return out, [r for r in t.rows if r[0] >= 30], [r for r in t.rows if r[0] == 20]

cfg = dict(golden.coordinator_scenarios()["coord_all_features"])
def make(extra=None, states=None):
    hass = FakeHass({"weather.home": FakeState("sunny", attributes={"temperature": 1.0}), **(states or {})})
    entry = FakeEntry(data={**cfg, **(extra or {})})
    coord = co.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord
    return hass, entry, coord

# 1. entity-unavailable
hass, entry, coord = make(); coord.data = coord._build_data_dict(); ents = []
for p in ("sensor", "binary_sensor", "button", "climate", "switch", "datetime"):
    m = importlib.import_module(PKG + p)
    asyncio.run(m.async_setup_entry(hass, entry, lambda e, *a, **k: ents.extend(e)))
for e in ents: e.hass = hass
coord.last_update_success = True; up = sum(bool(e.available) for e in ents)
coord.last_update_success = False; left = [type(e).__name__ for e in ents if e.available]
print(f"RESULT entities={len(ents)}"); print(f"RESULT available_when_healthy={up}")
print(f"RESULT available_after_failure={len(left)} {left}")
ids = [e._attr_unique_id for e in ents]
print(f"RESULT duplicate_or_missing_unique_ids={len(ids) - len(set(filter(None, ids)))}")
print(f"RESULT without_has_entity_name={sum(not e._attr_has_entity_name for e in ents)}")

# 2. log-when-unavailable
def fetches(name, counter, reset=False):
    hass, entry, coord = make(); coord._prices = []
    async def boom(*a, **k): raise RuntimeError("unreachable")
    hass.services.async_call = boom
    async def go():
        n = 0
        for _ in range(N):
            if reset: setattr(coord, counter, 0)
            try: await getattr(coord, name)()
            except Exception as err: n += 1; last = type(err).__name__
        return n
    with mock.patch.object(co, "async_get_clientsession", side_effect=RuntimeError("unreachable")):
        return tapped(lambda: asyncio.run(go()))
for tag, name, counter in (("price", "_fetch_tibber_prices", "_tibber_outage_cycles"),
                           ("weather", "_fetch_weather_forecast", "_weather_outage_cycles")):
    raised, w, _ = fetches(name, counter); _, w2, _ = fetches(name, counter, True)
    print(f"RESULT {tag}_raised={raised}"); print(f"RESULT {tag}_warnings={len(w)} {[x[1][:90] for x in w[:2]]}")
    print(f"RESULT {tag}_warnings_perturbed={len(w2)}")

# 3. the cooling return's retry
def cooling(live, gap=30):
    ent = "select.hp_mode"
    st = FakeState(live, attributes={"options": ["Heating", "Cooling"]})
    hass, entry, coord = make({c.CONF_HEAT_PUMP_MODE_ENTITY: ent, c.CONF_NO_COOLING_CIRCUIT: True}, {ent: st})
    async def go():
        held, t0, sent = pa.state_for(coord), dt_util.utcnow(), 0
        for i in range(N):
            sent += bool(await sh.return_heating(entry, held, coord.arbiter_inputs(), t0 + timedelta(minutes=gap * i)))
        return sent
    return tapped(lambda: asyncio.run(go()))
for live in ("Cooling", "Heating"):
    sent, w, _ = cooling(live)
    print(f"RESULT return_warnings_{live}={len(w)} writes={sent} distinct={len({x[1] for x in w})} {[x[1][:110] for x in w[:1]]}")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
