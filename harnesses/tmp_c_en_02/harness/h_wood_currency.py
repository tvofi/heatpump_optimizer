"""Unit 908: simulate_plan wood price 'in SEK' -- does the code read it in SEK or in the feed currency? RESULT false_rows=<n>."""
import inspect, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import setup
root, en, m = setup()
wf = m("wood_fuel")
text = en["services"]["simulate_plan"]["fields"]["wood_price_sek_m3"]["description"]
sig = inspect.signature(wf.wood_sek_per_kwh)
src = inspect.getsource(wf)
converts = any(k in sig.parameters for k in ("currency", "money_scale")) or "money_scale(" in src
# the per-kWh wood cost the what-if compares with the feed's per-kWh prices: identical for any currency
a = wf.wood_sek_per_kwh(700.0, "birch", "packed", 80.0)
says_feed = "the firewood price must be entered in {feed}" in en["issues"]["price_currency_mismatch"]["description"]
claims_sek = " SEK " in f" {text} "
false = int(claims_sek and not converts)
eff = en["services"]["simulate_plan"]["fields"]["wood_furnace_efficiency"]["description"]
null = "percent" in eff and "10.0 <= eff <= 95.0" in src
print(f"wood_sek_per_kwh{sig} = {a:.4f}/kWh for 700/m3 (no currency input: converts={converts}); compared raw with feed prices")
print(f"price_currency_mismatch states firewood price is entered in the feed currency: {says_feed}")
print(f"null control: efficiency 'in percent' matches the 10..95 check: {null}")
print(f"RESULT false_rows={false} null_control_ok={null}")
