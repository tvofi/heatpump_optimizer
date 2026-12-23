"""Metric (key: the sentences narrative.render returns for plans optimizer.classify_space_steps labelled):
 weather_false = kWh told as "pre-heating before colder weather" on a plan whose outdoor temperature is constant and whose wind only drops
   after the heated steps; solar_overstated = kWh told as "covered by solar surplus" minus the kWh the surplus could cover.
Expected: weather 6.0 kWh, solar told 18.0 kWh against 0.9 kWh covered; exact.
Perturbation: --exact replaces the two branches' inputs with none (loss factors flat, surplus below 1e-6) -> both to zero.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s6/narrative_claims.py [--exact]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
import numpy as np
O, N, TM = E.M("optimizer"), E.M("narrative"), E.M("thermal_model")
exact = "--exact" in sys.argv
n, dt = 96, 0.25
prices = np.linspace(1.0, 2.0, n)
room, floor = np.full(n + 1, 21.0), np.full(n, 19.0)
power = np.zeros(n); power[8:20] = 2.0            # 12 steps x 2 kW = 6 kWh
wind = np.full(n, 1.0); wind[8:20] = 9.0          # the wind blows only while the pump heats; the forecast after is calm
if exact: wind[:] = 1.0
model = TM.ThermalModel(TM.ThermalParameters.from_config({}))
def story(power, factors, surplus):
    codes = O.classify_space_steps(power, prices, room, floor, factors, surplus, n)
    items = N.build({"powers": list(power), "prices": list(prices), "reasons": codes}, {"powers": [], "prices": [], "reasons": []}, dt)
    for lang in ("en", "de"): print(lang, N.render(items, lang, "SEK"))
    return {i["reason"]: i for i in items}
w = story(power, O._weather_loss_factors(model, wind, np.zeros(n), n), None)
told = w.get("preheat_weather", {"kwh": 0.0})["kwh"]
print(f"RESULT weather_false={told:.2f} kWh (outdoor temperature constant, wind falls afterwards)")
p2 = np.zeros(n); p2[40:64] = 3.0                 # 24 steps x 3 kW = 18 kWh
s = np.zeros(n); s[40:64] = 0.0 if exact else 0.15    # 0.15 kW surplus covers 5 %
r = story(p2, np.ones(n), s)
sol = r.get("solar_surplus", {"kwh": 0.0})["kwh"]; can = float(np.sum(np.minimum(p2, s)) * dt)
print(f"RESULT solar_told={sol:.2f} kWh"); print(f"RESULT solar_covered={can:.2f} kWh"); print(f"RESULT solar_overstated={max(sol - can, 0):.2f} kWh")
