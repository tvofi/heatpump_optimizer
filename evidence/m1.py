import json
S="features_surface.py";F="features_model.py";W="wood_advisor.py"
ss="scenario_savings.py";so="scenario_offer.py";hy="hybrid_source.py";hp="heat_price.py";wf="wood_fuel.py"
m=[
["null",ss,"import math","import math",[S,F,W,"features_inputs.py"]],
["4702-extract-none-guard",so,"        if v is None or not math.isfinite(v):","        if False:",[S]],
["4702-kWh-passthrough",so,"    return normalizer(val, src_unit)","    return val if normalizer(val, src_unit) is None else normalizer(val, src_unit)",[S]],
["4702-nonmodel-dst",so,"        return val if src_unit == dst else None","        return val",[S]],
["4701-offer-seam",so,"        if scenario_savings.currency_mismatch(ent_cur, feed_currency, currency_factor):","        if False:",[S]],
["4701-helper-tol",ss,"abs(f - 1.0) < 1e-12","abs(f - 1.0) < 1e-6",[S]],
["4701-status-factor",ss,"    if f is None or f <= 0.0:\n        return \"entity_unavailable\"","    if False:\n        return \"entity_unavailable\"",[S]],
["4701-check-status",ss,"    if cur_status != \"ok\":\n        return None, cur_status","    if False:\n        return None, cur_status",[S]],
["4708-label-rounded",hy,"for hc in raw_costs]","for hc in pump_heat_cost]",[F]],
["4708-raw-round",hp,"            out.append(price / cop)","            out.append(round(price / cop, 3))",[F,W]],
["4705-available-step",hy,"    capacity, hold = (finite_float(config.get(key, 0.0)) or 0.0","    capacity, hold = ((config.get(key, 0.0) if isinstance(config.get(key, 0.0), (int, float)) else 0.0) or 0.0",[F]],
["4708-runs-ignored",wf,"        bool(on) and pump_cost is not None","        pump_cost is not None",[W]],
["4708-le",wf,"wood_sek < pump_cost","wood_sek <= pump_cost",[W]],
]
json.dump(m,open("/root/m1.json","w"))
