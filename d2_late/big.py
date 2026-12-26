for v, sign in ((1000.0, 1), (1000.0, -1), (750.0, 1)):
    for c in (21.2, 21.3, 21.5, 23.0):
        r = _cbs_tied(sign, (c, (0.5, 1.5), 55.0), volume=v)
        print("store", v, "maximum", c, "order", sign, "missed at price", round(r.dhw_breach_cost, 1), "objective", round(r.objective_value, 3), "bill", round(r.predicted_cost, 3), flush=True)
