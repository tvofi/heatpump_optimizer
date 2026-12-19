"""D6 harness: the card's heat-price note vs the published heat_price.

Run from the worktree root: PYTHONPATH=tests/hastub python3 <this> [derate]
Instrumented symbols: heat_price.space_heat_cops / heat_price.heat_prices driven
exactly as coordinator.py:4938 does (partload_at=thermal_model.partload_factor).
Count key: steps whose published heat_price differs (>1e-3) from the note's
formula, price / planned COP at the step's start (result.space_cop), while the
card's en note still says "before part-load losses".
"""
import os, re, sys
from types import SimpleNamespace
sys.path.insert(0, os.getcwd())
from custom_components.heatpump_optimizer import heat_price
from custom_components.heatpump_optimizer.thermal_model import partload_factor

derate = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2
src = open("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", encoding="utf8").read()
note = re.search(r'"series\.heat_note":\s*"([^"]*)"', src).group(1)
claims_before = "before part-load losses" in note
params = SimpleNamespace(max_electrical_power=6.0, min_electrical_power=1.0, cop_partload_derate=derate)
prices = [1.0, 1.2, 0.8, 1.5]
result = SimpleNamespace(space_cop=[3.0, 3.0, 2.5, 3.5], power_schedule=[1.0, 3.0, 6.0, 4.5], prices=prices)
cops = heat_price.space_heat_cops(result, params, partload_factor)
published = heat_price.heat_prices(prices, cops, len(prices), False)
note_formula = [p / c for p, c in zip(prices, result.space_cop)]
mism = sum(1 for a, b in zip(published, note_formula) if a is None or abs(a - b) > 1e-3) if claims_before else 0
print(f"note={note!r}")
print(f"derate={derate} published={published} note_formula={[round(x,3) for x in note_formula]}")
print(f"RESULT heat_note_mismatches={mism}")
