"""V2 own harness, D2-k2-2.  From the worktree root: PYTHONPATH=tests/hastub:. python3 SCR/own/D2-k2-2.py
Metric: over every single-cell digit-swap typo of docs/configuration.md's example map
(each COP 'a.b' -> 'b.a', 12 cells), the count of typo maps the options flow accepts
(cop_law.map_errors returns {}) while the COP the model prices AT THAT NODE
(ThermalModel.compute_cop_dhw(outdoor, supply) under ThermalParameters.from_config)
exceeds the Carnot COP (S+273.15)/(S-T); plus the max eta over those nodes."""
import os, sys
sys.path[:0] = ["tests/hastub", ".", "tests"]
from custom_components.heatpump_optimizer import cop_law
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
import profiles
OUT = [-15.0, -7.0, 2.0, 7.0]
ROWS = {35.0: ["2.3", "2.8", "3.4", "4.1"], 45.0: ["1.9", "2.3", "2.8", "3.4"], 55.0: ["1.6", "1.9", "2.3", "2.7"]}
def text(rows):
    return "-15 -7 2 7\n" + "".join(f"{int(s)} " + " ".join(v) + "\n" for s, v in rows.items())
acc = sup = 0; etamax = 0.0; n = 0
base_ok = cop_law.map_errors(text(ROWS), "f") == {}
for s, vals in ROWS.items():
    for j, v in enumerate(vals):
        a, b = v.split(".")
        if a == b: continue
        rows = {k: list(x) for k, x in ROWS.items()}; rows[s][j] = f"{b}.{a}"
        n += 1
        ok = cop_law.map_errors(text(rows), "f") == {}
        m = ThermalModel(ThermalParameters.from_config(profiles.house(heat_pump_cop_map=text(rows))))
        cop = m.compute_cop_dhw(OUT[j], s)
        eta = cop / ((s + 273.15) / (s - OUT[j]))
        acc += ok; hit = ok and eta > 1.0; sup += hit; etamax = max(etamax, eta if ok else 0)
        print(f"RESULT cell[{s},{OUT[j]}] {v}->{b}.{a} accepted={int(ok)} priced_cop={cop:.3f} eta={eta:.3f}")
print(f"RESULT doc_map_accepted={int(base_ok)}")
print(f"RESULT typos={n} accepted={acc} accepted_super_carnot={sup} max_eta_accepted={etamax:.4f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
