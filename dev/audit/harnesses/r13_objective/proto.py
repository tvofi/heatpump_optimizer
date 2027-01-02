"""Puts this design's arms behind DOB on the solve record's head: python3 proto4.py TREE. Throwaway."""
import sys
P = sys.argv[1] + "/custom_components/heatpump_optimizer/optimizer.py"
s = open(P).read()


def put(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old)
    s = s.replace(old, new)


put("_LOGGER = logging.getLogger(__name__)\n", '''_LOGGER = logging.getLogger(__name__)
import os as _os
_ARM = frozenset(x.partition("=")[0] for x in _os.environ.get("DOB", "").split(",") if x)
''')
# starts inside their box, no refill price under zero
put("    candidates = move_starts(list(candidates), maxiter)\n", '''    if "clip" in _ARM:
        candidates = _in_box(candidates, bounds)
    candidates = move_starts(list(candidates), maxiter)
''')
put("    return float(np.percentile(prices, 100.0 * _REFILL_PRICE_QUANTILE))\n", '''    price = float(np.percentile(prices, 100.0 * _REFILL_PRICE_QUANTILE))
    return max(0.0, price) if "refill" in _ARM else price
''')
# the smoothed stage, one for floors and groups, room and hot-water path
put("def _gil_yield() -> None:\n", '''def _in_box(starts: list[np.ndarray], bounds: list[tuple[float, float]]) -> list[np.ndarray]:
    lo, hi = np.array(bounds, dtype=float).T
    return [np.asarray(np.clip(x, lo, hi), dtype=float) for x in starts]


def _smoothed(
    opt: HeatPumpOptimizer, pair: tuple[Any, Any], bounds: list[tuple[float, float]], keep: str,
    cands: list[np.ndarray], maxiter: int, args: tuple[Any, ...] = (),
) -> list[np.ndarray]:
    """Starts moved over the smoothed objective, the two lowest kept, beside the best ("best") or every ("all") start as it stood."""
    if not (params := opt.model.params).several_zones:
        return cands
    cands = _unique_starts(_in_box(cands, bounds))

    def score(rows: list[np.ndarray]) -> list[int]:
        cost = np.asarray(pair[1](np.array(rows), *args), dtype=float)
        return list(np.argsort(cost, kind="stable"))
    opt._breach_width_k, opt._floor_l1_scale = (
        (0.0, 1.0 / len(zone_table(params))) if params.nzone_active else (_CONTINUATION_WIDTH_K, 1.0))
    try:
        moved = [np.asarray(_lbfgsb_run(*pair, x, bounds, args, maxiter).x, dtype=float) for x in cands]
    finally:
        opt._breach_width_k, opt._floor_l1_scale = 0.0, 1.0
    kept = [moved[i] for i in score(moved)[:_CONTINUATION_KEPT]]
    return _unique_starts([*cands, *kept] if keep == "all" else [*kept, cands[score(cands)[0]]])


def _gil_yield() -> None:
''')
put('''        **({"move_starts": partial(_with_group_continuation, opt, 0, pair, bounds, args=(dhw_plan,))}
           if opt.model.params.nzone_active else {}))
''', '''        **({"move_starts": partial(_smoothed, opt, pair, bounds, "best", args=(dhw_plan,))}
           if "grp" in _ARM and opt.model.params.nzone_active else
           {"move_starts": partial(_with_group_continuation, opt, 0, pair, bounds, args=(dhw_plan,))}
           if opt.model.params.nzone_active else
           {"move_starts": partial(_smoothed, opt, pair, bounds, "all" if "contu" in _ARM else "best", args=(dhw_plan,))}
           if {"cont", "contu"} & _ARM else {}))
''')
put('''            partial(_with_group_continuation, self, len(h.extra_starts or ()), (descent, descent_batch), bounds)
''', '''            partial(_smoothed, self, (descent, descent_batch), bounds, "best") if "grp" in _ARM and self.model.params.nzone_active else
            partial(_with_group_continuation, self, len(h.extra_starts or ()), (descent, descent_batch), bounds)
''')
# the second descent after the first one, from its two lowest ends: the plan of today stays in the race
put("""           if {"cont", "contu"} & _ARM else {}))
    return res
""", """           if {"cont", "contu"} & _ARM else {}))
    if "late" not in _ARM or opt.model.params.nzone_active or not opt.model.params.several_zones:
        return res
    ends = [np.asarray(x, dtype=float) for x in res.ends[:_CONTINUATION_KEPT]]
    moved = _smoothed(opt, pair, bounds, "best", ends, 300, (dhw_plan,))[:-1]
    if not moved:
        return res
    again = _multi_start_minimize(pair[0], moved, bounds, args=(dhw_plan,), maxiter=300, batch_objective=pair[1])
    low, high = (again, res) if again.fun < res.fun else (res, again)
    low.evaluations, low.ends = res.evaluations + again.evaluations, np.array(_unique_starts([*low.ends, *high.ends]))
    return low
""")
# four refined
put("descents(_RESOLVED_CANDIDATES, len(plans[0]))",
    'descents(min(len(plans), 4 if "four" in _ARM else _RESOLVED_CANDIDATES), len(plans[0]))')
