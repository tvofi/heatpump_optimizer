import json
S="features_surface.py";I="features_inputs.py"
ss="scenario_savings.py";so="scenario_offer.py"
m=[
["4700-book-gate-off",ss,"    if not cfg.scenario_savings_enabled or not primary_settled or baseline_kw is None:\n        return\n    if dt","    if False:\n        return\n    if dt",[S]],
["4700-book-gate-enabled-only",ss,"    if not cfg.scenario_savings_enabled or not primary_settled or baseline_kw is None:\n        return\n    if dt","    if not primary_settled or baseline_kw is None:\n        return\n    if dt",[S]],
["4700-book-gate-settled-only",ss,"    if not cfg.scenario_savings_enabled or not primary_settled or baseline_kw is None:\n        return\n    if dt","    if not cfg.scenario_savings_enabled or baseline_kw is None:\n        return\n    if dt",[S]],
["4700-weight-clamp",ss,"    demand_th = max(0.0, u_calm * (t_target - t_out) - p.internal_gains)\n    return min(p.max_electrical_power, max(0.0, demand_th / cop_h))","    demand_th = u_calm * (t_target - t_out) - p.internal_gains\n    return min(p.max_electrical_power, demand_th / cop_h)",[S]],
["4700-weight-maxpower",ss,"    return min(p.max_electrical_power, max(0.0, demand_th / cop_h))","    return max(0.0, demand_th / cop_h)",[S]],
["4700-backfill-clamp",ss,"        e_h = max(0.0, e_raw) * a_coeff","        e_h = e_raw * a_coeff",[S]],
["4700-coverage-boolop",ss,"eligible_h > 0 and key == open_m","eligible_h > 0 or key == open_m",[S]],
["4700-coverage-other",ss,"(other_basis or denom <= 0)","(other_basis and denom <= 0)",[S]],
]
json.dump(m,open("/root/m2.json","w"))