# peak smoothing, by the head's own relaxed peak term
put("    return cfg.peak_price_per_kw > 0 and cfg.peak_count > 1 and", '''    if "hinge" in _ARM:
        return cfg.peak_price_per_kw > 0
    return cfg.peak_price_per_kw > 0 and cfg.peak_count > 1 and''')
# the pull towards the day temperature
put("                   np.maximum(comfort_targets - temp_min_bounds, 1.0))\n", '''                   np.maximum((_band_targets(self.config, h, comfort_targets) if "band" in _ARM else comfort_targets) - temp_min_bounds, 1.0))
''')
put("def _comfort_bounds(\n", '''def _band_targets(config: OptimizationConfig, h: Any, targets: np.ndarray) -> np.ndarray:
    """``targets`` with the shipped day temperature on the day's steps, away and holidays as they are."""
    rows = np.atleast_2d(np.array(targets, dtype=float))
    whens = h.timestamps if h.timestamps is not None else [None] * len(h.step_hours)
    for own, row in zip(zone_configs(config) if np.ndim(targets) > 1 else [config], rows):
        for i, (hour, when) in enumerate(zip(h.step_hours, whens)):
            _, _, start, end = own._comfort_pair(when)
            if start <= hour < end and own.in_force_at(when) is own and own.holiday_setback(hour, when) is None:
                row[i] = 21.0
    return rows if np.ndim(targets) > 1 else rows[0]


def _comfort_bounds(
''')
# one list of stores: the surviving share in the caps; a tank that is no store in neither side
put('''        if mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode):
            tanks.append(("buffer", p.buffer_tank_thermal_mass,
''', '''        if p.buffer_is_store if "surv" in _ARM else mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode):
            tanks.append(("buffer", p.buffer_tank_thermal_mass * caps.get("_kept", 1.0),
''')
put('''        if mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode):
            stored += p.buffer_tank_thermal_mass * _capped''', '''        if p.buffer_is_store if "surv" in _ARM else mixing_valve.buffer_modelled(p.several_zones, p.mixing_valve_mode):
            stored += p.buffer_tank_thermal_mass * caps.get("_kept", 1.0) * _capped''')
put('''        caps = self._settlement_caps(h.outdoor_temps, humidity=h.humidity, room_heat_kw=h.room_heat_kw)
        source_price = end_price(h.second_source, h.source_cost)
''', '''        caps = self._settlement_caps(h.outdoor_temps, humidity=h.humidity, room_heat_kw=h.room_heat_kw)
        source_price = end_price(h.second_source, h.source_cost)
        kept = {}
        if "surv" in _ARM:
            kept = {"_kept": self._buffer_survival(h.outdoor_temps, h.solar_gains, caps.get("buffer"), h.room_heat_kw)}
            caps = {**caps, **kept}
            dhw_caps = None if dhw_caps is None else {**dhw_caps, **kept}
''')
put('''            include_dhw=True, caps=dhw_caps, humidity=h.humidity, source_price=source_price)
        held_over = self._deferred_energy_cost(
            baseline_end, optimized_end, h.money_prices, h.outdoor_temps,
            caps=None,''', '''            include_dhw=True, caps=dhw_caps, humidity=h.humidity, source_price=source_price)
        if "ref" in _ARM:
            walked = h.initial_state if h.initial_state.wood_tank_temperature is None else replace(
                h.initial_state, wood_tank_temperature=_NO_WOOD_TANK_C)
            (held_kw, _), (own_kw, own_end) = (self._compute_baseline_power(
                weather, h.initial_state, h.dt, reference_targets, start=at, step_hours=h.step_hours) for at in (None, walked))
            own_end = _sharing_wood_side(own_end, baseline_end)
            fewer = float(np.sum(held_kw) - np.sum(own_kw)) * h.dt * _refill_price(h.money_prices)
            return end + fewer - self._deferred_energy_cost(
                baseline_end, own_end, h.money_prices, h.outdoor_temps, caps=caps, humidity=h.humidity, source_price=source_price)
        held_over = self._deferred_energy_cost(
            baseline_end, optimized_end, h.money_prices, h.outdoor_temps,
            caps=kept or None,''')
put("for c in (caps, None))\n", 'for c in (caps, {"_kept": caps["_kept"]} if "_kept" in caps else None))\n')
# the reference's rooms get what the pump has beside its tank
put("        house, state = opened_house(p, state)\n\n        for i in range(n_steps):\n            target = targets[i]\n            required_thermal", '''        house, state = opened_house(p, state)
        room_kw = p.max_electrical_power
        if "refd" in _ARM and p.dhw_enabled:
            tank_c = p.dhw_tank_setpoint
            c = max(self.model.marginal_cop(float(np.mean(outdoor_temps)), "dhw", tank_c, mean_humidity(humidity)), 1e-3)
            lost = p.dhw_store.ua_kw_per_c * max(tank_c - p.dhw_store.ambient_c, 0.0)
            from .thermal_model import dhw_power_kw
            room_kw = max(0.0, room_kw - dhw_power_kw(p, tank_c, (p.dhw_draw_power + lost) / c, c))

        for i in range(n_steps):
            target = targets[i]
            required_thermal''')
put("power_for_heat_kw(p, cop, required_thermal), p.max_electrical_power)\n            baseline_power[i]",
    "power_for_heat_kw(p, cop, required_thermal), room_kw)\n            baseline_power[i]")
# the first guess stays the thermostat of today; only the money's reference has the tank beside it
put("        anchor_power = ref.baseline_power\n", """        anchor_power = ref.baseline_power
        if "anc" in _ARM:
            self._whole_pump = True
            try:
                anchor_power = self._compute_baseline_power(ref.weather, h.initial_state, h.dt, h.comfort_targets, step_hours=h.step_hours)[0]
            finally:
                self._whole_pump = False
""")
put('if "refd" in _ARM and p.dhw_enabled:', 'if "refd" in _ARM and p.dhw_enabled and not getattr(self, "_whole_pump", False):')
# one rule for every house of several zones, both paths: descend, then once more from the two lowest ends over the smoothed floor
put("def _gil_yield() -> None:\n", """def _second_descent(opt: HeatPumpOptimizer, res: Any, pair: tuple[Any, Any], bounds: list[tuple[float, float]], maxiter: int, args: tuple[Any, ...] = ()) -> Any:
    if not opt.model.params.several_zones:
        return res
    ends = [np.asarray(x, dtype=float) for x in res.ends[:_CONTINUATION_KEPT]]
    moved = _smoothed(opt, pair, bounds, "best", ends, maxiter, args)[:-1]
    if not moved:
        return res
    again = _multi_start_minimize(pair[0], moved, bounds, args=args, maxiter=maxiter, batch_objective=pair[1])
    low, high = (again, res) if again.fun < res.fun else (res, again)
    low.evaluations, low.ends = res.evaluations + again.evaluations, np.array(_unique_starts([*low.ends, *high.ends]))
    return low


def _gil_yield() -> None:
""")
put("""    pair = _descent_pair(opt, objective, objective_batch, descent)
    res = _multi_start_minimize(
""", """    pair = _descent_pair(opt, objective, objective_batch, descent)
    if "one" in _ARM:
        return _second_descent(opt, _multi_start_minimize(pair[0], starts, bounds, args=(dhw_plan,), maxiter=300, batch_objective=pair[1]), pair, bounds, 300, (dhw_plan,))
    res = _multi_start_minimize(
""")
put("""batch_objective=descent_batch, move_starts=move_starts)
""", """batch_objective=descent_batch, **({} if "one" in _ARM else {"move_starts": move_starts}))
            if "one" in _ARM:
                result = _second_descent(self, result, (descent, descent_batch), bounds, 200)
""")
# one judgement of missed hot water: both comparisons price the tank at the hot water's own draw
put("""            valve_targets=h.valve_targets)[4]
        return plan.objective_value""", """            valve_targets=h.valve_targets)[4]
        if "judge" in _ARM:
            at = WeatherSeries.from_horizon(h)
            walk_of = partial(opt.model.simulate_trajectory_with_dhw, initial_state=h.initial_state, space_power_schedule=space, dhw_power_schedule=dhw,
                              weather=at, dt_hours=h.dt, step_hours=h.step_hours, dhw_draw_rates=draw_rates, valve_targets=h.valve_targets)
            tank = planned_tank(opt.model, None, walk_of, dhw, at, h.initial_state.dhw_temperature, draw_rates, h.dt)
        return plan.objective_value""")
open(P, "w").write(s)
